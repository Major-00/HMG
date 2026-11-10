# Nov 9 polish, after the first Studio build of the merged map. Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/polish_nov9.py").read(), ns); ns["hub_walls2_checker"](); ns["reef_floor_cells"]()
# 1. hub_walls2_checker(): the hub's upper wall terraces (Hub_B9_Walls2_F_Md_Stone / _Stone2) were plain
#    single boxes above a checkered lower wall. Their hub-facing face gets the same checker: 8-unit
#    (10-stud) squares on the lower wall's own grid and parity, each square its own 1-unit-deep part
#    cut out of the terrace (never a thin tile over a slab). Rebuilt from the original boxes, which
#    are stored on the objects (custom property "orig_boxes"), so it can be run again.
# 2. reef_floor_cells(): the Reef's floor was one slab missing faces (so it exported as a smooth mesh)
#    with zero-thickness checker planes on top. It becomes real 16-unit (20-stud) cells, each its own
#    box on the stud grid, in Reef_Sand and Rf_Sand2, so the floor can carry studs like every other biome.
import bpy, bmesh, json
from mathutils import Matrix

def _boxes(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen = set(); res = []
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        st = [v0]; seen.add(v0.index); vs = []
        while st:
            v = st.pop(); vs.append(v.co.copy())
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index); st.append(w)
        res.append([round(min(c[i] for c in vs), 3) for i in range(3)] + [round(max(c[i] for c in vs), 3) for i in range(3)])
    bm.free()
    return res

def _write(o, boxes):
    bm = bmesh.new()
    for x0, y0, z0, x1, y1, z1 in boxes:
        M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    bm.to_mesh(o.data); bm.free(); o.data.update()

def _cells(lo, hi, origin, step=8.0):
    import math
    k = math.floor((lo - origin) / step)
    while origin + k * step < hi:
        a, b = max(lo, origin + k * step), min(hi, origin + (k + 1) * step)
        if b - a > 1e-6:
            yield k, a, b
        k += 1

def hub_walls2_checker():
    S, S2 = bpy.data.objects["Hub_B9_Walls2_F_Md_Stone"], bpy.data.objects["Hub_B9_Walls2_F_Md_Stone2"]
    orig = []
    for o in (S, S2):
        if "orig_boxes" not in o:
            o["orig_boxes"] = json.dumps(_boxes(o))
        orig.append(json.loads(o["orig_boxes"]))
    out = {0: [], 1: []}   # 0 = Md_Stone, 1 = Md_Stone2
    tiles = 0
    for mi, boxes in enumerate(orig):
        for x0, y0, z0, x1, y1, z1 in boxes:
            # which wall, and which face looks into the hub
            if y1 <= -91.5:      # back wall: face +y; the lower wall's squares start on x = 8k, Stone where (k + row) is odd
                front = y1 > -100
                zs = z0 if front else 40.0
                out[mi].append([x0, y0, z0, x1, y1 - 1, z1])
                for k, a, b in _cells(x0, x1, 0.0):
                    for r, c, d in _cells(zs, z1, 0.0):
                        out[0 if (k + r) % 2 else 1].append([a, y1 - 1, c, b, y1, d]); tiles += 1
            else:                 # side walls: face toward x = 0; squares start on y = 4 + 8k, same parity rule
                east = x0 > 0
                inner = abs(x0 if east else x1) < 185
                zs = z0 if inner else 24.0
                if east:
                    out[mi].append([x0 + 1, y0, z0, x1, y1, z1]); fx = (x0, x0 + 1)
                else:
                    out[mi].append([x0, y0, z0, x1 - 1, y1, z1]); fx = (x1 - 1, x1)
                for k, a, b in _cells(y0, y1, 4.0):
                    for r, c, d in _cells(zs, z1, 0.0):
                        out[0 if (k + r) % 2 else 1].append([fx[0], a, c, fx[1], b, d]); tiles += 1
    _write(S, out[0]); _write(S2, out[1])
    return {"tiles": tiles, "stone": len(out[0]), "stone2": len(out[1])}

def reef_floor_cells():
    sand = bpy.data.objects["Biome05_CoralReef_Reef_Sand"]
    sand2 = bpy.data.objects["Biome05_CoralReef_Extras_Rf_Sand2"]
    if "orig_cells" not in sand2:
        mw = sand2.matrix_world
        cells = set()
        for p in sand2.data.polygons:
            xs = [(mw @ sand2.data.vertices[i].co).x for i in p.vertices]; ys = [(mw @ sand2.data.vertices[i].co).y for i in p.vertices]
            cells.add((round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))))
        sand2["orig_cells"] = json.dumps(sorted(cells))
        sand["orig_boxes"] = json.dumps(_boxes(sand))
    dark = set(tuple(c) for c in json.loads(sand2["orig_cells"]))
    x0, y0, z0, x1, y1, z1 = json.loads(sand["orig_boxes"])[0]      # -72, 960, -2, 72, 1335, 0
    a, b = [], []
    a.append([x0, y0, z0, -48, y1, z1]); a.append([48, y0, z0, x1, y1, z1])      # under the walls
    for kx in range(-3, 3):
        cx0, cx1 = kx * 16, kx * 16 + 16
        y = y0
        while y < y1:
            cy1 = min(y + 16, y1)
            (b if (cx0, round(y), cx1, round(cy1)) in dark else a).append([cx0, y, z0, cx1, cy1, z1])
            y = cy1
    _write(sand, a); _write(sand2, b)
    return {"sand": len(a), "sand2": len(b)}

# 3. settle(collections): after the Nov 9 reshape some props (the Geyser's skyline chimneys, snags,
#    column tops) were left hanging in the air above the lower, narrower walls. Every group of
#    touching pieces that isn't connected to the ground is found, and dropped straight down until
#    its lowest piece rests on what is under it. settle(..., apply=False) only reports.
def _islands_world(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    mw = o.matrix_world
    seen = set(); res = []
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        st = [v0]; seen.add(v0.index); idx = []
        while st:
            v = st.pop(); idx.append(v.index)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index); st.append(w)
        cs = [mw @ bm.verts[i].co for i in idx] if False else None
        res.append(idx)
    bm.free()
    out = []
    for idx in res:
        cs = [mw @ o.data.vertices[i].co for i in idx]
        out.append((idx, [min(c[k] for c in cs) for k in range(3)] + [max(c[k] for c in cs) for k in range(3)]))
    return out

def settle(collections, apply=True, tol=0.3, ground_z=5.0):
    items = []   # (object, vertex indices, aabb)
    for cn in collections:
        col = bpy.data.collections.get(cn)
        if not col:
            continue
        for o in col.objects:
            if o.type != 'MESH' or o.hide_get() or o.modifiers:
                continue
            for idx, bb in _islands_world(o):
                items.append((o, idx, bb))
    n = len(items)
    order = sorted(range(n), key=lambda i: items[i][2][0])
    parent = list(range(n))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for ai in range(n):                      # sweep on x
        i = order[ai]; a = items[i][2]
        for bi in range(ai + 1, n):
            j = order[bi]; b = items[j][2]
            if b[0] > a[3] + tol:
                break
            if b[1] <= a[4] + tol and a[1] <= b[4] + tol and b[2] <= a[5] + tol and a[2] <= b[5] + tol:
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[ra] = rb
    comps = {}
    for i in range(n):
        comps.setdefault(find(i), []).append(i)
    grounded = set()
    for r, mem in comps.items():
        if min(items[i][2][2] for i in mem) <= ground_z:
            grounded.update(mem)
    report = []
    for r, mem in comps.items():
        if mem[0] in grounded:
            continue
        zmin = min(items[i][2][2] for i in mem)
        base = [items[i][2] for i in mem if items[i][2][2] <= zmin + 0.5]
        support = None
        for g in grounded:
            c = items[g][2]
            if c[5] > zmin + 0.01:
                continue
            for b in base:
                if min(b[3], c[3]) - max(b[0], c[0]) > 0.2 and min(b[4], c[4]) - max(b[1], c[1]) > 0.2:
                    support = c[5] if support is None else max(support, c[5]); break
        drop = None if support is None else zmin - support
        bb = [min(items[i][2][k] for i in mem) for k in range(3)] + [max(items[i][2][k] for i in mem) for k in range(3)]
        report.append({"col": items[mem[0]][0].users_collection[0].name, "pieces": len(mem), "bb": [round(x, 1) for x in bb],
                       "mats": sorted(set(items[i][0].material_slots[0].material.name for i in mem if items[i][0].material_slots))[:4],
                       "drop": None if drop is None else round(drop, 2)})
        if apply and drop is not None and drop > tol:
            for i in mem:
                o, idx, _ = items[i]
                dz = (o.matrix_world.inverted().to_3x3() @ __import__("mathutils").Vector((0, 0, -drop)))
                for vi in idx:
                    o.data.vertices[vi].co += dz
                o.data.update()
    return report
