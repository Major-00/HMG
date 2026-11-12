"""Isle Turtle (hidden, Mythic, a flier that drifts; 36 studs nose to tail). Toy style, the drifter plan.
Second pass (Nov 11): the one-of-one, so it gets a real shape. A sea turtle of the sky carrying an island.
The shell is a true dome: a rim of sixteen marginal scutes, three tiers that close in, raised scute plates
on the slopes and seams between them that glow sky-cyan, as if the orbs' light ran through it. The island
sits on the crown and overhangs it, smaller than the shell so the dome shows all round: rock, grass, a
hill, a pond whose water falls off the edge and runs down the shell, vines hanging over the lip, and three
Orb Trees in blossom bearing five glowing orbs, one in each rarity's colour from Common to Legendary; the
rainbow Mythic core is under its chest. Long sea-turtle flippers for wings, feathered and sky-tipped.
Signature: it rises, banks to show its island and makes one slow full turn."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

SKIN = mat("ItSkin", (0.06, 0.50, 0.58)); SKIND = mat("ItSkinDark", (0.03, 0.27, 0.36)); SKINL = mat("ItSkinLight", (0.22, 0.74, 0.70)); CREAM = mat("ItCream", (0.97, 0.93, 0.78))
SHELL = mat("ItShell", (0.50, 0.28, 0.12)); SHELLL = mat("ItShellLight", (0.86, 0.56, 0.20)); SHELLD = mat("ItShellDark", (0.26, 0.15, 0.08)); GLOW = mat("ItSeam", (0.35, 0.95, 1.0), studs=False, emit=0.7)
ROCK = mat("ItRock", (0.50, 0.50, 0.57)); ROCKD = mat("ItRockDark", (0.34, 0.34, 0.42)); GRASS = mat("ItGrass", (0.30, 0.80, 0.22)); GRASSD = mat("ItGrassDark", (0.14, 0.56, 0.18))
TRUNK = mat("ItTrunk", (0.46, 0.28, 0.14)); LEAF = mat("ItBlossom", (1.0, 0.66, 0.82)); LEAF2 = mat("ItBlossomDeep", (1.0, 0.36, 0.64)); WATER = mat("ItWater", (0.45, 0.82, 1.0), studs=False, emit=0.45)
PALEF = mat("ItFeather", (0.60, 0.90, 0.92)); FLOWER = mat("ItFlower", (1.0, 0.86, 0.25)); BEAK = mat("ItBeak", (0.95, 0.80, 0.48))
t = Toy("IsleTurtle")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 6), "Root"); t.bone("Neck", (0, -6.0, 5.6), "Body"); t.bone("Head", (0, -8.6, 6.3), "Neck"); t.bone("Jaw", (0, -8.9, 5.9), "Head")
t.bone("Tail", (0, 6.8, 5.3), "Body"); t.bone("Tree", (-1.2, 2.0, 11.4), "Body"); t.bone("Canopy", (-0.8, 1.7, 14.8), "Tree"); t.bone("Tree2", (2.5, -3.4, 10.4), "Body"); t.bone("Tree3", (-2.6, -2.6, 10.4), "Body")
SH = (4.6, -3.8, 5.3)
wing_bones(t, SH, [8.0])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Flip" + n, (4.2 * s, 5.0, 5.2), "Body")
CY = 0.2                                              # the shell's centre, a little behind the body's
# underside: the plastron, its seams glowing, the rainbow core under the chest
t.seg("Body", CREAM, (0, -6.2, 4.9), (0, 6.6, 4.9), (7.4, 1.3), (6.4, 1.3))
t.box("Body", CREAM, (0, CY, 4.75), (9.0, 9.4, 1.2))
core(t, "Body", (0, -1.4, 4.1), 0.9, "mythic", "down")
t.box("Body", GLOW, (0, 2.9, 4.12), (0.26, 5.6, 0.1))
for y in (1.6, 4.2):
    t.box("Body", GLOW, (0, y, 4.12), (8.4, 0.26, 0.1))
# the shell: a dark rim, sixteen marginal scutes round it, three tiers that close in to a dome
t.box("Body", SHELLD, (0, CY, 5.55), (11.4, 14.0, 0.7))
for i in range(16):
    a = 2 * math.pi * (i + 0.5) / 16
    cx, sy = math.cos(a), math.sin(a)
    t.seg("Body", SHELL if i % 2 else SHELLL, (0.9 * 5.7 * cx, CY + 0.9 * 7.0 * sy, 5.8), (1.1 * 5.7 * cx, CY + 1.1 * 7.0 * sy, 5.35), (2.3, 0.75), (1.9, 0.6))
t.seg("Body", SHELL, (0, CY, 5.8), (0, CY, 7.3), (10.4, 13.0), (8.6, 11.0))
t.seg("Body", SHELL, (0, CY, 7.3), (0, CY, 8.4), (8.6, 11.0), (6.2, 8.4))
t.seg("Body", SHELL, (0, CY, 8.4), (0, CY, 8.9), (6.2, 8.4), (5.0, 7.0))
UP = (0, 1, 0)
for s in (-1, 1):                                     # side slopes: three raised scutes, glowing seams between them running up the dome
    for y in (-3.5, 0.2, 3.9):
        t.seg("Body", SHELLL, (s * 5.32, CY + y, 5.95), (s * 4.44, CY + y, 7.2), (0.3, 3.0), (0.3, 2.6), hint=UP)
    for y in (-2.9, 0.2, 3.3):                         # and three smaller ones on the tier above, so the pattern climbs the dome
        t.seg("Body", SHELLL, (s * 4.3, CY + y, 7.42), (s * 3.3, CY + y * 0.8, 8.32), (0.28, 2.3), (0.28, 1.8), hint=UP)
    for y in (-1.65, 2.05):
        t.seg("Body", GLOW, (s * 5.36, CY + y, 5.85), (s * 4.44, CY + y, 7.3), (0.22, 0.26), hint=UP)
        t.seg("Body", GLOW, (s * 4.44, CY + y, 7.3), (s * 3.22, CY + y * 0.8, 8.42), (0.22, 0.26), hint=UP)
for e in (-1, 1):                                     # front and back slopes: two scutes each, a seam down the middle
    for x in (-1.9, 1.9):
        t.seg("Body", SHELLL, (x, CY + e * 6.62, 5.95), (x * 0.86, CY + e * 5.62, 7.2), (3.2, 0.3), (2.7, 0.3))
    for x in (-1.5, 1.5):
        t.seg("Body", SHELLL, (x, CY + e * 5.5, 7.42), (x * 0.8, CY + e * 4.4, 8.32), (2.4, 0.28), (1.8, 0.28))
    t.seg("Body", GLOW, (0, CY + e * 6.66, 5.85), (0, CY + e * 5.62, 7.3), (0.26, 0.22))
    t.seg("Body", GLOW, (0, CY + e * 5.62, 7.3), (0, CY + e * 4.32, 8.42), (0.26, 0.22))
# the island: rock that flares out over the crown, grass, a hill, rocks, flowers
t.seg("Body", ROCK, (0, CY, 8.7), (0, CY, 9.9), (5.6, 7.4), (7.4, 9.4))
t.seg("Body", GRASS, (0, CY, 9.9), (0, CY, 10.4), (7.7, 9.7), (7.3, 9.3))
t.seg("Body", ROCK, (-1.4, 2.2, 10.4), (-1.4, 2.2, 11.2), (3.8, 4.2), (3.2, 3.6))
t.box("Body", GRASS, (-1.4, 2.2, 11.35), (3.4, 3.8, 0.35))
t.seg("Body", ROCKD, (2.7, 3.5, 10.4), (2.8, 3.6, 11.4), (1.3, 1.3), (0.6, 0.6))
t.seg("Body", ROCKD, (-3.0, 0.2, 10.4), (-3.0, 0.2, 11.0), (1.0, 1.0), (0.55, 0.55))
for x, y, m in ((0.6, -3.4, FLOWER), (-1.0, -1.4, LEAF2), (1.2, 1.2, FLOWER), (3.0, 1.4, LEAF2), (-0.2, -4.0, LEAF2)):
    t.box("Body", m, (x, y, 10.55), (0.45, 0.45, 0.3))
# the pond, and its water: over the edge, down the dome, off the rim
t.box("Body", WATER, (1.9, -1.4, 10.43), (2.5, 2.3, 0.12))
t.box("Body", WATER, (3.3, -1.4, 10.43), (1.1, 0.9, 0.12))
t.seg("Body", WATER, (3.98, -1.4, 10.45), (3.98, -1.4, 7.75), (0.24, 0.9))
t.seg("Body", WATER, (4.28, -1.4, 7.62), (5.42, -1.4, 5.86), (0.22, 0.9), hint=UP)
t.seg("Body", WATER, (6.1, -1.4, 5.5), (6.15, -1.4, 3.9), (0.22, 0.7), (0.1, 0.3))
# vines hanging over the island's lip
for x, y, L in ((-3.92, 1.6, 1.7), (-3.92, -2.4, 1.2), (3.92, 2.6, 1.4)):
    t.seg("Body", GRASSD, (x, y, 10.3), (x, y, 10.3 - L), (0.22, 0.7), (0.22, 0.4))
for x, y, L in ((0.9, -4.72, 1.5), (-1.8, -4.72, 1.0), (1.4, 5.12, 1.3)):
    t.seg("Body", GRASSD, (x, y, 10.3), (x, y, 10.3 - L), (0.7, 0.22), (0.4, 0.22))
# the Orb Trees: a big one on the hill and two saplings, in blossom; five orbs, one in each rarity's colour
def orb(bone, p, r, rarity):
    t.seg(bone, TRUNK, (p[0], p[1], p[2] + r + 0.7), (p[0], p[1], p[2] + r * 0.6), (0.14, 0.14))
    t.orb(bone, core_mat(rarity), p, r)
t.seg("Tree", TRUNK, (-1.2, 2.0, 11.4), (-0.8, 1.7, 14.8), (1.35, 1.35), (0.8, 0.8))
t.seg("Tree", TRUNK, (-1.9, 2.4, 11.5), (-1.2, 2.0, 12.4), (0.7, 0.7), (0.5, 0.5))
t.seg("Tree", TRUNK, (-1.0, 1.85, 13.2), (-2.9, 0.9, 14.6), (0.55, 0.55), (0.3, 0.3))
t.seg("Tree", TRUNK, (-0.9, 1.8, 13.8), (1.2, 2.9, 14.8), (0.5, 0.5), (0.3, 0.3))
for (x, y, z, sx, sy, sz, m) in ((-0.8, 1.7, 16.1, 5.4, 5.4, 2.4, LEAF), (-3.1, 0.7, 15.3, 2.8, 2.8, 1.8, LEAF2), (1.5, 3.0, 15.4, 2.8, 2.8, 1.8, LEAF2),
                                 (-0.7, 1.5, 17.6, 3.0, 3.0, 1.3, LEAF), (-0.3, -0.7, 15.5, 2.4, 2.2, 1.5, LEAF2)):
    t.box("Canopy", m, (x, y, z), (sx, sy, sz))
orb("Canopy", (-3.3, 0.4, 13.7), 0.55, "rare"); orb("Canopy", (1.9, 3.3, 13.8), 0.55, "epic"); orb("Canopy", (-0.2, -1.0, 14.0), 0.6, "legendary")
t.seg("Tree2", TRUNK, (2.5, -3.4, 10.4), (2.9, -3.7, 12.6), (0.7, 0.7), (0.45, 0.45))
t.box("Tree2", LEAF2, (2.9, -3.7, 13.3), (2.6, 2.6, 1.5)); t.box("Tree2", LEAF, (2.9, -3.7, 14.3), (1.6, 1.6, 0.8))
orb("Tree2", (3.8, -4.5, 11.7), 0.45, "uncommon")
t.seg("Tree3", TRUNK, (-2.6, -2.6, 10.4), (-2.9, -2.9, 12.2), (0.65, 0.65), (0.42, 0.42))
t.box("Tree3", LEAF, (-2.9, -2.9, 12.9), (2.3, 2.3, 1.4)); t.box("Tree3", LEAF2, (-2.9, -2.9, 13.8), (1.4, 1.4, 0.7))
orb("Tree3", (-3.7, -3.6, 11.4), 0.45, "common")
# neck and head: a sea turtle's, with a hooked beak, a cream throat, pale plates on its crown
t.seg("Neck", SKIN, (0, -5.6, 5.5), (0, -8.6, 6.3), (3.2, 2.6), (2.6, 2.3))
t.seg("Neck", CREAM, (0, -5.8, 4.5), (0, -8.6, 5.25), (2.4, 0.5), (2.0, 0.5))
t.seg("Head", SKIN, (0, -8.3, 6.6), (0, -10.9, 6.5), (3.2, 2.8), (2.5, 2.1))
t.seg("Head", BEAK, (0, -10.88, 6.6), (0, -12.0, 5.9), (2.2, 1.5), (0.8, 0.45))
t.box("Head", SKINL, (0, -9.2, 8.03), (1.5, 1.3, 0.14))
for s in (-1, 1):
    t.box("Head", SKINL, (0.95 * s, -8.6, 8.03), (0.8, 0.9, 0.14)); t.box("Head", SKINL, (1.0 * s, -10.0, 7.72), (0.7, 0.8, 0.14))
    t.box("Head", CREAM, (1.5 * s, -9.4, 5.9), (0.14, 1.6, 0.8))                                   # a pale cheek
t.seg("Jaw", CREAM, (0, -8.9, 5.55), (0, -11.2, 5.55), (2.5, 0.7), (1.6, 0.45))
eye(t, "Head", 1.42, -9.9, 6.95, 1.15, SKIND, "mythic")
t.seg("Tail", SKIN, (0, 6.6, 5.3), (0, 8.4, 5.0), (1.6, 1.1), (0.25, 0.25))
# the front flippers are its wings: two long sea-turtle paddles a side, pale scale patches on top, feathers along the back edge
for n, s in (("L", -1), ("R", 1)):
    w1, w2 = f"Wing{n}1", f"Wing{n}2"
    t.seg(w1, SKIN, (4.6 * s, -3.8, 5.3), (8.0 * s, -2.7, 5.3), (3.8, 0.8), (3.4, 0.6))
    t.seg(w2, SKIND, (8.0 * s, -2.7, 5.3), (10.3 * s, 0.4, 5.3), (3.4, 0.6), (1.7, 0.36))
    t.seg(w2, SKYTIP, (10.3 * s, 0.4, 5.3), (10.9 * s, 1.4, 5.3), (1.7, 0.36), (0.25, 0.12))
    for x, y in ((5.6, -3.7), (6.9, -3.0), (6.0, -2.2)):
        t.box(w1, SKINL, (x * s, y, 5.69), (0.9, 0.8, 0.12))
    for x, y in ((8.7, -2.2), (9.5, -0.8)):
        t.box(w2, SKINL, (x * s, y, 5.6), (0.8, 0.7, 0.12))
    for j, x in enumerate((5.2, 6.3, 7.4)):
        feather(t, w1, PALEF if j % 2 else SKIN, (x * s, -1.9 + 0.35 * j, 5.25), (0.12 * s, 0.99, -0.04), 3.2, 1.15)
    for j, (x, y) in enumerate(((8.4, -0.9), (9.1, 0.0), (9.7, 0.9))):
        feather(t, w2, SKIN if j % 2 else PALEF, (x * s, y, 5.25), (0.3 * s, 0.95, -0.04), 2.5, 0.9)
    f_ = "Flip" + n
    t.seg(f_, SKIN, (4.2 * s, 5.0, 5.2), (6.4 * s, 7.4, 5.1), (2.6, 0.6), (1.2, 0.36))
    t.seg(f_, SKYTIP, (6.4 * s, 7.4, 5.1), (6.9 * s, 8.0, 5.1), (1.2, 0.36), (0.25, 0.12))
f = t.fit(length=36)
ob, arm = t.build()
def row(d, u, a, k=1, base=0.0):
    flap(d, "", [base + S(a, u, 0, k), S(a * 1.3, u, 0.9, k)])
    d["FlipL"] = (S(a * 0.8, u, 2.4, k), 0, S(-a * 0.8, u, 2.0, k)); d["FlipR"] = (S(a * 0.8, u, 2.4, k), 0, S(a * 0.8, u, 2.0, k))
    return d
def tree(d, u, a, k=1):
    d["Tree"] = (S(a, u, 0.4, k), 0, S(a * 0.8, u, 1.2, k)); d["Canopy"] = (S(a * 1.5, u, 1.3, k), 0, S(a * 1.2, u, 2.1, k))
    d["Tree2"] = (S(a * 1.6, u, 1.9, k), 0, S(a * 1.4, u, 0.6, k)); d["Tree3"] = (S(a * 1.6, u, 3.0, k), 0, S(a * 1.4, u, 2.6, k))
    d["Tail"] = (S(8, u, 2, k), S(10, u, 1.5, k), 0)
    return d
def hover(u):      # hanging in the sky, flippers rowing slowly, the trees swaying
    d = {"Body": (S(1.5, u, 1.6), 0, S(1.5, u, 0.8), -S(0.3 * f, u, 0.6)), "Neck": (S(4, u, 1), S(8, u), 0), "Head": (S(3, u, 2), S(6, u, 0.5), 0), "Jaw": (bend(8, u, 1), 0, 0)}
    return fill(tree(row(d, u, 14), u, 1.6), t)
def flight(u):     # drifting forward on longer strokes, tilting a little into each
    d = {"Body": (S(2, u, 0, 2), 0, S(5, u, 0.5), S(0.4 * f, u, 0.5, 2)), "Neck": (-6 + S(3, u, 1, 2), 0, 0), "Head": (S(3, u, 2, 2), 0, 0)}
    return fill(tree(row(d, u, 20, 2, 4), u, 2.4, 2), t)
def signature(u):  # the reveal: it rises, banks to show its island and makes one slow full turn, head high, the trees shaking their orbs
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Root": (0, 360 * k, 0, 0), "Body": (-5 * e, 0, 18 * e + e * S(3, u, 0, 2), 2.5 * f * e), "Neck": (-16 * e, 0, 0), "Head": (-8 * e, 0, -10 * e), "Jaw": (22 * e, 0, 0)}
    return fill(tree(row(d, u, 14 + 8 * e, 2, 14 * e), u, 1.6 + 3.4 * e, 3), t)
clip(arm, "Hover", 60, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob); result["kind"], result["f"] = "flier", round(f, 3)
