"""Flamingo (Rare, Coral Reef, a hybrid; 14 studs tall). Toy style, the bird plan. Hot pink with deeper coral
wings and black flight feathers, an S-curved neck in five segments, a bent black-tipped bill, and long
thin legs with a knee each. It stands on one leg. Its move is the flag march: neck stretched tall,
head snapping from side to side, wings flashing open, marching on the spot."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

PINK = mat("FlPink", (1.0, 0.34, 0.50)); PINKD = mat("FlCoral", (0.94, 0.14, 0.34)); PINKL = mat("FlPinkLight", (1.0, 0.64, 0.72)); BLK = mat("FlBlack", (0.05, 0.05, 0.07))
BILLW = mat("FlBill", (0.99, 0.90, 0.88)); LEG = mat("FlLeg", (1.0, 0.48, 0.55))
t = Toy("Flamingo")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 6.2), "Root")
NP = [(0, -1.2, 7.0), (0, -2.2, 8.0), (0, -2.6, 9.3), (0, -2.0, 10.5), (0, -1.9, 11.6), (0, -2.5, 12.2)]
last = chain(t, "Neck", NP, (0.95, 0.72, 0.62, 0.58, 0.56, 0.56), (PINK, PINKL, PINK, PINKL, PINK), "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.2, 12.0), "Head"); t.bone("Tail", (0, 1.8, 6.2), "Body")
SH = (1.0, -0.5, 7.05)
wing_bones(t, SH, [3.6])
t.seg("Body", PINK, (0, -1.4, 6.4), (0, 1.9, 6.1), (2.0, 1.9), (1.3, 1.2))
t.seg("Body", PINK, (0, -1.8, 6.6), (0, -1.0, 6.4), (1.4, 1.6), (2.0, 2.1))
core(t, "Body", (0, -1.82, 6.6), 0.28, "rare")
t.seg("Head", PINK, (0, -2.3, 12.4), (0, -3.2, 12.2), (0.9, 0.9), (0.72, 0.72))
t.seg("Head", BILLW, (0, -3.2, 12.2), (0, -3.9, 11.9), (0.62, 0.6), (0.52, 0.5))
t.seg("Head", BLK, (0, -3.88, 11.92), (0, -4.1, 11.2), (0.5, 0.48), (0.15, 0.15))
t.seg("Jaw", BILLW, (0, -3.2, 11.95), (0, -3.75, 11.6), (0.5, 0.26), (0.36, 0.18))
eye(t, "Head", 0.42, -2.85, 12.45, 0.42, PINKD, "rare")
for dx in (-0.4, 0, 0.4):
    feather(t, "Tail", PINKD, (dx, 1.8, 6.2), (dx * 0.35, 0.95, -0.2), 1.7 - abs(dx) * 0.6, 0.65, True, PINKL)
wings(t, SH, [3.6], 6.2, 2.4, (PINK, PINK), PINKD, (PINK, PINKD), (BLK, BLK), PINKD, 2.5, 3.2, 4, 5, coverts=(PINKD, PINKL))
for n, s in (("L", -1), ("R", 1)):
    x = 0.45 * s
    b2 = leg2(t, "Leg" + n, "Root", (x, 0.4, 5.7), (x, 0.7, 2.95), (x, 0.4, 0.3), (0.5, 0.3, 0.26), LEG)
    t.box(b2, PINKD, (x, 0.7, 2.95), (0.46, 0.46, 0.46))
    t.seg(b2, PINKD, (x, 0.6, 0.13), (x, -0.9, 0.1), (0.4, 0.24), (1.1, 0.14))
f = t.fit(height=14)
ob, arm = t.build()
FOLD = [(-32, 74, 0), (0, 6, 0)]
def neck(d, u, a, k=1, base=0.0):
    for i in range(5):
        d[f"Neck{i+1}"] = (base + S(a * 0.6, u, 0.5 * i, k), 0, S(a, u, 0.4 + 0.5 * i))
    return d
def idle(u):       # standing on one leg, the other tucked up; the neck weaves slowly
    d = {"Body": (S(0.8, u), 0, S(1.5, u, 0.5), S(0.04 * f, u)), "Head": (S(4, u, 1.5), S(14, u, 0.8), 0), "Tail": (S(3, u, 1), 0, S(4, u, 0, 2)),
         "LegR": (-62 + S(3, u), 0, 0), "LegR2": (128 + S(4, u, 1), 0, 0)}
    return fill(neck(flap(d, "", FOLD), u, 3), t)
def walk(u):       # slow wading steps, each knee lifting high
    d = {"Body": (S(1, u, 0, 2), 0, S(2, u), S(0.08 * f, u, 0.5, 2)), "Head": (S(4, u, 1, 2), 0, 0), "Tail": (S(3, u, 1, 2), 0, S(4, u)),
         "LegL": (S(20, u) - bend(18, u, 1.2), 0, 0), "LegR": (S(-20, u) - bend(-18, u, 1.2), 0, 0), "LegL2": (bend(52, u, 1.2), 0, 0), "LegR2": (bend(-52, u, 1.2), 0, 0)}
    return fill(neck(flap(d, "", FOLD), u, 2.5, 2), t)
def hover(u):      # neck stretched ahead, legs trailing straight out behind
    d = {"Root": (0, 0, 0, 3 * f + S(0.3 * f, u, 1.9)), "Body": (-4 + S(2, u, 1.2), 0, 0, 0), "Head": (-60 + S(2, u, 2.4), 0, 0), "Tail": (S(5, u, 1.5), 0, 0),
         "LegL": (84 + S(3, u, 2), 0, 0), "LegR": (84 + S(3, u, 2.4), 0, 0)}
    return fill(neck(flap(d, "", [S(36, u), S(28, u, 0.7)]), u, 1.5, 1, 14), t)
def greet(u):      # the flag march: neck tall, head snapping left and right, wings flashing open, marching on the spot
    e = envelope(u, 2.2)
    snap = max(-1.0, min(1.0, S(2.5, u, 0, 3)))
    d = {"Body": (-4 * e, 0, 0, 0), "Head": (6 * e, 62 * e * snap, 0), "Tail": (8 * e, 0, e * S(8, u, 0, 4)),
         "LegL": (-e * bend(34, u, 0, 4), 0, 0), "LegR": (-e * bend(34, u, math.pi, 4), 0, 0), "LegL2": (e * bend(70, u, 0, 4), 0, 0), "LegR2": (e * bend(70, u, math.pi, 4), 0, 0)}
    op = e * bend(1, u, 0, 2)
    flap(d, "", [(-32 * (1 - op), 74 * (1 - op), 44 * op), (0, 6 * (1 - op), 10 * op)])
    for i, a in enumerate((-10, -12, 6, 10, -4)):
        d[f"Neck{i+1}"] = (a * e, 0, 0)
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
