# TRY (Nov 9): the Orb Tosser, the home training machine that replaces the pec-deck. For a look only;
# never exported (TRY_ collections never are). Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/try_tosser.py").read(), ns); ns["try_tosser"]()
# Builds TRY_OrbTosser_Nov9 from scratch:
#  - tier 1 placed for real at home 1: the player stands at the mouth of the gap beside the home,
#    faces the hub's back wall, and hits through a target ring about 30 studs down the gap;
#  - all six tiers in a lineup off the map (y = -900) with CAM_TRY_Tosser, for review.
# Six tiers, named after the sky layers (nature and sky, nothing made by people):
#   1 Treetops: a springy bent sapling flicks the orb up; a ring of vines.
#   2 Cloud Base: a small cloud puffs the orb up on a gust; a ring of cloud.
#   3 Cloud Nine: a stone spring pops the orb up on a water jet; a ring of water.
#   4 High Sky: a little whirlwind spins the orb up; a ring of feathers.
#   5 Stratosphere: a crystal prism lifts the orb on a beam of light; a crystal hoop.
#   6 Edge of Space: a floating moon-rock drops the orb from orbit; a ring of aurora light.
# Blender units (1.25 studs each); a player is 4 units (5 studs) tall.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

COL = "TRY_OrbTosser_Nov9"
HOME1_PLAYER = Vector((104.0, -31.0, 0.0))   # the mouth of the gap between homes 1 and 2
RING_BACK = 24.0                              # units from the player to the ring (30 studs)
RING_Z = 4.5
LINEUP = Vector((-80.0, -900.0, 0.0))
LINEUP_STEP = -16.0   # tier 1 on the left when seen from behind the player
TOSSER_SCALE = 1.35   # the Tosser at about the player's height and a bit more

def _mat(name, rgb=None, emit=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    if rgb is not None:
        m.diffuse_color = (*rgb, 1)
        bsdf = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*rgb, 1)
            if emit and "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
                bsdf.inputs["Emission Strength"].default_value = emit
    return m

class Kit:
    def __init__(self):
        self.parts = {}
    def box(self, mat, c, s, rot=(0, 0, 0)):
        self.parts.setdefault(mat, []).append((Vector(c), Vector(s), Euler([math.radians(a) for a in rot], 'XYZ')))
    def build(self, prefix, col, origin=Vector((0, 0, 0)), facing=0.0, tosser_scale=1.0):
        R = Matrix.Rotation(math.radians(facing), 4, 'Z')
        for mat, boxes in self.parts.items():
            if tosser_scale != 1.0:  # the Tosser (everything near the player) grows about its base; the ring stays
                boxes = [((T + (c - T) * tosser_scale), s * tosser_scale, e) if c.y > -10 else (c, s, e) for c, s, e in boxes]
            me = bpy.data.meshes.new(prefix + "_" + mat)
            bm = bmesh.new()
            for c, s, e in boxes:
                M = Matrix.Translation(origin) @ R @ Matrix.Translation(c) @ e.to_matrix().to_4x4() @ Matrix.Diagonal((s.x, s.y, s.z, 1))
                bmesh.ops.create_cube(bm, size=1.0, matrix=M)
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(prefix + "_" + mat, me)
            ob.data.materials.append(_mat(mat))
            col.objects.link(ob)

def ring(k, mats, center, radius, seg, thick, depth, wave=0.0):
    cx, cy, cz = center
    chord = 2 * math.pi * radius / seg * 1.08
    for i in range(seg):
        a = 2 * math.pi * i / seg
        w = wave * math.sin(3 * a)
        k.box(mats[i % len(mats)], (cx + math.cos(a) * radius, cy + w, cz + math.sin(a) * radius),
              (chord, depth, thick), (0, -math.degrees(a + math.pi / 2), 0))

def player(k, p):
    x, y, z = p
    k.box("B_Hb_Cream", (x - 0.25, y, z + 0.8), (0.45, 0.5, 1.6))
    k.box("B_Hb_Cream", (x + 0.25, y, z + 0.8), (0.45, 0.5, 1.6))
    k.box("B_Hb_Cream", (x, y, z + 2.3), (1.2, 0.6, 1.4))
    k.box("B_Hb_Cream", (x, y, z + 3.5), (0.9, 0.9, 0.9))

def orb(k, p):
    k.box("B_Hb_GoldGlow", p, (0.55, 0.55, 0.55))

# Each tier is drawn around the player at (0, 0, 0), facing -y (toward the ring). The Tosser stands
# front-left of the player; the strike point is at about (-0.6, -1.6, 2.5).
T = Vector((-2.2, -1.4, 0))

def blob(k, mats, c, sizes):
    # a blocky clump: (dx, dy, dz, size) offsets around c, cycling through mats
    for i, (dx, dy, dz, sz) in enumerate(sizes):
        k.box(mats[i % len(mats)], (c[0] + dx, c[1] + dy, c[2] + dz), (sz, sz, sz * 0.85), (0, 0, (i * 37) % 45))

def flat_ring(k, mat, center, radius, seg, w, h):
    cx, cy, cz = center
    chord = 2 * math.pi * radius / seg * 1.08
    for i in range(seg):
        a = 2 * math.pi * i / seg
        k.box(mat, (cx + math.cos(a) * radius, cy + math.sin(a) * radius, cz), (chord, w, h), (0, 0, math.degrees(a) + 90))

def tier1(k):  # Treetops: a springy bent sapling flicks the orb up
    t = T
    k.box("B_Md_Grass", t + Vector((0, 0, 0.2)), (2.8, 2.8, 0.4))
    k.box("B_Md_Grass2", t + Vector((0.1, 0.1, 0.43)), (2.0, 2.0, 0.08))
    for a in (20, 140, 260):
        r = math.radians(a)
        k.box("B_Md_Trunk", t + Vector((math.cos(r) * 0.75, math.sin(r) * 0.75, 0.5)), (0.95, 0.35, 0.3), (0, -12, a))
    segs = [((0, 0, 0.95), 0.95, (0, 0, 0)), ((0.12, -0.05, 1.8), 0.85, (8, -6, 0)), ((0.4, -0.15, 2.55), 0.75, (14, -18, 10)),
            ((0.8, -0.25, 3.15), 0.65, (20, -32, 20)), ((1.25, -0.3, 3.55), 0.58, (24, -48, 25))]
    for (x, y, z), w, rot in segs:
        k.box("B_Md_Trunk", t + Vector((x, y, z)), (w, w, 0.95), rot)
        k.box("B_Wh_Trunk", t + Vector((x - w * 0.5 - 0.02, y, z + 0.1)), (0.06, w * 0.4, 0.5), rot)
    cup = t + Vector((1.7, -0.3, 3.85))
    k.box("B_Md_Leaf", cup, (1.35, 1.35, 0.35), (0, 0, 15))
    for a in (0, 90, 180, 270):
        r = math.radians(a + 15)
        k.box("B_Md_Leaf2", cup + Vector((math.cos(r) * 0.7, math.sin(r) * 0.7, 0.35)), (1.0, 0.25, 0.65), (0, 0, a + 105))
    orb(k, cup + Vector((0, 0, 0.5)))
    k.box("B_Md_Trunk", t + Vector((-0.35, 0.25, 2.2)), (0.7, 0.25, 0.25), (0, -30, 140))
    blob(k, ["B_Md_Leaf", "B_Md_Leaf2"], t + Vector((-0.75, 0.55, 2.55)), [(0, 0, 0, 0.8), (0.3, 0.2, 0.25, 0.55), (-0.2, 0.3, -0.1, 0.5)])
    blob(k, ["B_Md_Leaf2", "B_Md_Leaf"], t + Vector((0.5, 0.45, 1.5)), [(0, 0, 0, 0.5), (0.2, 0.1, 0.2, 0.35)])
    for dx, dy, m in ((-1.0, -0.9, "B_Md_White"), (0.9, 1.0, "B_Hb_Gold"), (-1.05, 0.8, "B_Md_White"), (1.1, -0.95, "B_Md_Leaf2")):
        k.box(m, t + Vector((dx, dy, 0.52)), (0.25, 0.25, 0.25), (0, 0, 45))
    c = (-1.0, -RING_BACK, RING_Z)
    ring(k, ["B_Jr_Vine", "B_Md_Leaf"], c, 3.0, 18, 0.55, 0.6, wave=0.15)
    ring(k, ["B_Jr_Vine"], (c[0], c[1] + 0.25, c[2]), 3.25, 14, 0.22, 0.25, wave=0.4)
    for a in (35, 85, 140, 200, 250, 310, 355):
        r = math.radians(a)
        blob(k, ["B_Md_Leaf2", "B_Md_Leaf"], (c[0] + math.cos(r) * 3.5, c[1], c[2] + math.sin(r) * 3.5), [(0, 0, 0, 0.75), (0.25, -0.2, 0.2, 0.45)])
    for a, m in ((60, "B_Md_White"), (165, "B_Hb_Gold"), (290, "B_Md_White"), (20, "B_Hb_Gold")):
        r = math.radians(a)
        k.box(m, (c[0] + math.cos(r) * 3.0, c[1] - 0.4, c[2] + math.sin(r) * 3.0), (0.28, 0.2, 0.28), (0, 45, 0))
    for side in (-1, 1):
        x = c[0] + side * 3.4
        k.box("B_Md_Trunk", (x, c[1], 2.1), (0.8, 0.8, 4.2))
        k.box("B_Jr_Moss", (x, c[1], 4.25), (0.9, 0.9, 0.15))
        k.box("B_Md_Trunk", (x + side * 0.5, c[1], 3.1), (0.6, 0.25, 0.25), (0, side * 35, 0))
        k.box("B_Md_Grass", (x, c[1], 0.2), (1.6, 1.6, 0.4))
        k.box("B_Md_Leaf2", (x + side * 0.6, c[1] + 0.5, 0.55), (0.35, 0.35, 0.35), (0, 0, 30))

def tier2(k):  # Cloud Base: a small cloud puffs the orb up on a gust
    t = T
    k.box("B_Hb_PuffBlue", t + Vector((0, 0, 0.25)), (2.8, 2.4, 0.5))
    k.box("B_Hb_Puff", t + Vector((0.3, 0.2, 0.6)), (1.9, 1.6, 0.4))
    for i in range(5):  # the gust: pale streaks curling up under the cloud
        a = math.radians(i * 72)
        k.box("B_Hb_Pale", t + Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.9 + i * 0.13)), (0.7, 0.12, 0.1), (0, 15, i * 72 + 90))
    u = t + Vector((0.2, -0.1, 1.4))
    k.box("B_Hb_PuffBlue", u + Vector((0, 0, 0.15)), (2.2, 1.8, 0.35))
    blob(k, ["B_Hb_Puff"], u, [(0, 0, 0.6, 1.4), (0.75, 0.3, 0.9, 1.1), (-0.8, -0.1, 0.8, 1.0), (0.1, -0.6, 1.0, 0.9), (0.4, 0.2, 1.35, 0.8), (-0.4, 0.45, 1.2, 0.7)])
    for dx, dy, dz in ((1.3, -0.7, 2.4), (-1.2, 0.6, 2.2), (0.9, 0.9, 2.6)):
        k.box("B_Hb_Puff", u + Vector((dx, dy, dz)), (0.3, 0.3, 0.3))
    orb(k, u + Vector((0.6, -0.5, 2.25)))
    c = (-1.0, -RING_BACK, RING_Z)
    for i in range(14):
        a = 2 * math.pi * i / 14
        sz = 1.1 + 0.4 * ((i * 7) % 3) / 2
        p = (c[0] + math.cos(a) * 3.2, c[1], c[2] + math.sin(a) * 3.2)
        k.box("B_Hb_Puff", p, (sz, sz, sz * 0.9), (0, 0, (i * 23) % 30))
        k.box("B_Hb_PuffBlue", (p[0], p[1] + 0.15, p[2] - sz * 0.42), (sz * 0.8, sz * 0.8, 0.2))
        if i % 2 == 0:
            k.box("B_Hb_Puff", (p[0] + 0.3, p[1] - 0.35, p[2] + 0.35), (sz * 0.55, sz * 0.55, sz * 0.5))
    k.box("B_Hb_PuffBlue", (c[0], c[1], 0.3), (6.5, 2.6, 0.6))
    blob(k, ["B_Hb_Puff"], (c[0], c[1], 0.6), [(-2.2, 0, 0.1, 1.2), (-1.0, 0.3, 0.25, 1.0), (0.4, -0.2, 0.2, 1.1), (1.7, 0.2, 0.15, 1.2), (2.6, -0.1, 0.0, 0.9)])

def tier3(k):  # Cloud Nine: a stone spring pops the orb up on a water jet
    t = T
    k.box("B_Md_Rock", t + Vector((0, 0, 0.35)), (2.6, 2.6, 0.7))
    for i in range(8):
        a = math.radians(i * 45 + 10)
        k.box("B_Md_Rock2" if i % 2 else "B_Md_Rock", t + Vector((math.cos(a) * 1.15, math.sin(a) * 1.15, 0.85 + (i % 3) * 0.06)),
              (0.75, 0.55, 0.45 + (i % 3) * 0.1), (0, 0, i * 45 + 100))
    for i in (1, 4, 6):
        a = math.radians(i * 45 + 10)
        k.box("B_Jr_Moss", t + Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, 1.12)), (0.5, 0.35, 0.08), (0, 0, i * 45 + 100))
    k.box("B_Hb_Water", t + Vector((0, 0, 0.82)), (1.7, 1.7, 0.08))
    flat_ring(k, "B_Fb_Turq", t + Vector((0, 0, 0.86)), 0.55, 10, 0.08, 0.04)
    k.box("B_Fb_Water", t + Vector((0, 0, 2.15)), (0.5, 0.5, 2.6))
    k.box("B_Hb_GemWater", t + Vector((0, 0, 2.15)), (0.28, 0.28, 2.7))
    for i in range(6):
        a = math.radians(i * 60)
        k.box("B_Md_White", t + Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 3.5)), (0.25, 0.25, 0.25), (0, 0, 45))
    k.box("B_Hb_GemWater", t + Vector((0, 0, 3.55)), (0.85, 0.85, 0.35))
    for dx, dy, dz in ((0.6, 0.3, 2.9), (-0.55, -0.4, 2.4), (0.35, -0.6, 1.8), (-0.5, 0.5, 1.4), (0.7, -0.1, 1.2)):
        k.box("B_Hb_Water", t + Vector((dx, dy, dz)), (0.18, 0.18, 0.22))
    orb(k, t + Vector((0, 0, 4.05)))
    c = (-1.0, -RING_BACK, RING_Z)
    ring(k, ["B_Hb_Water", "B_Fb_Turq"], c, 3.0, 18, 0.5, 0.6)
    for a in range(20, 170, 25):
        r = math.radians(a)
        k.box("B_Md_White", (c[0] + math.cos(r) * 3.2, c[1] - 0.1, c[2] + math.sin(r) * 3.2), (0.4, 0.4, 0.2), (0, -a, 0))
    for dx in (-1.6, -0.3, 1.1, 2.0):
        k.box("B_Hb_Water", (c[0] + dx, c[1], c[2] - 3.3 - abs(dx) * 0.15), (0.16, 0.16, 0.3))
    for side in (-1, 1):
        x = c[0] + side * 3.45
        for j, (h, off) in enumerate(((1.4, 0.0), (1.3, 0.12), (1.2, -0.1))):
            k.box("B_Md_Rock" if j % 2 == 0 else "B_Md_Rock2", (x + off * side, c[1], 0.7 + j * 1.35), (0.95 - j * 0.08, 0.95 - j * 0.08, h), (0, 0, j * 12))
        k.box("B_Jr_Moss", (x, c[1] + 0.2, 2.1), (0.7, 0.6, 0.1))
        k.box("B_Hb_GemWater", (x, c[1], 4.3), (0.55, 0.55, 0.35))
        k.box("B_Hb_Water", (x, c[1], 0.04), (1.8, 1.8, 0.08))

def tier4(k):  # High Sky: a little whirlwind spins the orb up
    t = T
    k.box("B_Hb_Pale", t + Vector((0, 0, 0.15)), (2.6, 2.6, 0.3))
    for i in range(3):
        k.box("B_Hb_Stone2", t + Vector((0, 0, 0.31)), (2.3 - i * 0.6, 0.08, 0.04), (0, 0, i * 60 + 15))
    mats = ["B_Hb_Pale", "B_Hb_PuffBlue", "B_Md_White"]
    for i in range(14):
        a = math.radians(i * 47)
        r = 0.35 + 0.085 * i
        k.box(mats[i % 3], t + Vector((math.cos(a) * r, math.sin(a) * r, 0.45 + 0.27 * i)), (0.85 + i * 0.02, 0.22, 0.18), (0, 6, math.degrees(a) + 90))
    k.box("B_Hb_PuffBlue", t + Vector((0, 0, 1.9)), (0.35, 0.35, 3.0))
    for i, m in enumerate(["B_Md_Leaf2", "B_Md_White", "B_Md_Leaf"]):
        a = math.radians(40 + i * 130)
        r = 0.9 + 0.2 * i
        k.box(m, t + Vector((math.cos(a) * r, math.sin(a) * r, 1.4 + i * 0.9)), (0.3, 0.12, 0.2), (30, 20, i * 50))
    orb(k, t + Vector((0, 0, 4.45)))
    c = (-1.0, -RING_BACK, RING_Z)
    ring(k, ["B_Hb_Pale"], c, 2.6, 16, 0.3, 0.4)
    ring(k, ["B_Hb_PuffBlue"], (c[0], c[1] + 0.15, c[2]), 2.35, 16, 0.12, 0.2)
    for i in range(16):
        a = 2 * math.pi * i / 16
        deg = -math.degrees(a)
        k.box("B_Md_White", (c[0] + math.cos(a) * 3.3, c[1], c[2] + math.sin(a) * 3.3), (1.4, 0.2, 0.38), (0, deg, 0))
        k.box("B_Hb_PuffBlue", (c[0] + math.cos(a) * 4.1, c[1], c[2] + math.sin(a) * 4.1), (0.4, 0.22, 0.3), (0, deg, 0))
        k.box("B_Hb_Gold", (c[0] + math.cos(a) * 2.75, c[1] - 0.05, c[2] + math.sin(a) * 2.75), (0.25, 0.24, 0.12), (0, deg, 0))
    k.box("B_Hb_Pale", (c[0], c[1], 0.4), (1.8, 1.2, 0.8))
    for side in (-1, 1):
        k.box("B_Hb_Pale", (c[0] + side * 0.45, c[1], 1.1), (0.35, 0.35, 0.9), (0, side * 18, 0))
    k.box("B_Hb_Stone2", (c[0], c[1] - 0.61, 0.45), (1.2, 0.04, 0.08))

def tier5(k):  # Stratosphere: a crystal prism lifts the orb on a beam of light
    t = T
    k.box("B_Tg_Rock", t + Vector((0, 0, 0.35)), (2.4, 2.4, 0.7))
    for dx, dy, s in ((0.9, 0.8, 0.7), (-0.9, -0.7, 0.6), (1.0, -0.8, 0.5)):
        k.box("B_Tg_Rock2", t + Vector((dx, dy, 0.7 + s / 2)), (s, s, s), (0, 0, 25))
    for i in range(3):
        k.box("B_Tg_CaveGlow", t + Vector((-0.3 + i * 0.35, 0.3 - i * 0.2, 0.71)), (0.7, 0.06, 0.03), (0, 0, 30 + i * 40))
    k.box("B_Tg_Crystal", t + Vector((0, 0, 2.15)), (1.0, 1.0, 3.2), (-10, 8, 45))
    k.box("B_Hb_Crystal", t + Vector((-0.6, 0.45, 1.5)), (0.6, 0.6, 1.8), (14, -12, 20))
    k.box("B_Tg_IceLight", t + Vector((0.65, 0.4, 1.25)), (0.5, 0.5, 1.2), (-12, 16, 60))
    for dx, dy, h, rot in ((0.55, -0.6, 0.8, (10, 20, 10)), (-0.75, -0.3, 0.6, (-15, 5, 70)), (0.15, 0.85, 0.7, (20, -10, 40))):
        k.box("B_Hb_Crystal", t + Vector((dx, dy, 0.7 + h / 2)), (0.3, 0.3, h), rot)
    k.box("B_Tg_CaveGlow", t + Vector((0.15, -0.15, 3.4)), (0.4, 0.4, 0.4), (0, 0, 45))
    k.box("B_Tg_CaveGlow", t + Vector((0.2, -0.2, 4.35)), (0.22, 0.22, 1.5))
    flat_ring(k, "B_Hb_GemIce", t + Vector((0.2, -0.2, 5.05)), 0.45, 8, 0.12, 0.08)
    orb(k, t + Vector((0.22, -0.22, 5.35)))
    c = (-1.0, -RING_BACK, RING_Z)
    ring(k, ["B_Tg_Crystal", "B_Hb_Crystal"], c, 3.0, 12, 0.6, 0.7)
    ring(k, ["B_Tg_CaveGlow"], (c[0], c[1] - 0.05, c[2]), 2.55, 16, 0.12, 0.15)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        L = 1.1 if i % 2 else 0.7
        k.box("B_Hb_Crystal" if i % 3 else "B_Tg_IceLight", (c[0] + math.cos(a) * (3.4 + L / 2), c[1], c[2] + math.sin(a) * (3.4 + L / 2)), (0.35, 0.35, L), (0, 90 - math.degrees(a), 0))
    for side in (-1, 1):
        x = c[0] + side * 3.4
        k.box("B_Tg_Rock", (x, c[1], 0.9), (1.3, 1.3, 1.8), (0, 0, 15))
        k.box("B_Tg_Rock2", (x + side * 0.5, c[1] + 0.4, 0.35), (0.7, 0.7, 0.7), (0, 0, 40))
        k.box("B_Hb_Crystal", (x - side * 0.3, c[1] - 0.3, 2.1), (0.3, 0.3, 0.9), (side * 15, 10, 0))

def tier6(k):  # Edge of Space: a floating moon-rock drops the orb from orbit
    t = T
    k.box("B_Vx_Basalt", t + Vector((0, 0, 0.1)), (2.2, 2.2, 0.2))
    flat_ring(k, "B_Ts_AuroraTeal", t + Vector((0, 0, 0.22)), 0.85, 12, 0.12, 0.05)
    m = t + Vector((0, 0, 4.7))
    k.box("B_Hb_Pale", m, (1.8, 1.8, 1.55))
    k.box("B_Hb_Pale", m + Vector((0.95, 0.3, 0.3)), (1.0, 1.1, 1.0), (0, 0, 20))
    k.box("B_Hb_Pale", m + Vector((-0.85, -0.2, -0.3)), (0.9, 1.0, 0.9), (0, 0, -15))
    k.box("B_Hb_Pale", m + Vector((0.1, 0.8, 0.55)), (0.9, 0.7, 0.7), (0, 0, 35))
    for off, s in (((0.25, -0.92, 0.3), 0.55), ((-0.45, -0.92, -0.35), 0.4), ((0.55, 0.92, -0.2), 0.45), ((-0.2, 0.0, 0.79), 0.5)):
        k.box("B_Vx_Basalt", m + Vector(off), (s, 0.1, s) if abs(off[1]) > 0.5 else (s, s, 0.1))
    k.box("B_Md_White", m + Vector((0, -0.2, 0.8)), (1.4, 0.15, 0.05))
    k.box("B_Ts_AuroraGreen", m + Vector((0, 0, -0.82)), (1.2, 1.2, 0.08))
    for i in range(5):
        a = math.radians(20 + i * 72)
        r = 1.9 + 0.15 * (i % 2)
        k.box("B_Hb_Pale" if i % 2 else "B_Vx_Basalt", m + Vector((math.cos(a) * r, math.sin(a) * r, 0.35 * (i - 2))), (0.35 + 0.08 * (i % 3),) * 3, (20 * i, 30, 45))
    k.box("B_Ts_AuroraTeal", m + Vector((0, 0, -1.55)), (0.12, 0.12, 1.4))
    orb(k, m + Vector((0, 0, -2.45)))
    c = (-1.0, -RING_BACK, RING_Z)
    ring(k, ["B_Ts_AuroraGreen", "B_Ts_AuroraTeal", "B_Ts_AuroraViolet"], c, 3.2, 21, 0.5, 0.5, wave=0.35)
    ring(k, ["B_Ts_AuroraViolet", "B_Ts_AuroraTeal"], (c[0], c[1] + 0.35, c[2]), 2.85, 18, 0.25, 0.3, wave=0.5)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.3
        r = 3.9 + 0.3 * (i % 2)
        k.box("B_Md_White", (c[0] + math.cos(a) * r, c[1] - 0.2, c[2] + math.sin(a) * r), (0.15, 0.15, 0.15), (45, 45, 0))
    k.box("B_Vx_Basalt", (c[0], c[1], 0.1), (2.6, 2.0, 0.2))
    flat_ring(k, "B_Ts_AuroraViolet", (c[0], c[1], 0.22), 0.8, 10, 0.1, 0.05)

TIERS = [tier1, tier2, tier3, tier4, tier5, tier6]
NAMES = ["Treetops", "Cloud Base", "Cloud Nine", "High Sky", "Stratosphere", "Edge of Space"]

def try_tosser():
    _mat("B_Ts_AuroraGreen", (0.25, 0.95, 0.55), 2.0)
    _mat("B_Ts_AuroraTeal", (0.2, 0.8, 0.95), 2.0)
    _mat("B_Ts_AuroraViolet", (0.62, 0.38, 0.98), 2.0)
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
    # tier 1 at home 1: the player at the mouth of the gap, facing the back wall (-y)
    k = Kit(); tier1(k); k.build("TOSSER_Home1_T1", col, HOME1_PLAYER, tosser_scale=TOSSER_SCALE)
    p = Kit(); player(p, (0, 0, 0)); p.build("TOSSER_Home1_ScalePlayer", col, HOME1_PLAYER)
    # the lineup
    ground = Kit(); ground.box("B_Md_Grass", (LINEUP_STEP * 2.5, -12, -0.2), (abs(LINEUP_STEP) * 6 + 10, 40, 0.4))
    ground.build("TOSSER_Lineup_Ground", col, LINEUP)
    for i, fn in enumerate(TIERS):
        name = "TOSSER_T%d_%s" % (i + 1, NAMES[i].replace(" ", ""))
        k = Kit(); fn(k); k.build(name, col, LINEUP + Vector((i * LINEUP_STEP, 0, 0)), tosser_scale=TOSSER_SCALE)
        p = Kit(); player(p, (0, 0, 0)); p.build(name + "_ScalePlayer", col, LINEUP + Vector((i * LINEUP_STEP, 0, 0)))
    cam = bpy.data.objects.get("CAM_TRY_Tosser")
    if cam is None:
        cam = bpy.data.objects.new("CAM_TRY_Tosser", bpy.data.cameras.new("CAM_TRY_Tosser"))
    if cam.name not in col.objects:
        for c in list(cam.users_collection):
            c.objects.unlink(cam)
        col.objects.link(cam)
    eye = LINEUP + Vector((LINEUP_STEP * 2.5, 64, 28)); at = LINEUP + Vector((LINEUP_STEP * 2.5, -11, 1))
    cam.location = eye; cam.rotation_euler = (at - eye).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 24
    return {"objects": len(col.objects)}
