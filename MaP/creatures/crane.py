"""Crane (Uncommon, Windy Highlands, a hybrid; 9 studs tall). Toy style, the bird plan.
White with a black neck and a black bustle of plumes, a red crown, a spear of a bill, stilt legs."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("CraneWhite", (0.96, 0.96, 0.94)); BLK = mat("CraneBlack", (0.04, 0.04, 0.055)); RED = mat("CraneRed", (0.92, 0.07, 0.07))
GREY = mat("CraneGrey", (0.36, 0.37, 0.42)); BILL = mat("CraneBill", (0.78, 0.72, 0.36)); EDGE = mat("CraneEdge", (0.78, 0.80, 0.84))
t = Toy("Crane")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 4.9), "Root")
NP = [(0, -1.4, 5.6), (0, -1.9, 6.7), (0, -2.15, 7.8), (0, -2.1, 8.9), (0, -1.95, 9.6)]
last = chain(t, "Neck", NP, (0.85, 0.7, 0.6, 0.55, 0.55), [WHT, BLK, BLK, BLK], "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -2.8, 9.6), "Head"); t.bone("Tail", (0, 1.8, 5.3), "Body")
SH = (1.0, -0.6, 5.75)
wing_bones(t, SH, [3.6])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.55 * s, 0.3, 4.1), "Root"); t.bone(f"Leg{n}2", (0.55 * s, 0.5, 2.2), "Leg" + n)
t.seg("Body", WHT, (0, -1.6, 5.0), (0, 2.0, 4.85), (2.0, 2.0), (1.5, 1.4))
t.seg("Body", WHT, (0, -1.9, 4.85), (0, -1.1, 4.9), (1.95, 2.3), (1.95, 2.1))
core(t, "Body", (0, -1.92, 4.75), 0.38, "uncommon")
t.seg("Head", WHT, (0, -1.7, 9.8), (0, -2.8, 9.75), (0.85, 0.85), (0.7, 0.62))
t.box("Head", RED, (0, -2.1, 10.28), (0.72, 0.85, 0.16))                # the red crown
t.seg("Head", BILL, (0, -2.8, 9.75), (0, -4.5, 9.6), (0.5, 0.4), (0.1, 0.08))
t.seg("Jaw", BILL, (0, -2.8, 9.58), (0, -4.2, 9.5), (0.4, 0.14), (0.08, 0.06))
eye(t, "Head", 0.39, -2.35, 9.9, 0.48, BLK, "uncommon")
for dx in (-0.9, -0.54, -0.18, 0.18, 0.54, 0.9):                         # the bustle
    feather(t, "Tail", BLK, (dx, 1.6, 5.7), (dx * 0.35, 0.8, -0.62), 2.7 - abs(dx) * 0.5, 0.62, True, RED)
wings(t, SH, [3.6], 6.0, 2.2, (WHT, WHT), EDGE, (BLK, BLK), (WHT, EDGE), RED, 2.5, 3.1, 4, 5)
for n, s in (("L", -1), ("R", 1)):
    x, b, b2 = 0.55 * s, "Leg" + n, f"Leg{n}2"
    t.seg(b, WHT, (x, 0.3, 4.4), (x, 0.35, 3.5), (0.9, 0.9), (0.55, 0.55))
    t.seg(b, GREY, (x, 0.35, 3.6), (x, 0.5, 2.2), (0.45, 0.45), (0.4, 0.4))
    t.seg(b2, GREY, (x, 0.5, 2.2), (x, 0.3, 0.25), (0.36, 0.36), (0.34, 0.34))
    for dx in (-0.4, 0, 0.4):
        t.seg(b2, GREY, (x, 0.2, 0.2), (x + dx, -0.8, 0.08), (0.24, 0.18), (0.1, 0.08))
    t.seg(b2, GREY, (x, 0.4, 0.2), (x, 0.9, 0.08), (0.2, 0.16), (0.08, 0.08))
f = t.fit(height=9)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.5, u), 0, 0, S(0.05 * f, u)), "Head": (S(3, u, 1.5), S(10, u, 0.8), 0), "Tail": (S(4, u, 1), 0, S(3, u))}
    flap(d, "", [(-32 + S(3, u, 1), 74, 0), (0, 6, 0)])      # wings folded down its flanks
    return fill(sway(d, "Neck", 4, u, 3), t)
def walk(u):       # stately: slow high steps, the head held level
    d = {"Body": (S(1, u, 0, 2), 0, S(1.2, u), S(0.1 * f, u, 0.5, 2)), "Head": (S(-3, u, 1.6, 2), 0, 0), "Tail": (S(5, u, 1, 2), 0, 0),
         "LegL": (S(21, u), 0, 0), "LegR": (S(-21, u), 0, 0), "LegL2": (bend(38, u, 1.2), 0, 0), "LegR2": (bend(-38, u, 1.2), 0, 0)}
    flap(d, "", [(-32 + S(3, u, 1, 2), 74, 0), (0, 6, 0)])
    for i in range(4):
        d[f"Neck{i+1}"] = (S(3, u, 0.5 * i, 2), 0, 0)
    return fill(d, t)
def hover(u):      # neck stretched out ahead, legs trailing behind
    d = {"Root": (0, 0, 0, 6 * f + S(0.3 * f, u, 1.9)), "Body": (-6 + S(2, u, 1.2), 0, 0, 0), "Head": (-34 + S(2, u, 2.4), 0, 0), "Tail": (S(6, u, 1.5), 0, 0),
         "LegL": (58 + S(4, u, 2), 0, 0), "LegR": (58 + S(4, u, 2.4), 0, 0), "LegL2": (14, 0, 0), "LegR2": (14, 0, 0)}
    flap(d, "", [S(34, u), S(26, u, 0.7)])
    for i in range(4):
        d[f"Neck{i+1}"] = (13 + S(1.5, u, 0.5 * i), 0, 0)
    return fill(d, t)
def greet(u):      # the crane dance: it bows, then leaps with wings spread wide, and bows again
    e = envelope(u, 2.2)
    leap = bend(1, u, -math.pi / 2, 2)
    d = {"Root": (0, 0, 0, 1.6 * f * e * leap), "Body": (e * (10 - 18 * leap), 0, 0, 0), "Head": (e * (10 - 26 * leap), 0, 0), "Jaw": (e * 20 * leap, 0, 0), "Tail": (e * 12 * leap, 0, 0),
         "LegL": (e * 20 * leap, 0, 0), "LegR": (e * 20 * leap, 0, 0), "LegL2": (e * 26 * leap, 0, 0), "LegR2": (e * 26 * leap, 0, 0)}
    op = e * (0.35 + 0.65 * leap)
    flap(d, "", [(-32 * (1 - op), 74 * (1 - op), 38 * op + e * S(10, u, 0, 6) * leap), (0, 6 * (1 - op), 12 * op)])
    for i in range(4):
        d[f"Neck{i+1}"] = (e * (9 - 14 * leap), 0, 0)
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
