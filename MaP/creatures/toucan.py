"""Toucan (Uncommon, Jungle Ruins, a hybrid; 10 studs nose to tail). Toy style, the bird plan. Black with
a white and yellow bib and an enormous bill that runs orange to yellow to a red tip.
Its move is the bill clatter: it throws its head back and clacks the bill fast, then nods."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLK = mat("ToBlack", (0.045, 0.045, 0.07)); NAVY = mat("ToNavy", (0.06, 0.10, 0.36)); WHT = mat("ToWhite", (0.98, 0.98, 0.94)); YEL = mat("ToYellow", (1.0, 0.82, 0.08))
ORG = mat("ToOrange", (1.0, 0.45, 0.04)); RED = mat("ToRed", (0.90, 0.10, 0.10)); SKYB = mat("ToEyeRing", (0.15, 0.62, 1.0)); LEG = mat("ToLeg", (0.35, 0.50, 0.75))
t = Toy("Toucan")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.4, 3.0), "Root"); t.bone("Neck", (0, -1.2, 3.9), "Body"); t.bone("Head", (0, -1.6, 4.7), "Neck")
t.bone("Jaw", (0, -2.4, 4.5), "Head"); t.bone("Tail", (0, 1.8, 2.9), "Body")
SH = (1.15, -0.6, 3.95)
wing_bones(t, SH, [3.6])
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.6 * s, 0.4, 2.0), "Root")
t.seg("Body", BLK, (0, -1.4, 3.3), (0, 1.9, 2.85), (2.3, 2.3), (1.5, 1.4))
t.seg("Body", BLK, (0, -1.9, 3.5), (0, -1.0, 3.3), (1.6, 2.0), (2.3, 2.5))
t.seg("Neck", BLK, (0, -1.2, 3.9), (0, -1.6, 4.8), (1.6, 1.6), (1.4, 1.4))
t.seg("Neck", WHT, (0, -2.0, 4.6), (0, -1.75, 3.5), (1.5, 0.5), (1.3, 0.45))                 # the bib
t.seg("Body", YEL, (0, -2.02, 3.55), (0, -1.9, 3.1), (1.4, 0.4), (1.0, 0.35))
t.seg("Body", RED, (0, 1.2, 2.2), (0, 1.9, 2.2), (1.0, 0.4), (0.8, 0.3))                      # under the tail
core(t, "Body", (0, -1.95, 2.75), 0.3, "uncommon")
t.seg("Head", BLK, (0, -1.2, 5.0), (0, -2.4, 4.95), (1.55, 1.5), (1.3, 1.3))
for s in (-1, 1):
    t.box("Head", SKYB, (0.72 * s, -2.0, 5.1), (0.1, 0.75, 0.7))
for (y0, z0, w0, y1, z1, w1, m) in ((-2.4, 5.0, 1.05, -3.6, 5.0, 1.0, ORG), (-3.6, 5.0, 1.0, -4.8, 4.8, 0.8, YEL), (-4.8, 4.8, 0.8, -5.6, 4.35, 0.22, RED)):
    t.seg("Head", m, (0, y0, z0), (0, y1, z1), (w0 * 0.8, w0), (w1 * 0.8, w1))
t.seg("Head", BLK, (0, -2.38, 4.98), (0, -2.55, 4.98), (0.9, 1.12), (0.9, 1.12))
t.seg("Jaw", ORG, (0, -2.4, 4.4), (0, -5.0, 4.3), (0.7, 0.36), (0.25, 0.15))
eye(t, "Head", 0.78, -2.0, 5.1, 0.45, BLK, "uncommon", (0.95, 0.95, 1.0))
for dx in (-0.45, 0, 0.45):
    feather(t, "Tail", BLK, (dx, 1.8, 2.9), (dx * 0.3, 0.97, -0.15), 2.8 - abs(dx), 0.75, True, RED)
wings(t, SH, [3.6], 6.0, 2.5, (BLK, BLK), NAVY, (BLK, NAVY), (BLK, NAVY), YEL, 2.6, 3.3, 4, 5)
for n, s in (("L", -1), ("R", 1)):
    x, b = 0.6 * s, "Leg" + n
    t.seg(b, BLK, (x, 0.4, 2.3), (x, 0.4, 1.3), (0.8, 0.8), (0.5, 0.5))
    t.seg(b, LEG, (x, 0.4, 1.3), (x, 0.3, 0.25), (0.34, 0.34), (0.34, 0.34))
    for dx in (-0.3, 0.3):
        t.seg(b, LEG, (x, 0.3, 0.2), (x + dx, -0.6, 0.08), (0.24, 0.18), (0.08, 0.08))
    t.seg(b, LEG, (x, 0.3, 0.2), (x, 1.0, 0.08), (0.24, 0.18), (0.08, 0.08))
f = t.fit(length=10)
ob, arm = t.build()
# its own stance (Nov 11): perched upright, the great bill carried level, tail cocked
from mathutils import Euler, Matrix
PITCH = -30
_r = Matrix.Rotation(math.radians(-PITCH * 0.75), 3, "X") @ Euler([math.radians(a) for a in (-32, 74, 0)], "XYZ").to_matrix()
FOLD = [tuple(math.degrees(a) for a in _r.to_euler("XYZ")), (0, 6, 0)]
STAND = {"Body": (PITCH, 0, 0), "Neck": (12, 0, 0), "Head": (18, 0, 0), "Tail": (36, 0, 0)}
def stand(d):
    for k, v in STAND.items():
        o = tuple(d.get(k, (0, 0, 0)))
        d[k] = tuple(o[i] + v[i] for i in range(3)) + o[3:]
    return d
def idle(u):       # wings folded; it turns the great bill one way, then the other
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Neck": (S(2, u, 0.5), 0, 0), "Head": (S(4, u, 1.5), S(30, u), S(8, u, 0.6)), "Tail": (S(6, u, 1, 2), 0, 0)}
    return fill(stand(flap(d, "", FOLD)), t)
def walk(u):       # two-footed hops
    hop = bend(1, u, 0, 2)
    d = {"Root": (0, 0, 0, 0.35 * f * hop), "Body": (-6 * hop, 0, 0, 0), "Head": (8 * hop, 0, 0), "LegL": (20 * hop, 0, 0), "LegR": (20 * hop, 0, 0), "Tail": (-12 * hop, 0, 0)}
    return fill(stand(flap(d, "", [(FOLD[0][0] + 10 * hop, FOLD[0][1], FOLD[0][2]), (0, 6, 0)])), t)
def hover(u):
    d = {"Root": (0, 0, 0, 5 * f + S(0.3 * f, u, 1.9)), "Body": (-12 + S(2, u, 1.2), 0, 0, 0), "Head": (10 + S(2, u, 2.4), 0, 0), "Tail": (S(7, u, 1.5), 0, 0),
         "LegL": (46 + S(5, u, 2), 0, 0), "LegR": (46 + S(5, u, 2.4), 0, 0)}
    return fill(flap(d, "", [S(36, u), S(28, u, 0.7)]), t)
def greet(u):      # the bill clatter: head thrown back, the bill clacking fast, then a deep nod
    e = envelope(u, 2.2)
    d = {"Body": (-8 * e, 0, 0, 0), "Neck": (-18 * e, 0, 0), "Head": (-30 * e + e * S(5, u, 0, 8), 0, e * S(6, u, 0, 2)), "Jaw": (e * bend(26, u, 0, 9), 0, 0), "Tail": (e * S(10, u, 0, 4), 0, 0)}
    return fill(stand(flap(d, "", [(FOLD[0][0] + 14 * e, FOLD[0][1] - 12 * e, FOLD[0][2] + 8 * e), (0, 6, 0)])), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet, 1)
takeoff_land(arm, idle, hover)
result = report(ob)
