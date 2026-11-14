"""launchers.py: the launcher roster as models (Nov 12), built on batkit. Launchers are looks: they carry no
power. Run in Blender:
    import sys; sys.path.insert(0, "/Users/majorm/HMG/MaP/launchers"); import launchers
    launchers.build_all()        # every launcher, in a row
    launchers.shot("row1")       # a review render into MaP/_review/launchers/"""
import bpy, math, random, importlib, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import batkit; importlib.reload(batkit)
from batkit import Bat, mat

OUT = "/Users/majorm/HMG/MaP/_review/launchers"

def _R(prof, z):
    """The radius of a lathe profile at height z."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return prof[-1][0]

def _around(prof, z, a, out=0.0):
    r = _R(prof, z) + out
    return Vector((math.cos(a) * r, math.sin(a) * r, z))

# ---------------------------------------------------------------- 1. Spikeheart
def spikeheart():
    b = Bat("Spikeheart")
    DARK = mat("L_Charcoal", (0.075, 0.07, 0.095), rough=0.55)
    SIL = mat("L_Silver", (0.80, 0.78, 0.86), rough=0.25, metal=0.7)
    TAN = mat("L_WrapTan", (0.86, 0.70, 0.52), rough=0.7)
    BLK = mat("L_Black", (0.025, 0.025, 0.035), rough=0.4)
    PUR = mat("L_TasselPurple", (0.42, 0.18, 0.86), rough=0.6)
    b.tassel(BLK, PUR)
    b.grip(TAN, 0.0, 1.32)
    b.lathe([(0.15, 1.30), (0.20, 1.35), (0.20, 1.46), (0.16, 1.52)], BLK, 16)
    head = [(0.17, 1.50), (0.23, 1.80), (0.35, 2.40), (0.46, 3.00), (0.52, 3.50), (0.50, 3.85), (0.40, 4.10), (0.22, 4.24), (0, 4.28)]
    b.lathe(head, DARK, 22)
    for row, z in enumerate((2.05, 2.5, 2.95, 3.4, 3.82)):
        n = 5
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (row % 2)) / n
            base = _around(head, z, a, -0.05)
            d = Vector((math.cos(a), math.sin(a), 0.22)).normalized()
            k = 0.85 + 0.25 * row / 4
            b.lathe([(0.135 * k, 0), (0.15 * k, 0.03), (0, 0.36 * k)], SIL, 10,
                    Matrix.Translation(base) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4())
    b.lathe([(0.15, 4.2), (0.17, 4.24), (0, 4.62)], SIL, 10)
    return b.build()

# ---------------------------------------------------------------- 2. Curseblade
def curseblade():
    b = Bat("Curseblade")
    INK = mat("L_SheathInk", (0.055, 0.045, 0.085), rough=0.35)
    VIO = mat("L_Violet", (0.48, 0.22, 0.88), rough=0.5)
    GLOW = mat("L_VioletGlow", (0.62, 0.34, 1.0), emit=1.6)
    GOLD = mat("L_Gold", (1.0, 0.70, 0.16), rough=0.28, metal=0.8)
    WOOD = mat("L_DarkWood", (0.30, 0.17, 0.10), rough=0.6)
    b.tassel(GOLD, VIO)
    b.lathe([(0.10, -0.01), (0.15, 0.0), (0.15, 0.09), (0.12, 0.12)], GOLD, 16)
    b.grip(VIO, 0.1, 1.22, r=0.112, bands=8)
    b.lathe([(0.12, 1.2), (0.16, 1.23), (0.16, 1.30), (0.13, 1.32)], GOLD, 16)
    # the guard: a flat gold disc with a raised rim
    b.lathe([(0.14, 1.31), (0.36, 1.33), (0.39, 1.37), (0.36, 1.41), (0.14, 1.43)], GOLD, 20, sy=0.72)
    sx, sy = 1.0, 0.62
    sheath = [(0.17, 1.42), (0.20, 1.5), (0.20, 3.0), (0.185, 4.15), (0.16, 4.3)]
    b.lathe(sheath, INK, 20, sx=sx, sy=sy)
    for z0, z1 in ((1.46, 1.58), (3.86, 3.96), (4.06, 4.2)):
        b.lathe([(_R(sheath, z0) + 0.012, z0), (_R(sheath, z0) + 0.03, z0 + 0.02), (_R(sheath, z1) + 0.03, z1 - 0.02), (_R(sheath, z1) + 0.012, z1)], GOLD, 20, sx=sx, sy=sy)
    # the wrap: two violet cords crossing up the sheath, with a glowing stud where they cross in front
    RATE = 7.27   # each cord turns two and a half times, so they cross five times on each face
    for sign in (1, -1):
        pts = []
        for k in range(61):
            z = 1.64 + (3.8 - 1.64) * k / 60
            a = sign * (z - 1.64) * RATE + (0 if sign > 0 else math.pi)
            r = _R(sheath, z) + 0.012
            pts.append((math.cos(a) * r * sx, math.sin(a) * r * sy, z))
        b.tube(pts, 0.03, VIO, 6)
    for k in range(5):
        z = 1.64 + (math.pi / 2 + k * math.pi) / RATE
        side = 1 if k % 2 == 0 else -1
        b.ball((0, side * (_R(sheath, z) * sy + 0.02), z), 0.05, GLOW, (8, 6))
        # between the crossings, a small gold stud on the same face
        b.ball((0, -side * (_R(sheath, z) * sy + 0.005), z), 0.032, GOLD, (8, 6))
    b.lathe([(0.11, 4.28), (0.115, 4.6), (0.09, 4.74), (0, 4.78)], WOOD, 14)
    return b.build()

# ---------------------------------------------------------------- 3. Stormclub
def stormclub():
    b = Bat("Stormclub")
    IVORY = mat("L_Ivory", (0.93, 0.90, 0.86), rough=0.4)
    GOLD = mat("L_Gold", (1.0, 0.70, 0.16), rough=0.28, metal=0.8)
    BOLT = mat("L_BoltGold", (1.0, 0.72, 0.10), emit=0.55)
    YEL = mat("L_TasselYellow", (1.0, 0.78, 0.12), rough=0.6)
    b.tassel(GOLD, YEL)
    b.lathe([(0.10, -0.01), (0.15, 0.0), (0.15, 0.08), (0.12, 0.11)], GOLD, 16)
    b.grip(IVORY, 0.09, 1.3, bands=7)
    b.lathe([(0.13, 1.28), (0.19, 1.32), (0.24, 1.42), (0.19, 1.5), (0.17, 1.56)], GOLD, 18)
    head = [(0.17, 1.54), (0.25, 1.95), (0.36, 2.55), (0.44, 3.1), (0.47, 3.5), (0.44, 3.8)]
    b.lathe(head, IVORY, 22)
    # the gold crown: a pointed cap with a brim
    b.lathe([(0.44, 3.74), (0.49, 3.8), (0.47, 3.9), (0.30, 4.2), (0.12, 4.5), (0, 4.72)], GOLD, 22)
    rnd = random.Random(3)
    for i in range(4):
        a0 = 2 * math.pi * i / 4 + 0.3
        pts, rs = [], []
        zs = [1.72, 2.05, 2.2, 2.6, 2.72, 3.12, 3.24, 3.66]
        for k, z in enumerate(zs):
            a = a0 + (0.26 if k % 2 else -0.26) * (0.6 + 0.4 * k / len(zs))
            pts.append(_around(head, z, a, 0.02))
            rs.append(0.035 + 0.035 * math.sin(math.pi * k / (len(zs) - 1)))
        rs[0] = 0
        b.tube(pts, rs, BOLT, 6)
        # a short fork off the middle of each bolt
        mid = pts[4]
        b.tube([mid, _around(head, 2.95, a0 + 0.55, 0.03), _around(head, 3.05, a0 + 0.42, 0.03)], [0.04, 0.03, 0], BOLT, 6)
    return b.build()

# ---------------------------------------------------------------- 4. Emberclub
def emberclub():
    b = Bat("Emberclub")
    ROCK = mat("L_Basalt", (0.085, 0.075, 0.08), rough=0.8)
    LAVA = mat("L_Lava", (1.0, 0.30, 0.03), emit=1.0)
    FLAME = mat("L_Flame", (1.0, 0.36, 0.04), emit=0.7)
    TIP = mat("L_FlameTip", (1.0, 0.66, 0.12), emit=0.8)
    RED = mat("L_WrapRed", (0.62, 0.13, 0.10), rough=0.7)
    IRON = mat("L_Iron", (0.10, 0.09, 0.10), rough=0.4, metal=0.5)
    BRZ = mat("L_Bronze", (0.72, 0.40, 0.16), rough=0.35, metal=0.7)
    b.tassel(BRZ, RED)
    b.lathe([(0.10, -0.01), (0.15, 0.0), (0.15, 0.08), (0.12, 0.11)], IRON, 16)
    b.grip(RED, 0.09, 1.25, bands=6)
    b.lathe([(0.13, 1.23), (0.2, 1.28), (0.2, 1.4), (0.17, 1.46)], IRON, 16)
    head = [(0.17, 1.44), (0.26, 1.85), (0.40, 2.45), (0.50, 3.05), (0.54, 3.5), (0.50, 3.9), (0.36, 4.2), (0, 4.34)]
    core = [(r * 0.86, z) for r, z in head]
    b.lathe(core, LAVA, 20)
    # basalt plates over a glowing core: the lava shows in the gaps between them
    rnd = random.Random(11)
    rows = [(1.72, 5), (2.08, 6), (2.46, 7), (2.86, 8), (3.26, 8), (3.66, 8), (4.0, 6), (4.24, 3)]
    for row, (z, n) in enumerate(rows):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (row % 2)) / n + rnd.uniform(-0.12, 0.12)
            zz = z + rnd.uniform(-0.07, 0.07)
            r = _R(head, zz)
            c = Vector((math.cos(a) * r * 0.93, math.sin(a) * r * 0.93, zz))
            slope = (_R(head, zz + 0.05) - _R(head, zz - 0.05)) / 0.1
            up = Vector((math.cos(a), math.sin(a), -slope)).normalized()
            w = 2 * math.pi * r / n * 0.53 * rnd.uniform(0.85, 1.08)
            b.ball(c, 1.0, ROCK, (rnd.choice((5, 6, 7)), 5), scale=(w, 0.225 * rnd.uniform(0.85, 1.12), 0.1), up=up)
    # flames: horns of fire curling up off the upper half, and a crest on top
    def flame(root, out, height, r):
        pts = [root, root + out * 0.55 + Vector((0, 0, height * 0.25)), root + out * 0.8 + Vector((0, 0, height * 0.62)), root + out * 0.55 + Vector((0, 0, height))]
        b.tube(pts[:3], [r, r * 0.8, r * 0.45], FLAME, 8)
        b.tube(pts[2:], [r * 0.45, 0], TIP, 8)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.2
        z = 3.2 + 0.25 * (i % 2)
        root = _around(head, z, a, -0.06)
        flame(root, Vector((math.cos(a), math.sin(a), 0)) * 0.42, 0.75 + 0.15 * (i % 2), 0.13)
    for i in range(3):
        a = 2 * math.pi * i / 3
        root = _around(head, 4.15, a, -0.1)
        flame(root, Vector((math.cos(a), math.sin(a), 0)) * 0.12, 0.6, 0.11)
    return b.build()

ROSTER = [spikeheart, curseblade, stormclub, emberclub]

def build_all(which=None):
    out = {}
    for i, fn in enumerate(ROSTER):
        if which and fn.__name__ not in which:
            continue
        ob = fn()
        ob.location = (i * 2.2, 0, 0)
        out[fn.__name__] = {"triangles": ob["triangles"], "size": [round(x, 2) for x in ob.dimensions]}
    return out

def stage():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.image_settings.file_format = "JPEG"
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.035, 0.022, 0.07, 1); bg.inputs[1].default_value = 1.0
    for name, kind, loc, energy, rot in (("Stage_Key", "SUN", (0, 0, 10), 3.2, (0.9, 0.2, 0.5)), ("Stage_Fill", "SUN", (0, 0, 10), 1.2, (1.2, 0, -2.2))):
        if name not in bpy.data.objects:
            l = bpy.data.lights.new(name, kind); o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
        o = bpy.data.objects[name]; o.data.energy = energy; o.rotation_euler = rot
    if "Stage_Cam" not in bpy.data.objects:
        c = bpy.data.cameras.new("Stage_Cam"); o = bpy.data.objects.new("Stage_Cam", c); sc.collection.objects.link(o)
    sc.camera = bpy.data.objects["Stage_Cam"]
    try:
        sc.view_settings.view_transform = "Standard"
    except Exception:
        pass

def shot(name, pos, target, lens=50, tilt=None):
    os.makedirs(OUT, exist_ok=True)
    stage()
    cam = bpy.data.objects["Stage_Cam"]
    cam.data.lens = lens
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = os.path.join(OUT, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    return bpy.context.scene.render.filepath
