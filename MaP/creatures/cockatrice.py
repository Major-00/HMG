"""Cockatrice (Epic, Geyser Flats, a hybrid; 20 studs nose to tail). Toy style. A rooster in front and a
dragon behind: a rooster head with a red comb and wattles on their own bones, a gold beak and a cape
of gold hackles; a teal scaled body on two heavy gold rooster legs with spurs; purple bat wings;
and a long serpent tail with a red arrow tip. Signature: the crow, reared up, wings wide, comb shaking."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

TEAL = mat("CkTeal", (0.02, 0.36, 0.38)); TEALD = mat("CkTealDark", (0.01, 0.17, 0.20)); TEALL = mat("CkTealLight", (0.06, 0.56, 0.54)); BELLY = mat("CkBelly", (0.99, 0.86, 0.42))
RED = mat("CkRed", (0.94, 0.06, 0.06)); GOLD = mat("CkGold", (1.0, 0.72, 0.08)); ORG = mat("CkOrange", (1.0, 0.45, 0.05))
PUR = mat("CkPurple", (0.48, 0.14, 0.72)); PURL = mat("CkPurpleLight", (0.72, 0.38, 0.95)); CLAW = mat("CkClaw", (0.10, 0.08, 0.08))
t = Toy("Cockatrice")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 1.0, 5.0), "Root")
NP = [(0, -1.8, 6.6), (0, -2.4, 7.8), (0, -2.7, 8.7)]
last = chain(t, "Neck", NP, (1.9, 1.5, 1.4), TEALL, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.8, 8.7), "Head"); t.bone("Wattle", (0, -3.7, 8.5), "Head"); t.bone("Comb", (0, -3.0, 9.75), "Head")
SH = (1.5, -0.9, 6.8)
wing_bones(t, SH, [4.6])
TP = [(0, 2.6, 4.5), (0, 4.4, 3.9), (0, 6.0, 3.4), (0, 7.5, 3.3), (0, 8.9, 3.7), (0, 10.1, 4.3)]
lastT = chain(t, "Tail", TP, (1.7, 1.35, 1.05, 0.8, 0.6, 0.45), (TEAL, TEALL, TEAL, TEALL, TEAL), "Body")
t.seg("Body", TEAL, (0, -2.0, 6.0), (0, 2.7, 4.4), (3.0, 3.0), (2.2, 2.0))
t.seg("Body", TEAL, (0, -2.6, 6.1), (0, -1.5, 5.8), (2.2, 2.5), (3.1, 3.2))
for i, (y, z) in enumerate(((-1.6, 4.25), (-0.3, 3.75), (1.0, 3.3))):
    t.seg("Body", BELLY, (0, y, z), (0, y + 1.3, z - 0.45), (2.0 - 0.15 * i, 0.45), (1.9 - 0.15 * i, 0.45))
core(t, "Body", (0, -2.63, 6.3), 0.5, "epic")
for i, dx in enumerate((-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)):           # the hackle: a cape of gold feathers off the neck
    t.seg("Neck1", GOLD if i % 2 else ORG, (dx, -1.7 + abs(dx) * 0.4, 7.6), (dx * 1.7, -0.9 + abs(dx) * 0.6, 5.7), (0.7, 0.32), (0.1, 0.08))
t.seg("Head", TEALL, (0, -2.3, 9.0), (0, -3.8, 8.9), (1.7, 1.7), (1.4, 1.3))
for y, h in ((-2.4, 0.7), (-2.85, 1.2), (-3.3, 1.0), (-3.7, 0.6)):   # the comb
    t.box("Comb", RED, (0, y, 9.75 + h / 2), (0.36, 0.42, h))
t.seg("Head", GOLD, (0, -3.8, 8.95), (0, -4.9, 8.7), (0.9, 0.75), (0.5, 0.42))
t.seg("Head", GOLD, (0, -4.88, 8.72), (0, -5.05, 8.2), (0.48, 0.4), (0.12, 0.12))
t.seg("Jaw", GOLD, (0, -3.8, 8.55), (0, -4.6, 8.42), (0.7, 0.28), (0.3, 0.14))
for s in (-1, 1):
    t.seg("Wattle", RED, (0.26 * s, -3.75, 8.45), (0.3 * s, -3.85, 7.4), (0.4, 0.4), (0.5, 0.44))
eye(t, "Head", 0.82, -3.2, 9.25, 0.75, TEALD, "epic")
for n, s in (("L", -1), ("R", 1)):
    x = 1.15 * s
    b2 = leg2(t, "Leg" + n, "Root", (x, 0.8, 4.6), (x, 0.2, 2.6), (x, 0.8, 0.6), (1.7, 0.95, 0.7), TEAL, GOLD)
    t.box(b2, GOLD, (x, 0.55, 0.34), (1.0, 1.2, 0.56))
    for dx in (-0.4, 0, 0.4):
        t.seg(b2, CLAW, (x + dx, 0.0, 0.46), (x + dx * 1.4, -0.85, 0.06), (0.32, 0.32), (0.06, 0.06))
    t.seg(b2, GOLD, (x, 1.05, 1.3), (x, 1.9, 1.7), (0.3, 0.3), (0.06, 0.06))                      # the spur
for i in (1, 2, 3):
    p = TP[i]
    t.seg(f"Tail{i+1}", RED, (0, p[1] + 0.2, p[2] + 0.5 - 0.08 * i), (0, p[1] + 1.0, p[2] + 1.25 - 0.14 * i), (0.36, 0.7), (0.1, 0.1))
t.seg(lastT, RED, (0, 9.9, 4.2), (0, 11.3, 4.9), (1.6, 0.4), (0.1, 0.1))
membrane_wings(t, SH, 4.6, 8.0, TEALD, PUR, PURL, GOLD, claw=CLAW, Lin=4.2, Lout=4.6, win=2.3, wout=2.1, nin=2, nout=4)
f = t.fit(length=20)
ob, arm = t.build()
def idle(u):       # a rooster's jerky looks, wattles swinging; wings half raised, the serpent tail weaving
    look = max(-1.0, min(1.0, S(2.0, u)))
    d = {"Body": (S(0.6, u), 0, 0, S(0.05 * f, u)), "Head": (S(3, u, 1.5), 22 * look, S(6, u, 0.4, 2)), "Wattle": (S(12, u, 0, 2), 0, S(6, u, 0.5, 2)), "Comb": (0, 0, S(5, u, 0, 2))}
    flap(d, "", [(0, 25, 46 + S(3, u, 0.8)), (0, 10, -50 + S(3, u, 1.4))])
    return fill(sway(sway(d, "Tail", 5, u, 9, 1, 0.4), "Neck", 2, u, 3), t)
def walk(u):       # the strut: the head pumps with every step
    d = {"Body": (S(2, u, 0, 2), 0, S(3, u), S(0.1 * f, u, 0.5, 2)), "Neck1": (S(9, u, 0, 2), 0, 0), "Neck2": (S(6, u, 0.5, 2), 0, 0), "Head": (S(-9, u, 0.3, 2), 0, 0),
         "Wattle": (S(18, u, 1, 2), 0, 0), "Comb": (0, 0, S(6, u, 0, 2)), "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0), "LegL2": (bend(28, u, 1.2), 0, 0), "LegR2": (bend(-28, u, 1.2), 0, 0)}
    flap(d, "", [(0, 25, 50 + S(3, u, 0.5, 2)), (0, 10, -56 + S(3, u, 1.1, 2))])
    return fill(sway(d, "Tail", 5, u, 11, 2, 0.4), t)
def hover(u):
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.4 * f, u, 1.9)), "Body": (-12 + S(2, u, 1.2), 0, 0, 0), "Head": (10 + S(3, u, 2.4), 0, 0), "Wattle": (S(14, u, 1, 1), 0, 0),
         "LegL": (30 + S(5, u, 2.0), 0, 0), "LegR": (30 + S(5, u, 2.3), 0, 0), "LegL2": (-36, 0, 0), "LegR2": (-36, 0, 0)}
    flap(d, "", [S(36, u), S(28, u, 0.7)])
    return fill(sway(d, "Tail", 5, u, 8, 1, 0.5), t)
def signature(u):  # the reveal: the crow. It rears, neck stretched to the sky, beak wide, wings spread and beating, comb shaking
    e = envelope(u)
    d = {"Body": (-22 * e, 0, 0, 0.1 * f * e), "Neck1": (-14 * e, 0, 0), "Neck2": (-12 * e, 0, 0), "Head": (-20 * e + e * S(3, u, 0, 6), 0, 0), "Jaw": (34 * e, 0, 0),
         "Wattle": (e * S(20, u, 0, 6), 0, 0), "Comb": (0, 0, e * S(10, u, 0, 6)), "LegL2": (-8 * e, 0, 0), "LegR2": (-8 * e, 0, 0)}
    flap(d, "", [(0, 25 - 25 * e, 46 - 24 * e + e * S(16, u, 0, 4)), (0, 10 - 10 * e, -50 + 56 * e + e * S(12, u, 0.7, 4))])
    for i in range(5):
        d[f"Tail{i+1}"] = (6 * e + S(3, u, 0.6 * i, 2), 0, S(7 + 8 * e, u, 0.4 + 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
