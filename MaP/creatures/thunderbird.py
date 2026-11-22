"""Thunderbird (Mythic, Windy Highlands, a flier; 26 studs nose to tail). Toy style, the bird plan.
Storm indigo with a crest of lightning bolts, bolt-shaped tail feathers, glowing bolts across three-slab wings."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

IND = mat("TbIndigo", (0.10, 0.13, 0.46)); INDD = mat("TbDark", (0.035, 0.045, 0.20)); STORM = mat("TbStorm", (0.66, 0.72, 0.86))
GOLD = mat("TbGold", (1.0, 0.70, 0.06)); BOLT = mat("TbBolt", (1.0, 0.86, 0.20), studs=False, emit=1.6); CLAW = mat("TbClaw", (0.05, 0.04, 0.06))
t = Toy("Thunderbird")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 5), "Root"); t.bone("Head", (0, -3.0, 5.6), "Body")
t.bone("Jaw", (0, -5.0, 5.5), "Head"); t.bone("Crest", (0, -3.5, 7.0), "Head"); t.bone("Tail", (0, 3.3, 5.0), "Body")
SH = (1.5, -0.8, 5.9)
wing_bones(t, SH, [4.6, 7.4])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (1.0 * s, 1.0, 3.9), "Body")
t.seg("Body", IND, (0, -3.0, 5.1), (0, 3.4, 4.8), (3.4, 3.2), (2.2, 1.9))
t.seg("Body", IND, (0, -3.3, 4.9), (0, -1.5, 5.0), (3.7, 3.8), (3.5, 3.4))
t.seg("Body", STORM, (0, -3.1, 3.25), (0, 2.2, 3.85), (3.0, 0.6), (1.8, 0.4))
core(t, "Body", (0, -2.2, 2.95), 0.72, "mythic", "down")
t.seg("Head", STORM, (0, -2.8, 5.9), (0, -5.0, 6.0), (2.6, 2.6), (2.0, 2.0))
for i, a in enumerate((-70, -35, 0, 35, 70)):                              # ruff
    r = math.radians(a)
    feather(t, "Head", IND, (1.2 * math.sin(r), -2.9, 6.0 + 1.2 * math.cos(r)), (0.5 * math.sin(r), 0.8, 0.5 * math.cos(r)), 2.2, 0.8, True, GOLD)
t.seg("Head", GOLD, (0, -5.0, 5.95), (0, -6.3, 5.7), (1.2, 0.95), (0.75, 0.6))
t.seg("Head", GOLD, (0, -6.28, 5.72), (0, -6.5, 4.85), (0.7, 0.55), (0.16, 0.16))
t.seg("Jaw", GOLD, (0, -5.0, 5.4), (0, -6.0, 5.25), (0.9, 0.35), (0.5, 0.2))
eye(t, "Head", 1.11, -4.2, 6.35, 1.15, INDD, "mythic")
for x in (-0.85, 0, 0.85):                                                 # the crest: three lightning bolts
    k = 1.0 if x == 0 else 0.8
    P = [(x, -3.6, 7.1), (x * 1.25, -2.7, 7.1 + 1.2 * k), (x * 1.25 + 0.45 * (1 if x >= 0 else -1), -3.4, 7.1 + 1.9 * k), (x * 1.6, -2.2, 7.1 + 3.3 * k)]
    for i, w in enumerate((0.6, 0.48, 0.36)):
        t.seg("Crest", BOLT, P[i], P[i + 1], (w, w * 0.6), (w * 0.8 if i < 2 else 0.08, w * 0.5 if i < 2 else 0.06))
for a in (-30, -15, 0, 15, 30):                                            # tail: five bolt-shaped feathers
    r = math.radians(a)
    fw, lat = (math.sin(r), math.cos(r)), (math.cos(r), -math.sin(r))
    P = []
    for i in range(5):
        L, o = 2.1 * i, (0, 0.45, -0.45, 0.4, 0)[i]
        P.append((math.sin(r) * 0.6 + fw[0] * L + lat[0] * o, 3.2 + fw[1] * L + lat[1] * o, 4.9 - 0.06 * L))
    for i, (m, w) in enumerate(((IND, 1.0), (INDD, 0.92), (GOLD, 0.8), (SKYTIP, 0.62))):
        t.seg("Tail", m, P[i], P[i + 1], (w, 0.26), (w * 0.88 if i < 3 else 0.12, 0.2 if i < 3 else 0.06))
wings(t, SH, [4.6, 7.4], 9.4, 3.4, (IND, IND, INDD), INDD, (INDD, IND), (INDD, IND), GOLD, 3.4, 4.4, 4, 6)
for n, s in (("L", -1), ("R", 1)):
    for b, P in ((f"Wing{n}1", ((2.0, -1.9), (3.0, -0.5), (3.5, -1.6), (4.4, -0.5))), (f"Wing{n}2", ((4.9, -1.6), (5.8, -0.4), (6.3, -1.4), (7.2, -0.4)))):
        for i in range(3):                                                 # a glowing bolt across each slab
            t.seg(b, BOLT, (P[i][0] * s, P[i][1], 6.33), (P[i + 1][0] * s, P[i + 1][1], 6.33), (0.34, 0.12), (0.26, 0.12))
    x, b = 1.0 * s, "Leg" + n
    t.seg(b, IND, (x, 1.0, 3.9), (x, 2.2, 2.9), (1.0, 1.0), (0.7, 0.7))
    t.seg(b, GOLD, (x, 2.2, 2.9), (x, 1.8, 2.2), (0.6, 0.6), (0.6, 0.6))
    for dx in (-0.34, 0, 0.34):
        t.seg(b, CLAW, (x + dx, 1.75, 2.2), (x + dx * 1.6, 1.15, 1.6), (0.26, 0.26), (0.06, 0.06))
f = t.fit(length=26)
ob, arm = t.build()
def hover(u):
    d = {"Body": (-8 + S(2, u, 1.2), 0, 0, S(0.4 * f, u, 1.9)), "Head": (6 + S(2.5, u, 2.4), 0, 0), "Crest": (S(4, u, 0, 2), 0, S(3, u, 0, 3)),
         "Tail": (S(7, u, 1.5), 0, 0), "LegL": (S(6, u, 2.0), 0, 0), "LegR": (S(6, u, 2.3), 0, 0)}
    return fill(flap(d, "", [S(32, u), S(22, u, 0.7), S(18, u, 1.4)]), t)
def flight(u):     # a long glide, then a burst of flaps
    e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 2
    d = {"Body": (S(1.5, u), 0, S(5, u, 0.6), e * S(0.3 * f, u, 1.9, 4)), "Head": (S(2, u, 1.0), S(5, u, 2.0), S(-4, u, 0.6)),
         "Jaw": (bend(10, u, 0.3), 0, 0), "Crest": (S(3, u, 0, 2), 0, 0), "Tail": (S(4, u, 1.0), 0, S(5, u, 0.9))}
    return fill(flap(d, "", [-5 + S(4, u) + e * S(28, u, 0, 4), -4 + S(3, u, 0.5) + e * S(20, u, 0.7, 4), -3 + e * S(16, u, 1.4, 4)]), t)
def signature(u):  # the reveal: it rears back in the air, wings thrown high, crest flaring, screaming
    e = min(1.0, max(0.0, math.sin(math.pi * u) * 1.7)); e = e * e * (3 - 2 * e)
    d = {"Body": (-34 * e, 0, 0, 0.6 * f * e), "Head": (-10 * e + e * S(3, u, 0, 4), 0, 0), "Jaw": (28 * e, 0, 0), "Crest": (-14 * e + e * S(5, u, 0, 5), 0, 0),
         "Tail": (18 * e, 0, e * S(5, u, 0, 3)), "LegL": (-30 * e, 0, 0), "LegR": (-30 * e, 0, 0)}
    return fill(flap(d, "", [34 * e + e * S(8, u, 0, 3), 16 * e + e * S(6, u, 0.7, 3), 10 * e + e * S(6, u, 1.4, 3)]), t)
clip(arm, "Hover", 30, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
