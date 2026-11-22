"""Macaw (Rare, Jungle Ruins, a flier; 14 studs nose to tail). Toy style, the bird plan. Blue above and
gold below, a white face, a heavy black hooked beak, and a very long tail on two bones.
Its move is the barrel roll: it squawks and rolls right over in the air."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLUE = mat("MaBlue", (0.03, 0.36, 0.95)); BLUED = mat("MaBlueDark", (0.02, 0.16, 0.55)); BLUEL = mat("MaBlueLight", (0.25, 0.62, 1.0)); GOLD = mat("MaGold", (1.0, 0.76, 0.06))
WHT = mat("MaWhite", (0.98, 0.98, 0.95)); BLK = mat("MaBlack", (0.05, 0.05, 0.07)); GREY = mat("MaGrey", (0.28, 0.28, 0.32))
t = Toy("Macaw")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 5), "Root"); t.bone("Head", (0, -2.0, 5.6), "Body"); t.bone("Jaw", (0, -3.2, 5.45), "Head")
t.bone("Tail1", (0, 2.2, 4.8), "Body"); t.bone("Tail2", (0, 5.2, 4.7), "Tail1")
SH = (1.2, -0.7, 5.75)
wing_bones(t, SH, [4.2])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.6 * s, 0.5, 4.3), "Body")
t.seg("Body", BLUE, (0, -2.0, 5.2), (0, 2.3, 4.85), (2.3, 2.2), (1.5, 1.3))
t.seg("Body", GOLD, (0, -2.5, 5.05), (0, -1.6, 5.0), (1.7, 2.0), (2.35, 2.4))
t.seg("Body", GOLD, (0, -2.0, 4.0), (0, 2.1, 4.2), (2.0, 0.6), (1.2, 0.45))
core(t, "Body", (0, -0.9, 3.72), 0.4, "rare", "down")
t.seg("Head", BLUE, (0, -1.8, 5.9), (0, -3.2, 5.8), (1.8, 1.8), (1.5, 1.5))
for s in (-1, 1):
    t.box("Head", WHT, (0.82 * s, -2.75, 5.72), (0.1, 0.95, 0.85))
t.seg("Head", BLK, (0, -3.2, 5.95), (0, -4.05, 5.6), (1.0, 1.0), (0.7, 0.7))
t.seg("Head", BLK, (0, -4.03, 5.62), (0, -4.25, 4.85), (0.62, 0.55), (0.15, 0.15))
t.seg("Jaw", BLK, (0, -3.2, 5.3), (0, -3.85, 5.1), (0.75, 0.4), (0.4, 0.2))
eye(t, "Head", 0.88, -2.7, 5.95, 0.6, BLUED, "rare")
for dx in (-0.5, 0, 0.5):
    feather(t, "Tail1", BLUE if dx else BLUEL, (dx, 2.2, 4.85), (dx * 0.2, 0.99, -0.05), 3.6, 0.8, True, GOLD)
for dx in (-0.3, 0.3):
    feather(t, "Tail2", BLUED if dx < 0 else BLUE, (dx, 5.0, 4.7), (dx * 0.15, 0.99, -0.05), 5.4, 0.75, True, GOLD, th=0.24)
wings(t, SH, [4.2], 7.4, 3.0, (BLUE, BLUE), BLUED, (BLUE, BLUEL), (BLUE, BLUED), GOLD, 3.0, 4.2, 4, 6, coverts=(GOLD, BLUEL))
for n, s in (("L", -1), ("R", 1)):
    x, b = 0.6 * s, "Leg" + n
    t.seg(b, GREY, (x, 0.5, 4.3), (x, 1.3, 3.75), (0.5, 0.5), (0.4, 0.4))
    for dx in (-0.25, 0.25):
        t.seg(b, GREY, (x, 1.3, 3.75), (x + dx, 0.75, 3.35), (0.22, 0.22), (0.06, 0.06))
f = t.fit(length=14)
ob, arm = t.build()
def tail(d, u, a, k=1):
    d["Tail1"] = (S(a, u, 1.0, k), 0, S(a * 0.6, u, 0.4)); d["Tail2"] = (S(a * 1.3, u, 1.7, k), 0, S(a, u, 1.1))
    return d
def hover(u):
    d = {"Body": (-10 + S(2, u, 1.2), 0, 0, S(0.35 * f, u, 1.9)), "Head": (8 + S(3, u, 2.4), S(8, u), 0), "LegL": (S(6, u, 2.0), 0, 0), "LegR": (S(6, u, 2.3), 0, 0)}
    return fill(tail(flap(d, "", [S(36, u), S(28, u, 0.7)]), u, 7), t)
def flight(u):     # a glide that tips from side to side, with a burst of flaps
    e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 2
    d = {"Body": (S(1.5, u), 0, S(9, u, 0.6), e * S(0.3 * f, u, 1.9, 4)), "Head": (S(2, u, 1.0), S(5, u, 2.0), S(-7, u, 0.6)), "Jaw": (bend(12, u, 0.3), 0, 0)}
    return fill(tail(flap(d, "", [-4 + S(4, u) + e * S(30, u, 0, 4), -3 + S(3, u, 0.5) + e * S(22, u, 0.7, 4)]), u, 5), t)
def greet(u):      # the barrel roll: a squawk, then it rolls right over
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Body": (-6 * e, 0, 360 * k, 0.5 * f * e), "Head": (e * S(6, u, 0, 4), 0, 0), "Jaw": (e * bend(30, u, 0, 3), 0, 0)}
    return fill(tail(flap(d, "", [10 * e + S(26, u, 0, 4), 6 * e + S(20, u, 0.7, 4)]), u, 6 + 6 * e, 2), t)
clip(arm, "Hover", 30, hover); clip(arm, "Flight", 60, flight); clip(arm, "Greet", 60, greet)
result = report(ob)
