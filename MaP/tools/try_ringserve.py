# TRY (Nov 9): option A for the Orb Tosser, "the ring serves". For a look only; never exported.
# Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/try_ringserve.py").read(), ns); ns["try_ringserve"]()
# One machine, one loop: a new orb forms in the middle of the ring, flies out to the player's hang
# point, the player lobs it straight back through the same ring, it pops, the next one forms.
# The six Tosser models from try_tosser.py are reused as each ring's base, rescaled so the spot where
# their orb used to sit lands exactly in the ring's centre (the "mouth"). Nothing stands beside the player.
# Path markers (review only, not game art): white dots = the serve, gold dots = the player's lob back.
# Lineup at y = -1100 (the old Tosser lineup at -900 is left untouched for comparison).
import bpy, math
from mathutils import Vector

BASE = "/Users/majorm/HMG/MaP/tools/try_tosser.py"
COL = "TRY_RingServe_Nov9"
LINEUP = Vector((-80.0, -1100.0, 0.0))
STEP = -16.0
C = Vector((-1.0, -24.0, 4.5))     # ring centre, relative to the player (30 studs down the gap)
HANG = Vector((-0.6, -1.6, 2.5))   # where the served orb hangs for the swing
# where each old Tosser held its orb, relative to its base point T (unscaled)
ORB_AT = [Vector((1.7, -0.3, 4.35)), Vector((0.8, -0.6, 3.65)), Vector((0.0, 0.0, 4.05)),
          Vector((0.0, 0.0, 4.45)), Vector((0.22, -0.22, 5.35)), Vector((0.0, 0.0, 2.25))]

def _arc(a, b, h, u):
    return a.lerp(b, u) + Vector((0, 0, h * 4 * u * (1 - u)))

def _split(ns, fn):
    k = ns["Kit"](); fn(k)
    toss, ring = {}, {}
    for mat, boxes in k.parts.items():
        for c, s, e in boxes:
            (toss if c.y > -10 else ring).setdefault(mat, []).append((c, s, e))
    return toss, ring

def build_tier(ns, i):
    T = ns["T"]
    toss, ringp = _split(ns, ns["TIERS"][i])
    out = ns["Kit"]()
    for mat, boxes in ringp.items():
        for c, s, e in boxes:
            if i == 3 and abs(c.x - C.x) < 1.2 and c.z < 1.7:   # High Sky: the old ring pedestal makes way for the whirlwind
                continue
            out.parts.setdefault(mat, []).append((c, s, e))
    orb_t = T + ORB_AT[i]
    if i == 5:   # Edge of Space: the moon-rock hangs above the ring and lets the orb down its beam
        lift = 3.0
        for mat, boxes in toss.items():
            for c, s, e in boxes:
                rel = c - T
                if rel.z < 0.5:            # its old ground pad: the ring's basalt base takes over
                    continue
                if mat == "B_Ts_AuroraTeal" and s.z > 1.0:   # the old short beam, replaced below
                    continue
                if mat == "B_Hb_GoldGlow":   # the orb itself sits in the ring's mouth
                    out.parts.setdefault(mat, []).append((C.copy(), s, e)); continue
                out.parts.setdefault(mat, []).append((C + (c - orb_t) + Vector((0, 0, lift)), s, e))
        top = C.z + (4.7 - 2.25) + lift - 0.9
        out.box("B_Ts_AuroraTeal", (C.x, C.y, (C.z + 0.3 + top) / 2), (0.14, 0.14, top - C.z - 0.3))
    else:
        sc = C.z / ORB_AT[i].z          # base on the ground, orb in the ring's centre
        for mat, boxes in toss.items():
            for c, s, e in boxes:
                out.parts.setdefault(mat, []).append((C + (c - orb_t) * sc, s * sc, e))
    # review markers: the serve (white) and the lob back through the ring (gold), then the pop
    for n in range(1, 12):
        u = n / 12
        out.box("B_Md_White", _arc(C, HANG, 1.4, u), (0.16, 0.16, 0.16), (45, 45, 0))
    for n in range(1, 15):
        u = n / 12
        out.box("B_Hb_Gold", _arc(HANG + Vector((0.0, 0.0, 0.0)), C, 4.0, u), (0.24, 0.24, 0.24), (0, 45, 45))
    pop = _arc(HANG, C, 4.0, 1.2)
    for a in range(0, 360, 45):
        r = math.radians(a)
        out.box("B_Hb_GoldGlow", pop + Vector((math.cos(r) * 0.8, 0, math.sin(r) * 0.8)), (0.22, 0.22, 0.22), (0, a, 45))
    ns["orb"](out, HANG)                  # the orb as it hangs, ready for the swing
    return out

def _cam(col, name, eye, at, lens):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    col.objects.link(cam)
    cam.location = eye; cam.rotation_euler = (at - eye).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; cam.data.clip_end = 6000
    return cam

def try_ringserve():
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
    g = ns["Kit"](); g.box("B_Md_Grass", (STEP * 2.5, -12, -0.2), (abs(STEP) * 6 + 10, 40, 0.4)); g.build("RSERVE_Ground", col, LINEUP)
    for i in range(6):
        name = "RSERVE_T%d_%s" % (i + 1, ns["NAMES"][i].replace(" ", ""))
        at = LINEUP + Vector((i * STEP, 0, 0))
        build_tier(ns, i).build(name, col, at)
        p = ns["Kit"](); ns["player"](p, (0, 0, 0)); p.build(name + "_Player", col, at)
    mid = LINEUP + Vector((STEP * 2.5, 0, 0))
    _cam(col, "CAM_TRY_RingServe", mid + Vector((0, 64, 28)), mid + Vector((0, -11, 1)), 24)
    P = LINEUP + Vector((70, 0, 0))   # a solo Cloud Nine off to the side, for the close-ups
    g = ns["Kit"](); g.box("B_Md_Grass", (0, -12, -0.2), (30, 40, 0.4)); g.build("RSERVE_Solo_Ground", col, P)
    build_tier(ns, 2).build("RSERVE_Solo_T3_CloudNine", col, P)
    p = ns["Kit"](); ns["player"](p, (0, 0, 0)); p.build("RSERVE_Solo_T3_CloudNine_Player", col, P)
    _cam(col, "CAM_TRY_RingServe_Side", P + Vector((30, -12, 5)), P + Vector((-1, -12, 3.5)), 30)
    _cam(col, "CAM_TRY_RingServe_Shoulder", P + Vector((3.5, 9, 6.5)), P + Vector((-1, -14, 3.5)), 30)
    return {"objects": len(col.objects)}
