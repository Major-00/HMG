# TRY (Nov 8, after Throw Food For Animals' double deck). For a look only; never exported.
# Run inside Blender with formula.py loaded into `ns`:
#   ns = {}; exec(open(".../formula.py").read(), ns); exec(open(".../try_decks.py").read(), ns); ns["try_decks"]()
# What it tries:
#  1. Double deck: the lane's wall stays 30 tall with a wide grass shelf on top (LEDGE), and a second,
#     taller wall stands set back behind it. Only the back wall climbs, biome by biome (H2).
#  2. Grass hangs over both edges in short drips, so each deck reads as a ledge, not a box.
#  3. Trees on all three levels (floor, shelf, top deck): the height shows through layers of trees.
#     Each biome's trees are rebuilt chunkier, two kinds per biome.
#  4. Cheap natural props per biome (no crates, nothing made by people), floor and shelf.
# Studs, the checker grid and the floor stay exactly as the formula builds them.
import random

DECK_COL = "TRY_Decks_Nov8"
LEDGE = 15.0                     # shelf depth on top of the 30-stud wall
BACK_D = 35.0                    # depth of the set-back upper wall
SEG2 = 40.0                      # step length of the upper wall
H2 = {"Biome01_Meadow": 45, "Biome02_WindyHighlands": 52, "Biome03_Tundra": 59, "Biome04_JungleRuins": 66}
HERO = {"Biome01_Meadow": (32, 2.4), "Biome02_WindyHighlands": (35, 2.2),
        "Biome03_Tundra": (36, 2.2), "Biome04_JungleRuins": (34, 1.8)}

# ---------------------------------------------------------------------------------------------- walls
def drips(k, cap, s, face, y, a0, a1, rng):
    """Grass hanging over an edge: short blocks under the cap's one-stud overhang."""
    z = a0
    while z < a1 - 2.5:
        w = rng.choice((2.5, 3.75, 5.0))
        if rng.random() < 0.65:
            d = rng.choice((1.25, 2.5, 2.5, 3.75))
            k.box(cap, face - s * PITCH, face, y - d, y, z, min(a1, z + w))
        z += w + rng.choice((1.25, 2.5))

def upper_cells(k, s, face, w0, w1, lo, hi, h):
    """The checker on the upper wall's face, on the map's one grid, rows of 10 from y = TOP."""
    rows = int((h - TOP) // WCELL_H)
    j0, j1 = math.floor((lo - GRID_Z0) / CELL), math.ceil((hi - GRID_Z0) / CELL)
    for r in range(rows):
        for j in range(j0, j1):
            a, c = max(lo, GRID_Z0 + j * CELL), min(hi, GRID_Z0 + (j + 1) * CELL)
            if c - a > 0.01:
                m = w0 if (r + j) % 2 == 0 else w1
                k.box(m, face, face + s * PANEL, TOP + r * WCELL_H, TOP + (r + 1) * WCELL_H, a, c)
    top = TOP + rows * WCELL_H
    if h - top > 0.1:
        k.box(w0, face, face + s * PANEL, top, h, lo, hi)

def walk(rng, n, base):
    out, h = [], rng.choice((0, 5))
    for _ in range(n):
        out.append(base + h)
        h = max(0, min(10, h + rng.choice((-5, 0, 0, 5))))
    return out

def decks(k, b, rng):
    """Both walls of one biome. Returns, per side, the upper wall's segments [(z0, z1, h)]."""
    z0, z1 = b["z0"], b["z1"]
    f0, f1 = b["floor"]; w0, w1 = b["wall"]; cap = b["cap"]
    floor_cells(k, -HALF, HALF, z0, z1, f0, f1)
    k.box(b["line"], -HALF, HALF, 0, 0.125, z0, z0 + 2.5)
    tops = {}
    for s in (-1, 1):
        # deck 1: the formula's wall, its checker, a wide shelf of grass on top
        k.box(w0, s * (HALF + PANEL), s * (HALF + LEDGE), BASE, TOP, z0, z1)
        k.box(w0, s * HALF, s * (HALF + PANEL), BASE, 0, z0, z1)
        wall_cells(k, "x", s, z0, z1, s * HALF, w0, w1)
        k.box(cap, s * (HALF - PITCH), s * (HALF + LEDGE), TOP, TOP + PITCH, z0, z1)
        drips(k, cap, s, s * HALF, TOP, z0, z1, rng)
        # deck 2: set back behind the shelf, climbing in long steps
        face2 = s * (HALF + LEDGE)
        n = max(1, round((z1 - z0) / SEG2)); L = (z1 - z0) / n
        segs = []
        for j, h in enumerate(walk(rng, n, H2[b["name"]])):
            lo, hi = z0 + j * L, z0 + (j + 1) * L
            k.box(w0, face2 + s * PANEL, s * (HALF + LEDGE + BACK_D), BASE, h, lo, hi)
            upper_cells(k, s, face2, w0, w1, lo, hi, h)
            k.box(cap, face2 - s * PITCH, s * (HALF + LEDGE + BACK_D), h, h + PITCH, lo, hi)
            drips(k, cap, s, face2, h, lo, hi, rng)
            segs.append((lo, hi, h))
        tops[s] = segs
    return tops

def top_at(segs, z):
    for lo, hi, h in segs:
        if lo <= z < hi:
            return h
    return segs[-1][2]

# ---------------------------------------------------------------------------------------------- trees
# Each tree: (k, x, y, z, sc, rng). y is the ground it stands on; sc scales the whole tree.
def B(k, m, x, y, z, sx, sy, sz):          # a box by its bottom centre
    k.boxc(m, x, y + sy / 2, z, sx, sy, sz)

def oak(k, x, y, z, sc, rng):              # Meadow: a big round oak, canopy in three uneven layers
    t, l1, l2 = "Md_Trunk", "Md_Leaf", "Md_Leaf2"
    B(k, t, x, y, z, 3 * sc, 12 * sc, 3 * sc)
    k.boxr(t, x + 2.5 * sc, y + 10 * sc, z, 1.6 * sc, 6 * sc, 1.6 * sc, "z", -40)       # a branch
    B(k, l1, x, y + 10 * sc, z, 15 * sc, 6 * sc, 15 * sc)
    for dx, dz in ((6, 2), (-5, -5), (-2, 6), (4, -6)):
        B(k, rng.choice((l1, l2)), x + dx * sc, y + rng.choice((8, 9, 11)) * sc, z + dz * sc, 7.5 * sc, 5 * sc, 7.5 * sc)
    B(k, l2, x + 1 * sc, y + 16 * sc, z - 1 * sc, 10 * sc, 4 * sc, 10 * sc)
    B(k, l1, x - 1 * sc, y + 20 * sc, z + 1 * sc, 5 * sc, 2.5 * sc, 5 * sc)

def bush(k, x, y, z, sc, rng, m1="Md_Hedge", m2="Md_Leaf2"):
    B(k, m1, x, y, z, 6 * sc, 3.5 * sc, 5 * sc)
    B(k, m2, x + 1 * sc, y + 2.5 * sc, z - 0.5 * sc, 3.5 * sc, 2 * sc, 3 * sc)

def acacia(k, x, y, z, sc, rng):           # Windy Highlands: a wind-bent tree with flat layered crowns
    t, l1, l2 = "Wh_Trunk", "Wh_Leaf", "Wh_Leaf2"
    B(k, t, x, y, z, 2.5 * sc, 7 * sc, 2.5 * sc)
    k.boxr(t, x, y + 10 * sc, z + 2 * sc, 2.2 * sc, 8 * sc, 2.2 * sc, "x", 28)
    k.boxr(t, x + 1.5 * sc, y + 11 * sc, z - 1 * sc, 1.5 * sc, 6 * sc, 1.5 * sc, "z", -35)
    B(k, l1, x, y + 13 * sc, z + 5 * sc, 13 * sc, 2.5 * sc, 11 * sc)
    B(k, l2, x + 0.5 * sc, y + 15.5 * sc, z + 6 * sc, 8 * sc, 2 * sc, 7 * sc)
    B(k, l2, x + 5 * sc, y + 12 * sc, z - 2 * sc, 7 * sc, 2 * sc, 6 * sc)

def boulder(k, x, y, z, sc, rng, m1="Wh_RidgeStone", m2="Wh_Strata", top="Wh_Moss"):
    B(k, m1, x, y, z, 6 * sc, 4 * sc, 5 * sc)
    B(k, m2, x + 1.5 * sc, y, z + 2 * sc, 4 * sc, 2.5 * sc, 4 * sc)
    B(k, top, x - 0.5 * sc, y + 4 * sc, z, 4.5 * sc, 0.6 * sc, 3.5 * sc)

def pine(k, x, y, z, sc, rng):             # Tundra: a tall pine in six uneven tiers, snow on each
    B(k, "Md_Trunk", x, y, z, 2.2 * sc, 4 * sc, 2.2 * sc)
    yy = y + 3 * sc
    for i, w in enumerate((13, 11, 9.5, 7.5, 5.5, 3.5)):
        h = 3.5 * sc
        ox = rng.choice((-0.6, 0, 0.6)) * sc
        B(k, "Tg_Pine", x + ox, yy, z, w * sc, h, w * sc)
        B(k, "Tg_SnowCap", x + ox, yy + h, z, (w - 1.5) * sc, 0.5 * sc, (w - 1.5) * sc)
        yy += 3.1 * sc
    B(k, "Tg_SnowCap", x, yy, z, 1.5 * sc, 1.5 * sc, 1.5 * sc)

def snow_rock(k, x, y, z, sc, rng):
    B(k, "Tg_Rock", x, y, z, 5.5 * sc, 3.5 * sc, 5 * sc)
    B(k, "Tg_Rock2", x - 1.5 * sc, y, z + 2 * sc, 3.5 * sc, 2 * sc, 3 * sc)
    B(k, "Tg_SnowCap", x, y + 3.5 * sc, z, 5 * sc, 0.75 * sc, 4.5 * sc)

def palm(k, x, y, z, sc, rng):             # Jungle Ruins: a curved palm with drooping fronds
    t, l1, l2 = "Jr_Trunk", "Jr_Leaf", "Jr_Leaf2"
    lean = rng.choice((-1, 1))
    yy = y
    for i, off in enumerate((0, 0.6, 1.5, 2.7, 4.2)):
        B(k, t, x + lean * off * sc, yy, z, 2.1 * sc, 4.5 * sc, 2.1 * sc)
        yy += 4.5 * sc
    cx = x + lean * 4.2 * sc
    B(k, l2, cx, yy, z, 3.5 * sc, 2 * sc, 3.5 * sc)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, -0.7)):
        k.boxc(l1, cx + dx * 5 * sc, yy + 0.5 * sc, z + dz * 5 * sc, (8 if abs(dx) > abs(dz) else 2.5) * sc, 1 * sc, (2.5 if abs(dx) > abs(dz) else 8) * sc)
        B(k, l2, cx + dx * 9 * sc, yy - 1.5 * sc, z + dz * 9 * sc, 2.5 * sc, 1.5 * sc, 2.5 * sc)
    B(k, "Wh_Berry", cx + 1 * sc, yy - 1.2 * sc, z + 1 * sc, 1.25 * sc, 1.25 * sc, 1.25 * sc)    # coconuts

def kapok(k, x, y, z, sc, rng):            # Jungle Ruins: a broad jungle tree on buttress roots
    t, l1, l2 = "Jr_Trunk", "Jr_Leaf", "Jr_Leaf2"
    B(k, t, x, y, z, 3.5 * sc, 16 * sc, 3.5 * sc)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):                       # buttress roots
        B(k, t, x + dx * 2.8 * sc, y, z + dz * 2.8 * sc, (3 if dx else 1.2) * sc, 4 * sc, (1.2 if dx else 3) * sc)
    B(k, l1, x, y + 15 * sc, z, 18 * sc, 3.5 * sc, 16 * sc)
    B(k, l2, x + 2 * sc, y + 18.5 * sc, z - 1 * sc, 12 * sc, 3 * sc, 11 * sc)
    B(k, l2, x - 6 * sc, y + 13 * sc, z + 4 * sc, 7 * sc, 2.5 * sc, 6 * sc)
    for dz in (-5, 3):
        B(k, "Jr_Vine", x + 7 * sc, y + 9 * sc, z + dz * sc, 0.6 * sc, 6 * sc, 0.6 * sc)  # hanging vines

def fern(k, x, y, z, sc, rng):
    for deg in (0, 60, 120):
        k.boxr("Jr_Leaf2", x, y + 1.2 * sc, z, 7 * sc, 0.6 * sc, 1.5 * sc, "y", deg + rng.choice((0, 15)))
    B(k, "Jr_Leaf", x, y, z, 2 * sc, 2 * sc, 2 * sc)

# ---------------------------------------------------------------------------------------------- props
def meadow_props(k, x, y, z, rng):         # flower patches, a red mushroom ring, a small pond
    c = rng.random()
    if c < 0.45:
        for i in range(5):
            m = rng.choice(("Md_Yellow", "Md_Pink", "Md_White"))
            B(k, "Md_Leaf2", x + rng.uniform(-4, 4), y, z + rng.uniform(-4, 4), 1.25, 1.25, 1.25)
            B(k, m, x + rng.uniform(-4, 4), y, z + rng.uniform(-4, 4), 1.25, 2.5, 1.25)
    elif c < 0.8:
        for dx, dz, h in ((0, 0, 3), (2.5, 2, 2), (-2, 2.5, 1.5)):
            B(k, "Md_White", x + dx, y, z + dz, 1.25, h, 1.25)
            B(k, "Fb_Rust", x + dx, y + h, z + dz, 3.75 if h > 2 else 2.5, 1.25, 3.75 if h > 2 else 2.5)
    else:
        B(k, "Md_Rock", x, y, z, 10, 0.5, 8)
        B(k, "Md_Water", x, y + 0.25, z, 7.5, 0.4, 5)
        B(k, "Md_Clover", x + 4, y, z + 3, 2.5, 1.25, 2.5)

def highland_props(k, x, y, z, rng):       # boulders, heather clumps, a cairn of stacked stones
    c = rng.random()
    if c < 0.45:
        boulder(k, x, y, z, rng.choice((1.0, 1.3)), rng)
    elif c < 0.8:
        for i in range(3):
            B(k, rng.choice(("Wh_Heather", "Wh_Heather2", "Wh_Gorse")), x + rng.uniform(-3, 3), y, z + rng.uniform(-3, 3), 3.75, 1.25, 3.75)
    else:
        for i, w in enumerate((4, 3, 2.25, 1.5)):                            # cairn: stones only
            B(k, "Wh_RidgeStone" if i % 2 == 0 else "Wh_Strata", x, y + i * 1.5, z, w, 1.5, w)

def tundra_props(k, x, y, z, rng):         # snow mounds, ice shards, snowy rocks
    c = rng.random()
    if c < 0.4:
        snow_rock(k, x, y, z, rng.choice((1.0, 1.4)), rng)
    elif c < 0.75:
        for dx, dz, h, deg in ((0, 0, 6, 0), (1.5, 1.5, 4, 18), (-1.5, 1, 3, -15)):
            k.boxr("Tg_Crystal", x + dx, y + h / 2, z + dz, 1.6, h, 1.6, "x", deg)
    else:
        B(k, "Tg_Snow", x, y, z, 8, 1.25, 6)
        B(k, "Tg_Snow2", x + 1, y + 1.25, z, 5, 1.25, 4)

def jungle_props(k, x, y, z, rng):         # ferns, broken pillar stubs (the ruins), big leaves
    c = rng.random()
    if c < 0.45:
        fern(k, x, y, z, rng.choice((1.0, 1.3)), rng)
    elif c < 0.8:
        h = rng.choice((5, 7.5, 10))
        B(k, "Jr_Stone2", x, y, z, 3.75, h, 3.75)
        B(k, "Jr_Moss", x, y + h, z, 3.75, 0.5, 3.75)
        k.boxr("Jr_Stone2", x + 3, y + 1, z + 2, 3.5, 2, 2, "y", 30)          # a fallen piece
    else:
        for deg in (0, 90):
            k.boxr("Jr_Leaf", x, y + 0.4, z, 6, 0.4, 3, "y", deg + 20)

KIT = {
    "Biome01_Meadow": dict(big=oak, small=lambda k, x, y, z, sc, r: bush(k, x, y, z, sc, r), props=meadow_props),
    "Biome02_WindyHighlands": dict(big=acacia, small=lambda k, x, y, z, sc, r: boulder(k, x, y, z, sc * 1.3, r), props=highland_props),
    "Biome03_Tundra": dict(big=pine, small=lambda k, x, y, z, sc, r: pine(k, x, y, z, sc * 0.55, r), props=tundra_props),
    "Biome04_JungleRuins": dict(big=kapok, small=palm, props=jungle_props),
}

def dress(k, b, tops, rng):
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    kit = KIT[b["name"]]
    # floor: two big trees a side by the walls, props near the walls (the middle stays clear)
    for s, f in ((-1, 0.2), (-1, 0.78), (1, 0.12), (1, 0.9)):
        kit["big"](k, s * 34, 0, z0 + L * f, 1.4, rng)
    for i in range(max(3, round(L / 60))):
        s = rng.choice((-1, 1))
        kit["props"](k, s * rng.uniform(24, 38), 0, z0 + rng.uniform(0.05, 0.95) * L, rng)
    # the shelf (deck 1): trees and props along it
    zs = z0 + 12
    while zs < z1 - 8:
        s = rng.choice((-1, 1))
        x = s * (HALF + rng.uniform(5, 10))
        if rng.random() < 0.55:
            kit["big" if rng.random() < 0.5 else "small"](k, x, TOP + PITCH, zs, 1.0, rng)
        else:
            kit["props"](k, x, TOP + PITCH, zs, rng)
        zs += rng.uniform(18, 30)
    # the top deck (deck 2): a row of big trees on each side, so the height reads from the lane
    for s in (-1, 1):
        zt = z0 + rng.uniform(5, 15)
        while zt < z1 - 5:
            h = top_at(tops[s], zt)
            kit["big"](k, s * (HALF + LEDGE + rng.uniform(8, 20)), h + PITCH, zt, rng.choice((1.1, 1.3, 1.5)), rng)
            zt += rng.uniform(22, 34)
    hx, hs = HERO[b["name"]]
    zc = z0 + L * 0.5
    HEROES[b["props"]](SK(k, hx, zc, hs), b, hx, zc)

def try_decks():
    col = bpy.data.collections.get(DECK_COL)
    if not col:
        col = bpy.data.collections.new(DECK_COL)
        bpy.context.scene.collection.children.link(col)
    col["export"] = False
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    report = {}
    for b in BIOMES:
        rng = random.Random(b["name"] + "decks")
        k = Kit("DECK_" + b["name"])
        tops = decks(k, b, rng)
        dress(k, b, tops, rng)
        report[b["name"]] = k.build(col)
    return report

def show_decks(on=True):
    """on: the double-deck try replaces biomes 1 to 4 (and hides the first try)."""
    for b in BIOMES:
        for o in bpy.data.collections[b["name"]].objects:
            o.hide_set(on); o.hide_render = on
    for name, vis in ((DECK_COL, on), ("TRY_Heights_Nov8", False)):
        c = bpy.data.collections.get(name)
        if c:
            for o in c.objects:
                o.hide_set(not vis); o.hide_render = not vis
