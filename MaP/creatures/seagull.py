"""Seagull (Common, Coral Reef, a walker; 8 studs nose to tail). Toy style, the bird plan. White with a grey
back and dark wing tips, a yellow beak with a red spot, orange webbed feet.
Its move is the long call: head down, then thrown to the sky, beak wide, three loud cries."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("SgWhite", (0.98, 0.98, 0.96)); GREY = mat("SgGrey", (0.36, 0.40, 0.50)); GREYD = mat("SgGreyDark", (0.12, 0.14, 0.20)); YEL = mat("SgYellow", (1.0, 0.80, 0.08))
RED = mat("SgRed", (0.92, 0.10, 0.10)); ORG = mat("SgOrange", (1.0, 0.48, 0.05))
t = Toy("Seagull")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 2.6), "Root")
NP = [(0, -1.4, 3.4), (0, -1.9, 4.3), (0, -2.1, 4.9)]
last = chain(t, "Neck", NP, (1.3, 1.05, 1.0), WHT, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -2.9, 4.8), "Head"); t.bone("Tail", (0, 1.9, 2.8), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.1 * s, -0.9, 3.4), "Body"); t.bone("Leg" + n, (0.55 * s, 0.3, 1.8), "Root")
t.seg("Body", WHT, (0, -1.6, 2.8), (0, 1.9, 2.65), (2.1, 2.0), (1.4, 1.3))
t.seg("Body", WHT, (0, -2.0, 3.0), (0, -1.1, 2.8), (1.5, 1.7), (2.1, 2.2))
t.seg("Body", GREY, (0, -0.9, 3.78), (0, 1.9, 3.3), (1.9, 0.4), (1.2, 0.3))
core(t, "Body", (0, -2.02, 3.0), 0.28, "common")
t.seg("Head", WHT, (0, -1.8, 5.1), (0, -2.9, 5.0), (1.15, 1.1), (0.95, 0.9))
t.seg("Head", YEL, (0, -2.9, 5.02), (0, -3.85, 4.88), (0.6, 0.5), (0.4, 0.34))
t.seg("Head", YEL, (0, -3.83, 4.9), (0, -3.98, 4.55), (0.38, 0.3), (0.1, 0.1))
t.seg("Jaw", YEL, (0, -2.9, 4.75), (0, -3.7, 4.66), (0.5, 0.2), (0.26, 0.12))
t.box("Jaw", RED, (0, -3.42, 4.62), (0.36, 0.3, 0.14))
eye(t, "Head", 0.52, -2.4, 5.2, 0.45, GREYD, "common", (1.0, 0.9, 0.5))
for dx in (-0.45, 0, 0.45):
    feather(t, "Tail", WHT, (dx, 1.8, 2.85), (dx * 0.35, 0.97, 0.0), 1.9 - abs(dx) * 0.6, 0.7, True, GREYD)
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.12 * s, -1.0, 3.2), (1.0 * s, 1.9, 2.95), 1.4, GREY, GREYD, GREYD, WHT)
    x, b = 0.55 * s, "Leg" + n
    t.seg(b, ORG, (x, 0.3, 1.9), (x, 0.3, 0.2), (0.34, 0.34), (0.34, 0.34))
    t.seg(b, ORG, (x, 0.5, 0.13), (x, -0.9, 0.1), (0.45, 0.24), (1.1, 0.14))
f = t.fit(length=8)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(22, u, 0.8), S(6, u, 0.3, 2)), "Tail": (S(3, u, 1), 0, S(5, u, 0, 2)),
         "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(sway(d, "Neck", 2, u, 3), t)
def walk(u):
    d = {"Body": (S(2, u, 0, 2), 0, S(4, u), S(0.07 * f, u, 0.5, 2)), "Neck1": (S(7, u, 0, 2), 0, 0), "Neck2": (S(5, u, 0.5, 2), 0, 0), "Head": (S(-8, u, 0.3, 2), 0, 0),
         "Tail": (S(4, u, 1, 2), 0, S(5, u)), "LegL": (S(24, u), 0, 0), "LegR": (S(-24, u), 0, 0)}
    return fill(d, t)
def greet(u):      # the long call: head down, then thrown to the sky, beak wide, three loud cries, wings half open
    e = envelope(u, 2.0)
    up = math.sin(math.pi * min(1.0, max(0.0, (u - 0.2) / 0.6)))
    cry = bend(1, u, 0, 3)
    d = {"Body": (e * (14 - 30 * up), 0, 0, 0), "Neck1": (e * (22 - 46 * up), 0, 0), "Neck2": (e * (10 - 26 * up), 0, 0), "Head": (e * (8 - 22 * up), 0, 0), "Jaw": (e * 34 * cry, 0, 0),
         "Tail": (e * 10 * up, 0, e * S(6, u, 0, 3)), "WingL": (0, 0, -e * (30 + 14 * cry)), "WingR": (0, 0, e * (30 + 14 * cry))}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet)
result = report(ob)
