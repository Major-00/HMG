# The lane formula (Nov 6): biomes 1 to 4 share one shape, after Steal An Egg. Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/formula.py").read(), ns); ns["build_all"]()
# Shape, in Roblox studs (the exporter converts): a floor 85 wide with a two-tone checker, two
# walls 30 thick and 30 tall with a two-tone checker on the inner face, a grass cap on each wall,
# a threshold strip where the biome starts, and a few props by the walls (the centre stays clear
# for the orb). Only the colours and the props change per biome. Old objects move to
# ARCHIVE_pre_formula (not exported), never deleted.
import bpy, bmesh, math
from mathutils import Vector

HALF = 42.5          # inner half width
WALL = 30.0          # wall thickness
TOP = 30.0           # wall height above the floor
BASE = -20.0         # walls and slab go down to here, so the lane reads as a solid block
# The checker (Nov 7, after Throw Food For Animals and Steal An Egg): 10-stud squares, 8 x 8 studs
# each, on one grid for the whole map (x from 0, z from the lane's start), so the hub runs into the
# lane and every biome into the next without a seam in the pattern. Every square is its own part
# (both colours), never a thin tile laid over a slab: Roblox lays a part's studs out from the part
# itself, so a tile over a slab put two stud grids on one floor that never lined up. Every studded
# face is a whole number of studs (PITCH) and starts on the stud grid, so no stud is cut at a seam.
PITCH = 1.25         # one stud at the map's 1.25 scale (StudsPerTile 5 = 4 studs)
CELL = 10.0          # checker square: 8 x 8 studs
GRID_Z0 = 18.75      # the grid's z origin: the lane's start (x origin 0, the lane's centre line)
WCELL_H = 10.0       # wall checker rows (three on a 30-stud wall)
PANEL = PITCH        # wall checker panels are one stud thick, set into the wall's face
SKIN = 0.0625        # (old checker tiles; kept for the archived builds)

BIOMES = [
    dict(name="Biome01_Meadow", z0=18.75, z1=206.25, floor=("Md_Grass", "Md_Grass2"), wall=("Md_Stone", "Md_Stone2"),
         cap="Md_GrassCap", line="Md_Threshold", props="trees", leaf=("Md_Leaf", "Md_Leaf2"), trunk="Md_Trunk"),
    dict(name="Biome02_WindyHighlands", z0=206.25, z1=456.25, floor=("Wh_Grass", "Wh_Grass2"), wall=("Wh_Stone", "Wh_Stone2"),
         cap="Wh_GrassCap", line="Wh_Threshold", props="boulders", rock="Wh_Strata", leaf=("Wh_Leaf", "Wh_Leaf2"), trunk="Wh_Trunk"),
    dict(name="Biome03_Tundra", z0=456.25, z1=768.75, floor=("Tg_Snow", "Tg_Snow2"), wall=("Tg_IceMid", "Tg_IceLight"),
         cap="Tg_SnowCap", line="Tg_Threshold", props="pines", pine="Tg_Pine", snow="Tg_SnowCap", trunk="Md_Trunk"),
    dict(name="Biome04_JungleRuins", z0=768.75, z1=1143.75, floor=("Jr_Grass", "Jr_Grass2"), wall=("Jr_Stone", "Jr_Stone2"),
         cap="Jr_Moss", line="Jr_Pave", props="jungle", leaf=("Jr_Leaf", "Jr_Leaf2"), trunk="Jr_Trunk", pillar="Jr_Stone2"),
]

def bl(p):
    """Roblox (x, y, z) -> Blender (x, y, z)."""
    return Vector((-p[0] / 1.25, p[2] / 1.25 + 45, p[1] / 1.25))

import json as _json
try:
    _CLASSES = _json.load(open("/Users/majorm/HMG/MaP/tools/lane_classes.json"))["classes"]
except Exception:
    _CLASSES = {}

def studded(mat):
    """Raised, sunk and rock materials show studs (lane_classes.json); smooth and neon don't."""
    c = _CLASSES.get(mat)
    return c is not None and c[0] in ("raised", "sunk", "rock")

def snap(v):
    return round(v / PITCH) * PITCH

class Kit:
    def __init__(self, biome):
        self.biome = biome
        self.boxes = {}   # material -> list of (lo, hi) Roblox corners
    def box(self, mat, x0, x1, y0, y1, z0, z1):
        lo = [min(x0, x1), min(y0, y1), min(z0, z1)]
        hi = [max(x0, x1), max(y0, y1), max(z0, z1)]
        if studded(mat):
            # On the stud grid (Nov 7): each side at least a stud long starts and ends on a stud
            # line, so its studs are whole and line up with its neighbours'. Thinner sides come
            # out smooth anyway and keep their size.
            for a in range(3):
                if hi[a] - lo[a] >= PITCH - 1e-6:
                    l, h = snap(lo[a]), snap(hi[a])
                    if h - l < PITCH:
                        h = l + PITCH
                    lo[a], hi[a] = l, h
        self.boxes.setdefault(mat, []).append((tuple(lo), tuple(hi)))
    def boxc(self, mat, cx, cy, cz, sx, sy, sz):
        self.box(mat, cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2)
    def boxr(self, mat, cx, cy, cz, sx, sy, sz, axis, deg):
        """A box turned `deg` degrees about the Roblox `axis` ("x", "y" or "z") through its centre."""
        self.boxes.setdefault(mat, []).append(("R", (cx, cy, cz), (sx, sy, sz), axis, deg))
    def build(self, col):
        made = 0
        for mat, boxes in self.boxes.items():
            bm = bmesh.new()
            seen = set()
            for box in boxes:
                key = repr(box)
                if key in seen:
                    continue      # the same box twice (a fence corner post drawn by both runs)
                seen.add(key)
                if box[0] == "R":
                    _, c, sz, axis, deg = box
                    t = math.radians(deg); ct, st = math.cos(t), math.sin(t)
                    def turn(v):
                        x, y, z = v
                        if axis == "x": return (x, y * ct - z * st, y * st + z * ct)
                        if axis == "y": return (x * ct + z * st, y, -x * st + z * ct)
                        return (x * ct - y * st, x * st + y * ct, z)
                    corners = []
                    for dx in (-0.5, 0.5):
                        for dy in (-0.5, 0.5):
                            for dz in (-0.5, 0.5):
                                o = turn((dx * sz[0], dy * sz[1], dz * sz[2]))
                                corners.append(bl((c[0] + o[0], c[1] + o[1], c[2] + o[2])))
                else:
                    lo, hi = box
                    corners = [bl((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
                vs = [bm.verts.new(c) for c in corners]
                # index = xi*4 + yi*2 + zi
                for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                    bm.faces.new([vs[i] for i in f])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            name = f"{self.biome}_F_{mat}"
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(name, me)
            m = bpy.data.materials.get("B_" + mat)
            assert m, "missing material B_" + mat
            ob.data.materials.append(m)
            col.objects.link(ob)
            made += len(boxes)
        return made

def floor_cells(k, x0, x1, z0, z1, f0, f1, y0=BASE):
    """The checker floor over [x0, x1] x [z0, z1], top at y = 0: one part per square (both
    colours), cut at the edges, on the map's one grid. Squares are solid down to y0."""
    i0, i1 = math.floor(x0 / CELL), math.ceil(x1 / CELL)
    j0, j1 = math.floor((z0 - GRID_Z0) / CELL), math.ceil((z1 - GRID_Z0) / CELL)
    for i in range(i0, i1):
        for j in range(j0, j1):
            a0, a1 = max(x0, i * CELL), min(x1, (i + 1) * CELL)
            c0, c1 = max(z0, GRID_Z0 + j * CELL), min(z1, GRID_Z0 + (j + 1) * CELL)
            if a1 - a0 > 0.01 and c1 - c0 > 0.01:
                k.box(f0 if (i + j) % 2 == 0 else f1, a0, a1, y0, 0, c0, c1)

def wall_cells(k, axis, s, a0, a1, face, w0, w1, rows=3):
    """The checker on a wall's inner face: one-stud-thick panels set into the wall, from the
    plane the player sees (`face`) to face + s * PANEL, CELL wide along the wall and WCELL_H
    tall, on the map's grid. axis "x": a wall along z at x = face; "z": a wall along x at z = face."""
    org = GRID_Z0 if axis == "x" else 0.0
    j0, j1 = math.floor((a0 - org) / CELL), math.ceil((a1 - org) / CELL)
    for r in range(rows):
        for j in range(j0, j1):
            lo, hi = max(a0, org + j * CELL), min(a1, org + (j + 1) * CELL)
            if hi - lo <= 0.01:
                continue
            m = w0 if (r + j) % 2 == 0 else w1
            y0, y1 = r * WCELL_H, (r + 1) * WCELL_H
            if axis == "x":
                k.box(m, face, face + s * PANEL, y0, y1, lo, hi)
            else:
                k.box(m, lo, hi, y0, y1, face, face + s * PANEL)

def shell(k, b):
    z0, z1 = b["z0"], b["z1"]
    f0, f1 = b["floor"]; w0, w1 = b["wall"]
    floor_cells(k, -HALF, HALF, z0, z1, f0, f1)
    for s in (-1, 1):
        # wall core behind the one-stud checker panels (and under them, below the floor)
        k.box(w0, s * (HALF + PANEL), s * (HALF + WALL), BASE, TOP, z0, z1)
        k.box(w0, s * HALF, s * (HALF + PANEL), BASE, 0, z0, z1)
        wall_cells(k, "x", s, z0, z1, s * HALF, w0, w1)
        # grass cap, overhanging the wall's face by one stud
        k.box(b["cap"], s * (HALF - PITCH), s * (HALF + WALL), TOP, TOP + PITCH, z0, z1)
    k.box(b["line"], -HALF, HALF, 0, 0.125, z0, z0 + 2.5)          # threshold strip

def props(k, b):
    """Heroes are natural landmarks, never buildings (Design: nothing human-made; the Jungle Ruins
    are the one historic exception). Four trees of the biome's own kind (two per side, by the walls) and one landmark on the +x side.
    The middle of the lane (|x| < 20) stays clear for the orb."""
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    trees = [(-31, z0 + L * 0.25), (-31, z0 + L * 0.75), (31, z0 + L * 0.14), (31, z0 + L * 0.88)]
    for x, z in trees:
        TREES[b["props"]](k, b, x, z)
    HEROES[b["props"]](k, b, 31, z0 + L * 0.5)

def oak(k, b, x, z):                      # Meadow: a round oak
    t, (l1, l2) = b["trunk"], b["leaf"]
    k.boxc(t, x, 4.5, z, 2.5, 9, 2.5)
    k.boxc(l1, x, 11, z, 11, 6, 11)
    k.boxc(l2, x, 15.5, z, 7, 3, 7)
    for dx, dz in ((5.5, 0), (-5.5, 0), (0, 5.5), (0, -5.5)):
        k.boxc(l2, x + dx, 10.5, z + dz, 5, 4, 5)

def windswept(k, b, x, z):                # Windy Highlands: a tree bent by the wind (leans down the lane)
    t, (l1, l2) = b["trunk"], b["leaf"]
    k.boxc(t, x, 3, z, 2, 6, 2)
    k.boxr(t, x, 7.5, z + 1.2, 1.8, 5, 1.8, "x", 25)
    k.boxc(l1, x, 10.5, z + 5, 7, 3, 12)
    k.boxc(l2, x, 12.5, z + 7, 5, 2, 8)

def pine(k, b, x, z):                     # Tundra: a snowy pine
    k.boxc(b["trunk"], x, 1.5, z, 2, 3, 2)
    for i, (w, y) in enumerate(((11, 4.75), (8.5, 8.25), (6, 11.75), (3.5, 15))):
        k.boxc(b["pine"], x, y, z, w, 3.5, w)
        k.boxc(b["snow"], x, y + 1.95, z, w - 1, 0.4, w - 1)

def palm(k, b, x, z):                     # Jungle Ruins: a leaning palm
    t, (l1, l2) = b["trunk"], b["leaf"]
    lean = -1 if x > 0 else 1                         # palms lean in toward the lane
    for i, (y, off) in enumerate(((2.5, 0), (7.5, 0.8), (12.5, 1.8), (17.5, 3.0))):
        k.boxc(t, x + lean * off, y, z, 2, 5, 2)
    cx = x + lean * 3.0
    k.boxc(l2, cx, 20.5, z, 3, 2, 3)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.boxc(l1, cx + dx * 5.5, 20.5, z + dz * 5.5, 9 if dx else 2.5, 1, 2.5 if dx else 9)
        k.boxc(l1, cx + dx * 10, 19.5, z + dz * 10, 3.5 if dx else 2.5, 1, 2.5 if dx else 3.5)

def flower(k, x, z, h, r):                # one sunflower: stem height h, head radius r, face to the lane (-x)
    k.boxc("Md_Leaf2", x, h / 2, z, 0.3 * r, h, 0.3 * r)                   # stem
    for i, y in enumerate((h * 0.3, h * 0.5, h * 0.7)):                      # leaves, alternating sides
        sd = 1 if i % 2 == 0 else -1
        k.boxr("Md_Leaf", x, y, z + sd * r * 0.55, 1.25, 1.5, r, "x", sd * 28)
    hy = h + r * 0.4
    for deg in (0, 45):                                                      # green back of the head
        k.boxr("Md_Leaf", x + 0.9, hy, z, 1.25, r * 1.35, r * 1.35, "x", deg)
    n = 12 if r > 5 else 8
    for i in range(n):                                                       # outer petals
        a = math.radians(i * 360 / n)
        k.boxr("Md_Yellow", x - 0.1, hy + math.sin(a) * r, z + math.cos(a) * r, 1.25, r * 0.6, r * 0.6, "x", 45)
    if r > 5:
        for i in range(n):                                                   # inner petals, between them
            a = math.radians(i * 360 / n + 15)
            k.boxr("Md_Yellow", x - 0.4, hy + math.sin(a) * r * 0.72, z + math.cos(a) * r * 0.72, 1.25, r * 0.42, r * 0.42, "x", 45)
    for deg in (0, 45):                                                      # seed disc
        k.boxr("Md_Trunk", x - 0.75, hy, z, 1.25, r, r, "x", deg)
    for dy, dz in ((0, 0), (1.3, 1.3), (-1.3, 1.3), (1.3, -1.3), (-1.3, -1.3)):  # seeds
        k.boxc("Md_Hole", x - 1.45, hy + dy * r / 7, z + dz * r / 7, 0.3, r * 0.14, r * 0.14)

def sunflower(k, b, x, z):                # Meadow landmark: a giant sunflower with a small one beside it
    flower(k, x, z, 22, 7)
    flower(k, x + 3, z + 9, 12, 4)
    k.boxc("Md_Grass2", x + 1, 0.5, z + 3, 9, 1, 15)                       # a grass tuft at their feet
    for dz in (-5, 1, 8):
        k.boxc("Md_Clover", x - 3.5, 0.6, z + dz, 2.5, 1.2, 2.5)

def henge(k, b, x, z):                    # Windy Highlands landmark: a standing-stone circle around a great gate
    st, st2 = "Fb_Travertine", "Fb_TravShade"                              # pale stone, so it stands off the walls
    for dz in (-5.5, 5.5):                                                  # the gate's uprights
        k.boxc(st, x, 8, z + dz, 4.5, 16, 3.5)
        k.boxc("Wh_Lichen", x - 2.35, 6 + dz * 0.3, z + dz, 0.2, 3, 2)      # lichen on the lane side
        k.boxc("Wh_Heather", x - 1.5, 0.75, z + dz, 3, 1.5, 4.5)
    k.boxc(st2, x, 17.5, z, 5.5, 3, 16.5)                                   # lintel
    k.boxc("Wh_Moss", x, 19.2, z, 5.3, 0.4, 16)                             # moss on top
    k.boxc("Wh_RidgeStone", x - 1, 0.75, z, 6, 1.5, 4)                      # altar stone in the gate
    for dx, dz, h, w in ((2, -14, 12, 3.5), (2, 14, 11, 3.5), (3.5, -22, 9, 3), (3.5, 22, 8, 3),
                         (-6, -11, 6, 2.5), (-6, 11, 5, 2.5)):              # the ring of stones
        k.boxc(st if h > 8 else st2, x + dx, h / 2, z + dz, w + 0.5, h, w)
        k.boxc("Wh_Moss", x + dx, h + 0.2, z + dz, w + 0.3, 0.4, w - 0.2)
        k.boxc("Wh_Heather2", x + dx - 1, 0.6, z + dz, 2.5, 1.2, 3)
    k.boxr(st2, x + 6, 1.5, z - 30, 3.5, 3, 11, "y", 25)                    # a fallen stone

def ice_spire(k, b, x, z):                # Tundra landmark: a spire of ice crystals out of a frozen pool
    snow, cr, deep, glow, light = b["snow"], "Tg_Crystal", "Tg_IceDeep", "Tg_CaveGlow", "Tg_IceLight"
    k.boxc("Tg_Frozen", x - 1, 0.12, z, 20, 0.25, 22)                       # frozen pool
    k.boxc(snow, x, 1, z, 13, 2, 13)                                        # snow mound
    k.boxc(snow, x, 2.5, z, 8.5, 1.5, 8.5)
    for deg in (0, 45):                                                     # the main crystal, eight-sided
        k.boxr(cr, x, 15, z, 5.5, 26, 5.5, "y", deg)
    k.boxr(cr, x, 29, z, 3.6, 3.6, 3.6, "y", 45)                            # its point
    k.boxc(cr, x, 29.5, z, 2.4, 5, 2.4)
    k.boxr(glow, x - 5, 2.75, z + 1.5, 1.6, 5.5, 1.6, "z", -14)             # a small glowing crystal in front
    for dx, dz, h, deg, m in ((2.5, -4.5, 15, -22, deep), (2.5, 4.5, 13, 20, cr), (1, -2.5, 9, -12, light),
                              (-2.5, 3.5, 8, 18, deep), (3.5, 0, 11, 0, deep)):
        k.boxr(m, x + dx, 2 + h / 2, z + dz, 2.6, h, 2.6, "x", deg)       # side crystals, leaning out
    k.boxr(cr, x - 3, 4.5, z - 3, 2.2, 7, 2.2, "z", 18)
    for dz in (-8, -2, 6, 9):                                               # shards on the ice
        k.boxr(light, x - 6.5, 0.9, z + dz, 1.2, 1.6, 1.2, "y", 45)

def temple(k, b, x, z):                   # Jungle Ruins landmark: a step temple with a fire on top
    s1, s2, moss, dark = "Fb_Sinter", "Fb_Sinter2", "Jr_Moss", "Jr_Dark"  # sandstone, so it stands off the walls
    tiers = ((22, 2), (17, 6), (12, 10), (8, 14))
    for i, (w, y) in enumerate(tiers):
        k.boxc(s1 if i % 2 == 0 else s2, x, y, z, w, 4, w)
        k.boxc(moss, x, y + 2.1, z, w - 1.5, 0.2, w - 1.5)
        for dz in (-w * 0.32, w * 0.3):                                     # vines over the lane-side face
            k.boxc("Jr_Vine", x - w / 2 - 0.15, y + 0.5, z + dz, 0.3, 3, 1.2)
    k.boxc(s2, x, 18.5, z, 6, 5, 6)                                         # shrine
    k.boxc(s1, x, 21.5, z, 7.5, 1, 7.5)                                     # its roof
    k.boxc(moss, x, 22.1, z, 7, 0.2, 7)
    k.boxc(s2, x, 22.75, z, 3, 1.5, 3)
    k.boxc(dark, x - 3.05, 17.75, z, 0.1, 3.5, 2.5)                         # shrine door, facing the lane
    k.boxr("Jr_Gold", x - 3.15, 20.4, z, 0.3, 1.4, 1.4, "x", 45)            # a gold sun above it
    k.boxc("Fb_Flame", x, 24.2, z, 1.6, 1.5, 1.6)                           # the shrine's fire
    for j in range(8):                                                      # stairs up the lane side
        k.boxc(s1, x - 11.6 + j * 1.25, j + 1, z, 1.25, 2 * (j + 1), 5)
    for dz in (-4, 4):                                                      # braziers at the foot
        k.boxc(s2, x - 12, 1.5, z + dz, 1.5, 3, 1.5)
        k.boxc("Fb_Flame", x - 12, 3.6, z + dz, 1.1, 1.2, 1.1)

TREES = {"trees": oak, "boulders": windswept, "pines": pine, "jungle": palm}
HEROES = {"trees": sunflower, "boulders": henge, "pines": ice_spire, "jungle": temple}

def archive():
    arch = bpy.data.collections.get("ARCHIVE_pre_formula")
    if not arch:
        arch = bpy.data.collections.new("ARCHIVE_pre_formula")
        bpy.context.scene.collection.children.link(arch)
        arch["export"] = False
    return arch

def build_all():
    arch = archive()
    report = {}
    for b in BIOMES:
        col = bpy.data.collections[b["name"]]
        sub = bpy.data.collections.get("OLD_" + b["name"])
        if not sub:
            sub = bpy.data.collections.new("OLD_" + b["name"])
            arch.children.link(sub)
        moved = 0
        for src in [col] + ([bpy.data.collections[b["name"] + "_Extras"]] if bpy.data.collections.get(b["name"] + "_Extras") else []):
            for o in list(src.objects):
                if o.name.startswith(b["name"] + "_F_"):
                    bpy.data.objects.remove(o)        # a previous run of this script
                    continue
                sub.objects.link(o); src.objects.unlink(o); moved += 1
        k = Kit(b["name"])
        shell(k, b); props(k, b)
        report[b["name"]] = {"archived": moved, "parts": k.build(col)}
    return report

# The hub (Nov 6): a plain walled rectangle in the lane's style, open where the lane starts, so the
# hub runs straight into the lane. Its decoration keeps its layout; only the enclosure changed.
HUB_HALF = 130.0     # inner half width (the hub ground's edge)
HUB_BACK = -232.5    # inner face of the back wall (just behind the cave arch)
HUB_FRONT = 18.75    # where the lane starts
HUB_PARTS = ("Hub_Rim", "Hub_Island", "Hub_SkyWindows", "Hub_Falls", "Hub_Trees", "HomeIsland", "Perches", "Collision")

def hub_walls(k):
    w0, w1, cap = "Hb_Stone", "Hb_Stone2", "Hb_Cap"
    def panels(axis, s, a0, a1, fixed):
        n = max(1, round((a1 - a0) / CELL)); c = (a1 - a0) / n
        for r in range(2):
            for j in range(n):
                if (r + j) % 2 == 0:
                    lo, hi = a0 + j * c, a0 + (j + 1) * c
                    if axis == "x":   # a panel on a side wall (runs along z)
                        k.box(w1, s * (fixed - SKIN), s * fixed, r * WCELL_H, (r + 1) * WCELL_H, lo, hi)
                    else:             # a panel on a wall that runs along x, facing +z (back) or -z (front)
                        k.box(w1, lo, hi, r * WCELL_H, (r + 1) * WCELL_H, fixed, fixed + s * SKIN)
    for s in (-1, 1):
        # side walls, full depth including the corners
        k.box(w0, s * HUB_HALF, s * (HUB_HALF + WALL), BASE, TOP, HUB_BACK - WALL, HUB_FRONT + 10)
        k.box(cap, s * (HUB_HALF - 0.625), s * (HUB_HALF + WALL), TOP, TOP + 1.25, HUB_BACK - WALL, HUB_FRONT + 10)
        panels("x", s, HUB_BACK, HUB_FRONT, HUB_HALF)
        # front walls either side of the lane opening (the lane's own walls fill HALF..HALF+WALL)
        k.box(w0, s * (HALF + WALL), s * HUB_HALF, BASE, TOP, HUB_FRONT, HUB_FRONT + 10)
        k.box(cap, s * (HALF + WALL), s * (HUB_HALF - 0.625), TOP, TOP + 1.25, HUB_FRONT - 0.625, HUB_FRONT + 10)
        lo, hi = sorted((s * (HALF + WALL), s * HUB_HALF))
        panels("z", -1, lo, hi, HUB_FRONT)
    # back wall
    k.box(w0, -HUB_HALF, HUB_HALF, BASE, TOP, HUB_BACK - WALL, HUB_BACK)
    k.box(cap, -(HUB_HALF - 0.625), HUB_HALF - 0.625, TOP, TOP + 1.25, HUB_BACK - WALL, HUB_BACK + 0.625)
    panels("z", 1, -HUB_HALF, HUB_HALF, HUB_BACK)
    # a solid base under the whole hub: the old ground had holes where the rim terraces and sky
    # windows used to be the floor. Its top sits 0.05 below the hub ground so no faces share a plane.
    k.box("Hb_Grass", -HUB_HALF, HUB_HALF, BASE, -0.05, HUB_BACK, HUB_FRONT)

def build_hub():
    arch = archive()
    moved = []
    for name in HUB_PARTS:
        c = bpy.data.collections.get(name)
        if not c or c.name in [x.name for x in arch.children]:
            continue
        for parent in [bpy.context.scene.collection] + list(bpy.data.collections):
            if c.name in [x.name for x in parent.children]:
                parent.children.unlink(c)
        arch.children.link(c)
        moved.append(name)
    col = bpy.data.collections.get("Hub_Walls")
    if not col:
        col = bpy.data.collections.new("Hub_Walls")
        bpy.data.collections["HubSanctuary"].children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    k = Kit("Hub_Walls")
    hub_walls(k)
    return {"archived": moved, "parts": k.build(col)}
