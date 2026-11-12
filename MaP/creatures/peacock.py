"""Peacock (Uncommon, Meadow, a walker; 9 studs nose to the end of its train). Toy style, the bird plan.
A royal blue bird with a crest of pins and a long green train of 21 eye-spot feathers on seven bones:
it trails behind when it walks, and fans open behind it as its greeting."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLUE = mat("PeBlue", (0.03, 0.20, 0.78)); BLUED = mat("PeBlueDark", (0.02, 0.09, 0.40)); GRN = mat("PeGreen", (0.04, 0.50, 0.22)); GRNL = mat("PeGreenLight", (0.30, 0.78, 0.25))
GOLD = mat("PeGold", (1.0, 0.72, 0.10)); TEAL = mat("PeTeal", (0.05, 0.75, 0.70)); WHT = mat("PeWhite", (0.96, 0.96, 0.94)); BRN = mat("PeBrown", (0.52, 0.34, 0.16))
GREY = mat("PeGrey", (0.45, 0.42, 0.40))
t = Toy("Peacock")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.2, 3.3), "Root")
NP = [(0, -1.1, 4.1), (0, -1.5, 5.1), (0, -1.7, 6.0), (0, -1.7, 6.7)]
last = chain(t, "Neck", NP, (1.0, 0.8, 0.7, 0.68), BLUE, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -2.3, 6.72), "Head"); t.bone("Crest", (0, -1.6, 7.3), "Head")
NF = 7                           # the train: seven bones, three feathers on each, built trailing back
for i in range(NF):
    t.bone(f"Fan{i+1}", (0, 1.4, 3.6), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.0 * s, -0.7, 4.2), "Body"); t.bone("Leg" + n, (0.5 * s, 0.2, 2.4), "Root")
t.seg("Body", BLUE, (0, -1.3, 3.4), (0, 1.5, 3.2), (1.9, 2.0), (1.5, 1.4))
t.seg("Body", BLUE, (0, -1.7, 3.6), (0, -0.9, 3.4), (1.2, 1.6), (1.9, 2.1))
core(t, "Body", (0, -1.72, 3.6), 0.27, "uncommon")
t.seg("Head", BLUE, (0, -1.4, 6.9), (0, -2.3, 6.85), (0.85, 0.85), (0.7, 0.65))
for s in (-1, 1):
    t.box("Head", WHT, (0.4 * s, -1.9, 6.72), (0.08, 0.5, 0.18))
t.seg("Head", GREY, (0, -2.3, 6.87), (0, -2.95, 6.72), (0.45, 0.35), (0.1, 0.1))
t.seg("Jaw", GREY, (0, -2.3, 6.7), (0, -2.8, 6.62), (0.35, 0.12), (0.08, 0.06))
for dx in (-0.25, 0, 0.25):       # the crest: three pins with a dot on each
    top = (dx * 2.2, -1.4, 8.15 - abs(dx) * 0.5)
    t.seg("Crest", BLUED, (dx, -1.6, 7.3), top, (0.1, 0.1), (0.08, 0.08))
    t.box("Crest", TEAL, top, (0.3, 0.3, 0.3))
eye(t, "Head", 0.38, -2.0, 7.0, 0.42, BLUED, "uncommon")
for i in range(NF):
    c = abs(i - 3)
    for j, (da, L, dz) in enumerate(((0, 6.6 - 0.3 * c, 0.0), (-8.7, 5.5 - 0.22 * c, 0.2), (8.7, 5.5 - 0.22 * c, 0.4))):
        r = math.radians((i - 3) * 3.0 + da)
        d = (math.sin(r), math.cos(r), -0.07)
        at = lambda k: (d[0] * L * k, 1.4 + d[1] * L * k, 3.6 + dz + d[2] * L * k)
        b = f"Fan{i+1}"
        t.seg(b, GRN, at(0), at(0.66), (0.4, 0.16), (0.34, 0.14))                     # the shaft
        t.seg(b, GRNL, at(0.66), at(0.9), (0.5, 0.16), (1.2, 0.16))                   # the paddle
        t.seg(b, GOLD, at(0.74), at(0.9), (0.5, 0.24), (0.85, 0.24))                  # the eye-spot: gold ...
        if j == 0:
            t.seg(b, BLUE, at(0.79), at(0.88), (0.3, 0.3), (0.45, 0.3))               # ... round blue
        t.seg(b, SKYTIP, at(0.9), at(1), (1.2, 0.16), (0.2, 0.08))
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.06 * s, -0.8, 3.9), (0.95 * s, 1.3, 3.6), 1.3, BRN, BLUED, BRN, GOLD)
    x, b = 0.5 * s, "Leg" + n
    t.seg(b, BLUE, (x, 0.2, 2.6), (x, 0.2, 1.8), (0.7, 0.7), (0.45, 0.45))
    t.seg(b, GREY, (x, 0.2, 1.8), (x, 0.1, 0.25), (0.3, 0.3), (0.3, 0.3))
    for dx in (-0.35, 0, 0.35):
        t.seg(b, GREY, (x, 0.1, 0.2), (x + dx, -0.75, 0.08), (0.2, 0.16), (0.08, 0.08))
f = t.fit(length=9)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(12, u, 0.8), 0), "Crest": (S(6, u, 0, 2), 0, S(4, u, 0, 3)),
         "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    for i in range(NF):
        d[f"Fan{i+1}"] = (S(1.5, u, 0.3 * i), S(2.5, u, 0.5), 0)
    return fill(sway(d, "Neck", 3, u, 3), t)
def walk(u):
    d = {"Body": (S(1.5, u, 0, 2), 0, S(1.5, u), S(0.08 * f, u, 0.5, 2)), "Neck1": (S(6, u, 0, 2), 0, 0), "Neck2": (S(4, u, 0.5, 2), 0, 0), "Head": (S(-8, u, 0.3, 2), 0, 0),
         "Crest": (S(10, u, 1, 2), 0, 0), "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0)}
    for i in range(NF):
        d[f"Fan{i+1}"] = (S(2, u, 0.4 * i, 2), S(4, u, 0.6), 0)
    return fill(d, t)
def greet(u):      # the display: the train lifts and spreads into a full fan, shimmers, and it turns to show it off
    e = envelope(u, 2.6)
    d = {"Root": (0, e * S(24, u), 0, 0), "Body": (-8 * e, 0, 0, e * bend(0.1 * f, u, 0, 6)), "Neck1": (-8 * e, 0, 0), "Neck2": (-4 * e, 0, 0),
         "Head": (6 * e, e * S(10, u, 0, 2), 0), "Crest": (e * S(10, u, 0, 6), 0, 0),
         "WingL": (0, 0, -30 * e + e * S(6, u, 0, 6)), "WingR": (0, 0, 30 * e + e * S(6, u, 0, 6)),
         "LegL": (e * bend(14, u, 0, 4), 0, 0), "LegR": (e * bend(14, u, math.pi, 4), 0, 0)}
    for i in range(NF):
        d[f"Fan{i+1}"] = (86 * e, 0, (i - 3) * 23.1 * e + e * S(3, u, 0.9 * i, 9))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 72, greet)
result = report(ob)
