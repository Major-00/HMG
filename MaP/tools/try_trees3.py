# TRY (Nov 8, sixth pass): fewer trees so each one reads (the Meadow most), and a detail pass on every
# tree. Load after try_props.py, then: ns["try_sky"](); ns["show_sky"](True, True); ns["tree_lineup"](dir)
# Every tree now varies from one copy to the next (its clumps, branches and height come from rng), so a
# row of them never repeats.
import random, math

# studs between trees along each wall (was 16 to 34 everywhere)
SPACING.update({"Biome01_Meadow": (42, 64), "Biome02_WindyHighlands": (22, 40),
                "Biome03_Tundra": (22, 38), "Biome04_JungleRuins": (20, 36)})

def ring(n, r, a0):
    return [(math.cos(math.radians(a0 + i * 360 / n)) * r, math.sin(math.radians(a0 + i * 360 / n)) * r) for i in range(n)]

def limb(k, m, x, y, z, ln, th, d, deg):
    """A branch leaning out from (x, y, z) toward one of four sides d = (dx, dz)."""
    dx, dz = d; r = math.radians(deg)
    cx, cy, cz = x + dx * math.sin(r) * ln / 2, y + math.cos(r) * ln / 2, z + dz * math.sin(r) * ln / 2
    if dx:
        k.boxr(m, cx, cy, cz, th, ln, th, "z", -dx * deg)
    else:
        k.boxr(m, cx, cy, cz, th, ln, th, "x", dz * deg)
    return x + dx * math.sin(r) * ln, y + math.cos(r) * ln, z + dz * math.sin(r) * ln

SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))

# ---------------------------------------------------------------------------------------- Meadow
def oak3(k, x, y, z, sc, rng):
    """A broad oak: a tapering trunk on flared roots, branches showing between the clumps, a domed crown
    in two rings and a bright top, a dark underside, a few leaves dropping off the edge."""
    t, d, l1, l2, hi = "Md_Trunk", "Md_Hedge", "Md_Leaf", "Md_Leaf2", "Md_Clover"
    B(k, t, x, y, z, 3.8 * sc, 5 * sc, 3.8 * sc)
    B(k, t, x, y + 5 * sc, z, 3.0 * sc, 5 * sc, 3.0 * sc)
    for dx, dz in SIDES:
        B(k, t, x + dx * 2.5 * sc, y, z + dz * 2.5 * sc, (2.2 if dx else 1.5) * sc, 1.6 * sc, (1.5 if dx else 2.2) * sc)
    for d_ in rng.sample(SIDES, 3):
        limb(k, t, x, y + 8 * sc, z, 6 * sc, 1.4 * sc, d_, rng.uniform(40, 60))
    lump(k, d, x, y + 9 * sc, z, 15 * sc, 1.6 * sc, rng.uniform(0, 45))
    a0 = rng.uniform(0, 72)
    for i, (dx, dz) in enumerate(ring(5, 6.3, a0)):
        clump(k, l1 if i % 2 else l2, l1, x + dx * sc, y + rng.uniform(9, 10.5) * sc, z + dz * sc,
              rng.uniform(7, 8.5) * sc, rng.uniform(5.5, 6.5) * sc, rng)
    for dx, dz in ring(3, 3.2, a0 + 36):
        clump(k, l1, hi, x + dx * sc, y + rng.uniform(12.5, 13.5) * sc, z + dz * sc, 7.5 * sc, 5.5 * sc, rng)
    clump(k, hi, hi, x + rng.uniform(-0.8, 0.8) * sc, y + 16.5 * sc, z, 5.5 * sc, 3.5 * sc, rng)
    for dx, dz in ring(3, 8, a0 + 20):
        B(k, l2, x + dx * sc, y + 8 * sc, z + dz * sc, 1.25 * sc, rng.choice((1.5, 2.5)) * sc, 1.25 * sc)

def birch3(k, x, y, z, sc, rng):
    """A tall birch: a white trunk that bends once, dark marks, thin branches and a narrow crown of
    small light clumps stacked up alternating sides."""
    lean = rng.choice(SIDES)
    B(k, "Md_White", x, y, z, 1.8 * sc, 8 * sc, 1.8 * sc)
    tx, tz = x + lean[0] * 0.5 * sc, z + lean[1] * 0.5 * sc
    B(k, "Md_White", tx, y + 8 * sc, tz, 1.5 * sc, 8 * sc, 1.5 * sc)
    for i, yy in enumerate((2, 4.5, 7, 10, 13)):
        sx = 1 if i % 2 else -1
        k.boxc("Md_Hole", (x if yy < 8 else tx) + sx * (0.92 if yy < 8 else 0.78) * sc, y + yy * sc, (z if yy < 8 else tz),
               0.2 * sc, 0.5 * sc, 1.0 * sc)
    for i, d_ in enumerate(rng.sample(SIDES, 3)):
        limb(k, "Md_White", tx, y + (9 + i * 2.5) * sc, tz, 3.5 * sc, 0.6 * sc, d_, 50)
    for i, yy in enumerate((9, 11.5, 14, 16.5)):
        d_ = SIDES[i % 4]
        clump(k, "Md_Clover" if i % 2 else "Md_Leaf2", "Md_Clover", tx + d_[0] * 2 * sc, y + yy * sc, tz + d_[1] * 2 * sc,
              rng.uniform(4.5, 5.5) * sc, 3.5 * sc, rng)
    clump(k, "Md_Clover", "Md_Leaf2", tx, y + 18 * sc, tz, 4 * sc, 3.5 * sc, rng)

# ---------------------------------------------------------------------------------------- Windy Highlands
def windswept3(k, x, y, z, sc, rng):
    """Bent hard by the wind: a gnarled trunk in pieces with a second limb, four flat crowns streaming
    down the lane, each with a lighter top layer and tufts hanging from its edge, lichen and heather."""
    t, l1, l2 = "Wh_Trunk", "Wh_Leaf", "Wh_Leaf2"
    B(k, t, x, y, z, 3 * sc, 5 * sc, 3 * sc)
    k.boxr(t, x, y + 7 * sc, z + 1.2 * sc, 2.6 * sc, 5 * sc, 2.6 * sc, "x", 28)
    k.boxr(t, x, y + 10.5 * sc, z + 3.8 * sc, 2.1 * sc, 4.5 * sc, 2.1 * sc, "x", 48)
    k.boxr(t, x + 1.2 * sc, y + 9 * sc, z + 0.5 * sc, 1.4 * sc, 4.5 * sc, 1.4 * sc, "z", -45)   # second limb
    k.boxc("Wh_Lichen", x - 1.55 * sc, y + 2.5 * sc, z, 0.2 * sc, 2 * sc, 1.8 * sc)
    k.boxc("Wh_Moss", x + 0.4 * sc, y + 5.1 * sc, z - 0.6 * sc, 2.2 * sc, 0.3 * sc, 1.6 * sc)
    for i, (dx, dy, dz, w, dd) in enumerate(((0, 12, 6, 12, 9), (3.5, 11, 0.5, 7, 6), (-0.5, 14, 9.5, 9, 7.5),
                                              (0.5, 15.8, 12.5, 6, 5))):
        cx = x + (dx + rng.uniform(-0.6, 0.6)) * sc; cy = y + dy * sc; cz = z + dz * sc
        a = rng.uniform(0, 20)
        lump(k, l1, cx, cy, cz, w * sc, 1.6 * sc, a, dd * sc)
        lump(k, l2, cx, cy + 1.6 * sc, cz + 0.6 * sc, w * 0.7 * sc, 0.8 * sc, a, dd * 0.7 * sc)
        k.boxc(l1, cx + w * 0.35 * sc, cy - 0.7 * sc, cz + dd * 0.3 * sc, 1.25, 1.4 * sc, 1.25)   # a hanging tuft
    B(k, "Wh_Heather", x + 1.5 * sc, y, z - 1.5 * sc, 3 * sc, 1.25 * sc, 3 * sc)
    B(k, "Wh_Heather2", x - 1.8 * sc, y, z + 1.2 * sc, 2 * sc, 1.25 * sc, 2 * sc)

def rowan3(k, x, y, z, sc, rng):
    """A rowan heavy with berries: a short trunk splitting into three limbs, a round crown of three
    clumps, red bunches hanging all round it."""
    t = "Wh_Trunk"
    B(k, t, x, y, z, 2.2 * sc, 5 * sc, 2.2 * sc)
    tips = [limb(k, t, x, y + 5 * sc, z, 4.5 * sc, 1.2 * sc, d_, 35) for d_ in rng.sample(SIDES, 3)]
    for i, (tx, ty, tz) in enumerate(tips):
        clump(k, "Wh_Leaf2" if i % 2 else "Wh_Leaf", "Wh_Leaf2", tx, ty - 0.5 * sc, tz, rng.uniform(6, 7.5) * sc, 5 * sc, rng)
    clump(k, "Wh_Leaf", "Wh_Leaf2", x, y + 9.5 * sc, z, 6.5 * sc, 4.5 * sc, rng)
    for dx, dz in ring(6, 4.6, rng.uniform(0, 60)):
        bx, by, bz = x + dx * sc, y + rng.uniform(7.5, 9.5) * sc, z + dz * sc
        k.boxc("Wh_Berry", bx, by, bz, 1.25, 1.25, 1.25)
        k.boxc("Wh_Berry", bx + 0.6, by - 1.1, bz + 0.3, 1.25, 1.25, 1.25)
    B(k, "Wh_Heather2", x - 1.5 * sc, y, z + 1.5 * sc, 2.5 * sc, 1.25 * sc, 2.5 * sc)

# ---------------------------------------------------------------------------------------- Tundra
def spruce3(k, x, y, z, sc, rng):
    """A snowy spruce of six to eight tiers, each turned a little, snow on every tier with a lip over
    one edge, darker branch tips poking out low down, a snow mound at its foot."""
    B(k, "Tg_Snow", x, y, z, 7.5 * sc, 1.25 * sc, 7.5 * sc)
    B(k, "Md_Trunk", x, y, z, 2.2 * sc, 4.5 * sc, 2.2 * sc)
    n = rng.choice((6, 7, 8)); yy = y + 3.5 * sc; a = rng.choice((0, 15))
    for i in range(n):
        w = 13.5 - i * (10.5 / (n - 1)); h = 3.1 * sc
        k.boxr("Tg_Pine", x, yy + h / 2, z, w * sc, h, w * sc, "y", a)
        k.boxr("Tg_SnowCap", x, yy + h + 0.3 * sc, z, (w - 1.8) * sc, 0.6 * sc, (w - 1.8) * sc, "y", a)
        if i < n - 2:
            ang = math.radians(a + rng.choice((0, 90, 180, 270)))
            k.boxc("Tg_SnowCap", x + math.cos(ang) * (w / 2 - 0.4) * sc, yy + h - 0.3 * sc,
                   z + math.sin(ang) * (w / 2 - 0.4) * sc, 1.6 * sc, 1.2 * sc, 1.6 * sc)
        if i < 3:                                                                       # branch tips
            ang = math.radians(a + 45 + rng.choice((0, 90, 180, 270)))
            k.boxc("Md_Hedge", x + math.cos(ang) * (w / 2 + 0.3) * sc, yy + 0.6 * sc,
                   z + math.sin(ang) * (w / 2 + 0.3) * sc, 1.25 * sc, 1.25 * sc, 1.25 * sc)
        yy += 2.8 * sc; a += 22.5
    B(k, "Tg_SnowCap", x, yy + 0.3 * sc, z, 1.4 * sc, 2 * sc, 1.4 * sc)

def frost_tree3(k, x, y, z, sc, rng):
    """A frosted birch, taller: a white trunk that bends, three branches each ending in a snowy clump,
    a snowy crown, icicles under the clumps and a snow mound."""
    lean = rng.choice(SIDES)
    B(k, "Tg_Snow", x, y, z, 5 * sc, 0.9 * sc, 5 * sc)
    B(k, "Md_White", x, y, z, 1.8 * sc, 7 * sc, 1.8 * sc)
    tx, tz = x + lean[0] * 0.5 * sc, z + lean[1] * 0.5 * sc
    B(k, "Md_White", tx, y + 7 * sc, tz, 1.5 * sc, 6 * sc, 1.5 * sc)
    for i, yy in enumerate((2, 5, 9)):
        k.boxc("Md_Hole", (x if yy < 7 else tx) + (0.92 if i % 2 else -0.92) * sc, y + yy * sc, (z if yy < 7 else tz), 0.2 * sc, 0.5 * sc, 1.0 * sc)
    for i, d_ in enumerate(rng.sample(SIDES, 3)):
        ex, ey, ez = limb(k, "Md_White", tx, y + (7 + i * 1.8) * sc, tz, 4.5 * sc, 0.8 * sc, d_, 55)
        clump(k, "Tg_Snow2", "Tg_SnowCap", ex, ey - 1 * sc, ez, 4.5 * sc, 3.2 * sc, rng)
        k.boxc("Tg_Icicle", ex + 1 * sc, ey - 2 * sc, ez, 0.45 * sc, 1.8 * sc, 0.45 * sc)
    clump(k, "Tg_Snow2", "Tg_SnowCap", tx, y + 13 * sc, tz, 6 * sc, 4.5 * sc, rng)
    k.boxc("Tg_Icicle", tx - 1.8 * sc, y + 12.2 * sc, tz + 1 * sc, 0.45 * sc, 2 * sc, 0.45 * sc)

# ---------------------------------------------------------------------------------------- Jungle Ruins
def kapok3(k, x, y, z, sc, rng):
    """A jungle giant: buttress roots, moss, two side branches each holding a crown of its own under a
    wide umbrella, vines of different lengths with leaves at their ends, bromeliads in bloom."""
    t, l1, l2 = "Jr_Trunk", "Jr_Leaf", "Jr_Leaf2"
    hgt = rng.uniform(15, 18)
    B(k, t, x, y, z, 3.8 * sc, hgt * sc, 3.8 * sc)
    for deg in (0, 72, 144, 216, 288):
        r = math.radians(deg + rng.uniform(-10, 10))
        k.boxr(t, x + math.cos(r) * 2.6 * sc, y + 2 * sc, z + math.sin(r) * 2.6 * sc, 4 * sc, 4 * sc, 1 * sc, "y", -deg)
    k.boxc("Jr_Moss", x - 1.95 * sc, y + 6 * sc, z + 0.5 * sc, 0.2 * sc, 3 * sc, 2.2 * sc)
    k.boxc("Jr_Moss", x + 0.5 * sc, y + 10 * sc, z - 1.95 * sc, 2 * sc, 2.5 * sc, 0.2 * sc)
    for d_ in rng.sample(SIDES, 2):
        ex, ey, ez = limb(k, t, x, y + (hgt - 5) * sc, z, 7 * sc, 1.6 * sc, d_, 58)
        clump(k, l2, l1, ex, ey - 0.5 * sc, ez, 7 * sc, 3 * sc, rng)
        B(k, "Jr_Flower2", ex - d_[0] * 2 * sc, ey - 2.6 * sc + 0.5, ez - d_[1] * 2 * sc, 1.6 * sc, 1.25 * sc, 1.6 * sc)
    lump(k, l2, x, y + (hgt - 0.5) * sc, z, 18 * sc, 2.5 * sc, rng.uniform(0, 45))
    clump(k, l1, l2, x + 1 * sc, y + (hgt + 1.5) * sc, z - 0.5 * sc, 12 * sc, 5 * sc, rng)
    for dx, dz in ring(6, 8, rng.uniform(0, 60)):
        ln = rng.choice((3.5, 5, 6.5, 8))
        k.boxc("Jr_Vine", x + dx * sc, y + (hgt - ln / 2) * sc, z + dz * sc, 0.5 * sc, ln * sc, 0.5 * sc)
        B(k, l2, x + dx * sc, y + (hgt - ln) * sc - 0.6, z + dz * sc, 1.25, 1.25, 1.25)

def palm3(k, x, y, z, sc, rng):
    """A curving palm: a ringed trunk tapering in two shades, six fronds that rise, run out and droop
    in three steps, each with leaflets across it, and a bunch of coconuts."""
    t1, t2, l1, l2 = "Jr_Trunk", "Hb_Trunk", "Jr_Leaf", "Jr_Leaf2"
    lean = rng.choice((-1, 1)); yy = y
    for i, off in enumerate((0, 0.4, 1.0, 1.8, 2.8, 4.0)):
        w = (2.4 - i * 0.13) * sc
        B(k, t1 if i % 2 == 0 else t2, x + lean * off * sc, yy, z, w, 3.6 * sc, w)
        yy += 3.6 * sc
    cx = x + lean * 4.0 * sc
    lump(k, l2, cx, yy - 0.6 * sc, z, 3.6 * sc, 1.6 * sc)
    a0 = rng.uniform(0, 60)
    for i in range(6):
        a = a0 + i * 60 + rng.uniform(-8, 8); r = math.radians(a); c, s = math.cos(r), math.sin(r)
        for j, (rad, dy, ln, wd) in enumerate(((2.8, 1.0, 4.0, 1.4), (6.0, 0.4, 3.6, 1.2), (8.9, -0.9, 3.0, 1.0))):
            m = l1 if j < 2 else l2
            k.boxr(m, cx + c * rad * sc, yy + dy * sc, z + s * rad * sc, ln * sc, 0.6 * sc, wd * sc, "y", -a)
        k.boxr(l2, cx + c * 5.2 * sc, yy + 0.45 * sc, z + s * 5.2 * sc, 1.0 * sc, 0.4 * sc, 4.2 * sc, "y", -a)  # leaflets
        k.boxc(l2, cx + c * 10.5 * sc, yy - 1.7 * sc, z + s * 10.5 * sc, 1.0 * sc, 1.4 * sc, 1.0 * sc)          # tip
    for dx, dz in ((0.9, 0.9), (-1, 0.5), (0.2, -1.1)):
        k.boxc("Hb_Bark", cx + dx * sc, yy - 1.4 * sc, z + dz * sc, 1.25, 1.25, 1.25)

oak2, birch, windswept2, rowan, spruce, frost_birch, kapok2, palm2 = oak3, birch3, windswept3, rowan3, spruce3, frost_tree3, kapok3, palm3
for name, (bg, sm) in {"Biome01_Meadow": (oak3, birch3), "Biome02_WindyHighlands": (windswept3, rowan3),
                       "Biome03_Tundra": (spruce3, frost_tree3), "Biome04_JungleRuins": (kapok3, palm3)}.items():
    KIT[name]["big"], KIT[name]["small"] = bg, sm
