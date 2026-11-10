# TRY (Nov 8): height and scale pass on the formula, for a look only. Never exported.
# Run inside Blender with formula.py already loaded into `ns`:
#   ns = {}; exec(open(".../formula.py").read(), ns); exec(open(".../try_heights.py").read(), ns); ns["try_heights"]()
# What it tries, without adding floor (floor squares are the costly parts):
#  1. Walls climb biome by biome (WALL_H). The checker stays on the bottom three rows (30 studs);
#     everything above is a few big studded blocks, so height costs a handful of parts.
#  2. Wall tops are broken into steps (20-stud segments), and a second, taller tier sits set back
#     on top of each wall, so the skyline reads in layers instead of one flat line.
#  3. Trees and heroes scaled up (same parts, bigger), heroes well above their wall.
#  4. The hub's walls get the same stepped upper tiers, tallest behind the homes.
import random

TRY_COL = "TRY_Heights_Nov8"
WALL_H = {"Biome01_Meadow": 30, "Biome02_WindyHighlands": 36, "Biome03_Tundra": 42, "Biome04_JungleRuins": 44}
FRONT_T = 12.5      # front tier depth (from the lane face), the back tier fills the rest of the wall
SEG = 40.0          # step length along the wall
# per biome: (tree x, tree scale, hero x, hero scale)
SCALE = {"Biome01_Meadow": (33, 1.8, 32, 2.4), "Biome02_WindyHighlands": (33, 1.8, 35, 2.2),
         "Biome03_Tundra": (33, 1.8, 38, 2.2), "Biome04_JungleRuins": (35, 1.5, 38, 2.0)}

class SK:
    """A kit seen through a uniform scale about (ax, 0, az)."""
    def __init__(self, k, ax, az, s):
        self.k, self.ax, self.az, self.s = k, ax, az, s
    def X(self, x): return self.ax + (x - self.ax) * self.s
    def Z(self, z): return self.az + (z - self.az) * self.s
    def box(self, m, x0, x1, y0, y1, z0, z1):
        self.k.box(m, self.X(x0), self.X(x1), y0 * self.s, y1 * self.s, self.Z(z0), self.Z(z1))
    def boxc(self, m, cx, cy, cz, sx, sy, sz):
        s = self.s
        self.k.boxc(m, self.X(cx), cy * s, self.Z(cz), sx * s, sy * s, sz * s)
    def boxr(self, m, cx, cy, cz, sx, sy, sz, axis, deg):
        s = self.s
        self.k.boxr(m, self.X(cx), cy * s, self.Z(cz), sx * s, sy * s, sz * s, axis, deg)

def walk(rng, n, base, lo=0, hi=10):
    """Heights that wander a step at a time (terraced cliffs), never up-down-up like battlements."""
    out, h = [], rng.choice((lo, (lo + hi) // 2))
    for _ in range(n):
        out.append(base + h)
        h = max(lo, min(hi, h + rng.choice((-5, 0, 0, 5))))
    return out

def stepped_wall(k, axis, s, a0, a1, face, h_front, h_back, w_front, w_back, cap, rng, depth=WALL):
    """Upper tiers on a wall whose checker ends at TOP (30). axis "x": wall along z at x = face,
    growing toward s; "z": wall along x at z = face. Each segment is one block plus its cap."""
    n = max(1, round((a1 - a0) / SEG)); L = (a1 - a0) / n
    hf = walk(rng, n, h_front)
    hb = walk(rng, n, h_back)
    for j in range(n):
        lo, hi = a0 + j * L, a0 + (j + 1) * L
        for (d0, d1, h, m, over) in ((0, FRONT_T, hf[j], w_front, PITCH), (FRONT_T, depth, max(hb[j], hf[j] + 5), w_back, 0)):
            p0, p1 = face + s * d0, face + s * d1
            if h > TOP + 0.1:
                if axis == "x": k.box(m, p0, p1, TOP, h, lo, hi)
                else:           k.box(m, lo, hi, TOP, h, p0, p1)
            q0 = face + s * (d0 - over)
            if axis == "x": k.box(cap, q0, p1, h, h + PITCH, lo, hi)
            else:           k.box(cap, lo, hi, h, h + PITCH, q0, p1)

def lane_try(k, b):
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    f0, f1 = b["floor"]; w0, w1 = b["wall"]
    H = WALL_H[b["name"]]
    rng = random.Random(b["name"])
    floor_cells(k, -HALF, HALF, z0, z1, f0, f1)
    for s in (-1, 1):
        k.box(w0, s * (HALF + PANEL), s * (HALF + WALL), BASE, TOP, z0, z1)
        k.box(w0, s * HALF, s * (HALF + PANEL), BASE, 0, z0, z1)
        wall_cells(k, "x", s, z0, z1, s * HALF, w0, w1)
        stepped_wall(k, "x", s, z0, z1, s * HALF, H, H + 8, w0, w1, b["cap"], rng)
    k.box(b["line"], -HALF, HALF, 0, 0.125, z0, z0 + 2.5)
    tx, ts, hx, hs = SCALE[b["name"]]
    for x, z in ((-tx, z0 + L * 0.25), (-tx, z0 + L * 0.75), (tx, z0 + L * 0.14), (tx, z0 + L * 0.88)):
        TREES[b["props"]](SK(k, x, z, ts), b, x, z)
    zc = z0 + L * 0.5
    HEROES[b["props"]](SK(k, hx, zc, hs), b, hx, zc)

# the hub (B9): inner half 226.25, back face -171.25, front 18.75, walls 30 thick
H_HALF, H_BACK, H_FRONT = 226.25, -171.25, 18.75

def hub_try(k):
    rng = random.Random("hub")
    w0, w1, cap = "Md_Stone", "Md_Stone2", "Md_GrassCap"
    # back wall, behind the homes: the tallest, so the hub has a backdrop
    stepped_wall(k, "z", -1, -(H_HALF + WALL), H_HALF + WALL, H_BACK, 45, 58, w0, w1, cap, rng)
    # side walls: climb from the front (35) to the back (45) in three stretches
    for s in (-1, 1):
        span = (H_FRONT + 10) - H_BACK
        for i, (hf, hb) in enumerate(((34, 44), (38, 50), (44, 56))):
            a1 = H_FRONT + 10 - i * span / 3; a0 = a1 - span / 3
            stepped_wall(k, "x", s, a0, a1, s * H_HALF, hf, hb, w0, w1, cap, rng)

def try_heights():
    col = bpy.data.collections.get(TRY_COL)
    if not col:
        col = bpy.data.collections.new(TRY_COL)
        bpy.context.scene.collection.children.link(col)
    col["export"] = False
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    report = {}
    for b in BIOMES:
        k = Kit("TRY_" + b["name"])
        lane_try(k, b)
        report[b["name"]] = k.build(col)
    k = Kit("TRY_HubWalls")
    hub_try(k)
    report["hub_upper_walls"] = k.build(col)
    return report

def show_try(on=True):
    """on: the try replaces biomes 1 to 4 (the hub try sits on top of today's hub walls)."""
    for b in BIOMES:
        for o in bpy.data.collections[b["name"]].objects:
            o.hide_set(on); o.hide_render = on
    for o in bpy.data.collections[TRY_COL].objects:
        o.hide_set(not on); o.hide_render = not on
