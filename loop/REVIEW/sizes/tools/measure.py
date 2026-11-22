import bpy, json, sys, os, glob
from mathutils import Vector
out = {}
skip = ("Eagle_styles", "Mammoth_sample")
for path in sorted(glob.glob("/Users/majorm/HMG/MaP/creatures/*.blend")):
    key = os.path.basename(path)[:-6]
    if key in skip: continue
    bpy.ops.wm.open_mainfile(filepath=path)
    rec = {"objects": []}
    for ob in bpy.data.objects:
        if ob.type != "MESH": continue
        me = ob.data
        mw = ob.matrix_world
        groups = {g.index: g.name for g in ob.vertex_groups}
        vg = {}
        for v in me.vertices:
            best = None
            for g in v.groups:
                if best is None or g.weight > best[1]: best = (g.group, g.weight)
            vg[v.index] = groups.get(best[0]) if best else None
        bb = {}
        vol = {}
        def add(name, co):
            b = bb.setdefault(name, [list(co), list(co)])
            for i in range(3):
                b[0][i] = min(b[0][i], co[i]); b[1][i] = max(b[1][i], co[i])
        for v in me.vertices:
            co = mw @ v.co
            add("_all", co); add(vg[v.index] or "_none", co)
        for p in me.polygons:
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            name = vg[p.vertices[0]] or "_none"
            for i in range(1, len(vs) - 1):
                vol[name] = vol.get(name, 0.0) + vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
        rec["objects"].append({"name": ob.name, "verts": len(me.vertices), "bb": bb, "vol": vol})
    out[key] = rec
json.dump(out, open(sys.argv[-1], "w"))
