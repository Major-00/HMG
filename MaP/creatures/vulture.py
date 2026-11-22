"""Vulture (Uncommon, Geyser Flats, a hybrid; 11 studs nose to tail). Toy style, the bird plan. Hunched and
dark, with a bald pink head on a drooping neck, a white ruff, a pale hooked beak and broad wings it lets
hang half open. Its move is the sunning pose: wings spread wide and held still while the head turns."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

DARK = mat("VuDark", (0.11, 0.09, 0.10)); BROWN = mat("VuBrown", (0.28, 0.19, 0.13)); PINK = mat("VuPink", (0.95, 0.42, 0.40)); WHT = mat("VuWhite", (0.97, 0.96, 0.92))
BEAK = mat("VuBeak", (0.93, 0.86, 0.66)); LEG = mat("VuLeg", (0.78, 0.74, 0.70))
t = Toy("Vulture")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.6, 3.2), "Root")
NP = [(0, -1.2, 4.6), (0, -2.0, 5.2), (0, -2.7, 5.1)]
last = chain(t, "Neck", NP, (1.0, 0.82, 0.76), PINK, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.6, 4.85), "Head"); t.bone("Tail", (0, 1.9, 2.7), "Body")
SH = (1.25, -0.4, 4.5)
wing_bones(t, SH, [3.8])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.7 * s, 0.6, 2.1), "Root")
t.seg("Body", DARK, (0, -1.2, 3.9), (0, 2.0, 2.7), (2.5, 2.5), (1.7, 1.6))
t.seg("Body", DARK, (0, -1.8, 3.9), (0, -0.9, 3.8), (1.8, 2.2), (2.5, 2.6))
core(t, "Body", (0, -1.82, 3.7), 0.32, "uncommon")
for i, a in enumerate((-100, -60, -20, 20, 60, 100)):                 # the white ruff
    r = math.radians(a)
    t.seg("Body", WHT, (0.75 * math.sin(r), -1.2 - 0.3 * math.cos(r), 4.75), (1.5 * math.sin(r), -1.2 - 0.9 * math.cos(r), 3.9), (0.8, 0.3), (0.12, 0.1), hint=(0, 0, 1))
t.seg("Head", PINK, (0, -2.5, 5.2), (0, -3.6, 5.0), (1.0, 1.0), (0.85, 0.8))
t.seg("Head", BEAK, (0, -3.6, 5.02), (0, -4.5, 4.82), (0.7, 0.6), (0.5, 0.42))
t.seg("Head", DARK, (0, -4.48, 4.84), (0, -4.65, 4.3), (0.48, 0.4), (0.12, 0.12))
t.seg("Jaw", BEAK, (0, -3.6, 4.72), (0, -4.3, 4.6), (0.55, 0.22), (0.3, 0.12))
eye(t, "Head", 0.46, -3.1, 5.25, 0.45, DARK, "uncommon", (0.75, 0.2, 0.1), slant=0.5)
for i, a in enumerate((-24, -12, 0, 12, 24)):
    r = math.radians(a)
    feather(t, "Tail", DARK if i % 2 else BROWN, (0.6 * math.sin(r), 1.9, 2.75), (math.sin(r), math.cos(r), -0.2), 2.3, 0.8, True, WHT)
wings(t, SH, [3.8], 6.6, 3.0, (DARK, DARK), BROWN, (DARK, BROWN), (DARK, BROWN), WHT, 2.9, 3.6, 4, 6, coverts=(BROWN, DARK))
for n, s in (("L", -1), ("R", 1)):
    x, b = 0.7 * s, "Leg" + n
    t.seg(b, DARK, (x, 0.6, 2.4), (x, 0.6, 1.4), (1.0, 1.0), (0.6, 0.6))
    t.seg(b, LEG, (x, 0.6, 1.4), (x, 0.5, 0.25), (0.4, 0.4), (0.4, 0.4))
    for dx in (-0.36, 0, 0.36):
        t.seg(b, LEG, (x, 0.5, 0.2), (x + dx, -0.5, 0.08), (0.26, 0.2), (0.08, 0.08))
f = t.fit(length=11)
ob, arm = t.build()
DROOP = [(0, 34, -22), (0, 12, -28)]
def idle(u):       # hunched, wings hanging half open; the bald head swings slowly from side to side
    d = {"Body": (S(0.8, u), 0, 0, S(0.04 * f, u)), "Neck1": (S(3, u, 0.5), S(8, u), 0), "Neck2": (S(3, u, 1.0), S(10, u, 0.4), 0), "Head": (S(4, u, 1.5), S(14, u, 0.8), 0), "Tail": (S(3, u, 1), 0, 0)}
    return fill(flap(d, "", [(0, 34, -22 + S(3, u, 0.8)), (0, 12, -28 + S(3, u, 1.4))]), t)
def walk(u):       # a hunched, loping hop-walk
    d = {"Body": (S(3, u, 0, 2), 0, S(5, u), S(0.1 * f, u, 0.5, 2)), "Neck1": (S(6, u, 0, 2), 0, 0), "Head": (S(-6, u, 0.3, 2), 0, 0), "Tail": (S(4, u, 1, 2), 0, S(4, u)),
         "LegL": (S(24, u), 0, 0), "LegR": (S(-24, u), 0, 0)}
    return fill(flap(d, "", [(0, 34, -22 + S(5, u, 0, 2)), (0, 12, -28)]), t)
def hover(u):      # soaring: wings held flat and wide, rocking gently, one lazy flap
    e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 3
    d = {"Root": (0, 0, 0, 5 * f + S(0.3 * f, u, 1.9)), "Body": (-6, 0, S(9, u, 0.6), 0), "Neck1": (10, 0, 0), "Head": (6, S(14, u), 0), "Tail": (S(4, u, 1.5), 0, S(6, u, 0.6)),
         "LegL": (40, 0, 0), "LegR": (40, 0, 0)}
    return fill(flap(d, "", [6 + e * S(26, u, 0, 3), 8 + e * S(18, u, 0.7, 3)]), t)
def greet(u):      # the sunning pose: wings spread wide and held, the head turning to one side then the other
    e = envelope(u, 2.4)
    d = {"Body": (-10 * e, 0, 0, 0), "Neck1": (-12 * e, e * S(10, u), 0), "Neck2": (-8 * e, e * S(12, u, 0.3), 0), "Head": (-4 * e, e * S(26, u, 0.6), 0), "Jaw": (e * bend(14, u, 0, 2), 0, 0), "Tail": (10 * e, 0, 0)}
    return fill(flap(d, "", [(0, 34 * (1 - e), -22 * (1 - e) + e * (8 + S(2, u, 0, 2))), (0, 12 * (1 - e), -28 * (1 - e) + e * (6 + S(2, u, 1, 2)))]), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 60, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
