# TRY (Nov 8, fifth pass): props with a job. Load after try_sky2.py, then:
#   ns["try_sky"](); ns["show_sky"](True, True); ns["prop_lineup"](render_dir)
# Every prop is a recognisable small thing (a daisy, a toadstool, a heather bush), and each biome's
# props change along it in three bands that follow its Luck: the start is plain, the middle blooms,
# the last stretch (the luckiest) is where the rare sight grows, with a touch of glow. So where the
# orb lands, the ground already says how lucky the spot is. Natural only: no cairns or stacked stones.
import random, math

def _t(z):
    z0, L = CUR
    return (z - z0) / L

def band(z):
    t = _t(z)
    return 0 if t < 0.35 else (1 if t < 0.72 else 2)

def blades(k, m1, m2, x, y, z, h, rng, n=4):
    """A grass tuft: thin blades leaning out at different angles."""
    for i in range(n):
        a = i * 360 / n + rng.uniform(-20, 20)
        r = math.radians(a)
        k.boxr(m1 if i % 2 else m2, x + math.cos(r) * 0.5, y + h / 2, z + math.sin(r) * 0.5,
               0.4, h * rng.uniform(0.75, 1.0), 0.9, "x" if i % 2 else "z", rng.choice((-14, 14)))

# ---------------------------------------------------------------------------------------- Meadow
def daisy(k, x, y, z, h, rng):
    k.boxc("Md_Leaf2", x, y + h / 2, z, 0.35, h, 0.35)
    a = rng.uniform(0, 45)
    for d in (0, 90):
        k.boxr("Md_White", x, y + h + 0.15, z, 2.0, 0.3, 0.6, "y", a + d)
    k.boxc("Md_Yellow", x, y + h + 0.35, z, 0.75, 0.4, 0.75)

def toadstool(k, x, y, z, s, rng):
    k.boxc("Md_White", x, y + 1.2 * s, z, 0.9 * s, 2.4 * s, 0.9 * s)
    lump(k, "Wh_Berry", x, y + 2.4 * s, z, 3.2 * s, 0.9 * s)
    k.boxr("Wh_Berry", x, y + 3.5 * s, z, 2 * s, 0.5 * s, 2 * s, "y", 22.5)
    for dx, dz in ((0.8, 0.2), (-0.5, 0.7), (-0.3, -0.8)):
        k.boxc("Md_White", x + dx * s, y + 3.35 * s + 0.12, z + dz * s, 0.5 * s, 0.25, 0.5 * s)

def meadow_prop(k, x, y, z, rng):
    b = band(z)
    if b == 0:                                    # start: tall grass tufts with a clover patch
        for dx, dz in ((0, 0), (2.2, 1.4), (-1.6, 2)):
            blades(k, "Md_Leaf2", "Md_Clover", x + dx, y, z + dz, 2.5, rng)
        lump(k, "Md_Clover", x + 0.5, y, z - 1.5, 2.5, 0.5)
    elif b == 1:                                  # middle: a daisy patch
        lump(k, "Md_Leaf2", x, y, z, 5, 0.5)
        for dx, dz, h in ((0, 0, 2), (1.6, 1.1, 1.6), (-1.4, 1.3, 2.4), (0.9, -1.5, 1.8)):
            daisy(k, x + dx, y + 0.5, z + dz, h, rng)
    else:                                         # lucky end: a fairy ring of toadstools, softly glowing in its middle
        for i in range(6):
            a = math.radians(i * 60 + rng.uniform(-10, 10))
            toadstool(k, x + math.cos(a) * 4, y, z + math.sin(a) * 4, rng.uniform(0.8, 1.15), rng)
        lump(k, "Hb_GoldGlow", x, y, z, 5, 0.15)

# ---------------------------------------------------------------------------------------- Windy Highlands
def heather(k, x, y, z, s, rng, bloom="Wh_Heather"):
    lump(k, "Wh_HeatherBase", x, y, z, 3.5 * s, 1.2 * s)
    for dx, dz, h in ((0, 0, 1.6), (1, 0.6, 1.2), (-0.9, 0.7, 1.4), (0.4, -1, 1.1), (-0.6, -0.7, 1.3)):
        k.boxc(bloom, x + dx * s, y + 1.2 * s + h * s / 2, z + dz * s, 0.5 * s, h * s, 0.5 * s)

def harebell(k, x, y, z, h, rng):
    k.boxc("Wh_TallGrass", x, y + h / 2, z, 0.3, h, 0.3)
    k.boxr("Wh_TallGrass", x + 0.4, y + h, z, 0.3, 0.9, 0.3, "z", -55)
    k.boxc("Wh_Harebell", x + 0.8, y + h - 0.45, z, 0.7, 0.8, 0.7)

def highland_prop(k, x, y, z, rng):
    b = band(z)
    if b == 0:                                    # start: wind-combed tall grass, all leaning down the lane
        for dx, dz in ((0, 0), (1.8, 1.5), (-1.5, 1.8), (0.6, -1.8)):
            for i in range(3):
                k.boxr("Wh_TallGrass" if i % 2 else "Wh_TallGrass2", x + dx + i * 0.4 - 0.4, y + 1.3, z + dz, 0.35, 2.8, 0.7, "x", 22)
    elif b == 1:                                  # middle: heather in bloom, harebells between
        heather(k, x, y, z, 1.0, rng); heather(k, x + 3, y, z + 2, 0.8, rng, "Wh_Heather2")
        for dx, dz in ((1.5, -1.8), (-2.2, 1.2)):
            harebell(k, x + dx, y, z + dz, 2.2, rng)
    else:                                         # lucky end: a lichen boulder wrapped in yellow gorse, a gold glint
        boulder(k, x, y, z, 1.1, rng)
        for dx, dz in ((3.5, 1), (-3, 2), (1, -3)):
            lump(k, "Wh_Gorse", x + dx, y, z + dz, 2.5, 1.6)
        k.boxc("Hb_GoldGlow", x + 0.5, y + 4.9, z - 0.3, 1.0, 0.25, 1.0)

# ---------------------------------------------------------------------------------------- Tundra
def drift(k, x, y, z, w, rng):
    lump(k, "Tg_Snow", x, y, z, w, 1.0, rng.uniform(0, 45))
    lump(k, "Tg_SnowCap", x + 0.3 * w * 0.2, y + 1.0, z, w * 0.6, 0.8, rng.uniform(0, 45))

def tundra_prop(k, x, y, z, rng):
    b = band(z)
    if b == 0:                                    # start: wind-shaped snow drifts
        drift(k, x, y, z, 6, rng); drift(k, x + 3.5, y, z + 3, 3.5, rng)
    elif b == 1:                                  # middle: a snowy rock with icicles and a frozen puddle
        snow_rock(k, x, y, z, 1.2, rng)
        for dz in (-1.2, 0.6, 1.8):
            k.boxc("Tg_Icicle", x - 3.4, y + 2.6, z + dz, 0.4, 1.4, 0.4)
        k.boxc("Tg_Frozen", x - 5, y + 0.06, z + 3, 6, 0.12, 4)
    else:                                         # lucky end: a cluster of glowing ice crystals out of the snow
        drift(k, x, y, z, 6.5, rng)
        for dx, dz, h, deg, m in ((0, 0, 7, 0, "Tg_Crystal"), (1.6, 1.2, 4.5, 20, "Tg_CaveGlow"),
                                  (-1.4, 1, 5, -18, "Tg_Crystal"), (0.6, -1.6, 3.5, 12, "Tg_CaveGlow")):
            k.boxr(m, x + dx, y + 1 + h / 2, z + dz, 1.5, h, 1.5, "x", deg)

# ---------------------------------------------------------------------------------------- Jungle Ruins
def fern2(k, x, y, z, s, rng):
    for i in range(6):
        a = i * 60 + rng.uniform(-12, 12); r = math.radians(a)
        c, sn = math.cos(r), math.sin(r)
        k.boxr("Jr_Leaf2", x + c * 1.6 * s, y + 1.2 * s, z + sn * 1.6 * s, 3.2 * s, 0.4, 1.0 * s, "y", -a)
        k.boxr("Jr_Leaf", x + c * 3.6 * s, y + 0.8 * s, z + sn * 3.6 * s, 1.8 * s, 0.4, 0.8 * s, "y", -a)
    k.boxc("Jr_Leaf", x, y + 0.5 * s, z, 1.2 * s, 1.0 * s, 1.2 * s)

def jungle_prop(k, x, y, z, rng):
    b = band(z)
    if b == 0:                                    # start: ferns
        fern2(k, x, y, z, 1.2, rng); fern2(k, x + 3.5, y, z + 2.5, 0.8, rng)
    elif b == 1:                                  # middle: a broken pillar, moss on top, a vine down its side, ferns at its foot
        h = rng.choice((6.25, 8.75))
        B(k, "Jr_Stone2", x, y, z, 3.75, h, 3.75)
        k.boxr("Jr_Stone", x, y + h + 0.6, z, 3.75, 1.25, 3.75, "z", 8)
        lump(k, "Jr_Moss", x, y + h + 1.2, z, 3, 0.4)
        k.boxc("Jr_Vine", x - 1.95, y + h * 0.55, z + 0.8, 0.25, h * 0.9, 0.5)
        fern2(k, x + 2.5, y, z - 2, 0.7, rng)
    else:                                         # lucky end: a giant flower in bloom with a glowing heart
        for i in range(5):
            a = i * 72; r = math.radians(a)
            k.boxr("Jr_Leaf", x + math.cos(r) * 2.2, y + 0.4, z + math.sin(r) * 2.2, 3.5, 0.4, 1.6, "y", -a)
        for i in range(5):
            a = i * 72 + 36; r = math.radians(a)
            k.boxr("Jr_Flower2", x + math.cos(r) * 1.5, y + 1.6, z + math.sin(r) * 1.5, 2.6, 0.5, 1.8, "y", -a)
        k.boxc("Hb_GoldGlow", x, y + 1.9, z, 1.2, 0.6, 1.2)

PROPS = {"Biome01_Meadow": meadow_prop, "Biome02_WindyHighlands": highland_prop,
         "Biome03_Tundra": tundra_prop, "Biome04_JungleRuins": jungle_prop}
CUR = (0.0, 1.0)

_base_prev = base_biome
def base_biome(k, b, rng):
    """try_sky's biome with the old props switched off, then the new ones laid out by band."""
    global CUR
    z0, z1 = b["z0"], b["z1"]; L = z1 - z0
    CUR = (z0, L)
    kit = KIT[b["name"]]; keep = kit["props"]
    kit["props"] = lambda *a, **kw: None
    walls, placed = _base_prev(k, b, rng)
    kit["props"] = keep
    _, _, hx, hs = SCALE[b["name"]]
    zc = z0 + L * 0.5; hz = 30 * hs / 2.2
    f = PROPS[b["name"]]
    z = z0 + rng.uniform(6, 14)
    while z < z1 - 6:
        s = rng.choice((-1, 1))
        if not (s == 1 and zc - hz < z < zc + hz):
            f(k, s * rng.uniform(23, 37), 0, z, rng)
        z += rng.uniform(22, 34)
    return walls, placed

PROP_COL = "TRY_PropLineup_Nov8"
def prop_lineup(render_dir=None):
    """Each biome's three bands side by side (rows: Meadow, Highlands, Tundra, Jungle; columns: start,
    middle, lucky end), away from the map at Roblox z = -900, with a camera above at an angle."""
    global CUR
    col = bpy.data.collections.get(PROP_COL)
    if not col:
        col = bpy.data.collections.new(PROP_COL)
        bpy.context.scene.collection.children.link(col)
    col["export"] = False
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    k = Kit("PROPLINE"); rng = random.Random("props")
    Z = -900.0
    floors = ("Md_Grass", "Wh_Grass", "Tg_Snow", "Jr_Grass")
    for r, name in enumerate(("Biome01_Meadow", "Biome02_WindyHighlands", "Biome03_Tundra", "Biome04_JungleRuins")):
        zr = Z + 30 - r * 20
        k.box(floors[r], -40, 40, -1, 0, zr - 10, zr + 10)
        for c, t in enumerate((0.1, 0.5, 0.9)):
            CUR = (zr - t * 100, 100)             # so this z sits at fraction t of a 100-stud biome
            PROPS[name](k, -24 + c * 24, 0, zr, rng)
    k.build(col)
    cam = bpy.data.objects.get("CAM_TRY_Props")
    if not cam:
        cam = bpy.data.objects.new("CAM_TRY_Props", bpy.data.cameras.new("CAM_TRY_Props"))
        col.objects.link(cam)
    eye, at = bl((0, 38, Z + 70)), bl((0, 0, Z))
    cam.location = eye
    cam.rotation_euler = (at - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 32
    if render_dir:
        sc = bpy.context.scene; prev = sc.camera
        sc.camera = cam; sc.render.filepath = render_dir + "/PROPS.png"
        bpy.ops.render.render(write_still=True)
        sc.camera = prev
    return {"rows": 4}
