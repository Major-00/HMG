"""Swan (Rare, Meadow, a hybrid; 11 studs nose to tail). Toy style, the bird plan. Second pass.
All white with ice-blue shading: a long S-curved neck in five segments, an orange bill under a black
knob and mask, layered wings. Its look is the sail: standing, it holds its wings arched up over its
back; walking, it folds them down its flanks; its greeting raises the sails high and bows."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("SwWhite", (0.97, 0.97, 0.95)); PALE = mat("SwPale", (0.84, 0.88, 0.93)); ICE = mat("SwIce", (0.66, 0.80, 0.97))
ORANGE = mat("SwOrange", (1.0, 0.45, 0.05)); BLK = mat("SwBlack", (0.04, 0.04, 0.05))
t = Toy("Swan")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.4, 2.7), "Root")
NP = [(0, -1.6, 3.4), (0, -2.6, 4.6), (0, -3.0, 6.0), (0, -2.6, 7.4), (0, -2.3, 8.6), (0, -2.7, 9.4)]
last = chain(t, "Neck", NP, (1.05, 0.85, 0.74, 0.68, 0.64, 0.64), WHT, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.6, 9.1), "Head"); t.bone("Tail", (0, 2.7, 3.3), "Body")
SH = (1.15, -0.6, 3.8)
wing_bones(t, SH, [4.2])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.75 * s, 0.6, 1.6), "Root")
t.seg("Body", WHT, (0, -1.8, 2.6), (0, 2.4, 2.7), (2.6, 2.3), (1.7, 1.5))
t.seg("Body", WHT, (0, -2.3, 2.9), (0, -1.2, 2.6), (1.6, 1.8), (2.5, 2.5))
t.seg("Body", PALE, (0, -1.7, 1.55), (0, 2.2, 2.05), (2.1, 0.4), (1.4, 0.3))
t.seg("Body", WHT, (0, 1.6, 3.0), (0, 3.0, 3.5), (1.7, 1.4), (0.8, 0.6))                 # the upswept rump
for s in (-1, 1):                                                                        # flank feathers
    for j, y in enumerate((-0.7, 0.4, 1.4)):
        x = 1.36 - 0.107 * (y + 1.8)
        t.seg("Body", ICE if j % 2 else PALE, (x * s, y, 2.75 - 0.08 * j), ((x - 0.1) * s, y + 1.6, 2.35), (0.95, 0.2), (0.15, 0.08), hint=(1, 0, 0))
core(t, "Body", (0, -2.32, 2.9), 0.34, "rare")
t.seg("Head", WHT, (0, -2.5, 9.55), (0, -3.6, 9.25), (0.9, 0.9), (0.75, 0.7))
t.box("Head", BLK, (0, -3.55, 9.55), (0.5, 0.42, 0.36))                                  # the knob
for s in (-1, 1):
    t.box("Head", BLK, (0.4 * s, -3.5, 9.36), (0.1, 0.5, 0.3))                           # the mask
t.seg("Head", ORANGE, (0, -3.6, 9.25), (0, -4.6, 8.9), (0.7, 0.4), (0.42, 0.2))
t.seg("Head", BLK, (0, -4.52, 8.93), (0, -4.7, 8.87), (0.42, 0.2), (0.3, 0.14))
t.seg("Jaw", ORANGE, (0, -3.6, 9.05), (0, -4.45, 8.78), (0.6, 0.16), (0.36, 0.1))
eye(t, "Head", 0.42, -3.05, 9.6, 0.5, BLK, "rare")
for dx in (-0.7, -0.35, 0, 0.35, 0.7):
    feather(t, "Tail", PALE if abs(dx) == 0.35 else WHT, (dx * 0.8, 2.8, 3.45), (dx * 0.5, 0.85, 0.5), 1.9 - abs(dx) * 0.5, 0.6, True, ORANGE)
wings(t, SH, [4.2], 7.2, 2.9, (WHT, WHT), ICE, (WHT, PALE), (WHT, PALE), ORANGE, 3.2, 4.0, 4, 6, coverts=(PALE, ICE))
for n, s in (("L", -1), ("R", 1)):
    x = 0.75 * s
    t.seg("Leg" + n, BLK, (x, 0.6, 1.7), (x, 0.6, 0.2), (0.45, 0.45), (0.42, 0.42))
    t.seg("Leg" + n, BLK, (x, 0.75, 0.14), (x, -1.0, 0.1), (0.5, 0.28), (1.4, 0.16))   # a webbed foot
f = t.fit(length=11)
ob, arm = t.build()
def neck(d, u, a, k=1, base=0):
    for i in range(5):
        d[f"Neck{i+1}"] = (base + S(a * 0.6, u, 0.5 * i, k), 0, S(a, u, 0.4 + 0.5 * i))
    return d
def idle(u):       # the sail: wings arched up over its back, breathing; the neck swaying
    d = {"Body": (S(0.5, u), 0, 0, S(0.05 * f, u)), "Head": (S(3, u, 1.5), S(9, u, 0.8), 0), "Tail": (0, 0, S(8, u, 0, 2))}
    flap(d, "", [(44 + S(4, u, 0.8), 72, 0), (S(3, u, 1.4), 8, 0)])
    return fill(neck(d, u, 3), t)
def walk(u):       # wings folded down its flanks, a waddle
    d = {"Body": (S(1, u, 0, 2), 0, S(5, u), S(0.08 * f, u, 0.5, 2)), "Head": (S(3, u, 1, 2), 0, S(-4, u)), "Tail": (0, 0, S(10, u, 0.5)),
         "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0)}
    flap(d, "", [(-30 + S(3, u, 0.5, 2), 74, 0), (0, 6, 0)])
    return fill(neck(d, u, 2.5, 2), t)
def hover(u):      # the neck stretched straight out ahead, feet trailing, long slow beats
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.3 * f, u, 1.9)), "Body": (-6 + S(2, u, 1.2), 0, 0, 0), "Head": (-66 + S(2, u, 2.4), 0, 0), "Tail": (S(6, u, 1.5), 0, 0),
         "LegL": (62 + S(4, u, 2), 0, 0), "LegR": (62 + S(4, u, 2.4), 0, 0)}
    flap(d, "", [S(36, u), S(28, u, 0.7)])
    return fill(neck(d, u, 1.5, 1, 15), t)
def greet(u):      # the display: the sails rise high and shiver, the neck arches back and bows, the tail wags
    e = envelope(u, 2.2)
    d = {"Body": (-5 * e, 0, 0, e * bend(0.12 * f, u, 0, 4)), "Head": (e * (26 + S(10, u, 0, 2)), 0, 0), "Jaw": (e * bend(14, u, 0, 4), 0, 0), "Tail": (8 * e, 0, e * S(16, u, 0, 6))}
    flap(d, "", [(44 + 18 * e + e * S(5, u, 0, 9), 72 - 24 * e, 12 * e), (e * S(5, u, 1, 9), 8, 0)])
    for i in range(5):
        d[f"Neck{i+1}"] = (e * (-5 + S(4, u, 0.5 * i, 2)), 0, e * S(3, u, 0.5 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
