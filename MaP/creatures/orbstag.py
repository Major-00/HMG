"""Orb Stag (hidden, Legendary, a hybrid; 18 studs tall to the top of its antlers). Toy style, the beast plan.
Our own: a winged stag the colour of the night sky, with gold star-spots, gold hooves and tall gold
antlers that cradle a glowing orb. The orb floats on its own bone, turning and bobbing between them.
Shape first, like the Pegasus: a clean deer build, long slim legs, plain wings with a few big feathers.
Signature: it bows, then throws its head up; the orb rises high above the antlers as the wings open wide."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

IND = mat("OsIndigo", (0.10, 0.11, 0.44)); INDD = mat("OsIndigoDark", (0.05, 0.05, 0.22)); INDL = mat("OsIndigoLight", (0.26, 0.32, 0.80)); PALE = mat("OsPale", (0.80, 0.86, 1.0))
GOLD = mat("OsGold", (1.0, 0.76, 0.12), emit=0.15); STAR = mat("OsStar", (1.0, 0.88, 0.35), studs=False, emit=1.2); ORBM = mat("OsOrb", (1.0, 0.80, 0.25), studs=False, emit=1.1)
t = Toy("OrbStag")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.8, 6.6), "Root")
NP = [(0, -2.6, 7.9), (0, -3.2, 9.6), (0, -3.6, 11.0), (0, -4.2, 12.0)]
NW = (2.3, 1.8, 1.5, 1.3)
last = chain(t, "Neck", NP, NW, IND, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -5.0, 11.75), "Head"); t.bone("Orb", (0, -3.6, 16.4), "Head"); t.bone("Tail", (0, 4.1, 6.9), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Ear" + n, (0.7 * s, -3.9, 12.6), "Head")
SH = (1.5, -1.5, 8.3)
wing_bones(t, SH, [4.8, 7.8])
t.seg("Body", IND, (0, -3.1, 6.9), (0, -1.4, 6.7), (2.4, 3.2), (3.0, 3.7))
t.seg("Body", IND, (0, -1.4, 6.7), (0, 0.9, 6.9), (3.0, 3.7), (2.4, 2.6))
t.seg("Body", IND, (0, 0.9, 6.9), (0, 2.0, 7.0), (2.4, 2.6), (2.4, 2.4))
t.seg("Body", IND, (0, 2.0, 6.95), (0, 4.1, 6.6), (3.1, 3.2), (2.3, 2.2))
t.seg("Body", PALE, (0, -2.8, 4.9), (0, -1.0, 4.9), (1.9, 0.4), (2.0, 0.4))
for i, x in enumerate((-0.62, 0, 0.62)):                                  # a pale ruff on the chest, under the core
    t.seg("Body", PALE, (x, -3.2, 6.5), (x, -3.0, 4.9 + abs(x) * 0.5), (0.64, 0.3), (0.1, 0.08))
core(t, "Body", (0, -3.18, 7.3), 0.5, "legendary")
for s in (-1, 1):
    for y, z in ((1.6, 7.6), (2.6, 6.9), (3.3, 7.7), (0.2, 7.4)):          # star-spots on the flanks
        t.box("Body", STAR, (1.56 * s if y > 1 else 1.3 * s, y, z), (0.12, 0.34, 0.34))
t.seg("Head", IND, (0, -3.9, 12.3), (0, -5.4, 11.9), (1.5, 1.5), (1.15, 1.1))
t.seg("Head", IND, (0, -5.4, 11.9), (0, -6.5, 11.5), (1.1, 1.0), (0.8, 0.7))
t.seg("Head", INDD, (0, -6.48, 11.52), (0, -6.66, 11.42), (0.8, 0.7), (0.66, 0.54))
t.seg("Jaw", PALE, (0, -5.0, 11.6), (0, -6.3, 11.15), (0.85, 0.36), (0.6, 0.22))
t.seg("Head", GOLD, (0, -5.0, 12.52), (0, -5.1, 12.64), (0.44, 0.44), hint=(1, 0.6, 0.8))
eye(t, "Head", 0.7, -4.75, 12.25, 0.72, INDD, "legendary")
for n, s in (("L", -1), ("R", 1)):
    t.seg("Ear" + n, IND, (0.7 * s, -3.9, 12.6), (1.9 * s, -3.5, 13.2), (0.8, 0.4), (0.1, 0.08), hint=(0, 0, 1))
    A = [(0.55 * s, -4.1, 12.9), (1.9 * s, -3.6, 14.6), (2.4 * s, -3.4, 16.4), (1.5 * s, -3.6, 18.0)]       # the antlers: a cradle
    for i, w in enumerate((0.62, 0.5, 0.4)):
        t.seg("Head", GOLD, A[i], A[i + 1], (w, w), (w * 0.82 if i < 2 else 0.1, w * 0.82 if i < 2 else 0.1))
    t.seg("Head", GOLD, A[1], (1.6 * s, -5.1, 15.3), (0.4, 0.4), (0.08, 0.08))
    t.seg("Head", GOLD, A[2], (3.7 * s, -3.2, 17.3), (0.36, 0.36), (0.08, 0.08))
    t.seg("Head", GOLD, A[2], (2.2 * s, -1.9, 17.5), (0.36, 0.36), (0.08, 0.08))
t.orb("Orb", ORBM, (0, -3.6, 16.6), 1.1)
t.seg("Tail", INDL, (0, 4.0, 6.9), (0, 4.9, 7.7), (0.9, 0.7), (0.3, 0.2))
t.seg("Tail", PALE, (0, 4.05, 6.75), (0, 4.85, 7.35), (0.6, 0.3), (0.2, 0.12))
for n, s in (("L", -1), ("R", 1)):
    x = 1.0 * s
    b2 = leg2(t, "LegF" + n, "Body", (x, -2.3, 5.5), (x, -2.4, 2.9), (x, -2.3, 0.7), (1.2, 0.62, 0.48), IND, INDD)
    t.box(b2, IND, (x, -2.4, 2.9), (0.78, 0.82, 0.58))
    t.seg(b2, GOLD, (x, -2.3, 0.75), (x, -2.42, 0.0), (0.58, 0.66), (0.86, 1.0))
    x = 1.05 * s
    b2 = leg2(t, "LegB" + n, "Root", (x, 3.1, 5.7), (x, 4.0, 3.1), (x, 3.4, 0.7), (1.15, 0.68, 0.48), IND, INDD)
    t.seg("LegB" + n, IND, (x, 2.7, 6.5), (x, 3.75, 3.9), (1.4, 2.2), (0.95, 1.05))
    t.box(b2, IND, (x, 4.02, 3.1), (0.8, 0.86, 0.6))
    t.seg(b2, GOLD, (x, 3.4, 0.75), (x, 3.28, 0.0), (0.58, 0.66), (0.86, 1.0))
wings(t, SH, [4.8, 7.8], 10.2, 3.8, (IND, IND, INDL), GOLD, (IND, INDL), (INDL, IND), GOLD, 4.0, 5.4, 3, 5)
f = t.fit(height=18)
ob, arm = t.build()
def orb(d, u, lift=0.0):       # the orb turns once a loop and bobs between the antlers
    d["Orb"] = (0, 360 * u, 0, lift + S(0.22 * f, u, 0, 2))
    return d
def idle(u):       # wings held high; the orb turning, an ear flicking, the tail flicking
    flick = bend(1, u, 0, 3) ** 6 * 30
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Neck1": (S(2, u, 0.5), 0, 0), "Neck2": (S(2, u, 1.0), 0, 0), "Head": (S(3, u, 1.5), S(9, u, 1.6), 0),
         "EarL": (0, flick, 0), "EarR": (0, S(6, u, 2), 0), "Tail": (bend(30, u, 0.5, 3), 0, 0)}
    flap(d, "", [(0, 16, 60 + S(3, u, 0.8)), (0, 6, -24 + S(3, u, 1.4)), (0, 4, -14 + S(3, u, 2.0))])
    return fill(orb(d, u), t)
def walk(u):       # a light, high-stepping walk
    A = 18
    d = {"Body": (S(1.2, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Neck1": (S(3, u, 0.8, 2), 0, 0), "Head": (S(5, u, 1.4, 2), 0, 0), "Tail": (S(10, u, 1, 2), 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(38, u, 1.2), 0, 0), "LegFR2": (bend(-38, u, 1.2), 0, 0), "LegBR2": (bend(24, u, 1.5), 0, 0), "LegBL2": (bend(-24, u, 1.5), 0, 0)}
    flap(d, "", [(0, 30, 64 + S(4, u, 0.5, 2)), (0, 10, -56 + S(4, u, 1.1, 2)), (0, 5, -32 + S(4, u, 1.7, 2))])
    return fill(orb(d, u), t)
def hover(u):      # bounding on air, legs gathering and stretching
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.35 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Neck1": (6, 0, 0), "Head": (-4 + S(2.5, u, 2.4), 0, 0),
         "LegFL": (-24 + S(18, u), 0, 0), "LegFR": (-24 + S(18, u, 0.4), 0, 0), "LegFL2": (46 + S(22, u, 0.6), 0, 0), "LegFR2": (46 + S(22, u, 1.0), 0, 0),
         "LegBL": (26 + S(16, u, 2.6), 0, 0), "LegBR": (26 + S(16, u, 3.0), 0, 0), "LegBL2": (30 + S(16, u, 3.2), 0, 0), "LegBR2": (30 + S(16, u, 3.6), 0, 0), "Tail": (20, 0, 0)}
    flap(d, "", [S(38, u), S(26, u, 0.7), S(20, u, 1.4)])
    return fill(orb(d, u), t)
def signature(u):  # the reveal: it bows low, then throws its head up; the orb rises high above the antlers as the wings open wide
    bow = math.sin(math.pi * min(1.0, u / 0.35)) if u < 0.35 else 0.0
    up = envelope(max(0.0, (u - 0.3) / 0.7), 1.9) if u > 0.3 else 0.0
    d = {"Body": (6 * bow - 10 * up, 0, 0, 0), "Neck1": (26 * bow - 10 * up, 0, 0), "Neck2": (20 * bow - 8 * up, 0, 0), "Neck3": (12 * bow - 6 * up, 0, 0),
         "Head": (14 * bow - 16 * up, 0, 0), "EarL": (0, -20 * up, 0), "EarR": (0, 20 * up, 0), "Tail": (40 * up, 0, 0),
         "LegFR": (-26 * up * bend(1, u, 0, 4), 0, 0), "LegFR2": (48 * up * bend(1, u, 0, 4), 0, 0)}
    flap(d, "", [(0, 16 - 16 * up, 60 - 30 * up - 20 * bow + up * S(8, u, 0, 3)), (0, 6 - 6 * up, -24 + 30 * up + up * S(6, u, 0.7, 3)), (0, 4 - 4 * up, -14 + 20 * up + up * S(6, u, 1.4, 3))])
    return fill(orb(d, u, 2.8 * f * up), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
