"""Snowy Owl (Uncommon, Tundra, a hybrid; 9 studs tall). Toy style. So it stands out on snow, only its
face and barred breast are white: the head, back and wings are deep slate blue. Big forward-facing
yellow eyes. Its move is the head turn: in its greeting the head goes all the way round."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("OwWhite", (0.98, 0.98, 0.96)); SLATE = mat("OwSlate", (0.13, 0.22, 0.42)); SLATED = mat("OwSlateDark", (0.06, 0.10, 0.22))
YEL = mat("OwYellow", (1.0, 0.80, 0.05), studs=False, emit=0.2); BLK = mat("OwBlack", (0.02, 0.02, 0.04), studs=False); BEAK = mat("OwBeak", (0.10, 0.10, 0.14))
t = Toy("SnowyOwl")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 2.2), "Root"); t.bone("Head", (0, 0, 5.0), "Body"); t.bone("Jaw", (0, -1.3, 5.6), "Head"); t.bone("Tail", (0, 1.6, 1.9), "Body")
SH = (1.5, 0.0, 4.7)
wing_bones(t, SH, [4.2])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.75 * s, 0.3, 1.6), "Root")
t.seg("Body", WHT, (0, 0.5, 1.3), (0, 0.25, 3.2), (2.5, 2.4), (3.3, 3.0))            # egg-shaped: widest at the middle
t.seg("Body", WHT, (0, 0.25, 3.2), (0, 0.0, 5.0), (3.3, 3.0), (2.7, 2.5))
t.seg("Body", SLATE, (0, 1.7, 1.5), (0, 1.75, 3.2), (2.2, 0.5), (3.0, 0.5))
t.seg("Body", SLATE, (0, 1.75, 3.2), (0, 1.25, 4.9), (3.0, 0.5), (2.4, 0.4))
def front(z):
    if z < 3.2:
        k = (z - 1.3) / 1.9
        return 0.5 - 0.25 * k - (2.4 + 0.6 * k) / 2
    k = (z - 3.2) / 1.8
    return 0.25 - 0.25 * k - (3.0 - 0.5 * k) / 2
for r, z in enumerate((1.9, 2.6, 3.3)):                               # bars across the breast
    for x in ((-0.8, 0, 0.8) if r % 2 == 0 else (-0.45, 0.45)):
        t.box("Body", SLATE, (x, front(z) - 0.02, z), (0.6, 0.16, 0.28))
core(t, "Body", (0, front(4.2) - 0.06, 4.2), 0.34, "uncommon")
# head: slate, wider than the body, with a white face plate so it reads from every side
t.seg("Head", SLATE, (0, 1.1, 6.05), (0, -1.2, 6.05), (3.5, 2.6), (3.2, 2.4))
t.seg("Head", WHT, (0, -1.2, 6.0), (0, -1.4, 6.0), (2.9, 2.0), (2.6, 1.7))
for s in (-1, 1):                                                     # eyes that face forward, under a brow
    t.box("Head", YEL, (0.72 * s, -1.46, 6.15), (0.85, 0.14, 0.85))
    t.box("Head", BLK, (0.68 * s, -1.54, 6.15), (0.42, 0.12, 0.48))
    t.seg("Head", SLATED, (1.3 * s, -1.52, 6.82), (0.22 * s, -1.54, 6.5), (0.34, 0.28))
    t.seg("Head", SLATED, (1.2 * s, 0.2, 7.3), (1.75 * s, 0.9, 7.9), (0.6, 0.3), (0.08, 0.08))   # small ear tufts
t.seg("Head", BEAK, (0, -1.4, 5.85), (0, -1.9, 5.42), (0.5, 0.45), (0.1, 0.1))
t.seg("Jaw", BEAK, (0, -1.4, 5.55), (0, -1.7, 5.36), (0.32, 0.12), (0.08, 0.06))
wings(t, SH, [4.2], 6.6, 2.8, (SLATE, SLATE), SLATED, (WHT, SLATE), (WHT, SLATE), SLATED, 2.8, 3.6, 4, 5, coverts=(WHT, SLATE))
for n, s in (("L", -1), ("R", 1)):
    x = 0.75 * s
    t.seg("Leg" + n, WHT, (x, 0.3, 1.7), (x, 0.2, 0.35), (0.9, 0.9), (0.75, 0.75))
    for dx in (-0.3, 0, 0.3):
        t.seg("Leg" + n, BEAK, (x + dx, -0.1, 0.3), (x + dx * 1.5, -0.95, 0.06), (0.24, 0.24), (0.06, 0.06))
for dx in (-0.6, 0, 0.6):
    feather(t, "Tail", WHT if dx else SLATE, (dx, 1.6, 1.9), (dx * 0.3, 0.55, -0.8), 1.9, 0.8, True, SLATED)
f = t.fit(height=9)
ob, arm = t.build()
def idle(u):       # perched: the head swivels far to one side, then the other
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5, 2), S(78, u), S(6, u, 0.8)), "Tail": (S(4, u, 1), 0, 0)}
    return fill(flap(d, "", [(0, 60, -50 + S(3, u, 0.8)), (0, 10, 0)]), t)
def walk(u):       # two hops a loop
    hop = bend(1, u, 0, 2)
    d = {"Root": (0, 0, 0, 0.4 * f * hop), "Body": (6 * hop, 0, 0, 0), "Head": (-6 * hop, 0, 0), "LegL": (18 * hop, 0, 0), "LegR": (18 * hop, 0, 0), "Tail": (8 * hop, 0, 0)}
    return fill(flap(d, "", [(0, 60 - 20 * hop, -50 + 30 * hop), (0, 10, 0)]), t)
def hover(u):      # silent, slow beats; legs hanging
    d = {"Root": (0, 0, 0, 5 * f + S(0.3 * f, u, 1.9)), "Body": (-14 + S(2, u, 1.2), 0, 0, 0), "Head": (12 + S(2, u, 2.4), S(14, u), 0), "Tail": (10 + S(6, u, 1.5), 0, 0),
         "LegL": (-20 + S(5, u, 2), 0, 0), "LegR": (-20 + S(5, u, 2.4), 0, 0)}
    return fill(flap(d, "", [S(36, u), S(28, u, 0.7)]), t)
def greet(u):      # the head turns all the way round, with a hoot at each half, wings shrugging
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.2)
    d = {"Body": (S(1, u), 0, 0, e * bend(0.12 * f, u, 0, 2)), "Head": (0, 360 * k, e * S(12, u, 0, 2)), "Jaw": (e * bend(26, u, 0, 2), 0, 0), "Tail": (e * S(8, u, 0, 4), 0, 0)}
    return fill(flap(d, "", [(0, 60 - 30 * e, -50 + e * (44 + S(8, u, 0, 6))), (0, 10, 0)]), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
