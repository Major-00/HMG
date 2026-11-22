"""Raven (Uncommon, Tundra, a hybrid; 10 studs nose to tail). Toy style, the bird plan. Black with an
indigo and violet sheen, a heavy beak, shaggy throat hackles on their own bone, a wedge tail.
Its move is the caw: it bows, hackles flaring, and calls three times with its wings half open."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLK = mat("RvBlack", (0.045, 0.045, 0.085)); IND = mat("RvIndigo", (0.13, 0.10, 0.48)); VIO = mat("RvViolet", (0.42, 0.14, 0.72)); GREY = mat("RvGrey", (0.16, 0.16, 0.20))
t = Toy("Raven")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.4, 3.0), "Root")
NP = [(0, -1.4, 3.8), (0, -2.0, 4.7), (0, -2.3, 5.3)]
last = chain(t, "Neck", NP, (1.5, 1.2, 1.1), BLK, "Body")
t.bone("Hackle", (0, -2.2, 4.6), "Neck2"); t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.1, 5.2), "Head"); t.bone("Tail", (0, 1.8, 3.0), "Body")
SH = (1.15, -0.7, 3.95)
wing_bones(t, SH, [4.0])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.65 * s, 0.4, 2.1), "Root")
t.seg("Body", BLK, (0, -1.6, 3.2), (0, 1.9, 2.95), (2.3, 2.3), (1.6, 1.5))
t.seg("Body", BLK, (0, -2.1, 3.4), (0, -1.1, 3.2), (1.6, 2.0), (2.3, 2.5))
core(t, "Body", (0, -2.12, 3.35), 0.32, "uncommon")
for i, dx in enumerate((-0.45, -0.15, 0.15, 0.45)):                   # throat hackles
    t.seg("Hackle", IND if i % 2 else VIO, (dx, -2.45, 4.75), (dx * 1.6, -2.75, 3.75 + abs(dx) * 0.4), (0.42, 0.3), (0.08, 0.08))
t.seg("Head", BLK, (0, -1.9, 5.5), (0, -3.1, 5.4), (1.25, 1.25), (1.0, 0.95))
t.seg("Head", GREY, (0, -3.1, 5.45), (0, -4.35, 5.1), (0.8, 0.75), (0.25, 0.3))
t.seg("Head", IND, (0, -2.95, 5.85), (0, -3.6, 5.7), (0.6, 0.3), (0.3, 0.14))                # bristles over the beak
t.seg("Jaw", GREY, (0, -3.1, 5.12), (0, -4.1, 4.95), (0.62, 0.26), (0.2, 0.12))
eye(t, "Head", 0.56, -2.6, 5.62, 0.5, IND, "uncommon", (0.85, 0.92, 1.0))
for i, dx in enumerate((-0.8, -0.4, 0, 0.4, 0.8)):                    # the wedge tail: longest in the middle
    feather(t, "Tail", BLK if i % 2 else IND, (dx * 0.7, 1.8, 3.0), (dx * 0.28, 0.97, -0.1), 3.6 - abs(dx) * 1.2, 0.75, True, VIO)
wings(t, SH, [4.0], 6.8, 2.7, (BLK, BLK), IND, (BLK, IND), (BLK, IND), VIO, 2.9, 3.8, 4, 5, coverts=(IND, BLK))
for n, s in (("L", -1), ("R", 1)):
    x, b = 0.65 * s, "Leg" + n
    t.seg(b, BLK, (x, 0.4, 2.4), (x, 0.4, 1.4), (0.85, 0.85), (0.5, 0.5))
    t.seg(b, GREY, (x, 0.4, 1.4), (x, 0.3, 0.25), (0.32, 0.32), (0.32, 0.32))
    for dx in (-0.35, 0, 0.35):
        t.seg(b, GREY, (x, 0.3, 0.2), (x + dx, -0.6, 0.08), (0.22, 0.18), (0.08, 0.08))
f = t.fit(length=10)
ob, arm = t.build()
def idle(u):       # wings folded; it cocks its head sharply to one side, then the other
    cock = max(-1, min(1, S(2.2, u)))
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Neck1": (S(2, u, 0.5), 0, 0), "Head": (S(3, u, 1.5), S(10, u, 0.8), 20 * cock), "Hackle": (S(4, u, 0, 2), 0, 0), "Tail": (S(4, u, 1), 0, S(3, u))}
    return fill(flap(d, "", [(-32 + S(3, u, 0.8), 74, 0), (0, 6, 0)]), t)
def walk(u):       # a swaggering strut, head bobbing
    d = {"Body": (S(2, u, 0, 2), 0, S(3, u), S(0.07 * f, u, 0.5, 2)), "Neck1": (S(8, u, 0, 2), 0, 0), "Neck2": (S(5, u, 0.5, 2), 0, 0), "Head": (S(-9, u, 0.3, 2), 0, 0),
         "Hackle": (S(8, u, 1, 2), 0, 0), "Tail": (S(4, u, 1, 2), 0, S(5, u)), "LegL": (S(24, u), 0, 0), "LegR": (S(-24, u), 0, 0)}
    return fill(flap(d, "", [(-32, 74, 0), (0, 6, 0)]), t)
def hover(u):
    d = {"Root": (0, 0, 0, 5 * f + S(0.3 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Head": (8 + S(2, u, 2.4), 0, 0), "Hackle": (S(6, u, 1), 0, 0), "Tail": (S(7, u, 1.5), 0, 0),
         "LegL": (48 + S(5, u, 2), 0, 0), "LegR": (48 + S(5, u, 2.4), 0, 0)}
    return fill(flap(d, "", [S(36, u), S(28, u, 0.7)]), t)
def greet(u):      # the caw: it bows, hackles flaring, and calls three times, wings half open
    e = envelope(u, 2.2)
    caw = bend(1, u, 0, 3)
    d = {"Body": (e * (14 + 6 * caw), 0, 0, 0), "Neck1": (e * (10 + 8 * caw), 0, 0), "Neck2": (e * 6 * caw, 0, 0), "Head": (-e * 10, 0, 0), "Jaw": (e * 34 * caw, 0, 0),
         "Hackle": (-e * (18 + 14 * caw), 0, 0), "Tail": (e * (-10 + 8 * caw), 0, e * S(6, u, 0, 3))}
    return fill(flap(d, "", [(-32 + 30 * e, 74 - 34 * e, e * (14 + 10 * caw)), (0, 6, -e * 12)]), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
