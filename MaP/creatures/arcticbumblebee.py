"""Arctic Bumblebee (Common, Tundra, a walker; 7 studs nose to tail). Toy style; not a bird: an insect plan.
Long and low so it is not the Cloud Puff's ball: a black head with elbowed antennae, a fuzzy yellow
thorax with a black band, a big striped abdomen with an orange tail, six splayed legs, and four small
pale wings folded back over its abdomen. It is too heavy to fly.
Its move is the bumble: wings buzzing, it heaves itself a little way off the ground, wobbles, and drops."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

YEL = mat("AbYellow", (1.0, 0.78, 0.08)); BLK = mat("AbBlack", (0.06, 0.05, 0.06)); ORG = mat("AbOrange", (1.0, 0.42, 0.06)); WING = mat("AbWing", (0.80, 0.92, 1.0), studs=False); LEG = mat("AbLeg", (0.13, 0.10, 0.10))
t = Toy("ArcticBumblebee")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 2.3), "Root"); t.bone("Head", (0, -1.15, 2.5), "Body"); t.bone("Ant", (0, -1.85, 3.05), "Head"); t.bone("Abdomen", (0, 1.05, 2.3), "Body")
# thorax: yellow, a black band between the wings, yellow again; fuzz on top; the orb core under the chin
t.seg("Body", YEL, (0, -1.15, 2.3), (0, -0.3, 2.35), (2.2, 2.1), (2.5, 2.3))
t.seg("Body", BLK, (0, -0.3, 2.35), (0, 0.45, 2.35), (2.5, 2.3), (2.5, 2.3))
t.seg("Body", YEL, (0, 0.45, 2.35), (0, 1.05, 2.3), (2.5, 2.3), (2.3, 2.1))
for dx, y in ((-0.6, -0.8), (0.6, -0.8), (0, -0.55), (-0.5, 0.75), (0.5, 0.75)):
    t.seg("Body", YEL, (dx, y, 3.4), (dx * 1.25, y + 0.15, 3.85), (0.5, 0.5), (0.14, 0.14))
core(t, "Body", (0, -1.17, 1.62), 0.3, "common")
# head: black, a yellow tuft, eyes, mandibles, elbowed antennae
t.seg("Head", BLK, (0, -1.1, 2.5), (0, -2.1, 2.3), (1.7, 1.6), (1.3, 1.2))
t.seg("Head", YEL, (0, -1.2, 3.3), (0, -1.9, 3.0), (1.1, 0.3), (0.7, 0.25))
eye(t, "Head", 0.76, -1.6, 2.55, 0.8, YEL, "common", (0.86, 0.95, 1.0))
for s in (-1, 1):
    t.seg("Head", ORG, (0.25 * s, -2.1, 2.0), (0.15 * s, -2.4, 1.72), (0.26, 0.22), (0.08, 0.08))
    t.seg("Ant", BLK, (0.45 * s, -1.85, 3.05), (0.8 * s, -2.3, 3.9), (0.2, 0.2))
    t.seg("Ant", BLK, (0.8 * s, -2.3, 3.9), (1.0 * s, -3.2, 3.6), (0.2, 0.2), (0.12, 0.12))
# abdomen: yellow, black, an orange tail, a stinger
t.seg("Abdomen", YEL, (0, 1.05, 2.3), (0, 2.0, 2.15), (2.4, 2.2), (2.8, 2.6))
t.seg("Abdomen", BLK, (0, 2.0, 2.15), (0, 3.0, 1.85), (2.8, 2.6), (2.4, 2.2))
t.seg("Abdomen", ORG, (0, 3.0, 1.85), (0, 3.8, 1.55), (2.4, 2.2), (1.3, 1.2))
t.seg("Abdomen", BLK, (0, 3.8, 1.55), (0, 4.3, 1.4), (0.4, 0.4), (0.06, 0.06))
# six legs: up and out to the knee, then down; four wings folded back
for n, s in (("L", -1), ("R", 1)):
    for nm, y, dy in (("F", -0.7, -0.5), ("M", 0.1, 0.0), ("B", 0.8, 0.6)):
        b = "Leg" + nm + n
        hip, knee, foot = (0.9 * s, y, 1.45), (1.65 * s, y + dy * 0.5, 1.75), (2.05 * s, y + dy * 1.2, 0.1)
        t.bone(b, hip, "Root")
        t.seg(b, LEG, hip, knee, (0.5, 0.5), (0.4, 0.4))
        t.seg(b, LEG, knee, foot, (0.4, 0.4), (0.26, 0.26))
    w = "Wing" + n
    t.bone(w, (0.75 * s, 0.1, 3.4), "Body")
    petal(t, w, WING, WING, (0.75 * s, 0.1, 3.44), (0.34 * s, 0.93, 0.08), 3.6, 1.5, 0.14)
    petal(t, w, WING, WING, (0.7 * s, 0.3, 3.36), (0.55 * s, 0.83, 0.0), 2.5, 1.1, 0.14)
f = t.fit(length=7)
ob, arm = t.build()
A, Bg = ("LegFL", "LegMR", "LegBL"), ("LegFR", "LegML", "LegBR")
def wings(d, open_, beat):
    d["WingR"] = (0, -open_, beat); d["WingL"] = (0, open_, -beat)
    return d
def legs(d, swing, lift):                           # swing(group) fore and aft; lift(group) off the ground
    for g, names in enumerate((A, Bg)):
        for b in names:
            s = 1 if b.endswith("R") else -1
            d[b] = (swing(g), 0, s * lift(g))
    return d
def idle(u):       # breathing, feelers working, head turning; once a loop the wings buzz for a moment
    burst = max(0.0, math.sin(2 * math.pi * u)) ** 4
    d = {"Body": (S(0.8, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(14, u, 0.8), 0), "Ant": (S(10, u, 0, 2), 0, S(6, u)), "Abdomen": (S(3, u, 0.5, 2), 0, 0)}
    return fill(legs(wings(d, 22 * burst, burst * S(18, u, 0, 10)), lambda g: 0, lambda g: 0), t)
def walk(u):       # three legs step while three stand, the abdomen wagging behind
    d = {"Body": (S(1.5, u, 0, 2), 0, S(4, u), S(0.05 * f, u, 0.5, 2)), "Head": (S(3, u, 0.3, 2), S(-5, u), 0), "Ant": (S(8, u, 0, 2), 0, 0), "Abdomen": (S(3, u, 1, 2), S(8, u, 0.6), 0)}
    return fill(legs(wings(d, 0, 0), lambda g: S(18, u, g * math.pi), lambda g: bend(10, u, g * math.pi + 1.2)), t)
def greet(u):      # the bumble: wings buzzing, it heaves itself up, wobbles in the air, legs dangling, and drops
    e = envelope(u, 2.2)
    d = {"Root": (0, 0, 0, 1.5 * f * e + e * S(0.25 * f, u, 0, 3)), "Body": (-10 * e + e * S(5, u, 0, 3), 0, e * S(10, u, 0, 2), 0), "Head": (8 * e, e * S(10, u, 0, 2), 0),
         "Ant": (e * S(12, u, 0, 4), 0, 0), "Abdomen": (-14 * e + e * S(6, u, 0.5, 3), 0, 0)}
    return fill(legs(wings(d, 58 * e, e * S(30, u, 0, 15)), lambda g: e * S(8, u, g * math.pi, 3), lambda g: -16 * e), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet, 1)
result = report(ob); result["kind"], result["f"] = "walker", round(f, 3)
