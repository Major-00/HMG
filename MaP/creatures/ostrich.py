"""Ostrich (Common, Windy Highlands, a walker; 7 studs tall). Toy style, the bird plan.
All legs and neck: long bare neck, tiny head, a black body with white plumes, big two-jointed strides."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLK = mat("OstBlack", (0.05, 0.05, 0.065)); WHT = mat("OstWhite", (0.96, 0.96, 0.94)); SKIN = mat("OstSkin", (0.90, 0.60, 0.55))
BILL = mat("OstBill", (0.85, 0.62, 0.30)); ACC = mat("OstAccent", (1.0, 0.30, 0.42)); CLAW = mat("OstClaw", (0.12, 0.1, 0.1))
t = Toy("Ostrich")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 5.4), "Root")
NP = [(0, -1.5, 6.3), (0, -1.9, 7.4), (0, -2.1, 8.5), (0, -2.1, 9.5), (0, -2.0, 10.3)]
last = chain(t, "Neck", NP, (0.9, 0.75, 0.65, 0.6, 0.6), SKIN, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -2.9, 10.25), "Head"); t.bone("Tail", (0, 1.8, 5.9), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.4 * s, -0.8, 6.0), "Body")
    t.bone("Leg" + n, (0.8 * s, 0.2, 4.5), "Root"); t.bone(f"Leg{n}2", (0.8 * s, 0.6, 2.5), "Leg" + n)
t.seg("Body", BLK, (0, -1.7, 5.5), (0, 1.9, 5.4), (2.7, 2.5), (2.3, 2.1))
t.seg("Body", BLK, (0, -2.25, 5.5), (0, -1.2, 5.3), (1.6, 1.8), (2.6, 2.7))
t.seg("Body", BLK, (0, -1.0, 6.8), (0, 1.6, 6.6), (2.1, 0.7), (1.8, 0.5))
t.box("Body", WHT, (0, -1.55, 6.55), (1.25, 1.25, 0.4))               # the white collar
core(t, "Body", (0, -2.27, 5.5), 0.36, "common")
t.seg("Head", SKIN, (0, -1.75, 10.55), (0, -2.9, 10.45), (0.95, 0.9), (0.75, 0.6))
for dx in (-0.2, 0.2):
    t.seg("Head", BLK, (dx, -1.9, 10.95), (dx * 1.6, -1.5, 11.4), (0.25, 0.25), (0.05, 0.05))
t.seg("Head", BILL, (0, -2.9, 10.42), (0, -3.8, 10.3), (0.7, 0.3), (0.45, 0.14))
t.seg("Jaw", BILL, (0, -2.9, 10.22), (0, -3.65, 10.15), (0.6, 0.16), (0.4, 0.1))
eye(t, "Head", 0.43, -2.45, 10.68, 0.52, BLK, "common", (0.80, 0.50, 0.12))
for dx in (-0.9, -0.45, 0, 0.45, 0.9):
    feather(t, "Tail", WHT, (dx, 1.8, 6.3), (dx * 0.4, 0.75, -0.5), 2.5, 0.8, True, ACC)
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.5 * s, -1.2, 5.9), (1.42 * s, 1.3, 5.6), 2.0, BLK, BLK, WHT, ACC, 4, 3.2)
    x, b, b2 = 0.8 * s, "Leg" + n, f"Leg{n}2"
    t.seg(b, BLK, (x, 0.2, 4.9), (x, 0.3, 3.9), (1.35, 1.45), (1.0, 1.0))
    t.seg(b, SKIN, (x, 0.3, 4.0), (x, 0.6, 2.5), (0.95, 1.0), (0.6, 0.6))
    t.seg(b2, SKIN, (x, 0.6, 2.5), (x, 0.2, 0.3), (0.5, 0.5), (0.45, 0.45))
    t.seg(b2, SKIN, (x, 0.3, 0.2), (x, -1.0, 0.15), (0.65, 0.34), (0.38, 0.22))
    t.seg(b2, CLAW, (x, -1.0, 0.15), (x, -1.35, 0.08), (0.3, 0.2), (0.06, 0.06))
f = t.fit(height=7)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.6, u), 0, 0, S(0.05 * f, u)), "Head": (S(4, u, 1.5), S(14, u, 0.8), S(6, u, 0, 2)), "Jaw": (bend(10, u, 2, 1) ** 2 / 10, 0, 0),
         "Tail": (S(5, u, 1.0), 0, S(4, u)), "WingL": (0, 0, S(4, u, 1)), "WingR": (0, 0, S(-4, u, 1.4))}
    return fill(sway(d, "Neck", 4, u, 3.5), t)
def walk(u):       # long strides, knees bending, the head bobbing ahead of the body
    d = {"Body": (S(2, u, 0, 2), 0, S(2, u), S(0.14 * f, u, 0.5, 2)), "Head": (S(-5, u, 1.6, 2), 0, 0), "Tail": (S(7, u, 1, 2), 0, 0),
         "LegL": (S(27, u), 0, 0), "LegR": (S(-27, u), 0, 0), "LegL2": (bend(34, u, 1.2), 0, 0), "LegR2": (bend(-34, u, 1.2), 0, 0),
         "WingL": (0, 0, S(6, u, 1, 2)), "WingR": (0, 0, S(-6, u, 1, 2))}
    for i in range(4):
        d[f"Neck{i+1}"] = (S(4, u, 0.5 * i, 2), 0, 0)
    return fill(d, t)
def greet(u):      # its welcome when you come home: wings flared and shaking, tail plumes fanned high, a stomping dance
    d = {"Body": (S(4, u, 0, 2), S(14, u), S(5, u), 0.5 * f * bend(1, u, 0, 4)), "Head": (S(6, u, 1, 4), S(10, u, 0.5, 2), S(-12, u, 0.8, 2)), "Jaw": (10 + S(10, u, 0, 4), 0, 0),
         "Tail": (58 + S(10, u, 0, 6), 0, S(16, u, 0, 6)), "WingL": (0, 0, -(82 + S(22, u, 0, 6))), "WingR": (0, 0, 82 + S(22, u, 1.2, 6)),
         "LegL": (-bend(20, u, 0, 2), 0, 0), "LegR": (-bend(-20, u, 0, 2), 0, 0), "LegL2": (bend(34, u, 0, 2), 0, 0), "LegR2": (bend(-34, u, 0, 2), 0, 0)}
    for i in range(4):
        d[f"Neck{i+1}"] = (S(3, u, 0.5 * i, 4), 0, S(8, u, 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 48, greet)
result = report(ob)
