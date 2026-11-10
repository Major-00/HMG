# TRY (Nov 8, third pass): our own height, not another game's deck. For a look only; never exported.
# Run inside Blender with formula.py, try_heights.py and try_decks.py loaded into `ns`, then:
#   ns["try_sky"](); ns["show_sky"](base=True, touches=True)
# Base (TRY_Sky_Nov8): the height pass (one wall that climbs biome by biome in long terraced steps,
#   a set-back tier on top), the scaled heroes, and the new tree models from the deck try placed at
#   random along the walls (the middle of the lane stays clear for the orb), with the cheap props.
# Touches (TRY_SkyTouches_Nov8), each from our own game rather than a reference:
#   1. The lane climbs into the sky: the wall tops pick up the training's sky layers. The Meadow is
#      Treetops (no cloud), the Highlands reach Cloud Base, the Tundra Cloud Nine, the Jungle High Sky,
#      and blocky clouds (the hub's own puffs) rest on the wall tops and spill over their edges,
#      thicker each biome. Our "drip" is a cloud, not grass.
#   2. Orb fruit: the big trees carry a few glowing orbs in their biome's element colour, the way the
#      Orb Tree in the hub does. The orb is in the world, not only in your hand.
#   3. Perches: bare branches stick out of the wall faces at different heights, a winged world's
#      roosts (no nests, nothing placed for a creature).
import random

SKY_COL, TOUCH_COL = "TRY_Sky_Nov8", "TRY_SkyTouches_Nov8"
SPACING = {}       # per biome: (min, max) studs between trees along a wall; later tries set it
# clouds per 100 studs of wall top, and how many spill over the lane edge (Treetops has none)
CLOUDS = {"Biome01_Meadow": (0, 0), "Biome02_WindyHighlands": (2.5, 0.35),
          "Biome03_Tundra": (4, 0.5), "Biome04_JungleRuins": (5.5, 0.6)}
ORB_MAT = {"Biome01_Meadow": "Hb_GemNature", "Biome02_WindyHighlands": "Hb_GemAir",
           "Biome03_Tundra": "Hb_GemIce", "Biome04_JungleRuins": "Hb_GemEarth"}
TRUNK = {"Biome01_Meadow": "Md_Trunk", "Biome02_WindyHighlands": "Wh_Trunk",
         "Biome03_Tundra": "Md_Trunk", "Biome04_JungleRuins": "Jr_Trunk"}
# where a big tree's crown is, per kind, at scale 1: (height of the crown's underside, radius)
CROWN = {oak: (10, 7), acacia: (13, 6), pine: (6, 5), kapok: (15, 8)}

def wall_segments(k, s, a0, a1, face, h_front, h_back, w_front, w_back, cap, rng):
    """try_heights.stepped_wall, returning its segments [(z0, z1, front top, back top)]."""
    n = max(1, round((a1 - a0) / SEG)); L = (a1 - a0) / n
    hf = walk(rng, n, h_front)
    hb = walk(rng, n, h_back)
    segs = []
    for j in range(n):
        lo, hi = a0 + j * L, a0 + (j + 1) * L
        tops = []
        for (d0, d1, h, m, over) in ((0, FRONT_T, hf[j], w_front, PITCH), (FRONT_T, WALL, max(hb[j], hf[j] + 5), w_back, 0)):
            p0, p1 = face + s * d0, face + s * d1
            if h > TOP + 0.1:
                k.box(m, p0, p1, TOP, h, lo, hi)
            k.box(cap, face + s * (d0 - over), p1, h, h + PITCH, lo, hi)
            tops.append(h + PITCH)
        segs.append((lo, hi, tops[0], tops[1]))
    return segs

def base_biome(k, b, rng):
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    f0, f1 = b["floor"]; w0, w1 = b["wall"]
    H = WALL_H[b["name"]]
    floor_cells(k, -HALF, HALF, z0, z1, f0, f1)
    k.box(b["line"], -HALF, HALF, 0, 0.125, z0, z0 + 2.5)
    walls = {}
    for s in (-1, 1):
        k.box(w0, s * (HALF + PANEL), s * (HALF + WALL), BASE, TOP, z0, z1)
        k.box(w0, s * HALF, s * (HALF + PANEL), BASE, 0, z0, z1)
        wall_cells(k, "x", s, z0, z1, s * HALF, w0, w1)
        walls[s] = wall_segments(k, s, z0, z1, s * HALF, H, H + 8, w0, w1, b["cap"], rng)
    # the hero, scaled, as in the height pass
    _, _, hx, hs = SCALE[b["name"]]
    zc = z0 + L * 0.5
    HEROES[b["props"]](SK(k, hx, zc, hs), b, hx, zc)
    hero_zone = (zc - 30 * hs / 2.2, zc + 30 * hs / 2.2)
    # trees at random along both walls: big and small mixed, varied size, never in the middle
    kit = KIT[b["name"]]
    placed = []
    for s in (-1, 1):
        z = z0 + rng.uniform(4, 14)
        while z < z1 - 6:
            if not (s == 1 and hero_zone[0] < z < hero_zone[1]):
                big = rng.random() < 0.6
                sc = rng.uniform(1.0, 1.5) if big else rng.uniform(0.9, 1.3)
                x = s * rng.uniform(28, 36) if big else s * rng.uniform(24, 37)
                (kit["big"] if big else kit["small"])(k, x, 0, z, sc, rng)
                if big:
                    placed.append((kit["big"], x, z, sc))
            z += rng.uniform(*SPACING.get(b["name"], (16, 34)))
    # cheap props, scattered by the walls
    for i in range(max(4, round(L / 45))):
        s = rng.choice((-1, 1)); z = z0 + rng.uniform(0.04, 0.96) * L
        if s == 1 and hero_zone[0] < z < hero_zone[1]:
            continue
        kit["props"](k, s * rng.uniform(22, 38), 0, z, rng)
    return walls, placed

def cloud(k, cx, y0, cz, w, h, rng):
    """The hub's blocky puff (an eight-sided lump, a smaller one on top), white on a pale-blue foot."""
    for deg in (0, 45):
        k.boxr("Hb_PuffBlue", cx, y0 + h * 0.2, cz, w * 0.9, h * 0.4, w * 0.9, "y", deg)
        k.boxr("Hb_Puff", cx, y0 + h * 0.4 + h * 0.3, cz, w, h * 0.6, w, "y", deg)
    k.boxr("Hb_Puff", cx + rng.uniform(-1, 1) * w * 0.15, y0 + h, cz, w * 0.6, h * 0.5, w * 0.6, "y", 22.5)

def touches(k, b, walls, placed, rng):
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    # 1. clouds on the wall tops, some spilling over the lane edge
    per100, spill = CLOUDS[b["name"]]
    for s in (-1, 1):
        for i in range(round(per100 * L / 100)):
            z = z0 + rng.uniform(0.03, 0.97) * L
            seg = next((g for g in walls[s] if g[0] <= z < g[1]), walls[s][-1])
            if rng.random() < spill:     # over the edge: sits on the front tier, lapping past the face
                cloud(k, s * (HALF + rng.uniform(1.5, 4)), seg[2] - 2.5, z, rng.uniform(9, 13), rng.uniform(5, 7), rng)
            else:                        # on the back tier
                cloud(k, s * (HALF + rng.uniform(16, 26)), seg[3] - 1.25, z, rng.uniform(10, 16), rng.uniform(6, 9), rng)
    # 2. orb fruit in the big trees
    om = "Hb_Orb"                  # the orb's own colour everywhere: green orbs vanished in green crowns
    for kind, x, z, sc in placed:
        y, r = CROWN.get(kind, (10, 6))
        for j in range(rng.choice((2, 3))):
            a = rng.uniform(0, 6.283)
            k.boxc(om, x + math.cos(a) * r * sc * 0.55, (y - 3) * sc, z + math.sin(a) * r * sc * 0.55, 2.5, 2.5, 2.5)   # hanging under the crown
            k.boxc(TRUNK[b["name"]], x + math.cos(a) * r * sc * 0.55, (y - 3) * sc + 2.5, z + math.sin(a) * r * sc * 0.55, 0.5, 2.5 * sc, 0.5)  # its stalk
    # 3. perches: bare branches out of the wall faces
    t = TRUNK[b["name"]]
    for s in (-1, 1):
        z = z0 + rng.uniform(10, 40)
        while z < z1 - 10:
            y = rng.choice((12.5, 17.5, 22.5, 27.5))
            ln = rng.choice((5, 7.5))
            k.box(t, s * (HALF - ln), s * HALF, y, y + 1.25, z, z + 1.25)
            k.box(t, s * (HALF - ln + 1.25), s * (HALF - ln + 2.5), y + 1.25, y + 3.75, z, z + 1.25)   # a twig up
            z += rng.uniform(45, 80)

def try_sky():
    report = {}
    cols = {}
    for name in (SKY_COL, TOUCH_COL):
        c = bpy.data.collections.get(name)
        if not c:
            c = bpy.data.collections.new(name)
            bpy.context.scene.collection.children.link(c)
        c["export"] = False
        for o in list(c.objects):
            bpy.data.objects.remove(o)
        cols[name] = c
    for b in BIOMES:
        rng = random.Random(b["name"] + "sky")
        k = Kit("SKY_" + b["name"])
        walls, placed = base_biome(k, b, rng)
        kt = Kit("SKYT_" + b["name"])
        touches(kt, b, walls, placed, rng)
        report[b["name"]] = {"base": k.build(cols[SKY_COL]), "touches": kt.build(cols[TOUCH_COL])}
    k = Kit("SKY_HubWalls")                # the hub's upper walls from the height pass
    hub_try(k)
    report["hub_upper_walls"] = k.build(cols[SKY_COL])
    return report

def show_sky(base=True, touches=True):
    """Shows this try in place of biomes 1 to 4 and hides the earlier tries."""
    def vis(col_name, on):
        c = bpy.data.collections.get(col_name)
        if c:
            for o in c.objects:
                o.hide_set(not on); o.hide_render = not on
    for b in BIOMES:
        for o in bpy.data.collections[b["name"]].objects:
            o.hide_set(base); o.hide_render = base
    vis("TRY_Heights_Nov8", False); vis("TRY_Decks_Nov8", False)
    vis(SKY_COL, base); vis(TOUCH_COL, touches)
