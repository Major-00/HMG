"""Ruin Gargoyle (Epic, Jungle Ruins, a hybrid; 18 studs nose to tail). Toy style, the beast plan. A living
creature of carved sandstone: hunched, with huge forearms it knuckle-walks on, a heavy underbite jaw
with tusks, swept horns, stone-slab wings and a spade tail, cut with glowing amber glyphs.
It holds as still as a statue, then moves all at once. Signature: it wakes, rears, beats its chest and roars."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

STONE = mat("GaStone", (0.74, 0.60, 0.38)); STONED = mat("GaStoneDark", (0.42, 0.31, 0.18)); STONEL = mat("GaStoneLight", (0.92, 0.82, 0.60))
GLYPH = mat("GaGlyph", (1.0, 0.52, 0.04), studs=False, emit=1.3); CLAW = mat("GaClaw", (0.22, 0.16, 0.10))
t = Toy("RuinGargoyle")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.0, 3.4), "Root"); t.bone("Head", (0, -2.4, 6.2), "Body"); t.bone("Jaw", (0, -2.8, 5.7), "Head")
SH = (1.7, -0.6, 6.3)
wing_bones(t, SH, [4.8])
TP = [(0, 2.6, 3.0), (0, 4.2, 2.2), (0, 5.8, 1.6), (0, 7.2, 1.5), (0, 8.4, 1.9)]
lastT = chain(t, "Tail", TP, (1.5, 1.2, 0.95, 0.75, 0.6), STONE, "Body")
# torso: low hips rising to wide shoulders; a carved chest plate; the orb core
t.seg("Body", STONE, (0, 2.5, 3.2), (0, -2.0, 5.6), (3.0, 2.8), (4.4, 3.4))
t.seg("Body", STONEL, (0, -3.0, 6.0), (0, -2.1, 4.1), (3.2, 0.6), (2.3, 0.5))
core(t, "Body", (0, -2.95, 5.2), 0.55, "epic")
for i, (y, z) in enumerate(((-1.0, 6.75), (0.0, 6.2), (1.0, 5.65), (2.0, 5.1))):             # glyphs down the spine
    t.box("Body", GLYPH, (0, y, z), (1.2 - 0.15 * i, 0.5, 0.14))
# head: a blocky skull, a brow ridge, a heavy underbite jaw with tusks, swept horns, pointed ears
t.seg("Head", STONE, (0, -2.0, 6.7), (0, -4.0, 6.5), (2.9, 2.4), (2.5, 2.0))
t.box("Head", STONED, (0, -3.85, 7.45), (2.7, 0.7, 0.5))
t.seg("Jaw", STONEL, (0, -2.6, 5.45), (0, -4.4, 5.5), (2.5, 0.85), (2.1, 0.75))
for s in (-1, 1):
    t.seg("Jaw", STONEL, (0.8 * s, -4.2, 5.8), (0.85 * s, -4.3, 6.7), (0.4, 0.4), (0.08, 0.08))     # tusks
    H = [(1.0 * s, -2.6, 7.7), (1.7 * s, -1.6, 8.5), (1.9 * s, -0.4, 8.6), (1.6 * s, 0.4, 8.0)]
    for i, w in enumerate((0.8, 0.62, 0.45)):
        t.seg("Head", STONED, H[i], H[i + 1], (w, w), (w * 0.78 if i < 2 else 0.1, w * 0.78 if i < 2 else 0.1))
    t.seg("Head", STONE, (1.4 * s, -2.4, 6.9), (2.4 * s, -1.6, 7.4), (0.8, 0.3), (0.1, 0.1), hint=(0, 0, 1))
    t.box("Head", GLYPH, (1.46 * s, -2.9, 6.3), (0.12, 0.9, 0.2))                               # a cheek glyph
eye(t, "Head", 1.26, -3.55, 6.9, 0.9, STONED, "epic")
# arms: huge forearms and fists it stands on; three glowing bars on each upper arm
for n, s in (("L", -1), ("R", 1)):
    b2 = leg2(t, "Arm" + n, "Body", (2.4 * s, -1.9, 5.6), (2.7 * s, -2.6, 3.1), (2.6 * s, -3.2, 0.9), (1.5, 1.3, 1.7), STONE, STONEL)
    t.box(b2, STONED, (2.6 * s, -3.4, 0.5), (1.9, 2.0, 1.0))
    for dx in (-0.55, 0, 0.55):
        t.seg(b2, CLAW, (2.6 * s + dx, -4.3, 0.55), (2.6 * s + dx * 1.1, -5.0, 0.08), (0.42, 0.4), (0.08, 0.08))
    for j in range(3):
        t.box("Arm" + n, GLYPH, (3.22 * s, -2.1 - 0.12 * j, 4.9 - 0.5 * j), (0.12, 0.8, 0.16))
    b2 = leg2(t, "Leg" + n, "Root", (1.5 * s, 2.2, 3.0), (1.7 * s, 1.0, 1.75), (1.6 * s, 2.0, 0.55), (1.8, 1.15, 1.0), STONE, STONED)
    t.box(b2, STONED, (1.6 * s, 1.6, 0.3), (1.4, 1.9, 0.6))
    for dx in (-0.4, 0.4):
        t.seg(b2, CLAW, (1.6 * s + dx, 0.75, 0.4), (1.6 * s + dx * 1.2, 0.15, 0.06), (0.36, 0.34), (0.06, 0.06))
t.seg(lastT, STONED, (0, 8.2, 1.9), (0, 9.7, 2.35), (1.7, 0.5), (0.1, 0.1))                    # the spade
membrane_wings(t, SH, 4.8, 8.6, STONED, STONE, STONEL, STONED, claw=CLAW, Lin=4.2, Lout=4.6, win=2.3, wout=2.1, nin=2, nout=4)
f = t.fit(length=18)
ob, arm = t.build()
REST = [(0, 28, 44), (0, 10, -60)]
def idle(u):       # a statue: dead still, then one sharp look to the side, a shrug of the wings, and still again
    w = max(0.0, 1 - abs(u - 0.5) / 0.16)
    w = w * w * (3 - 2 * w)
    d = {"Head": (-4 * w, 46 * w * (1 if u < 0.5 else 1), 0), "Jaw": (10 * w, 0, 0)}
    flap(d, "", [(0, 28, 44 + 10 * w), (0, 10, -60 + 14 * w)])
    for i in range(4):
        d[f"Tail{i+1}"] = (0, 0, 10 * w * math.sin(1.2 * i))
    return fill(d, t)
def walk(u):       # the knuckle walk: a fist and the opposite foot swing together, shoulders rolling
    A = 16
    d = {"Body": (S(1.5, u, 0, 2), S(4, u), S(4, u), S(0.12 * f, u, 0.5, 2)), "Head": (S(3, u, 1.4, 2), S(-5, u), 0),
         "ArmL": (S(A, u), 0, 0), "LegR": (S(A, u, 0.3), 0, 0), "ArmR": (S(-A, u), 0, 0), "LegL": (S(-A, u, 0.3), 0, 0),
         "ArmL2": (bend(22, u, 1.2), 0, 0), "ArmR2": (bend(-22, u, 1.2), 0, 0), "LegR2": (bend(20, u, 1.5), 0, 0), "LegL2": (bend(-20, u, 1.5), 0, 0)}
    flap(d, "", [(0, 28, 44 + S(3, u, 0.5, 2)), (0, 10, -60 + S(3, u, 1.1, 2))])
    return fill(sway(d, "Tail", 4, u, 9, 2, 0.4), t)
def hover(u):      # heavy, labouring beats; the fists hang
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.5 * f, u, 1.9)), "Body": (-14 + S(3, u, 1.2), 0, 0, 0), "Head": (12 + S(3, u, 2.4), 0, 0),
         "ArmL": (14 + S(6, u, 2.0), 0, 0), "ArmR": (14 + S(6, u, 2.3), 0, 0), "ArmL2": (-20, 0, 0), "ArmR2": (-20, 0, 0),
         "LegL": (26 + S(5, u, 2.0), 0, 0), "LegR": (26 + S(5, u, 2.4), 0, 0), "LegL2": (-30, 0, 0), "LegR2": (-30, 0, 0)}
    flap(d, "", [S(38, u), S(30, u, 0.7)])
    return fill(sway(d, "Tail", 4, u, 8, 1, 0.5), t)
def signature(u):  # the reveal: the statue wakes, rears up, beats its chest with both fists and roars, wings wide
    e = envelope(u)
    beat = e * bend(1, u, 0, 4)
    d = {"Body": (-34 * e, 0, 0, 0), "Head": (-8 * e + e * S(4, u, 0, 6), 0, 0), "Jaw": (32 * e, 0, 0),
         "ArmL": (-22 * e, 0, e * (-12 + 26 * beat)), "ArmR": (-22 * e, 0, e * (12 - 26 * (e * bend(1, u, math.pi, 4)))),
         "ArmL2": (e * (-70 + 24 * beat), 0, 0), "ArmR2": (e * (-70 + 24 * e * bend(1, u, math.pi, 4)), 0, 0), "LegL2": (-10 * e, 0, 0), "LegR2": (-10 * e, 0, 0)}
    flap(d, "", [(0, 28 - 28 * e, 44 - 24 * e + e * S(10, u, 0, 3)), (0, 10 - 10 * e, -60 + 66 * e + e * S(8, u, 0.7, 3))])
    for i in range(4):
        d[f"Tail{i+1}"] = (8 * e, 0, S(5 + 8 * e, u, 0.4 + 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
