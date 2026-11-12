"""Isle Turtle (hidden, Mythic, a flier that drifts; 30 studs nose to tail). Toy style, the drifter plan.
Our own, and the end of the hidden page: a winged sky turtle carrying a small floating island on its
shell, with a blossoming Orb Tree hung with glowing orbs. Teal skin, a brown shell in tiers, grass on
top, feathered front flippers of two slabs, paddle flippers behind. The tree sways on its own bone and
the crown, with its orbs, on another. Signature: it rises and makes one slow full turn to show its island."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

SKIN = mat("ItSkin", (0.06, 0.50, 0.58)); SKIND = mat("ItSkinDark", (0.03, 0.27, 0.36)); CREAM = mat("ItCream", (0.97, 0.93, 0.78)); SHELL = mat("ItShell", (0.56, 0.42, 0.27))
SHELLD = mat("ItShellDark", (0.36, 0.25, 0.16)); ROCK = mat("ItRock", (0.50, 0.50, 0.57)); GRASS = mat("ItGrass", (0.30, 0.80, 0.22)); TRUNK = mat("ItTrunk", (0.46, 0.28, 0.14))
LEAF = mat("ItBlossom", (1.0, 0.82, 0.92)); LEAF2 = mat("ItBlossomDeep", (1.0, 0.56, 0.78)); ORBM = mat("ItOrb", (1.0, 0.80, 0.25), studs=False, emit=1.1); PALEF = mat("ItFeather", (0.60, 0.90, 0.92))
t = Toy("IsleTurtle")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 6), "Root"); t.bone("Neck", (0, -5.2, 5.9), "Body"); t.bone("Head", (0, -7.4, 6.5), "Neck"); t.bone("Jaw", (0, -7.6, 6.2), "Head")
t.bone("Tail", (0, 5.4, 5.5), "Body"); t.bone("Tree", (0, 0.6, 9.1), "Body"); t.bone("Canopy", (0.3, 0.4, 12.4), "Tree")
SH = (4.2, -3.2, 5.6)
wing_bones(t, SH, [6.8])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Flip" + n, (3.8 * s, 4.2, 5.4), "Body")
t.seg("Body", CREAM, (0, -5.2, 5.2), (0, 5.4, 5.2), (8.0, 1.2), (7.0, 1.2))
t.box("Body", SHELLD, (0, 0, 5.85), (9.8, 11.4, 0.5))
t.box("Body", SHELL, (0, 0, 6.6), (9.0, 10.5, 1.2))
t.box("Body", SHELLD, (0, 0, 7.55), (7.6, 9.0, 0.9))
t.box("Body", ROCK, (0, 0.2, 8.3), (6.4, 7.6, 0.7))
t.box("Body", GRASS, (0, 0.2, 8.85), (6.9, 8.1, 0.5))
t.box("Body", ROCK, (-2.2, -2.4, 9.5), (1.3, 1.2, 0.9)); t.box("Body", GRASS, (2.3, 2.6, 9.4), (1.5, 1.4, 0.8)); t.box("Body", LEAF2, (2.3, 2.6, 9.95), (0.7, 0.7, 0.4))
core(t, "Body", (0, -1.0, 4.4), 0.8, "mythic", "down")
t.seg("Neck", SKIN, (0, -5.0, 5.9), (0, -7.4, 6.5), (2.5, 2.2), (2.1, 1.9))
t.seg("Head", SKIN, (0, -7.2, 6.7), (0, -9.4, 6.6), (2.7, 2.3), (2.1, 1.7))
t.seg("Head", SKIND, (0, -9.38, 6.6), (0, -9.9, 6.3), (1.9, 1.3), (1.2, 0.5))
t.seg("Jaw", CREAM, (0, -7.6, 5.85), (0, -9.5, 5.85), (2.2, 0.6), (1.5, 0.4))
eye(t, "Head", 1.3, -8.4, 7.0, 1.0, SKIND, "mythic")
t.seg("Tail", SKIN, (0, 5.2, 5.5), (0, 7.6, 5.3), (1.5, 1.0), (0.2, 0.2))
# the Orb Tree: a leaning trunk, a crown of blossom on its own bone, five glowing orbs hanging from it
t.seg("Tree", TRUNK, (0, 0.6, 9.1), (0.3, 0.4, 12.4), (1.2, 1.2), (0.75, 0.75))
t.seg("Tree", TRUNK, (0.1, 0.5, 10.8), (-1.5, -0.4, 12.1), (0.5, 0.5), (0.3, 0.3))
for (x, y, z, sx, sy, sz, m) in ((0.3, 0.4, 13.6, 4.8, 4.8, 2.2, LEAF), (-1.7, -0.7, 12.9, 2.5, 2.5, 1.6, LEAF2), (2.1, 1.5, 12.8, 2.5, 2.5, 1.6, LEAF2), (0.4, 0.2, 15.0, 2.7, 2.7, 1.2, LEAF)):
    t.box("Canopy", m, (x, y, z), (sx, sy, sz))
for x, y, z in ((-2.3, -1.2, 11.7), (2.6, 2.0, 11.6), (1.6, -1.6, 12.0), (-1.2, 2.2, 12.05), (0.3, 0.4, 11.9)):
    t.seg("Canopy", TRUNK, (x, y, z + 0.9), (x, y, z + 0.4), (0.12, 0.12), (0.12, 0.12))
    t.orb("Canopy", ORBM, (x, y, z), 0.5)
for n, s in (("L", -1), ("R", 1)):                                        # feathered front flippers, paddle flippers behind
    slabs = ((1, 4.2, -3.2, 6.8, -2.7, 3.6, 3.2, 0.7, 0.55, SKIN), (2, 6.8, -2.7, 9.0, -1.4, 3.2, 1.4, 0.55, 0.3, SKIND))
    for i, x0, y0, x1, y1, c0, c1, h0, h1, m in slabs:
        b = f"Wing{n}{i}"
        t.seg(b, m, (x0 * s, y0, 5.6), (x1 * s, y1, 5.6), (c0, h0), (c1, h1))
        for j in range(3):
            x = x0 + (x1 - x0) * (j + 0.5) / 3
            feather(t, b, PALEF if j % 2 else SKIN, (x * s, y0 + (y1 - y0) * (j + 0.5) / 3 + c0 / 2 - 0.4, 5.55), (0.14 * s * i, 1, -0.04), 2.8 - 0.4 * i, (x1 - x0) / 3 * 1.05)
    t.seg(f"Wing{n}2", SKYTIP, (9.0 * s, -1.4, 5.6), (9.8 * s, -0.7, 5.6), (1.4, 0.3), (0.2, 0.1))
    t.seg("Flip" + n, SKIN, (3.8 * s, 4.2, 5.4), (6.4 * s, 6.6, 5.3), (2.4, 0.5), (0.8, 0.3))
f = t.fit(length=30)
ob, arm = t.build()
def row(d, u, a, k=1, base=0.0):
    flap(d, "", [base + S(a, u, 0, k), S(a * 1.3, u, 0.9, k)])
    d["FlipL"] = (S(a * 0.8, u, 2.4, k), 0, S(-a * 0.8, u, 2.0, k)); d["FlipR"] = (S(a * 0.8, u, 2.4, k), 0, S(a * 0.8, u, 2.0, k))
    return d
def tree(d, u, a, k=1):
    d["Tree"] = (S(a, u, 0.4, k), 0, S(a * 0.8, u, 1.2, k)); d["Canopy"] = (S(a * 1.5, u, 1.3, k), 0, S(a * 1.2, u, 2.1, k))
    d["Tail"] = (S(8, u, 2, k), S(10, u, 1.5, k), 0)
    return d
def hover(u):      # hanging in the sky, flippers rowing slowly, the tree swaying
    d = {"Body": (S(1.5, u, 1.6), 0, S(1.5, u, 0.8), -S(0.3 * f, u, 0.6)), "Neck": (S(4, u, 1), S(8, u), 0), "Head": (S(3, u, 2), S(6, u, 0.5), 0), "Jaw": (bend(8, u, 1), 0, 0)}
    return fill(tree(row(d, u, 14), u, 1.6), t)
def flight(u):     # drifting forward on longer strokes, tilting a little into each
    d = {"Body": (S(2, u, 0, 2), 0, S(5, u, 0.5), S(0.4 * f, u, 0.5, 2)), "Neck": (-6 + S(3, u, 1, 2), 0, 0), "Head": (S(3, u, 2, 2), 0, 0)}
    return fill(tree(row(d, u, 20, 2, 4), u, 2.4, 2), t)
def signature(u):  # the reveal: it rises and makes one slow full turn to show its island, head high, the tree shaking its orbs
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Root": (0, 360 * k, 0, 0), "Body": (-6 * e, 0, e * S(4, u, 0, 2), 2.5 * f * e), "Neck": (-16 * e, 0, 0), "Head": (-8 * e, 0, 0), "Jaw": (22 * e, 0, 0)}
    return fill(tree(row(d, u, 14 + 8 * e, 2, 14 * e), u, 1.6 + 3.4 * e, 3), t)
clip(arm, "Hover", 60, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
