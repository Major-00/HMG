"""Flying Fish (Common, Coral Reef, a walker; 8 studs nose to tail). Toy style; not a bird: a fish plan of its
own. A sunset-orange torpedo propped nose-up on its two pelvic fins and the long lower lobe of its forked
tail, with a pair of great pink wing fins folded back along its sides. It skips rather than walks.
Its move is the glide: it leaps, snaps its wing fins open and sails, tail fluttering, then drops back."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

ORG = mat("FfOrange", (1.0, 0.30, 0.04)); ORGD = mat("FfOrangeDark", (0.78, 0.12, 0.04)); CREAM = mat("FfCream", (1.0, 0.90, 0.66))
PINK = mat("FfPink", (1.0, 0.36, 0.62)); MAG = mat("FfMagenta", (0.80, 0.10, 0.46)); BROW = mat("FfBrow", (0.42, 0.10, 0.04))
t = Toy("FlyingFish")
A, B, C, D = (0, -3.7, 2.75), (0, -1.7, 2.5), (0, 2.2, 1.6), (0, 3.3, 1.5)      # nose, shoulder, tail root, fork
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.2, 2.0), "Root"); t.bone("Jaw", (0, -2.7, 2.35), "Body")
t.bone("Tail1", C, "Body"); t.bone("Tail2", D, "Tail1")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Fin" + n, (0.75 * s, -1.1, 2.6), "Body")
    t.bone("Leg" + n, (0.5 * s, 0.2, 1.4), "Root")
# body: a blunt head swelling to the shoulder, tapering to the tail; a dark back, a cream belly, a small sail
t.seg("Body", ORG, A, B, (0.6, 0.62), (1.5, 1.7))
t.seg("Body", ORG, B, C, (1.5, 1.7), (0.8, 0.9))
t.seg("Body", ORGD, (0, -1.6, 3.32), (0, 2.1, 2.06), (1.0, 0.2), (0.45, 0.2))
t.seg("Body", CREAM, (0, -1.6, 1.68), (0, 2.0, 1.18), (1.2, 0.25), (0.6, 0.25))
t.seg("Body", CREAM, (0, -3.5, 2.47), (0, -1.6, 1.7), (0.5, 0.25), (1.2, 0.25))
core(t, "Body", (0, -1.1, 1.52), 0.36, "common", "down")
eye(t, "Body", 0.66, -2.25, 2.9, 0.85, BROW, "common", (1.0, 0.95, 0.5), slant=0.15)
t.seg("Jaw", ORGD, (0, -2.7, 2.22), (0, -3.8, 2.5), (0.75, 0.24), (0.5, 0.18))
feather(t, "Body", MAG, (0, 0.6, 2.45), (0, 0.72, 0.69), 1.7, 1.0, hint=(1, 0, 0))
# the wing fins: a short arm and five long rays, banded and sky-tipped; spread here, folded back in the clips
for n, s in (("L", -1), ("R", 1)):
    fin, leg = "Fin" + n, "Leg" + n
    t.seg(fin, ORG, (0.75 * s, -1.15, 2.6), (1.7 * s, -1.2, 2.62), (0.6, 0.45), (0.4, 0.3))
    for i, (a, L) in enumerate(((6, 4.6), (22, 4.5), (38, 4.1), (56, 3.5), (74, 2.7))):
        r = math.radians(a)
        feather(t, fin, PINK if i % 2 == 0 else MAG, ((0.9 + 0.08 * i) * s, -1.15 + 0.1 * i, 2.62 - 0.03 * i), (s * math.cos(r), math.sin(r), 0), L, 1.0, True, MAG if i % 2 == 0 else PINK, th=0.16)
    # the pelvic fins it stands on
    t.seg(leg, ORGD, (0.5 * s, 0.2, 1.4), (1.0 * s, 0.0, 0.45), (0.5, 0.22), (0.6, 0.2))
    for dx in (-0.35, 0, 0.35):
        t.seg(leg, PINK, (1.0 * s, 0.0, 0.42), (1.0 * s + dx, -0.85, 0.08), (0.3, 0.14), (0.1, 0.08))
# tail: a stalk and a fork, the lower lobe the longer, reaching the ground
t.seg("Tail1", ORG, C, D, (0.8, 0.9), (0.45, 0.6))
feather(t, "Tail2", ORG, D, (0, 0.62, 0.78), 2.3, 1.0, True, MAG, hint=(1, 0, 0), th=0.18)
feather(t, "Tail2", ORG, D, (0, 0.75, -0.66), 2.15, 1.0, True, MAG, hint=(1, 0, 0), th=0.18)
f = t.fit(length=8)
ob, arm = t.build()
FOLD = 50
def fins(d, sweep, lift):
    d["FinR"] = (0, sweep, lift); d["FinL"] = (0, -sweep, -lift)
    return d
def idle(u):       # propped on its fins, mouth working, tail swaying; twice a loop the wing fins flick half open
    flick = bend(1, u, 0, 2) ** 3
    d = {"Body": (S(1.2, u), 0, S(2, u, 0.5), S(0.05 * f, u)), "Jaw": (bend(16, u, 0, 3), 0, 0), "Tail1": (0, S(7, u), 0), "Tail2": (0, S(9, u, 0.7), 0)}
    return fill(fins(d, FOLD - 30 * flick, -12 + 16 * flick), t)
def walk(u):       # the skip: two hops a loop, the tail pushing off, the wing fins fluttering half open
    hop = bend(1, u, 0, 2)
    d = {"Root": (0, 0, 0, 0.55 * f * hop), "Body": (-8 * hop, 0, S(4, u), 0), "Jaw": (10 * hop, 0, 0), "Tail1": (-16 * hop + 6, S(6, u), 0), "Tail2": (-10 * hop, 0, 0),
         "LegL": (34 * hop, 0, 0), "LegR": (34 * hop, 0, 0)}
    return fill(fins(d, FOLD - 34 * hop, -12 + 18 * hop + hop * S(6, u, 0, 6)), t)
def greet(u):      # the glide: it leaps, the wing fins snap open flat, it sails with its tail fluttering, and drops back
    e = envelope(u, 2.0)
    d = {"Root": (0, 0, 0, 2.6 * f * e), "Body": (14 * e + e * S(4, u, 0, 3), 0, e * S(9, u, 0, 2), 0), "Jaw": (20 * e, 0, 0),
         "Tail1": (6 * e, e * S(22, u, 0, 6), 0), "Tail2": (0, e * S(26, u, 0.8, 6), 0), "LegL": (44 * e, 0, 0), "LegR": (44 * e, 0, 0)}
    return fill(fins(d, FOLD * (1 - e) + 4 * e, -12 * (1 - e) + e * (6 + S(5, u, 0, 6))), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet, 1)
result = report(ob); result["kind"], result["f"] = "walker", round(f, 3)
