"""Goose (Common, Windy Highlands, a walker; 7 studs nose to tail). Toy style, the bird plan.
A long black neck that sways and honks, a waddle, orange bill and feet, wings folded at its sides."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BODY = mat("GooseBody", (0.58, 0.42, 0.24)); BACK = mat("GooseBack", (0.34, 0.23, 0.13)); PALE = mat("GoosePale", (0.92, 0.88, 0.78))
BLACK = mat("GooseBlack", (0.035, 0.035, 0.045)); WHITE = mat("GooseWhite", (0.96, 0.96, 0.94)); ORANGE = mat("GooseOrange", (1.0, 0.42, 0.04))
t = Toy("Goose")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.4, 2.6), "Root")
NP = [(0, -1.7, 3.4), (0, -2.3, 4.5), (0, -2.6, 5.6), (0, -2.7, 6.6)]
last = chain(t, "Neck", NP, (1.3, 1.05, 0.9, 0.85), BLACK, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.7, 6.6), "Head"); t.bone("Tail", (0, 2.1, 2.8), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.35 * s, -1.2, 3.4), "Body"); t.bone("Leg" + n, (0.7 * s, 0.3, 1.7), "Root")
t.seg("Body", BODY, (0, -2.0, 2.7), (0, 2.2, 2.6), (2.6, 2.5), (1.8, 1.6))
t.seg("Body", BACK, (0, -1.6, 3.8), (0, 2.0, 3.3), (2.2, 0.5), (1.5, 0.4))
t.seg("Body", PALE, (0, -1.9, 1.6), (0, 2.0, 1.95), (2.2, 0.6), (1.5, 0.5))
t.seg("Body", PALE, (0, -2.55, 2.75), (0, -1.2, 2.5), (1.5, 1.7), (2.5, 2.7))
t.seg("Body", WHITE, (0, 1.6, 2.2), (0, 2.5, 2.5), (1.6, 1.2), (1.2, 0.8))
core(t, "Body", (0, -2.57, 2.7), 0.33, "common")
t.seg("Head", BLACK, (0, -2.35, 6.95), (0, -3.7, 6.85), (1.15, 1.15), (0.95, 0.9))
for s in (-1, 1):
    t.box("Head", WHITE, (0.55 * s, -2.85, 6.7), (0.12, 0.75, 0.5))      # cheek patch
t.seg("Head", ORANGE, (0, -3.7, 6.9), (0, -4.7, 6.75), (0.8, 0.45), (0.55, 0.22))
t.seg("Head", BLACK, (0, -4.6, 6.76), (0, -4.78, 6.7), (0.5, 0.24), (0.4, 0.16))
t.seg("Jaw", ORANGE, (0, -3.7, 6.62), (0, -4.55, 6.55), (0.7, 0.22), (0.45, 0.14))
eye(t, "Head", 0.52, -3.2, 7.12, 0.62, BODY, "common")
for dx in (-0.55, 0, 0.55):
    feather(t, "Tail", BACK, (dx, 2.2, 2.95), (dx * 0.5, 1, 0.12), 1.7, 0.7, True, ORANGE)
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.42 * s, -1.3, 3.0), (1.3 * s, 2.0, 2.95), 1.7, BACK, BLACK, BACK, ORANGE)
    x = 0.7 * s
    t.seg("Leg" + n, ORANGE, (x, 0.3, 1.7), (x, 0.3, 0.25), (0.45, 0.45), (0.45, 0.45))
    t.box("Leg" + n, ORANGE, (x, -0.25, 0.12), (1.1, 1.5, 0.24))
f = t.fit(length=7)
ob, arm = t.build()
def idle(u):
    honk = bend(1, u, 0, 2) ** 8
    d = {"Body": (S(0.6, u), 0, 0, S(0.05 * f, u)), "Head": (S(3, u, 1.5) - 8 * honk, S(12, u, 0.8), 0), "Jaw": (22 * honk, 0, 0),
         "Tail": (0, 0, S(11, u, 0, 3)), "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(sway(d, "Neck", 3, u, 3.5), t)
def walk(u):       # the waddle: the body rolls side to side over short legs
    d = {"Body": (S(1, u, 0, 2), 0, S(6.5, u), S(0.08 * f, u, 0.5, 2)), "Head": (S(3, u, 1, 2), 0, S(-5, u)), "Tail": (0, 0, S(13, u, 0.5)),
         "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0), "WingL": (0, 0, S(4, u, 1, 2)), "WingR": (0, 0, S(-4, u, 1, 2))}
    return fill(sway(d, "Neck", 3, u, 3, 2, 1.0), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk)
result = report(ob)
