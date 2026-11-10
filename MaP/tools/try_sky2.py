# TRY (Nov 8, fourth pass): softer clouds, detailed trees, no orb fruit (the Orb Tree is now a shop stall).
# Load after formula.py, try_heights.py, try_decks.py and try_sky.py, then:
#   ns["try_sky"](); ns["show_sky"](True, True); ns["tree_lineup"]()
# It overrides the tree kit, the cloud and the touches; the walls and placement stay try_sky's.
import random, math

def B(k, m, x, y, z, sx, sy, sz):              # a box by its bottom centre
    k.boxc(m, x, y + sy / 2, z, sx, sy, sz)

def lump(k, m, x, y, z, w, h, a=0.0, d=None):
    """A rounded block: two boxes turned 45 degrees apart (an eight-sided lump), bottom at y."""
    d = d or w
    k.boxr(m, x, y + h / 2, z, w, h, d, "y", a)
    k.boxr(m, x, y + h / 2, z, w * 0.82, h, d * 0.82, "y", a + 45)

def clump(k, m_low, m_top, x, y, z, w, h, rng):
    """A leaf clump with a rounded top: a wide lump and a narrower one on it, a little off centre."""
    a = rng.choice((0, 10, 20, 30))
    lump(k, m_low, x, y, z, w, h * 0.65, a)
    k.boxr(m_top, x + rng.uniform(-0.1, 0.1) * w, y + h * 0.65 + h * 0.175, z + rng.uniform(-0.1, 0.1) * w,
           w * 0.66, h * 0.35, w * 0.66, "y", a + 22.5)

# ---------------------------------------------------------------------------------------- Meadow
def oak2(k, x, y, z, sc, rng):
    """A full oak: flared roots, a forked trunk, a dark underside and four rounded clumps around a crown."""
    t, d, l1, l2, hi = "Md_Trunk", "Md_Hedge", "Md_Leaf", "Md_Leaf2", "Md_Clover"
    B(k, t, x, y, z, 3.5 * sc, 10 * sc, 3.5 * sc)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                  # roots
        B(k, t, x + dx * 2.4 * sc, y, z + dz * 2.4 * sc, (2 if dx else 1.4) * sc, 1.5 * sc, (1.4 if dx else 2) * sc)
    k.boxr(t, x + 2.2 * sc, y + 11 * sc, z + 0.5 * sc, 1.8 * sc, 6 * sc, 1.8 * sc, "z", -32)   # fork
    k.boxr(t, x - 2 * sc, y + 11.5 * sc, z - 0.5 * sc, 1.6 * sc, 5 * sc, 1.6 * sc, "z", 30)
    lump(k, d, x, y + 9 * sc, z, 15 * sc, 1.5 * sc, 15)                                 # shaded underside
    clump(k, l1, hi, x, y + 10 * sc, z, 15 * sc, 9 * sc, rng)                           # crown
    for i, (dx, dz) in enumerate(((6.5, 1.5), (-6, -3), (-1.5, 6.5), (2, -6.5))):
        clump(k, l2 if i % 2 else l1, l1 if i % 2 else hi, x + dx * sc, y + rng.choice((9, 10.5, 12)) * sc,
              z + dz * sc, rng.choice((7.5, 8.5)) * sc, 6 * sc, rng)
    for dx, dz in ((7, -1), (-4, 6)):                                                   # leaves hanging off the edge
        B(k, l2, x + dx * sc, y + 8 * sc, z + dz * sc, 1.25 * sc, 2 * sc, 1.25 * sc)

def birch(k, x, y, z, sc, rng):
    """A slim birch: white bark with dark marks, a tall narrow crown in light green."""
    B(k, "Md_White", x, y, z, 1.8 * sc, 15 * sc, 1.8 * sc)
    for i, yy in enumerate((3, 6.5, 10)):
        k.boxc("Md_Hole", x + (0.92 if i % 2 else -0.92) * sc, y + yy * sc, z, 0.2 * sc, 0.6 * sc, 1.1 * sc)
    k.boxr("Md_White", x + 1.6 * sc, y + 11 * sc, z, 0.8 * sc, 4 * sc, 0.8 * sc, "z", -35)
    clump(k, "Md_Clover", "Md_Leaf2", x, y + 10 * sc, z, 7.5 * sc, 6 * sc, rng)
    clump(k, "Md_Leaf2", "Md_Clover", x + 0.5 * sc, y + 15 * sc, z - 0.5 * sc, 5.5 * sc, 5 * sc, rng)
    clump(k, "Md_Clover", "Md_Leaf2", x + 2.5 * sc, y + 12 * sc, z + 1 * sc, 4.5 * sc, 3.5 * sc, rng)

# ---------------------------------------------------------------------------------------- Windy Highlands
def windswept2(k, x, y, z, sc, rng):
    """Bent by the wind down the lane: a leaning trunk in three pieces, lichen, layered flat crowns streaming one way."""
    t, l1, l2 = "Wh_Trunk", "Wh_Leaf", "Wh_Leaf2"
    B(k, t, x, y, z, 2.8 * sc, 6 * sc, 2.8 * sc)
    k.boxr(t, x, y + 8 * sc, z + 1.5 * sc, 2.4 * sc, 5 * sc, 2.4 * sc, "x", 30)
    k.boxr(t, x, y + 11.5 * sc, z + 4.2 * sc, 1.9 * sc, 4.5 * sc, 1.9 * sc, "x", 50)
    k.boxc("Wh_Lichen", x - 1.45 * sc, y + 3 * sc, z, 0.2 * sc, 2 * sc, 1.6 * sc)
    for i, (dy, dz, w, d) in enumerate(((12, 6, 12, 9), (14, 9, 9, 8), (15.8, 11.5, 6, 5.5), (11.5, 1.5, 6, 5))):
        lump(k, l1 if i % 2 == 0 else l2, x + rng.uniform(-0.6, 0.6) * sc, y + dy * sc, z + dz * sc, w * sc, 1.8 * sc, 5, d * sc)
    B(k, "Wh_Heather", x + 1.5 * sc, y, z - 1.5 * sc, 3 * sc, 1.25 * sc, 3 * sc)

def rowan(k, x, y, z, sc, rng):
    """A highland rowan: a short forked trunk, round crown, bunches of red berries."""
    t = "Wh_Trunk"
    B(k, t, x, y, z, 2 * sc, 6 * sc, 2 * sc)
    k.boxr(t, x + 1.3 * sc, y + 7 * sc, z, 1.3 * sc, 4 * sc, 1.3 * sc, "z", -30)
    k.boxr(t, x - 1.2 * sc, y + 7 * sc, z + 0.5 * sc, 1.3 * sc, 4 * sc, 1.3 * sc, "z", 28)
    clump(k, "Wh_Leaf2", "Wh_Leaf", x, y + 7.5 * sc, z, 9 * sc, 6.5 * sc, rng)
    clump(k, "Wh_Leaf", "Wh_Leaf2", x + 3 * sc, y + 7 * sc, z - 2 * sc, 5 * sc, 4 * sc, rng)
    for dx, dy, dz in ((4.5, 8, 1), (-4, 9, -1.5), (1, 8, 4.5), (-1, 9.5, -4.2)):     # berry bunches
        k.boxc("Wh_Berry", x + dx * sc, y + dy * sc, z + dz * sc, 1.25, 1.25, 1.25)
        k.boxc("Wh_Berry", x + dx * sc, y + dy * sc - 1.25, z + dz * sc + 0.6, 1.25, 1.25, 1.25)
    B(k, "Wh_Heather2", x - 1.5 * sc, y, z + 1.5 * sc, 2.5 * sc, 1.25 * sc, 2.5 * sc)

# ---------------------------------------------------------------------------------------- Tundra
def spruce(k, x, y, z, sc, rng):
    """A snowy spruce: seven tiers turned a little each step so it reads round, snow on every tier with lips
    hanging over the edge, a snow mound at its foot."""
    B(k, "Tg_Snow", x, y, z, 7 * sc, 1.25 * sc, 7 * sc)
    B(k, "Md_Trunk", x, y, z, 2.2 * sc, 4.5 * sc, 2.2 * sc)
    yy = y + 3.5 * sc; a = rng.choice((0, 15))
    for i, w in enumerate((13, 11.5, 10, 8.5, 6.5, 5, 3.2)):
        h = 3.2 * sc
        k.boxr("Tg_Pine", x, yy + h / 2, z, w * sc, h, w * sc, "y", a)
        k.boxr("Tg_SnowCap", x, yy + h + 0.3 * sc, z, (w - 1.8) * sc, 0.6 * sc, (w - 1.8) * sc, "y", a)
        if i < 5:                                                                        # a snow lip over one edge
            ang = math.radians(a + rng.choice((0, 90, 180, 270)))
            k.boxc("Tg_SnowCap", x + math.cos(ang) * (w / 2 - 0.4) * sc, yy + h - 0.3 * sc,
                   z + math.sin(ang) * (w / 2 - 0.4) * sc, 1.6 * sc, 1.2 * sc, 1.6 * sc)
        yy += 2.9 * sc; a += 22.5
    B(k, "Tg_SnowCap", x, yy + 0.3 * sc, z, 1.4 * sc, 2 * sc, 1.4 * sc)

def frost_birch(k, x, y, z, sc, rng):
    """A frosted birch: white trunk, pale icy crown, icicles under it."""
    B(k, "Md_White", x, y, z, 1.6 * sc, 11 * sc, 1.6 * sc)
    for i, yy in enumerate((2.5, 6)):
        k.boxc("Md_Hole", x + (0.82 if i % 2 else -0.82) * sc, y + yy * sc, z, 0.2 * sc, 0.5 * sc, 1 * sc)
    clump(k, "Tg_Snow2", "Tg_SnowCap", x, y + 8 * sc, z, 8 * sc, 5.5 * sc, rng)
    clump(k, "Tg_SnowCap", "Tg_Snow", x - 2 * sc, y + 11 * sc, z + 1.5 * sc, 5 * sc, 4 * sc, rng)
    for dx, dz, h in ((3, 1, 2.5), (-2.5, -2.5, 1.8), (1, -3.2, 2)):
        k.boxc("Tg_Icicle", x + dx * sc, y + (8 - h / 2) * sc, z + dz * sc, 0.5 * sc, h * sc, 0.5 * sc)
    B(k, "Tg_Snow", x, y, z, 4.5 * sc, 0.8 * sc, 4.5 * sc)

# ---------------------------------------------------------------------------------------- Jungle Ruins
def kapok2(k, x, y, z, sc, rng):
    """A jungle giant: buttress roots fanning out, moss on the trunk, a two-layer umbrella crown,
    vines of different lengths and a flowering bromeliad on a branch."""
    t, l1, l2 = "Jr_Trunk", "Jr_Leaf", "Jr_Leaf2"
    B(k, t, x, y, z, 3.8 * sc, 17 * sc, 3.8 * sc)
    for deg in (0, 90, 180, 270, 45):                                                   # buttress roots
        r = math.radians(deg)
        k.boxr(t, x + math.cos(r) * 2.6 * sc, y + 2 * sc, z + math.sin(r) * 2.6 * sc, 4 * sc, 4 * sc, 1 * sc, "y", -deg)
    k.boxc("Jr_Moss", x - 1.95 * sc, y + 6 * sc, z + 0.5 * sc, 0.2 * sc, 3 * sc, 2.2 * sc)
    k.boxc("Jr_Moss", x + 0.5 * sc, y + 10 * sc, z - 1.95 * sc, 2 * sc, 2.5 * sc, 0.2 * sc)
    k.boxr(t, x + 4 * sc, y + 14 * sc, z, 1.6 * sc, 7 * sc, 1.6 * sc, "z", -55)         # a side branch
    B(k, "Jr_Flower2", x + 6.2 * sc, y + 15.2 * sc, z, 1.6 * sc, 1.25 * sc, 1.6 * sc)
    lump(k, l2, x, y + 16 * sc, z, 19 * sc, 2.5 * sc, 10)
    clump(k, l1, l2, x + 1 * sc, y + 18 * sc, z - 0.5 * sc, 13 * sc, 5 * sc, rng)
    clump(k, l1, l2, x - 7 * sc, y + 15 * sc, z + 3 * sc, 7 * sc, 3.5 * sc, rng)
    for dx, dz, ln in ((8, 2, 7), (5, -6, 4.5), (-6, -5, 6), (-8, 3, 3.5)):             # vines
        k.boxc("Jr_Vine", x + dx * sc, y + (16 - ln / 2) * sc, z + dz * sc, 0.5 * sc, ln * sc, 0.5 * sc)
        B(k, l2, x + dx * sc, y + (16 - ln) * sc - 0.6, z + dz * sc, 1.25, 1.25, 1.25)

def palm2(k, x, y, z, sc, rng):
    """A curving palm: a ringed trunk in two shades, six fronds that droop at the tips, coconuts."""
    t1, t2, l1, l2 = "Jr_Trunk", "Hb_Trunk", "Jr_Leaf", "Jr_Leaf2"
    lean = rng.choice((-1, 1)); yy = y
    for i, off in enumerate((0, 0.4, 1.0, 1.8, 2.8, 4.0)):
        B(k, t1 if i % 2 == 0 else t2, x + lean * off * sc, yy, z, (2.3 - i * 0.12) * sc, 3.6 * sc, (2.3 - i * 0.12) * sc)
        yy += 3.6 * sc
    cx = x + lean * 4.0 * sc
    lump(k, l2, cx, yy - 0.5 * sc, z, 3.5 * sc, 1.5 * sc)
    for i in range(6):
        ang = math.radians(i * 60 + 15)
        c, s = math.cos(ang), math.sin(ang)
        k.boxr(l1, cx + c * 3.2 * sc, yy + 0.6 * sc, z + s * 3.2 * sc, 6 * sc, 0.8 * sc, 2.4 * sc, "y", -math.degrees(ang))
        k.boxr(l2, cx + c * 7.4 * sc, yy - 0.6 * sc, z + s * 7.4 * sc, 4 * sc, 0.8 * sc, 1.8 * sc, "y", -math.degrees(ang))
        k.boxc(l2, cx + c * 9.3 * sc, yy - 1.6 * sc, z + s * 9.3 * sc, 1.2 * sc, 1.5 * sc, 1.2 * sc)   # the drooping tip
    for dx, dz in ((0.9, 0.9), (-1, 0.5), (0.2, -1.1)):
        k.boxc("Hb_Bark", cx + dx * sc, yy - 1.3 * sc, z + dz * sc, 1.25, 1.25, 1.25)

KIT = {
    "Biome01_Meadow": dict(big=oak2, small=birch, props=meadow_props),
    "Biome02_WindyHighlands": dict(big=windswept2, small=rowan, props=highland_props),
    "Biome03_Tundra": dict(big=spruce, small=frost_birch, props=tundra_props),
    "Biome04_JungleRuins": dict(big=kapok2, small=palm2, props=jungle_props),
}

# ---------------------------------------------------------------------------------------- clouds
CLOUDS = {"Biome01_Meadow": (0, 0), "Biome02_WindyHighlands": (1.6, 0.35),
          "Biome03_Tundra": (2.4, 0.45), "Biome04_JungleRuins": (3.2, 0.55)}

def cloud(k, cx, y0, cz, w, h, rng):
    """A soft cloud: three or four big lobes overlapping a lot along a random direction, the middle one
    tallest. Each lobe is a rounded dome in three steps (wide, narrower, a small cap), all lobes turned
    the same way so the outline reads as one body, not a pile; a flat pale-blue foot underneath."""
    n = rng.choice((3, 4, 4))
    ang = rng.uniform(0, math.pi); ux, uz = math.cos(ang), math.sin(ang)
    a0 = rng.uniform(0, 45)
    k.boxr("Hb_PuffBlue", cx, y0 + h * 0.08, cz, w * 1.0, h * 0.16, w * 0.5, "y", -math.degrees(ang))
    for i in range(n):
        t = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        size = 1 - 0.35 * abs(t) + rng.uniform(-0.05, 0.05)
        lw, lh = w * 0.55 * size, h * size
        px, pz = cx + ux * t * w * 0.32, cz + uz * t * w * 0.32
        py = y0 + h * 0.12
        lump(k, "Hb_Puff", px, py, pz, lw, lh * 0.45, a0)
        lump(k, "Hb_Puff", px, py + lh * 0.45, pz, lw * 0.72, lh * 0.3, a0 + 11)
        k.boxr("Hb_Puff", px, py + lh * 0.75 + lh * 0.1, pz, lw * 0.42, lh * 0.2, lw * 0.42, "y", a0 + 22.5)

# ---------------------------------------------------------------------------------------- touches
def touches(k, b, walls, placed, rng):
    """Clouds on the wall tops (some lapping over the lane edge) and perches. No orb fruit."""
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    per100, spill = CLOUDS[b["name"]]
    for s in (-1, 1):
        for i in range(round(per100 * L / 100)):
            z = z0 + rng.uniform(0.03, 0.97) * L
            seg = next((g for g in walls[s] if g[0] <= z < g[1]), walls[s][-1])
            if rng.random() < spill:
                cloud(k, s * (HALF + rng.uniform(2, 5)), seg[2] - 3, z, rng.uniform(14, 20), rng.uniform(6, 8), rng)
            else:
                cloud(k, s * (HALF + rng.uniform(15, 24)), seg[3] - 1.5, z, rng.uniform(16, 26), rng.uniform(7, 10), rng)
    t = TRUNK[b["name"]]
    for s in (-1, 1):
        z = z0 + rng.uniform(10, 40)
        while z < z1 - 10:
            y = rng.choice((12.5, 17.5, 22.5, 27.5)); ln = rng.choice((5, 7.5))
            k.box(t, s * (HALF - ln), s * HALF, y, y + 1.25, z, z + 1.25)
            k.box(t, s * (HALF - ln + 1.25), s * (HALF - ln + 2.5), y + 1.25, y + 3.75, z, z + 1.25)
            z += rng.uniform(45, 80)

# ---------------------------------------------------------------------------------------- the lineup
LINEUP_COL = "TRY_TreeLineup_Nov8"
def tree_lineup(render_dir=None):
    """Every tree kind side by side away from the map (Roblox z = -700), plus two clouds, with a camera,
    so the detail can be judged up close. Renders to render_dir when given."""
    col = bpy.data.collections.get(LINEUP_COL)
    if not col:
        col = bpy.data.collections.new(LINEUP_COL)
        bpy.context.scene.collection.children.link(col)
    col["export"] = False
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    k = Kit("LINEUP"); rng = random.Random("lineup")
    Z = -700.0
    k.box("Md_Grass", -150, 150, -1, 0, Z - 40, Z + 40)
    kinds = (oak2, birch, windswept2, rowan, spruce, frost_birch, kapok2, palm2)
    for i, f in enumerate(kinds):
        f(k, -122 + i * 35, 0, Z, 1.0, rng)
    cloud(k, -60, 34, Z - 25, 26, 10, rng); cloud(k, 55, 32, Z - 25, 20, 8, rng)
    k.build(col)
    cam = bpy.data.objects.get("CAM_TRY_Lineup")
    if not cam:
        cam = bpy.data.objects.new("CAM_TRY_Lineup", bpy.data.cameras.new("CAM_TRY_Lineup"))
        col.objects.link(cam)
    from mathutils import Vector
    eye, at = bl((0, 34, Z + 175)), bl((0, 14, Z))
    cam.location = eye
    cam.rotation_euler = (at - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 24
    if render_dir:
        sc = bpy.context.scene; prev = sc.camera
        sc.camera = cam; sc.render.filepath = render_dir + "/LINEUP.png"
        bpy.ops.render.render(write_still=True)
        sc.camera = prev
    return {"lineup": len(kinds)}
