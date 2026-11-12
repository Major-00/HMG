"""Cardinal (Common, Geyser Flats, a walker; 9 studs nose to tail). Toy style, the bird plan. Vivid crimson with
a black mask, a stout orange beak, a tall pointed crest on its own bone and a long tail.
Its move is the song: chest puffed, crest raised, beak chattering, hopping from side to side."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

RED = mat("CaRed", (0.94, 0.05, 0.08)); REDD = mat("CaRedDark", (0.55, 0.03, 0.06)); BLK = mat("CaBlack", (0.04, 0.04, 0.06)); ORG = mat("CaOrange", (1.0, 0.46, 0.05)); LEG = mat("CaLeg", (0.42, 0.24, 0.15))
t = Toy("Cardinal")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 2.7), "Root"); t.bone("Neck", (0, -1.0, 3.6), "Body"); t.bone("Head", (0, -1.2, 4.0), "Neck")
t.bone("Jaw", (0, -2.3, 4.1), "Head"); t.bone("Crest", (0, -1.4, 5.2), "Head"); t.bone("Tail", (0, 1.6, 2.8), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.15 * s, -0.8, 3.5), "Body"); t.bone("Leg" + n, (0.55 * s, 0.3, 1.8), "Root")
t.seg("Body", RED, (0, -1.3, 2.9), (0, 1.7, 2.7), (2.2, 2.2), (1.5, 1.4))
t.seg("Body", RED, (0, -1.8, 3.1), (0, -0.9, 2.9), (1.6, 1.9), (2.2, 2.4))
t.seg("Neck", RED, (0, -1.0, 3.5), (0, -1.2, 4.1), (1.7, 1.7), (1.6, 1.5))
core(t, "Body", (0, -1.82, 3.0), 0.3, "common")
t.seg("Head", RED, (0, -0.9, 4.5), (0, -2.2, 4.4), (1.7, 1.6), (1.4, 1.3))
t.seg("Head", BLK, (0, -2.2, 4.3), (0, -2.38, 4.3), (1.3, 1.05), (1.2, 0.95))
for s in (-1, 1):
    t.box("Head", BLK, (0.72 * s, -1.95, 4.42), (0.1, 0.7, 0.62))
t.seg("Head", ORG, (0, -2.35, 4.38), (0, -3.15, 4.2), (0.85, 0.7), (0.15, 0.15))
t.seg("Jaw", ORG, (0, -2.3, 4.02), (0, -2.95, 4.02), (0.62, 0.26), (0.12, 0.1))
t.seg("Crest", RED, (0, -1.6, 5.15), (0, -0.4, 6.7), (0.95, 0.6), (0.1, 0.1))
for s in (-1, 1):
    t.seg("Crest", REDD, (0.3 * s, -1.3, 5.15), (0.5 * s, -0.2, 6.1), (0.5, 0.4), (0.08, 0.08))
eye(t, "Head", 0.78, -1.9, 4.6, 0.45, BLK, "common", (1.0, 0.82, 0.3))
for dx in (-0.4, 0, 0.4):
    feather(t, "Tail", RED if dx else REDD, (dx, 1.6, 2.85), (dx * 0.25, 0.98, 0.05), 3.6 - abs(dx) * 0.8, 0.72, True, ORG)
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.17 * s, -0.9, 3.3), (1.05 * s, 1.5, 3.05), 1.4, RED, REDD, REDD, ORG)
    x, b = 0.55 * s, "Leg" + n
    t.seg(b, RED, (x, 0.3, 2.0), (x, 0.3, 1.3), (0.8, 0.8), (0.5, 0.5))
    t.seg(b, LEG, (x, 0.3, 1.3), (x, 0.2, 0.25), (0.3, 0.3), (0.3, 0.3))
    for dx in (-0.32, 0, 0.32):
        t.seg(b, LEG, (x, 0.2, 0.2), (x + dx, -0.65, 0.08), (0.2, 0.16), (0.07, 0.07))
f = t.fit(length=9)
ob, arm = t.build()
def idle(u):       # quick looks about; the crest lifts and settles, the tail flicks
    look = max(-1.0, min(1.0, S(2.0, u)))
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), 24 * look, S(6, u, 0.4, 2)), "Crest": (-bend(14, u, 0.5, 2), 0, 0), "Tail": (bend(14, u, 0, 3), 0, S(4, u)),
         "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(d, t)
def walk(u):       # hops
    hop = bend(1, u, 0, 2)
    d = {"Root": (0, 0, 0, 0.4 * f * hop), "Body": (-6 * hop, 0, 0, 0), "Head": (8 * hop, 0, 0), "Crest": (-10 * hop, 0, 0), "Tail": (-14 * hop, 0, 0),
         "LegL": (22 * hop, 0, 0), "LegR": (22 * hop, 0, 0), "WingL": (0, 0, -10 * hop), "WingR": (0, 0, 10 * hop)}
    return fill(d, t)
def greet(u):      # the song: chest puffed, crest raised, beak chattering, hopping from side to side
    e = envelope(u, 2.2)
    d = {"Root": (0, 0, 0, e * bend(0.25 * f, u, 0, 4)), "Body": (-14 * e, 0, e * S(9, u, 0, 2), 0), "Neck": (-10 * e, 0, 0), "Head": (-12 * e, 0, e * S(-10, u, 0, 2)), "Jaw": (e * bend(30, u, 0, 8), 0, 0),
         "Crest": (-22 * e + e * S(6, u, 0, 6), 0, 0), "Tail": (16 * e + e * S(10, u, 0, 4), 0, e * S(10, u, 0, 2)),
         "WingL": (0, 0, -e * (18 + S(10, u, 0, 6))), "WingR": (0, 0, e * (18 + S(10, u, 0, 6)))}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet, 1)
result = report(ob)
