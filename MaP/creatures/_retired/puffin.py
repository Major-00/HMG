"""Puffin (Uncommon, Coral Reef, a walker; 8 studs tall). Toy style. Upright and stocky: black back, white
front and face, bright orange feet, and a tall triangular beak striped grey, yellow and red.
Its move is the wing whirr: it shakes its beak from side to side, wings buzzing, with little hops."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLK = mat("PuBlack", (0.05, 0.05, 0.10)); WHT = mat("PuWhite", (0.98, 0.98, 0.96)); ORG = mat("PuOrange", (1.0, 0.42, 0.04)); RED = mat("PuRed", (0.92, 0.12, 0.08))
YEL = mat("PuYellow", (1.0, 0.82, 0.10)); GREYB = mat("PuBeakBase", (0.34, 0.40, 0.58))
t = Toy("Puffin")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.1, 1.2), "Root"); t.bone("Head", (0, -0.1, 3.7), "Body"); t.bone("Jaw", (0, -1.0, 3.75), "Head"); t.bone("Tail", (0, 1.1, 1.1), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.2 * s, 0, 3.2), "Body"); t.bone("Leg" + n, (0.6 * s, 0.2, 0.7), "Root")
t.seg("Body", BLK, (0, 0.2, 0.75), (0, 0.0, 3.6), (2.6, 2.3), (2.0, 1.8))
t.seg("Body", WHT, (0, -0.8, 0.85), (0, -0.7, 3.4), (2.1, 1.0), (1.6, 0.8))
core(t, "Body", (0, -1.26, 2.3), 0.3, "uncommon")
t.seg("Head", BLK, (0, 0.85, 4.4), (0, -1.0, 4.4), (2.1, 1.7), (1.8, 1.5))
for s in (-1, 1):
    t.box("Head", WHT, (0.96 * s, -0.3, 4.3), (0.12, 1.5, 1.3))
t.seg("Head", GREYB, (0, -1.0, 4.35), (0, -1.5, 4.35), (0.6, 1.5), (0.6, 1.48))           # the beak: tall, striped, as big as the head
t.seg("Head", YEL, (0, -1.5, 4.35), (0, -1.7, 4.35), (0.64, 1.5), (0.64, 1.44))
t.seg("Head", ORG, (0, -1.7, 4.35), (0, -2.5, 4.25), (0.56, 1.4), (0.46, 1.0))
t.seg("Head", RED, (0, -2.5, 4.25), (0, -3.3, 3.95), (0.46, 1.0), (0.15, 0.25))
t.seg("Jaw", ORG, (0, -1.0, 3.5), (0, -2.7, 3.6), (0.5, 0.4), (0.15, 0.1))
eye(t, "Head", 1.0, -0.45, 4.6, 0.5, BLK, "uncommon", (0.95, 0.45, 0.1))
for n, s in (("L", -1), ("R", 1)):
    t.seg("Wing" + n, BLK, (1.25 * s, 0, 3.2), (1.6 * s, 0.3, 1.6), (1.1, 0.3), (0.7, 0.22), hint=(1, 0, 0))
    t.seg("Wing" + n, SKYTIP, (1.6 * s, 0.3, 1.6), (1.7 * s, 0.38, 1.15), (0.7, 0.22), (0.3, 0.12), hint=(1, 0, 0))
    x = 0.6 * s
    t.seg("Leg" + n, ORG, (x, 0.2, 0.8), (x, 0.15, 0.2), (0.55, 0.55), (0.55, 0.55))
    t.seg("Leg" + n, ORG, (x, 0.45, 0.13), (x, -1.2, 0.1), (0.6, 0.26), (1.3, 0.16))
t.seg("Tail", BLK, (0, 1.0, 1.1), (0, 1.9, 0.6), (1.2, 0.4), (0.3, 0.15))
f = t.fit(height=8)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(1, u), 0, S(2, u, 0.6), 0), "Head": (S(4, u, 1.5), S(24, u, 0.8), S(8, u, 0.3, 2)), "WingL": (0, 0, -5 + S(5, u, 0, 2)), "WingR": (0, 0, 5 - S(5, u, 0, 2)), "Tail": (0, 0, S(10, u, 0, 2))}
    return fill(d, t)
def walk(u):       # a quick, busy waddle
    d = {"Body": (6, 0, S(8, u, 0, 2), S(0.05 * f, u, 0.5, 4)), "Head": (-6, 0, S(-6, u, 0, 2)), "WingL": (0, 0, -16 + S(6, u, 0, 2)), "WingR": (0, 0, 16 + S(6, u, 0, 2)),
         "LegL": (S(24, u, 0, 2), 0, 0), "LegR": (S(-24, u, 0, 2), 0, 0), "Tail": (0, 0, S(12, u, 1, 2))}
    return fill(d, t)
def greet(u):      # the wing whirr: beak shaking side to side, wings buzzing, little hops
    e = envelope(u, 2.2)
    d = {"Root": (0, 0, 0, e * bend(0.22 * f, u, 0, 3)), "Body": (-6 * e, 0, 0, 0), "Head": (-8 * e, e * S(34, u, 0, 4), 0), "Jaw": (e * bend(18, u, 0, 4), 0, 0),
         "WingL": (0, 0, -e * (55 + S(30, u, 0, 9))), "WingR": (0, 0, e * (55 + S(30, u, 0, 9))), "Tail": (e * 10, 0, e * S(16, u, 0, 6)),
         "LegL": (e * bend(16, u, 0, 3), 0, 0), "LegR": (e * bend(16, u, 0, 3), 0, 0)}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet, 1)
result = report(ob)
