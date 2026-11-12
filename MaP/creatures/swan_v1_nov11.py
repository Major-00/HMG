"""Swan (Rare, Meadow, a hybrid; 11 studs nose to tail). Toy style, the bird plan.
All white, with a long S-curved neck in five segments, an orange bill under a black knob, and wings
it holds arched over its back when it stands."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("SwWhite", (0.97, 0.97, 0.95)); PALE = mat("SwPale", (0.84, 0.88, 0.93)); ORANGE = mat("SwOrange", (1.0, 0.45, 0.05)); BLK = mat("SwBlack", (0.04, 0.04, 0.05))
t = Toy("Swan")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.4, 2.7), "Root")
NP = [(0, -1.6, 3.4), (0, -2.6, 4.6), (0, -3.0, 6.0), (0, -2.6, 7.4), (0, -2.3, 8.6), (0, -2.7, 9.4)]
last = chain(t, "Neck", NP, (1.0, 0.82, 0.72, 0.66, 0.62, 0.62), WHT, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.6, 9.1), "Head"); t.bone("Tail", (0, 2.4, 2.9), "Body")
SH = (1.1, -0.5, 3.75)
wing_bones(t, SH, [3.8])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.75 * s, 0.6, 1.6), "Root")
t.seg("Body", WHT, (0, -1.8, 2.6), (0, 2.4, 2.7), (2.6, 2.3), (1.7, 1.5))
t.seg("Body", WHT, (0, -2.3, 2.9), (0, -1.2, 2.6), (1.6, 1.8), (2.5, 2.5))
t.seg("Body", PALE, (0, -1.7, 1.55), (0, 2.2, 2.05), (2.1, 0.4), (1.4, 0.3))
core(t, "Body", (0, -2.32, 2.9), 0.34, "rare")
t.seg("Head", WHT, (0, -2.5, 9.55), (0, -3.6, 9.25), (0.9, 0.9), (0.75, 0.7))
t.box("Head", BLK, (0, -3.55, 9.55), (0.5, 0.42, 0.36))                   # the knob
t.seg("Head", ORANGE, (0, -3.6, 9.25), (0, -4.6, 8.9), (0.7, 0.4), (0.42, 0.2))
t.seg("Head", BLK, (0, -4.52, 8.93), (0, -4.7, 8.87), (0.42, 0.2), (0.3, 0.14))
t.seg("Jaw", ORANGE, (0, -3.6, 9.05), (0, -4.45, 8.78), (0.6, 0.16), (0.36, 0.1))
eye(t, "Head", 0.42, -3.1, 9.55, 0.5, BLK, "rare")
for dx in (-0.5, 0, 0.5):
    feather(t, "Tail", WHT, (dx, 2.3, 3.0), (dx * 0.4, 0.85, 0.45), 1.7, 0.7, True, ORANGE)
wings(t, SH, [3.8], 6.4, 2.6, (WHT, WHT), PALE, (WHT, PALE), (WHT, PALE), ORANGE, 2.7, 3.5, 4, 5)
for n, s in (("L", -1), ("R", 1)):
    x = 0.75 * s
    t.seg("Leg" + n, BLK, (x, 0.6, 1.7), (x, 0.6, 0.24), (0.45, 0.45), (0.42, 0.42))
    t.box("Leg" + n, BLK, (x, 0.05, 0.12), (1.1, 1.5, 0.24))
f = t.fit(length=11)
ob, arm = t.build()
def neck(d, u, a, k=1, base=0):
    for i in range(5):
        d[f"Neck{i+1}"] = (base + S(a * 0.6, u, 0.5 * i, k), 0, S(a, u, 0.4 + 0.5 * i))
    return d
def idle(u):       # wings arched over the back, the neck swaying
    d = {"Body": (S(0.5, u), 0, 0, S(0.05 * f, u)), "Head": (S(3, u, 1.5), S(9, u, 0.8), 0), "Tail": (0, 0, S(8, u, 0, 2))}
    flap(d, "", [50 + S(3, u, 0.8), -44 + S(3, u, 1.4)])
    return fill(neck(d, u, 3), t)
def walk(u):
    d = {"Body": (S(1, u, 0, 2), 0, S(5, u), S(0.08 * f, u, 0.5, 2)), "Head": (S(3, u, 1, 2), 0, S(-4, u)), "Tail": (0, 0, S(10, u, 0.5)),
         "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0)}
    flap(d, "", [54 + S(3, u, 0.5, 2), -48 + S(3, u, 1.1, 2)])
    return fill(neck(d, u, 2.5, 2), t)
def hover(u):      # the neck stretched out ahead, feet trailing
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.3 * f, u, 1.9)), "Body": (-6 + S(2, u, 1.2), 0, 0, 0), "Head": (-30 + S(2, u, 2.4), 0, 0), "Tail": (S(6, u, 1.5), 0, 0),
         "LegL": (62 + S(4, u, 2), 0, 0), "LegR": (62 + S(4, u, 2.4), 0, 0)}
    flap(d, "", [S(34, u), S(26, u, 0.7)])
    return fill(neck(d, u, 1.5, 1, 11), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover)
result = report(ob)
