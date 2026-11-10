# TRY (Nov 9): the Orb Tosser as one form ("hybrid"). For a look only; never exported.
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/try_ringhybrid.py").read(), ns); ns["try_ringhybrid"]()
# Each tier's element IS the ring; no machine sits in or under it. The orb forms on the rim,
# rides the element around, and is flung off the bottom to the player's hang point; the player lobs
# it back through the clear middle, where it pops.
#   1 Treetops: a living hoop of bent wood; the orb ripens at the top, rolls down inside, the springy foot flicks it.
#   2 Cloud Base: a smoke-ring of cloud; the orb glows up in the top puff, swirls down the left, a puff blows it out.
#   3 Cloud Nine: a water loop leaping out of a stone pool; the orb bubbles up at the left foot, rides the loop over, the jet kicks it.
#   4 High Sky: a sideways whirlwind funnel; the orb spins down the front lip and is spat out.
#   5 Stratosphere: a split geode standing on end; the orb grows in the crystals at the bottom and the light fires it.
#   6 Edge of Space: a broken moon ring wrapped in aurora; the orb slides down the aurora and is let go.
# Review markers (not game art): white = the orb's ride and serve, gold = the player's lob back, then the pop.
import bpy, math
from mathutils import Vector

BASE = "/Users/majorm/HMG/MaP/tools/try_tosser.py"
COL = "TRY_RingHybrid_Nov9"
LINEUP = Vector((-80.0, -1300.0, 0.0))
STEP = -16.0
C = Vector((-1.0, -24.0, 4.5))
HANG = Vector((-0.6, -1.6, 2.5))

def P(a, r, dy=0.0, dz=0.0):
    t = math.radians(a)
    return Vector((C.x + math.cos(t) * r, C.y + dy, C.z + math.sin(t) * r + dz))

def arc(k, mats, a0, a1, r, seg, thick, depth, dy=0.0, jit=0.0):
    chord = 2 * math.pi * r * abs(a1 - a0) / 360 / seg * 1.14
    for i in range(seg):
        a = a0 + (a1 - a0) * (i + 0.5) / seg
        rr = r + jit * (((i * 7) % 3) - 1)
        k.box(mats[i % len(mats)], P(a, rr, dy), (chord, depth, thick), (0, -(a + 90), 0))

def spike(k, mat, a, r, L, w, dy=0.0):   # a block pointing along the radius (inward if L < 0)
    k.box(mat, P(a, r + L / 2, dy), (w, w, abs(L)), (0, 90 - a, 0))

def _arcp(a, b, h, u):
    return a.lerp(b, u) + Vector((0, 0, h * 4 * u * (1 - u)))

def markers(ns, k, form, ride, launch):
    ns["orb"](k, form)
    if ride:
        a0, a1, r, dy = ride
        for n in range(1, 10):
            k.box("B_Md_White", P(a0 + (a1 - a0) * n / 10, r, dy), (0.15, 0.15, 0.15), (45, 45, 0))
    for n in range(1, 12):
        k.box("B_Md_White", _arcp(launch, HANG, 1.6, n / 12), (0.16, 0.16, 0.16), (45, 45, 0))
    for n in range(1, 15):
        k.box("B_Hb_Gold", _arcp(HANG, C, 4.0, n / 12), (0.24, 0.24, 0.24), (0, 45, 45))
    pop = _arcp(HANG, C, 4.0, 1.2)
    for a in range(0, 360, 45):
        r = math.radians(a)
        k.box("B_Hb_GoldGlow", pop + Vector((math.cos(r) * 0.8, 0, math.sin(r) * 0.8)), (0.22, 0.22, 0.22), (0, a, 45))
    ns["orb"](k, HANG)

def h1(ns, k):   # Treetops: a living hoop of bent wood
    r = 3.0
    k.box("B_Md_Grass", (C.x, C.y, 0.25), (5.4, 3.2, 0.5))
    k.box("B_Md_Grass2", (C.x, C.y, 0.52), (4.0, 2.4, 0.08))
    arc(k, ["B_Md_Trunk"], -90, 270, r, 24, 0.8, 0.85)
    arc(k, ["B_Wh_Trunk"], -60, 240, r + 0.05, 14, 0.12, 0.2, dy=0.45)          # bark streaks on the face
    for a in (-120, -90, -60):                                                    # root flare into the mound
        p = P(a, r)
        k.box("B_Md_Trunk", (p.x, p.y, (p.z + 0.4) / 2), (0.9, 0.9, p.z - 0.4 + 0.3), (0, (a + 90) * 0.5, 0))
    for a in (-140, -40):
        p = P(a, r + 0.3)
        k.box("B_Md_Trunk", (p.x, p.y + 0.3, 0.6), (1.3, 0.35, 0.3), (0, 0, a))
    for i, a in enumerate(range(15, 170, 20)):                                    # the canopy along the top
        blob = ns["blob"]
        blob(k, ["B_Md_Leaf", "B_Md_Leaf2"], P(a, r + 0.85), [(0, 0, 0, 1.0), (0.3, -0.25, 0.3, 0.6), (-0.3, 0.3, 0.2, 0.55)])
    for a, m in ((40, "B_Md_White"), (95, "B_Hb_Gold"), (140, "B_Md_White"), (65, "B_Hb_Gold")):
        k.box(m, P(a, r + 1.45, -0.3), (0.28, 0.28, 0.28), (0, 45, 0))
    k.box("B_Md_Trunk", P(90, r - 0.55, 0.15), (0.12, 0.12, 0.45))               # the fruit stem
    for a in (-100, -80):                                                          # the springy leaf cup at the foot
        k.box("B_Md_Leaf2", P(a, r - 0.45, 0.45), (0.6, 0.35, 0.18), (0, -(a + 90) + (25 if a < -90 else -25), 0))
    markers(ns, k, P(90, r - 0.95, 0.3), (80, -80, r - 0.6, 0.45), P(-90, r - 0.6, 0.5))

def h2(ns, k):   # Cloud Base: a smoke-ring of cloud
    r = 3.2
    for i in range(16):
        a = i * 22.5
        sz = 1.15 + 0.35 * ((i * 5) % 3) / 2
        p = P(a, r)
        k.box("B_Hb_Puff", p, (sz, sz * 0.95, sz), (0, (i * 23) % 40, 0))
        k.box("B_Hb_PuffBlue", P(a, r + 0.15, -0.35), (sz * 0.75, 0.3, sz * 0.75), (0, (i * 23) % 40, 0))
        if i % 3 == 0:
            k.box("B_Hb_Puff", P(a, r + 0.75, 0.2), (sz * 0.6, sz * 0.6, sz * 0.55))
    for a0 in (100, 160, 220):                                                    # the swirl on the face
        arc(k, ["B_Hb_Pale"], a0, a0 + 40, r - 0.25, 4, 0.12, 0.1, dy=0.75)
    k.box("B_Hb_PuffBlue", (C.x, C.y, 0.25), (4.2, 2.2, 0.5))                     # a low bank under it, never inside
    ns["blob"](k, ["B_Hb_Puff"], Vector((C.x, C.y, 0.55)), [(-1.4, 0, 0, 0.9), (0, 0.2, 0.1, 0.8), (1.3, -0.1, 0, 0.9)])
    k.box("B_Hb_Puff", P(90, r + 0.2, 0.0, 0.35), (1.7, 1.4, 1.3))                # the glowing top puff
    markers(ns, k, P(90, r - 0.35, 0.75), (100, 260, r - 0.35, 0.75), P(-90, r - 0.35, 0.75))

def h3(ns, k):   # Cloud Nine: a water loop leaping out of a stone pool
    r = 3.0
    k.box("B_Md_Rock", (C.x, C.y, 0.55), (5.6, 3.2, 1.1))
    for i in range(10):
        t = math.radians(i * 36 + 10)
        k.box("B_Md_Rock2" if i % 2 else "B_Md_Rock", (C.x + math.cos(t) * 2.6, C.y + math.sin(t) * 1.45, 1.2 + (i % 3) * 0.06),
              (0.9, 0.6, 0.5 + (i % 3) * 0.1), (0, 0, i * 36 + 100))
    for i in (1, 4, 7):
        t = math.radians(i * 36 + 10)
        k.box("B_Jr_Moss", (C.x + math.cos(t) * 2.6, C.y + math.sin(t) * 1.45, 1.5), (0.6, 0.4, 0.08), (0, 0, i * 36 + 100))
    k.box("B_Hb_Water", (C.x, C.y, 1.12), (4.4, 2.3, 0.08))
    arc(k, ["B_Hb_Water", "B_Fb_Turq"], -55, 235, r, 22, 0.55, 0.65)
    arc(k, ["B_Hb_GemWater"], -40, 220, r + 0.05, 16, 0.18, 0.7)
    for a in range(-30, 220, 30):
        k.box("B_Md_White", P(a, r + 0.32, 0.1), (0.4, 0.4, 0.2), (0, -(a + 90), 0))
    for a, dz in ((-55, -0.35), (235, -0.35)):                                    # where the loop dives back in
        k.box("B_Md_White", P(a, r, 0, dz), (0.9, 0.9, 0.25))
    for dx, dz in ((-3.4, 3.0), (2.9, 4.2), (3.5, 2.2), (-2.6, 5.6)):
        k.box("B_Hb_Water", (C.x + dx, C.y + 0.2, dz), (0.16, 0.16, 0.24))
    flat = ns["flat_ring"]; flat(k, "B_Fb_Turq", Vector(P(235, r - 0.1)[:2] + (1.18,)), 0.45, 8, 0.08, 0.04)
    markers(ns, k, P(232, r, 0.4), (225, -45, r, 0.4), P(-50, r, 0.4))

def h4(ns, k):   # High Sky: a sideways whirlwind funnel
    mats = ["B_Hb_Pale", "B_Hb_PuffBlue", "B_Md_White", "B_Hb_Pale"]
    for j in range(4):
        r = 3.4 - 0.35 * j
        a0 = j * 25
        arc(k, [mats[j]], a0, a0 + 320, r, 16, 0.34 - 0.04 * j, 0.5, dy=-0.85 * j)
    for i in range(12):                                                          # feathers caught in the outer edge
        a = i * 30 + 10
        spike(k, "B_Md_White", a, 3.6, 1.1, 0.3, dy=0.05)
        k.box("B_Hb_Gold", P(a, 4.75, 0.05), (0.22, 0.22, 0.22), (0, 45 - a, 0))
    for i in range(6):                                                           # the gust tail touching the ground
        t = math.radians(i * 70)
        k.box("B_Hb_Pale" if i % 2 else "B_Hb_PuffBlue", (C.x + math.cos(t) * 0.5, C.y + math.sin(t) * 0.5, 0.15 + i * 0.16),
              (0.9 - i * 0.06, 0.2, 0.14), (0, 0, i * 70 + 90))
    k.box("B_Hb_Stone2", (C.x, C.y, 0.03), (1.6, 1.6, 0.06), (0, 0, 45))
    markers(ns, k, P(90, 3.4, 0.35), (100, 260, 3.4, 0.35), P(-90, 3.3, 0.4))

def h5(ns, k):   # Stratosphere: a split geode standing on end
    r = 3.0
    arc(k, ["B_Tg_Rock", "B_Tg_Rock2"], 0, 360, r + 0.55, 16, 1.1, 1.6, jit=0.12)
    arc(k, ["B_Tg_CaveGlow"], 0, 360, r - 0.02, 20, 0.14, 1.65)
    for i in range(22):                                                          # crystals lining the hollow
        a = i * (360 / 22) + 4
        L = 0.45 + 0.25 * ((i * 5) % 3)
        mat = ["B_Hb_Crystal", "B_Tg_Crystal", "B_Tg_IceLight"][i % 3]
        spike(k, mat, a, r, -L, 0.32, dy=0.3 * (((i * 3) % 3) - 1))
    k.box("B_Tg_Rock", (C.x, C.y, 0.45), (3.2, 2.4, 0.9), (0, 0, 8))
    for dx, s in ((-1.9, 0.8), (1.8, 0.7)):
        k.box("B_Tg_Rock2", (C.x + dx, C.y + 0.4, s / 2), (s, s, s), (0, 0, 30))
    for a, L in ((-110, -1.1), (-90, -1.4), (-72, -1.0)):                         # the growing cluster at the bottom
        spike(k, "B_Tg_Crystal" if a == -90 else "B_Hb_Crystal", a, r, L, 0.42, dy=0.25)
    markers(ns, k, P(-90, r - 1.75, 0.35), None, P(-90, r - 1.75, 0.5))

def h6(ns, k):   # Edge of Space: a broken moon ring wrapped in aurora
    r = 3.1
    for i in range(13):
        a = i * (360 / 13) + 8
        sz = 1.0 + 0.35 * ((i * 7) % 3) / 2
        p = P(a, r + 0.1 * (((i * 5) % 3) - 1))
        k.box("B_Hb_Pale", p, (sz, sz * 0.9, sz * 0.95), ((i * 31) % 40, (i * 17) % 50, (i * 23) % 45))
        if i % 2:
            k.box("B_Vx_Basalt", P(a, r, 0.48), (sz * 0.4, 0.08, sz * 0.4))
    arc(k, ["B_Ts_AuroraGreen", "B_Ts_AuroraTeal", "B_Ts_AuroraViolet"], 0, 360, r - 0.8, 22, 0.22, 0.25, dy=0.3)
    arc(k, ["B_Ts_AuroraViolet", "B_Ts_AuroraTeal"], 20, 200, r + 0.95, 10, 0.18, 0.2, dy=-0.5)
    arc(k, ["B_Ts_AuroraGreen", "B_Ts_AuroraTeal"], 210, 340, r + 0.85, 8, 0.18, 0.2, dy=-0.5)
    for i in range(8):
        k.box("B_Md_White", P(i * 45 + 20, r + 1.5 + 0.3 * (i % 2), -0.2), (0.15, 0.15, 0.15), (45, 45, 0))
    k.box("B_Vx_Basalt", (C.x, C.y, 0.1), (2.6, 2.0, 0.2))
    ns["flat_ring"](k, "B_Ts_AuroraViolet", Vector((C.x, C.y, 0.22)), 0.8, 10, 0.1, 0.05)
    markers(ns, k, P(90, r - 0.8, 0.45), (80, -80, r - 0.8, 0.45), P(-90, r - 0.8, 0.45))

H = [h1, h2, h3, h4, h5, h6]

def _cam(col, name, eye, at, lens):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    col.objects.link(cam)
    cam.location = eye; cam.rotation_euler = (at - eye).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; cam.data.clip_end = 6000

def try_ringhybrid():
    ns = {}; exec(open(BASE).read(), ns)
    for nm, rgb in (("B_Ts_AuroraGreen", (0.25, 0.95, 0.55)), ("B_Ts_AuroraTeal", (0.2, 0.8, 0.95)), ("B_Ts_AuroraViolet", (0.62, 0.38, 0.98))):
        ns["_mat"](nm, rgb, 2.0)
    old = bpy.data.collections.get(COL)
    if old:
        for o in list(old.all_objects):
            me = o.data if o.type == 'MESH' else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(COL)
    bpy.context.scene.collection.children.link(col)
    g = ns["Kit"](); g.box("B_Md_Grass", (STEP * 2.5, -12, -0.2), (abs(STEP) * 6 + 10, 40, 0.4)); g.build("RHYB_Ground", col, LINEUP)
    for i in range(6):
        name = "RHYB_T%d_%s" % (i + 1, ns["NAMES"][i].replace(" ", ""))
        at = LINEUP + Vector((i * STEP, 0, 0))
        k = ns["Kit"](); H[i](ns, k); k.build(name, col, at)
        p = ns["Kit"](); ns["player"](p, (0, 0, 0)); p.build(name + "_Player", col, at)
        _cam(col, "CAM_TRY_RingHybrid_T%d" % (i + 1), at + Vector((C.x + 6.5, -12.5, 6.0)), at + Vector((C.x, C.y, 4.0)), 35)
    mid = LINEUP + Vector((STEP * 2.5, 0, 0))
    _cam(col, "CAM_TRY_RingHybrid", mid + Vector((0, 64, 28)), mid + Vector((0, -11, 1)), 24)
    return {"objects": len(col.objects)}
