"""Duck (Common, Meadow, a walker; 6 studs nose to tail). Toy style, the bird plan.
A green head over a white ring, a broad flat yellow bill, a curled tail feather, a waddle, and a quacking tail-wag."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

GREY = mat("DuGrey", (0.74, 0.72, 0.68)); GREYD = mat("DuGreyDark", (0.42, 0.40, 0.38)); CHEST = mat("DuChest", (0.42, 0.19, 0.11))
GREEN = mat("DuGreen", (0.02, 0.40, 0.20)); GREEND = mat("DuGreenDark", (0.01, 0.20, 0.11)); WHT = mat("DuWhite", (0.96, 0.96, 0.94))
YEL = mat("DuYellow", (1.0, 0.80, 0.10)); ORANGE = mat("DuOrange", (1.0, 0.45, 0.04)); BLUE = mat("DuBlue", (0.12, 0.30, 0.95)); DARK = mat("DuDark", (0.05, 0.05, 0.07))
t = Toy("Duck")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 2.1), "Root")
NP = [(0, -1.3, 2.8), (0, -1.6, 3.6), (0, -1.7, 4.2)]
last = chain(t, "Neck", NP, (1.1, 0.9, 0.9), GREEN, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -2.4, 4.12), "Head"); t.bone("Tail", (0, 1.9, 2.4), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.25 * s, -0.8, 2.9), "Body"); t.bone("Leg" + n, (0.65 * s, 0.4, 1.2), "Root")
t.seg("Body", GREY, (0, -1.6, 2.0), (0, 1.9, 2.1), (2.4, 2.0), (1.6, 1.3))
t.seg("Body", GREYD, (0, -1.3, 2.95), (0, 1.7, 2.7), (2.0, 0.4), (1.3, 0.3))
t.seg("Body", CHEST, (0, -2.0, 2.3), (0, -1.1, 2.1), (1.5, 1.6), (2.3, 2.1))
t.box("Body", WHT, (0, -1.35, 2.95), (1.25, 1.25, 0.3))          # the white ring
core(t, "Body", (0, -2.02, 2.3), 0.28, "common")
t.seg("Head", GREEN, (0, -1.3, 4.5), (0, -2.4, 4.4), (1.15, 1.1), (0.95, 0.85))
t.seg("Head", YEL, (0, -2.4, 4.3), (0, -3.5, 4.15), (0.95, 0.38), (1.0, 0.2))      # the flat bill, wider at the tip
t.box("Head", DARK, (0, -3.45, 4.22), (0.4, 0.2, 0.1))
t.seg("Jaw", YEL, (0, -2.4, 4.1), (0, -3.3, 4.0), (0.8, 0.14), (0.85, 0.1))
eye(t, "Head", 0.5, -1.95, 4.72, 0.5, GREEND, "common", (0.75, 0.42, 0.10))
for dx in (-0.5, 0, 0.5):
    feather(t, "Tail", WHT, (dx, 1.8, 2.5), (dx * 0.4, 0.9, 0.35), 1.4, 0.65, True, BLUE)
t.seg("Tail", DARK, (0, 1.9, 2.9), (0, 2.5, 3.5), (0.42, 0.3), (0.36, 0.25))       # the curl
t.seg("Tail", DARK, (0, 2.5, 3.5), (0, 2.1, 3.95), (0.36, 0.25), (0.1, 0.1))
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.3 * s, -0.9, 2.6), (1.15 * s, 1.6, 2.5), 1.3, GREY, CHEST, GREYD, BLUE)
    x = 0.65 * s
    t.seg("Leg" + n, ORANGE, (x, 0.4, 1.3), (x, 0.4, 0.22), (0.4, 0.4), (0.4, 0.4))
    t.box("Leg" + n, ORANGE, (x, -0.1, 0.11), (1.0, 1.3, 0.22))
f = t.fit(length=6)
ob, arm = t.build()
def idle(u):
    wag = bend(1, u, 0, 2) ** 4
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(12, u, 0.8), S(8, u, 0, 2)), "Tail": (0, 0, wag * S(22, u, 0, 10)),
         "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(sway(d, "Neck", 2, u, 3), t)
def walk(u):       # the waddle
    d = {"Body": (S(1, u, 0, 2), 0, S(8, u), S(0.07 * f, u, 0.5, 2)), "Head": (S(3, u, 1, 2), 0, S(-6, u)), "Tail": (0, 0, S(16, u, 0.5)),
         "LegL": (S(24, u), 0, 0), "LegR": (S(-24, u), 0, 0), "WingL": (0, 0, S(4, u, 1, 2)), "WingR": (0, 0, S(-4, u, 1, 2))}
    return fill(sway(d, "Neck", 2, u, 3, 2, 1.0), t)
def greet(u):      # quacking: it bobs, flaps its bill and wags its tail hard
    d = {"Body": (S(9, u, 0, 4), 0, S(3, u, 0, 2), 0.1 * f * bend(1, u, 0, 4)), "Neck1": (S(-8, u, 0, 4), 0, 0), "Head": (S(-6, u, 0.5, 4), S(10, u, 0, 2), 0),
         "Jaw": (bend(26, u, 0, 4), 0, 0), "Tail": (10, 0, S(26, u, 0, 8)), "WingL": (0, 0, -(14 + S(12, u, 0, 4))), "WingR": (0, 0, 14 + S(12, u, 0, 4))}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 48, greet)
result = report(ob)
