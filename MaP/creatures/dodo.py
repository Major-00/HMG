"""Dodo (Common, Jungle Ruins, a walker; 8 studs nose to tail). Toy style, the bird plan. Plump and
blue-grey with a pale face, a huge yellow beak with a red hook, stub wings and a curled cream tail tuft.
Its move is a clumsy dance: it hops from foot to foot, stub wings flapping, tail wiggling, honking."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

GREY = mat("DoGrey", (0.34, 0.42, 0.56)); GREYD = mat("DoGreyDark", (0.17, 0.22, 0.34)); CREAM = mat("DoCream", (0.95, 0.90, 0.74))
YEL = mat("DoYellow", (1.0, 0.78, 0.12)); RED = mat("DoRed", (0.88, 0.14, 0.10)); LEG = mat("DoLeg", (0.95, 0.60, 0.08))
t = Toy("Dodo")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 2.6), "Root")
NP = [(0, -1.3, 3.9), (0, -1.9, 4.9), (0, -2.2, 5.6)]
last = chain(t, "Neck", NP, (1.7, 1.35, 1.25), GREY, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.0, 5.25), "Head"); t.bone("Tail", (0, 1.9, 3.3), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.5 * s, -0.7, 3.5), "Body"); t.bone("Leg" + n, (0.75 * s, 0.3, 1.9), "Root")
t.seg("Body", GREY, (0, -1.5, 2.8), (0, 1.9, 2.9), (2.9, 3.0), (2.6, 2.6))
t.seg("Body", GREY, (0, -2.0, 3.0), (0, -1.2, 2.8), (2.0, 2.4), (2.9, 3.1))
t.seg("Body", CREAM, (0, -1.4, 1.25), (0, 1.6, 1.5), (2.2, 0.4), (1.9, 0.4))
core(t, "Body", (0, -2.02, 3.1), 0.32, "common")
t.seg("Head", CREAM, (0, -1.8, 5.8), (0, -3.0, 5.7), (1.45, 1.45), (1.25, 1.2))
t.seg("Head", GREY, (0, -1.65, 6.5), (0, -2.7, 6.42), (1.35, 0.3), (1.1, 0.25))
t.seg("Head", YEL, (0, -3.0, 5.7), (0, -4.3, 5.45), (1.05, 1.05), (0.95, 0.9))
t.seg("Head", RED, (0, -4.3, 5.45), (0, -4.8, 4.7), (0.9, 0.85), (0.25, 0.25))
t.seg("Jaw", YEL, (0, -3.0, 5.2), (0, -4.15, 5.02), (0.85, 0.32), (0.6, 0.2))
eye(t, "Head", 0.66, -2.55, 5.95, 0.5, GREYD, "common", (1.0, 0.85, 0.2))
for dx in (-0.5, 0, 0.5):                                            # the tail tuft: three curled plumes
    P = [(dx, 1.9, 3.4), (dx * 1.5, 2.7, 4.4), (dx * 1.8, 2.4, 5.1 - abs(dx) * 0.4)]
    t.seg("Tail", CREAM, P[0], P[1], (0.75, 0.4), (0.6, 0.35))
    t.seg("Tail", SKYTIP if dx == 0 else CREAM, P[1], P[2], (0.6, 0.35), (0.12, 0.1))
for n, s in (("L", -1), ("R", 1)):
    t.seg("Wing" + n, GREYD, (1.52 * s, -0.7, 3.5), (1.75 * s, 0.6, 2.9), (1.1, 0.36), (0.7, 0.26), hint=(1, 0, 0))
    for j in range(2):
        feather(t, "Wing" + n, CREAM, (1.75 * s, 0.5, 3.1 - 0.4 * j), (0.06 * s, 1, -0.2 - 0.2 * j), 1.1, 0.42, hint=(1, 0, 0))
    x, b = 0.75 * s, "Leg" + n
    t.seg(b, GREY, (x, 0.3, 2.0), (x, 0.3, 1.2), (1.05, 1.05), (0.6, 0.6))
    t.seg(b, LEG, (x, 0.3, 1.2), (x, 0.2, 0.25), (0.42, 0.42), (0.42, 0.42))
    for dx in (-0.4, 0, 0.4):
        t.seg(b, LEG, (x, 0.2, 0.2), (x + dx, -0.8, 0.08), (0.28, 0.2), (0.08, 0.08))
f = t.fit(length=8)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.8, u), 0, S(1.5, u, 0.6), S(0.04 * f, u)), "Head": (S(4, u, 1.5), S(14, u, 0.8), S(5, u, 0.4, 2)), "Tail": (S(4, u, 1), 0, S(8, u, 0, 2)),
         "WingL": (0, 0, S(4, u, 1)), "WingR": (0, 0, S(-4, u, 1.4))}
    return fill(sway(d, "Neck", 2, u, 3), t)
def walk(u):       # a heavy plod, the head nodding low with each step
    d = {"Body": (S(2, u, 0, 2), 0, S(6, u), S(0.08 * f, u, 0.5, 2)), "Neck1": (S(8, u, 0, 2), 0, 0), "Neck2": (S(5, u, 0.5, 2), 0, 0), "Head": (S(-7, u, 0.3, 2), 0, S(-4, u)),
         "Tail": (S(5, u, 1, 2), 0, S(8, u)), "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0), "WingL": (0, 0, S(5, u)), "WingR": (0, 0, S(5, u))}
    return fill(d, t)
def greet(u):      # the clumsy dance: it hops from foot to foot, stub wings flapping, tail wiggling, honking
    e = envelope(u, 2.2)
    d = {"Root": (0, 0, 0, e * bend(0.3 * f, u, 0, 4)), "Body": (-6 * e, 0, e * S(13, u, 0, 2), 0), "Neck1": (-8 * e, 0, 0), "Head": (-10 * e, 0, e * S(-12, u, 0, 2)), "Jaw": (e * bend(26, u, 0, 4), 0, 0),
         "Tail": (10 * e, 0, e * S(24, u, 0, 6)), "WingL": (0, 0, -e * (46 + S(34, u, 0, 6))), "WingR": (0, 0, e * (46 + S(34, u, 0, 6))),
         "LegL": (e * bend(30, u, 0, 2), 0, 0), "LegR": (e * bend(30, u, math.pi, 2), 0, 0)}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet)
result = report(ob)
