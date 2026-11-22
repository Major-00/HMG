# TRY (Nov 9): the one-form Orb Tosser rings, made smooth. For a look only; never exported.
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/try_ringsmooth.py").read(), ns); ns["try_ringsmooth"]()
# Rule tried here: "the ground is blocks, the magic is smooth". Each Tosser's foot (pool, plinth, mound,
# pad) is a studded block on the stud grid like the map; the ring itself is smooth like the creatures
# and orbs (meshes stay unstudded, per the export rule). Same six forms and the same loop as try_ringhybrid.py.
# Review markers: white = the orb's ride and serve, gold = the player's lob back, then the pop.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

BASE = "/Users/majorm/HMG/MaP/tools/try_tosser.py"
COL = "TRY_RingSmooth_Nov9"
LINEUP = Vector((-80.0, -1500.0, 0.0))
STEP = -16.0
C = Vector((-1.0, -24.0, 4.5))
HANG = Vector((-0.6, -1.6, 2.5))
Y = Vector((0, 1, 0))

def P(a, r, dy=0.0, dz=0.0):
    t = math.radians(a)
    return Vector((C.x + math.cos(t) * r, C.y + dy, C.z + math.sin(t) * r + dz))

def radial(a):
    t = math.radians(a)
    return Vector((math.cos(t), 0, math.sin(t)))

class SKit:
    def __init__(s, mat):
        s.mat = mat; s.items = {}; s.curves = []
    def _add(s, m, item):
        s.items.setdefault(m, []).append(item)
    def sphere(s, m, c, r, sc=(1, 1, 1), rot=(0, 0, 0)):
        M = Matrix.Translation(Vector(c)) @ Euler([math.radians(x) for x in rot], 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((r * sc[0], r * sc[1], r * sc[2], 1))
        s._add(m, ("s", M))
    def box(s, m, c, size, rot=(0, 0, 0)):
        M = Matrix.Translation(Vector(c)) @ Euler([math.radians(x) for x in rot], 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        s._add(m, ("b", M))
    def crystal(s, m, base, d, L, w):
        d = Vector(d).normalized()
        M = Matrix.Translation(Vector(base) + d * (L / 2)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        s._add(m, ("c", M, L, w))
    def tube(s, m, pts, r, cyclic=False, radii=None):
        s.curves.append((m, [Vector(p) for p in pts], r, cyclic, radii))
    def build(s, prefix, col, origin):
        for m, items in s.items.items():
            me = bpy.data.meshes.new(prefix + "_" + m); bm = bmesh.new()
            for it in items:
                if it[0] == "s":
                    ret = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=it[1])
                    for f in {f for v in ret["verts"] for f in v.link_faces}:
                        f.smooth = True
                elif it[0] == "b":
                    bmesh.ops.create_cube(bm, size=1.0, matrix=it[1])
                else:
                    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=it[3], radius2=it[3] * 0.25, depth=it[2], matrix=it[1])
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(prefix + "_" + m, me); ob.data.materials.append(s.mat(m)); ob.location = origin
            col.objects.link(ob)
        for j, (m, pts, r, cyc, radii) in enumerate(s.curves):
            cu = bpy.data.curves.new("%s_Tube%02d_%s" % (prefix, j, m), 'CURVE')
            cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = 10; cu.use_fill_caps = True
            sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
            for i, p in enumerate(pts):
                sp.points[i].co = (p.x, p.y, p.z, 1)
                if radii:
                    sp.points[i].radius = radii[i]
            sp.use_cyclic_u = cyc; sp.order_u = 4; sp.use_endpoint_u = not cyc
            cu.materials.append(s.mat(m))
            ob = bpy.data.objects.new(cu.name, cu); ob.location = origin
            col.objects.link(ob)

def _arcp(a, b, h, u):
    return a.lerp(b, u) + Vector((0, 0, h * 4 * u * (1 - u)))

def markers(k, form, ride, launch):
    k.sphere("B_Hb_GoldGlow", form, 0.34)
    if ride:
        a0, a1, r, dy = ride
        for n in range(1, 10):
            k.sphere("B_Md_White", P(a0 + (a1 - a0) * n / 10, r, dy), 0.09)
    for n in range(1, 12):
        k.sphere("B_Md_White", _arcp(launch, HANG, 1.6, n / 12), 0.1)
    for n in range(1, 15):
        k.sphere("B_Hb_Gold", _arcp(HANG, C, 4.0, n / 12), 0.14)
    pop = _arcp(HANG, C, 4.0, 1.2)
    for a in range(0, 360, 45):
        r = math.radians(a)
        k.sphere("B_Hb_GoldGlow", pop + Vector((math.cos(r) * 0.8, 0, math.sin(r) * 0.8)), 0.13)
    k.sphere("B_Hb_GoldGlow", HANG, 0.34)

def circle(r, n, dy=0.0, wob=None):
    out = []
    for i in range(n):
        a = i * 360 / n
        w = wob(a) if wob else (0, 0)
        out.append(P(a, r + w[0], dy + w[1]))
    return out

def s1(k):   # Treetops: a living hoop of bent wood
    r = 3.0
    k.box("B_Md_Grass", (C.x, C.y, 0.3), (4.4, 2.6, 0.6))                      # studded foot
    k.box("B_Md_Grass2", (C.x, C.y, 0.62), (3.6, 2.0, 0.05))
    n = 28
    pts = circle(r, n, wob=lambda a: (0.08 * math.sin(math.radians(3 * a)), 0.12 * math.sin(math.radians(2 * a))))
    radii = [1 + 0.5 * max(0.0, -math.sin(math.radians(i * 360 / n))) for i in range(n)]
    k.tube("B_Md_Trunk", pts, 0.38, cyclic=True, radii=radii)
    for a, dx in ((-118, -1.7), (-90, 0.2), (-62, 1.7)):                          # roots into the mound
        k.tube("B_Md_Trunk", [P(a, r - 0.1), P(a, r + 0.35), Vector((C.x + dx * 0.8, C.y + 0.15, 1.0)), Vector((C.x + dx, C.y + 0.3, 0.62))], 0.3, radii=[1.0, 0.9, 0.7, 0.45])
    vine = []
    for i in range(140):                                                          # a vine winding over the top
        t = i / 139; a = 200 - 220 * t; w = math.radians(7 * 360 * t)
        vine.append(P(a, r) + radial(a) * math.cos(w) * 0.47 + Y * math.sin(w) * 0.47)
    k.tube("B_Jr_Vine", vine, 0.07)
    for j, a in enumerate(range(10, 176, 15)):                                    # the canopy
        sz = 0.75 + 0.25 * ((j * 7) % 3) / 2
        k.sphere("B_Md_Leaf" if j % 2 else "B_Md_Leaf2", P(a, r + 0.6 + 0.15 * (j % 2), 0.15 * (((j * 5) % 3) - 1)), sz, (1.2, 1.0, 0.85), (0, -a, 0))
    for j, a in enumerate(range(35, 150, 28)):
        k.sphere("B_Md_Leaf2" if j % 2 else "B_Md_Leaf", P(a, r + 1.25, -0.1), 0.55, (1.2, 1.0, 0.85), (0, -a, 0))
    for a, m in ((40, "B_Md_White"), (75, "B_Hb_Gold"), (110, "B_Md_White"), (145, "B_Hb_Gold"), (95, "B_Md_White")):
        k.sphere(m, P(a, r + 1.35, 0.55), 0.14)
    k.tube("B_Md_Trunk", [P(90, r - 0.3), P(90, r - 0.55, 0.05), P(90, r - 0.8)], 0.05)   # the fruit stem
    for a, tilt in ((-102, 25), (-78, -25)):                                     # the springy leaf cup
        k.sphere("B_Md_Leaf2", P(a, r - 0.5, 0.3), 0.42, (1.2, 0.5, 0.35), (0, tilt, 0))
    markers(k, P(90, r - 1.1), (80, -80, r - 0.6, 0.35), P(-90, r - 0.75, 0.4))

def s2(k):   # Cloud Base: a smoke-ring of cloud
    for i in range(18):
        a = i * 20 + 5; rad = 0.8 + 0.25 * ((i * 7) % 3) / 2
        k.sphere("B_Hb_Puff", P(a, 3.2 + 0.1 * (((i * 5) % 3) - 1), 0.15 * (((i * 3) % 3) - 1)), rad, (1, 0.85, 0.9))
    for i in range(9):
        k.sphere("B_Hb_Puff", P(i * 40 + 25, 3.95, -0.1), 0.5)
    for i in range(10):
        k.sphere("B_Hb_PuffBlue", P(200 + i * 14, 3.25, -0.3, -0.35), 0.62, (1, 0.8, 0.6))
    k.sphere("B_Hb_Puff", P(90, 3.5, 0.1, 0.3), 1.15, (1.1, 0.9, 0.9))            # the glowing top puff
    for a0 in (110, 170, 230):                                                   # the swirl on the face
        k.tube("B_Hb_Pale", [P(a0 + 45 * t / 5, 2.5 + 0.12 * t / 5, 0.8) for t in range(6)], 0.06)
    k.box("B_Hb_PuffBlue", (C.x, C.y, 0.2), (3.4, 2.0, 0.4))                      # studded foot
    for dx, r in ((-1.0, 0.55), (0.0, 0.62), (1.0, 0.5)):
        k.sphere("B_Hb_Puff", (C.x + dx, C.y + 0.2, 0.6), r, (1, 0.9, 0.8))
    markers(k, P(90, 2.75, 0.75), (100, 260, 2.75, 0.75), P(-90, 2.75, 0.75))

def s3(k):   # Cloud Nine: a water loop leaping out of a stone pool
    r = 3.0
    k.box("B_Md_Rock", (C.x, C.y, 0.55), (5.6, 3.2, 1.1))                        # studded pool
    for i in range(10):
        t = math.radians(i * 36 + 10)
        k.box("B_Md_Rock2" if i % 2 else "B_Md_Rock", (C.x + math.cos(t) * 2.6, C.y + math.sin(t) * 1.45, 1.2 + (i % 3) * 0.06), (0.9, 0.6, 0.5 + (i % 3) * 0.1), (0, 0, i * 36 + 100))
    for i in (1, 4, 7):
        t = math.radians(i * 36 + 10)
        k.box("B_Jr_Moss", (C.x + math.cos(t) * 2.6, C.y + math.sin(t) * 1.45, 1.5), (0.6, 0.4, 0.08), (0, 0, i * 36 + 100))
    k.box("B_Hb_Water", (C.x, C.y, 1.12), (4.4, 2.3, 0.08))
    path = [Vector((C.x + math.cos(math.radians(-55)) * r * 0.85, C.y, 0.95))] + [P(-55 + 290 * i / 20, r) for i in range(21)] + [Vector((C.x + math.cos(math.radians(235)) * r * 0.85, C.y, 0.95))]
    radii = [1.35, 1.15] + [1.0] * 19 + [1.15, 1.35]
    k.tube("B_Hb_Water", path, 0.42, radii=radii)
    k.tube("B_Md_White", [P(-25 + 220 * i / 14, r + 0.3, 0.12) for i in range(15)], 0.06)   # the foam crest
    k.tube("B_Fb_Turq", [P(-40 + 250 * i / 16, r - 0.3, 0.25) for i in range(17)], 0.07)
    for a in (-55, 235):
        b = Vector((C.x + math.cos(math.radians(a)) * r * 0.85, C.y, 1.2))
        for dx, dy, rr in ((0, 0.3, 0.35), (0.35, -0.2, 0.26), (-0.35, -0.1, 0.24), (0.1, 0.6, 0.18)):
            k.sphere("B_Md_White", b + Vector((dx, dy, 0)), rr, (1, 1, 0.6))
    for dx, dz in ((-3.6, 3.0), (3.0, 4.4), (3.7, 2.3), (-2.7, 5.8), (0.5, 7.9)):
        k.sphere("B_Hb_Water", (C.x + dx, C.y + 0.2, dz), 0.12, (1, 1, 1.4))
    markers(k, P(232, r, 0.45), (225, -45, r, 0.45), P(-50, r, 0.45))

def s4(k):   # High Sky: a whirlwind turned on its side
    for s, m in enumerate(["B_Hb_Pale", "B_Hb_PuffBlue", "B_Md_White"]):
        pts, radii = [], []
        for i in range(60):
            t = i / 59
            pts.append(P(s * 120 + 720 * t, 3.4 - 1.1 * t, -2.6 * t)); radii.append(1 - 0.6 * t)
        k.tube(m, pts, 0.2, radii=radii)
    k.tube("B_Hb_Pale", circle(3.55, 24, 0.05), 0.1, cyclic=True)                # the clean front lip
    for i in range(10):                                                          # feathers caught in the edge
        a = i * 36 + 10
        k.sphere("B_Md_White", P(a, 4.2, 0.05), 0.62, (0.16, 0.08, 1.0), (0, 90 - a, 0))
        k.sphere("B_Hb_Gold", P(a, 4.85, 0.05), 0.13)
    tail = []
    for i in range(30):
        t = i / 29; w = math.radians(3 * 360 * t); rr = 0.7 - 0.4 * t
        tail.append(Vector((C.x + math.cos(w) * rr, C.y + math.sin(w) * rr, 0.15 + 1.2 * t)))
    k.tube("B_Hb_PuffBlue", tail, 0.06)
    k.box("B_Hb_Stone2", (C.x, C.y, 0.06), (1.6, 1.6, 0.12))                     # studded plate
    markers(k, P(90, 3.4, 0.35), (100, 260, 3.4, 0.35), P(-90, 3.3, 0.4))

def s5(k):   # Stratosphere: a split geode standing on end
    n = 24
    k.tube("B_Tg_Rock", circle(3.6, n), 0.85, cyclic=True, radii=[1 + 0.15 * (((i * 7) % 3) - 1) for i in range(n)])
    for a in range(15, 360, 50):
        k.sphere("B_Tg_Rock2", P(a, 4.3, -0.2), 0.5, (1, 0.9, 0.8))
    k.tube("B_Tg_CaveGlow", circle(2.8, 24, 0.6), 0.09, cyclic=True)
    k.tube("B_Tg_CaveGlow", circle(2.8, 24, -0.6), 0.09, cyclic=True)
    for i in range(20):
        a = i * 18 + 5
        if 245 < a < 295:
            continue
        L = 0.45 + 0.2 * ((i * 5) % 3)
        mat = ["B_Hb_Crystal", "B_Tg_Crystal", "B_Tg_IceLight"][i % 3]
        k.crystal(mat, P(a, 2.85, 0.35 * (((i * 3) % 3) - 1)), -radial(a), L, 0.17)
    for sdeg, L in ((-25, 0.7), (0, 0.95), (25, 0.7)):                            # the growing cluster at the bottom
        d = Vector((math.sin(math.radians(sdeg)), 0, math.cos(math.radians(sdeg))))
        k.crystal("B_Tg_Crystal" if sdeg == 0 else "B_Hb_Crystal", P(-90, 2.85, 0.2), d, L, 0.24)
    k.box("B_Tg_Rock", (C.x, C.y, 0.45), (3.2, 2.4, 0.9))                         # studded plinth
    for dx, s in ((-1.9, 0.8), (1.8, 0.7)):
        k.box("B_Tg_Rock2", (C.x + dx, C.y + 0.4, s / 2), (s, s, s), (0, 0, 30))
    markers(k, P(-90, 1.55, 0.2), None, P(-90, 1.55, 0.3))

def s6(k):   # Edge of Space: a broken moon ring wrapped in aurora
    r = 3.1
    for a0, a1, n in ((40, 190, 12), (215, 385, 14)):
        k.tube("B_Hb_Pale", [P(a0 + (a1 - a0) * i / (n - 1), r) for i in range(n)], 0.6, radii=[0.7 if i in (0, n - 1) else 1 + 0.15 * (((i * 7) % 3) - 1) for i in range(n)])
    for a, rr in ((198, 0.38), (207, 0.28), (28, 0.35), (35, 0.22)):              # chunks drifting in the breaks
        k.sphere("B_Hb_Pale", P(a, r + 0.1, 0.1), rr, (1, 0.9, 1))
    for a in (60, 120, 160, 245, 300, 350):
        k.sphere("B_Vx_Basalt", P(a, r, 0.55), 0.3, (1, 0.12, 1))
    for s, m in enumerate(["B_Ts_AuroraGreen", "B_Ts_AuroraTeal", "B_Ts_AuroraViolet"]):
        pts = []
        for i in range(160):
            t = i / 159; a = 360 * t; w = math.radians(6 * 360 * t + s * 120)
            pts.append(P(a, r) + radial(a) * math.cos(w) * 0.82 + Y * math.sin(w) * 0.82)
        k.tube(m, pts, 0.06)
    k.tube("B_Ts_AuroraViolet", [P(20 + 150 * i / 10, 4.1, -0.6) for i in range(11)], 0.07)
    k.tube("B_Ts_AuroraTeal", [P(200 + 130 * i / 9, 4.1, -0.6) for i in range(10)], 0.07)
    k.tube("B_Ts_AuroraGreen", [P(60 + 80 * i / 6, 4.5, -1.0) for i in range(7)], 0.05)
    for i in range(9):
        k.sphere("B_Md_White", P(i * 40 + 20, 4.7 + 0.3 * (i % 2), -0.2), 0.09)
    k.box("B_Vx_Basalt", (C.x, C.y, 0.1), (2.6, 2.0, 0.2))                       # studded pad
    k.tube("B_Ts_AuroraViolet", [Vector((C.x + math.cos(math.radians(i * 30)) * 0.8, C.y + math.sin(math.radians(i * 30)) * 0.8, 0.24)) for i in range(12)], 0.05, cyclic=True)
    markers(k, P(90, r - 0.85, 0.45), (80, -80, r - 0.85, 0.45), P(-90, r - 0.85, 0.45))

S = [s1, s2, s3, s4, s5, s6]

def _cam(col, name, eye, at, lens):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    col.objects.link(cam)
    cam.location = eye; cam.rotation_euler = (at - eye).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; cam.data.clip_end = 6000

def try_ringsmooth():
    ns = {}; exec(open(BASE).read(), ns)
    for nm, rgb in (("B_Ts_AuroraGreen", (0.25, 0.95, 0.55)), ("B_Ts_AuroraTeal", (0.2, 0.8, 0.95)), ("B_Ts_AuroraViolet", (0.62, 0.38, 0.98))):
        ns["_mat"](nm, rgb, 2.0)
    old = bpy.data.collections.get(COL)
    if old:
        for o in list(old.all_objects):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.curves if isinstance(d, bpy.types.Curve) else bpy.data.cameras).remove(d)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(COL)
    bpy.context.scene.collection.children.link(col)
    g = ns["Kit"](); g.box("B_Md_Grass", (STEP * 2.5, -12, -0.2), (abs(STEP) * 6 + 10, 40, 0.4)); g.build("RSMO_Ground", col, LINEUP)
    for i in range(6):
        name = "RSMO_T%d_%s" % (i + 1, ns["NAMES"][i].replace(" ", ""))
        at = LINEUP + Vector((i * STEP, 0, 0))
        k = SKit(ns["_mat"]); S[i](k); k.build(name, col, at)
        p = ns["Kit"](); ns["player"](p, (0, 0, 0)); p.build(name + "_Player", col, at)
        _cam(col, "CAM_TRY_RingSmooth_T%d" % (i + 1), at + Vector((C.x + 6.5, -12.5, 6.0)), at + Vector((C.x, C.y, 4.0)), 35)
    mid = LINEUP + Vector((STEP * 2.5, 0, 0))
    _cam(col, "CAM_TRY_RingSmooth", mid + Vector((0, 64, 28)), mid + Vector((0, -11, 1)), 24)
    return {"objects": len(col.objects)}
