"""Rooster (Common, Meadow, a walker; 6 studs nose to tail). Toy style, the bird plan.
Red comb and swinging wattle, a golden hackle, arching dark tail sickles, a strut, and a crow for its greeting."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

RUST = mat("RoRust", (0.62, 0.20, 0.06)); RUSTD = mat("RoRustDark", (0.30, 0.09, 0.03)); HACK = mat("RoHackle", (1.0, 0.62, 0.10))
RED = mat("RoRed", (0.92, 0.06, 0.06)); YEL = mat("RoYellow", (1.0, 0.74, 0.08)); TEAL = mat("RoTeal", (0.03, 0.30, 0.26)); TEALD = mat("RoTealDark", (0.02, 0.15, 0.15))
t = Toy("Rooster")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.2, 3.1), "Root")
NP = [(0, -1.3, 3.9), (0, -1.7, 4.9), (0, -1.8, 5.6)]
last = chain(t, "Neck", NP, (1.25, 1.0, 0.95), HACK, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -2.5, 5.55), "Head"); t.bone("Wattle", (0, -2.45, 5.45), "Head"); t.bone("Tail", (0, 1.6, 3.6), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.15 * s, -0.9, 3.9), "Body"); t.bone("Leg" + n, (0.6 * s, 0.2, 2.1), "Root")
t.seg("Body", RUST, (0, -1.6, 3.0), (0, 1.6, 3.2), (2.2, 2.4), (1.8, 1.9))
t.seg("Body", RUST, (0, -2.0, 3.3), (0, -1.0, 3.0), (1.5, 2.0), (2.2, 2.5))
core(t, "Body", (0, -2.02, 3.25), 0.3, "common")
for i, dx in enumerate((-0.8, -0.4, 0, 0.4, 0.8)):          # the hackle: a cape of pointed feathers off the neck
    t.seg("Neck1", HACK if i % 2 else YEL, (dx, -1.2 + abs(dx) * 0.3, 4.7), (dx * 1.7, -0.5 + abs(dx) * 0.5, 3.3), (0.6, 0.3), (0.1, 0.08))
t.seg("Head", HACK, (0, -1.45, 5.8), (0, -2.5, 5.75), (1.0, 1.0), (0.85, 0.8))
for y, h in ((-1.55, 0.6), (-1.95, 0.9), (-2.35, 0.55)):     # the comb
    t.box("Head", RED, (0, y, 6.25 + h / 2), (0.3, 0.42, h))
t.seg("Head", YEL, (0, -2.5, 5.8), (0, -3.2, 5.65), (0.6, 0.45), (0.15, 0.12))
t.seg("Jaw", YEL, (0, -2.5, 5.55), (0, -3.0, 5.5), (0.45, 0.18), (0.12, 0.08))
for s in (-1, 1):
    t.seg("Wattle", RED, (0.2 * s, -2.5, 5.45), (0.22 * s, -2.55, 4.75), (0.3, 0.3), (0.38, 0.34))
eye(t, "Head", 0.46, -2.05, 5.95, 0.5, RUSTD, "common", (1.0, 0.55, 0.05))
for i, dx in enumerate((-0.7, -0.35, 0, 0.35, 0.7)):         # the sickles: each arcs up and over
    k = 1 - abs(dx) * 0.35
    P = [(dx * 0.4, 1.5, 3.7), (dx * 0.8, 2.3, 3.7 + 1.9 * k), (dx, 3.3, 3.7 + 2.9 * k), (dx * 1.1, 4.4, 3.7 + 2.5 * k), (dx * 1.2, 5.0, 3.7 + 1.5 * k)]
    for j, (m, w) in enumerate(((TEAL, 0.7), (TEALD if i % 2 else TEAL, 0.65), (RED, 0.55), (SKYTIP, 0.45))):
        t.seg("Tail", m, P[j], P[j + 1], (w, 0.2), (w * 0.85 if j < 3 else 0.12, 0.16 if j < 3 else 0.06))
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.22 * s, -1.0, 3.5), (1.1 * s, 1.4, 3.3), 1.5, RUST, RUSTD, TEAL, RED)
    x, b = 0.6 * s, "Leg" + n
    t.seg(b, RUST, (x, 0.2, 2.4), (x, 0.2, 1.5), (0.8, 0.8), (0.5, 0.5))
    t.seg(b, YEL, (x, 0.2, 1.5), (x, 0.1, 0.25), (0.32, 0.32), (0.32, 0.32))
    for dx in (-0.35, 0, 0.35):
        t.seg(b, YEL, (x, 0.1, 0.2), (x + dx, -0.75, 0.08), (0.22, 0.18), (0.08, 0.08))
    t.seg(b, YEL, (x, 0.25, 0.7), (x, 0.75, 0.9), (0.18, 0.18), (0.05, 0.05))     # spur
f = t.fit(length=6)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(16, u, 0.8, 2), 0), "Wattle": (S(10, u, 0, 2), 0, 0),
         "Tail": (S(3, u, 1), 0, S(4, u)), "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(sway(d, "Neck", 2, u, 3), t)
def walk(u):       # the strut: the head pumps forward and back with every step
    d = {"Body": (S(2, u, 0, 2), 0, S(2, u), S(0.08 * f, u, 0.5, 2)), "Neck1": (S(9, u, 0, 2), 0, 0), "Neck2": (S(6, u, 0.5, 2), 0, 0), "Head": (S(-9, u, 0.3, 2), 0, 0),
         "Wattle": (S(16, u, 1, 2), 0, 0), "Tail": (S(5, u, 1, 2), 0, S(3, u)), "LegL": (S(25, u), 0, 0), "LegR": (S(-25, u), 0, 0)}
    return fill(d, t)
def greet(u):      # it crows: neck stretched to the sky, beak wide, wings beating
    e = envelope(u)
    d = {"Body": (-12 * e, 0, 0, 0.12 * f * e), "Neck1": (-16 * e, 0, 0), "Neck2": (-14 * e, 0, 0), "Head": (-22 * e + e * S(3, u, 0, 6), 0, 0),
         "Jaw": (30 * e, 0, 0), "Wattle": (e * S(18, u, 0, 6), 0, 0), "Tail": (12 * e, 0, e * S(5, u, 0, 4)),
         "WingL": (0, 0, -e * (38 + S(30, u, 0, 5))), "WingR": (0, 0, e * (38 + S(30, u, 0, 5)))}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 48, greet)
result = report(ob)
