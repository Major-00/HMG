"""Penguin (Common, Tundra, a walker; 7 studs tall). Toy style. Navy back, white front, orange beak and
feet, yellow brow plumes. Its move is the belly slide: it flops forward and toboggans, flippers paddling."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

NAVY = mat("PnNavy", (0.05, 0.08, 0.24)); WHT = mat("PnWhite", (0.98, 0.98, 0.96)); ORG = mat("PnOrange", (1.0, 0.45, 0.05)); YEL = mat("PnYellow", (1.0, 0.80, 0.08)); BLK = mat("PnBlack", (0.02, 0.02, 0.04))
t = Toy("Penguin")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.1, 1.2), "Root"); t.bone("Head", (0, -0.1, 4.5), "Body"); t.bone("Jaw", (0, -1.1, 4.85), "Head"); t.bone("Tail", (0, 1.1, 1.1), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.25 * s, 0, 3.9), "Body"); t.bone("Leg" + n, (0.6 * s, 0.2, 0.7), "Root")
t.seg("Body", NAVY, (0, 0.15, 0.7), (0, 0.1, 4.4), (2.7, 2.4), (2.0, 1.8))
t.seg("Body", WHT, (0, -0.85, 0.8), (0, -0.65, 4.1), (2.1, 1.0), (1.5, 0.8))
t.box("Body", YEL, (0, -1.0, 3.85), (1.35, 0.3, 0.45))
core(t, "Body", (0, -1.24, 2.7), 0.3, "common")
t.seg("Head", NAVY, (0, 0.75, 5.0), (0, -1.1, 5.0), (2.0, 1.5), (1.6, 1.2))
t.seg("Head", ORG, (0, -1.1, 5.02), (0, -1.95, 4.9), (0.62, 0.42), (0.15, 0.12))
t.seg("Jaw", ORG, (0, -1.1, 4.8), (0, -1.75, 4.74), (0.5, 0.16), (0.12, 0.08))
for s in (-1, 1):
    t.box("Head", WHT, (0.86 * s, -0.55, 4.72), (0.1, 0.8, 0.5))
    for dy, dz in ((1.6, 0.6), (1.4, 0.15)):
        t.seg("Head", YEL, (0.8 * s, -0.95, 5.55), (1.4 * s, -0.95 + dy, 5.55 + dz), (0.42, 0.24), (0.06, 0.06))
eye(t, "Head", 0.86, -0.7, 5.2, 0.5, BLK, "common", (1.0, 0.35, 0.1))
for n, s in (("L", -1), ("R", 1)):
    t.seg("Wing" + n, NAVY, (1.3 * s, 0, 3.9), (1.7 * s, 0.25, 1.9), (1.15, 0.3), (0.7, 0.22), hint=(1, 0, 0))
    t.seg("Wing" + n, SKYTIP, (1.7 * s, 0.25, 1.9), (1.8 * s, 0.32, 1.4), (0.7, 0.22), (0.3, 0.12), hint=(1, 0, 0))
    x = 0.6 * s
    t.seg("Leg" + n, ORG, (x, 0.2, 0.75), (x, 0.15, 0.2), (0.6, 0.6), (0.6, 0.6))
    t.seg("Leg" + n, ORG, (x, 0.45, 0.13), (x, -1.2, 0.1), (0.6, 0.26), (1.25, 0.16))
t.seg("Tail", NAVY, (0, 1.0, 1.1), (0, 2.0, 0.55), (1.2, 0.4), (0.3, 0.15))
f = t.fit(height=7)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(1, u), 0, S(2.5, u, 0.6), 0), "Head": (S(4, u, 1.5), S(18, u, 0.8), 0), "WingL": (0, 0, -6 + S(6, u, 0, 2)), "WingR": (0, 0, 6 - S(6, u, 0, 2)), "Tail": (0, 0, S(10, u, 0, 2))}
    return fill(d, t)
def walk(u):       # the waddle: it rocks from foot to foot, flippers held out for balance
    d = {"Body": (4, 0, S(11, u), S(0.05 * f, u, 0.5, 2)), "Head": (-4, 0, S(-8, u)), "WingL": (0, 0, -24 + S(8, u)), "WingR": (0, 0, 24 + S(8, u)),
         "LegL": (S(20, u), 0, 0), "LegR": (S(-20, u), 0, 0), "Tail": (0, 0, S(12, u, 1))}
    return fill(d, t)
def greet(u):      # the belly slide: it flops forward and toboggans, flippers paddling, feet kicking
    e = envelope(u, 2.2)
    d = {"Root": (0, e * S(7, u, 0, 4), 0, 0), "Body": (84 * e, 0, e * S(5, u, 0, 4), -0.15 * f * e), "Head": (-62 * e + e * S(6, u, 0, 4), 0, 0), "Jaw": (e * bend(20, u, 0, 4), 0, 0),
         "WingL": (0, 0, -e * (42 + S(32, u, 0, 6))), "WingR": (0, 0, e * (42 + S(32, u, 0, 6))),
         "LegL": (e * (84 + S(14, u, 0, 6)), 0, 0), "LegR": (e * (84 - S(14, u, 0, 6)), 0, 0), "Tail": (e * S(14, u, 0, 6), 0, 0)}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet)
result = report(ob)
