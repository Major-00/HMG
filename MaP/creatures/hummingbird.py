"""Hummingbird (Rare, Jungle Ruins, a flier; 14 studs bill tip to tail). Toy style, the bird plan. Violet
with a glowing magenta throat, a white belly, a needle bill and narrow lilac wings that beat so fast
they blur. Its move is the pirouette: it rises, spins once on the spot with its throat flashing, and settles."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

VIO = mat("HuViolet", (0.36, 0.14, 0.88)); VIOD = mat("HuVioletDark", (0.17, 0.06, 0.50)); LILAC = mat("HuLilac", (0.74, 0.62, 1.0)); WHT = mat("HuWhite", (0.97, 0.97, 1.0))
MAG = mat("HuMagenta", (1.0, 0.12, 0.60), emit=0.35); BLK = mat("HuBlack", (0.05, 0.05, 0.07))
t = Toy("Hummingbird")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 5), "Root"); t.bone("Head", (0, -1.5, 5.8), "Body"); t.bone("Tail", (0, 1.4, 4.0), "Body")
SH = (1.0, -0.7, 5.45)
wing_bones(t, SH, [2.8])
t.seg("Body", VIO, (0, -1.6, 5.6), (0, 1.4, 4.0), (2.0, 2.0), (1.3, 1.2))
t.seg("Body", WHT, (0, -1.2, 4.55), (0, 1.0, 3.55), (1.6, 0.5), (1.0, 0.4))
t.seg("Body", MAG, (0, -2.05, 5.6), (0, -1.5, 4.6), (1.6, 0.5), (1.8, 0.5))                  # the throat
for s in (-1, 1):
    t.seg("Body", MAG, (0.7 * s, -1.75, 5.0), (1.5 * s, -1.35, 4.3), (0.6, 0.3), (0.1, 0.08))
core(t, "Body", (0, -0.45, 3.98), 0.3, "rare", "down")
t.seg("Head", VIO, (0, -1.2, 6.1), (0, -2.4, 6.0), (1.5, 1.5), (1.25, 1.2))
t.seg("Head", MAG, (0, -1.3, 6.85), (0, -2.3, 6.72), (1.0, 0.25), (0.7, 0.2))               # a crown plate
t.seg("Head", BLK, (0, -2.4, 6.0), (0, -5.6, 5.82), (0.3, 0.3), (0.08, 0.08))               # the needle bill
eye(t, "Head", 0.72, -1.9, 6.2, 0.5, VIOD, "rare")
for i, a in enumerate((-36, -18, 0, 18, 36)):
    r = math.radians(a)
    feather(t, "Tail", VIOD if i % 2 else VIO, (0.5 * math.sin(r), 1.3, 4.0), (math.sin(r) * 0.8, 0.75 * math.cos(r), -0.6), 2.4 - abs(a) / 36 * 0.5, 0.7, True, MAG)
wings(t, SH, [2.8], 4.6, 1.5, (LILAC, LILAC), VIOD, (LILAC, VIO), (LILAC, VIO), MAG, 1.5, 2.4, 3, 4)
f = t.fit(length=14)
ob, arm = t.build()
def blur(d, u, a=44, k=6, sweep=0):   # the wings: six beats a loop, the hand a beat behind
    return flap(d, "", [(0, sweep, S(a, u, 0, k)), (0, 0, S(a * 0.6, u, 0.8, k))])
def hover(u):      # hanging on the spot: the body steady, the tail pumping, the head turning
    d = {"Body": (S(2, u), 0, 0, S(0.18 * f, u, 0.5)), "Head": (-S(2, u), S(16, u, 1), 0), "Tail": (S(12, u, 0.5, 2), 0, S(5, u))}
    return fill(blur(d, u), t)
def flight(u):     # darting: a quick rise, a hang, a drop, tilting into each
    d = {"Body": (S(14, u, 1.2), 0, S(8, u, 0.4, 2), max(-1, min(1, S(1.8, u))) * 0.9 * f), "Head": (-S(10, u, 1.2), S(8, u, 2), 0), "Tail": (S(16, u, 0.5, 2), 0, 0)}
    return fill(blur(d, u, 44, 6, 10), t)
def greet(u):      # the pirouette: it rises, spins once with its throat flashing, and settles
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Root": (0, 360 * k, 0, 0), "Body": (-14 * e, 0, e * S(8, u, 0, 2), 1.2 * f * e), "Head": (10 * e, 0, 0), "Tail": (e * (20 + S(14, u, 0, 4)), 0, 0)}
    return fill(blur(d, u, 48, 6), t)
clip(arm, "Hover", 30, hover, 1); clip(arm, "Flight", 60, flight, 1); clip(arm, "Greet", 60, greet, 1)
result = report(ob)
