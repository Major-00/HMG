"""Cloud Puff (hidden, Rare, a flier that floats low; 14 studs nose to wisp). Toy style, the drifter plan.
Our own: a round little cloud of white lumps with stubby wings, a face on its front, and a trail of
three wisps that follow it. Three of its lumps sit on their own bones so it jiggles as it bounces.
Its move is the happy spin: a big bounce and one full turn, wings whirring."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

CLOUD = mat("CpCloud", (0.99, 0.99, 1.0)); SHADE = mat("CpShade", (0.78, 0.87, 1.0)); BROW = mat("CpBrow", (0.50, 0.64, 0.92)); SKYB = mat("CpSky", (0.40, 0.70, 1.0))
EYE = mat("Eye_rare", tuple(min(1.0, c * 1.25 + 0.08) for c in RARITY["rare"]), studs=False, emit=1.0)
t = Toy("CloudPuff")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 4), "Root")
t.bone("LumpT", (0, 0, 5.0), "Body"); t.bone("LumpL", (-1.6, 0, 4), "Body"); t.bone("LumpR", (1.6, 0, 4), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (2.7 * s, -0.3, 4.5), "Body")
for i, y in enumerate((2.9, 4.6, 5.9)):
    t.bone(f"Tail{i+1}", (0, y, 4.0), "Body" if i == 0 else f"Tail{i}")
t.box("Body", CLOUD, (0, 0, 4.0), (5.2, 4.6, 3.6))
t.box("Body", SHADE, (0, 0, 2.1), (4.4, 3.8, 0.5))
for s in (-1, 1):
    t.box("Body", CLOUD, (1.5 * s, -2.4, 3.3), (1.7, 1.0, 1.6))                                # cheeks
t.box("Body", CLOUD, (0, 2.6, 4.2), (2.8, 1.2, 2.2))
t.box("LumpT", CLOUD, (0.3, 0.2, 6.2), (3.2, 3.0, 1.6)); t.box("LumpT", CLOUD, (-1.2, -0.8, 6.7), (1.6, 1.6, 1.2))
t.box("LumpL", CLOUD, (-3.0, 0.4, 4.4), (1.6, 2.8, 2.4)); t.box("LumpR", CLOUD, (3.0, -0.2, 3.9), (1.6, 2.6, 2.2))
core(t, "Body", (0, -0.4, 1.85), 0.45, "rare", "down")
for s in (-1, 1):                                                                              # a face on the front
    t.box("Body", NAVY, (1.1 * s, -2.36, 4.7), (0.8, 0.12, 0.8))
    t.seg("Body", EYE, (1.1 * s, -2.4, 4.7), (1.1 * s, -2.5, 4.7), (0.48, 0.48), hint=(1, 0, 1))
    t.box("Body", GLINT, (1.1 * s - 0.15, -2.52, 4.86), (0.16, 0.06, 0.16))
    t.seg("Body", BROW, (1.95 * s, -2.42, 5.5), (0.45 * s, -2.44, 5.2), (0.32, 0.26))
    t.seg("Wing" + ("L" if s < 0 else "R"), CLOUD, (2.7 * s, -0.3, 4.5), (4.5 * s, 0.0, 4.7), (1.9, 0.4), (1.3, 0.3))
    for j, x in enumerate((3.2, 3.9, 4.5)):
        feather(t, "Wing" + ("L" if s < 0 else "R"), CLOUD, (x * s, 0.5, 4.6), (0.3 * s + 0.2 * j * s, 0.9, 0), 2.0 - 0.2 * j, 0.62, True, SKYB)
t.box("Tail1", CLOUD, (0, 3.8, 4.0), (1.5, 1.4, 1.2)); t.box("Tail2", CLOUD, (0, 5.2, 4.1), (1.05, 1.0, 0.9)); t.box("Tail3", SHADE, (0, 6.4, 4.2), (0.75, 0.7, 0.6))
f = t.fit(length=14)
ob, arm = t.build()
def puff(d, u, a, k=2):
    d["LumpT"] = (S(a, u, 0.6, k), 0, S(a * 0.6, u, 1.0, k)); d["LumpL"] = (0, 0, S(a, u, 1.2, k)); d["LumpR"] = (0, 0, S(-a, u, 1.6, k))
    for i in range(3):
        d[f"Tail{i+1}"] = (S(a * 1.6, u, 1.0 + 0.9 * i, k), S(a, u, 0.4 + 0.9 * i, 1), 0)
    return d
def wing(d, u, a, k):
    d["WingL"] = (0, 0, -8 - S(a, u, 0, k)); d["WingR"] = (0, 0, 8 + S(a, u, 0, k))
    return d
def hover(u):      # floating low and bouncing gently, lumps and wisps jiggling a beat behind
    d = {"Body": (S(3, u, 0.5, 2), S(6, u), 0, 0.6 * f * abs(math.sin(2 * math.pi * u)))}
    return fill(wing(puff(d, u, 5), u, 24, 4), t)
def flight(u):     # drifting along in bigger bounces, tipping into each
    d = {"Body": (S(8, u, 0.3, 2), 0, S(8, u), 1.1 * f * abs(math.sin(2 * math.pi * u)))}
    return fill(wing(puff(d, u, 7), u, 30, 4), t)
def greet(u):      # the happy spin: a big bounce and one full turn, wings whirring
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Root": (0, 360 * k, 0, 0), "Body": (-10 * e, 0, e * S(8, u, 0, 2), 1.8 * f * e + 0.3 * f * e * abs(math.sin(4 * math.pi * u)))}
    return fill(wing(puff(d, u, 6 + 6 * e, 3), u, 30 + 16 * e, 8), t)
clip(arm, "Hover", 30, hover, 1); clip(arm, "Flight", 60, flight, 1); clip(arm, "Greet", 60, greet, 1)
result = report(ob)
