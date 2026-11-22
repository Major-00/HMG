"""Frost Roc (Epic, Tundra, a hybrid; 17 studs nose to tail). Toy style, the bird plan. A giant raptor
standing upright on heavy legs: deep teal with a lighter head, a gold hooked beak and gold feet, and
ice for its crest (five long crystals on their own bone), with an ice band on every long feather.
It folds its wings down its flanks to stand. Signature: it mantles, wings arched wide, crest flaring, screaming."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

TEAL = mat("FrTeal", (0.02, 0.24, 0.32)); TEALD = mat("FrTealDark", (0.01, 0.11, 0.17)); TEALL = mat("FrTealLight", (0.05, 0.46, 0.55)); ICEW = mat("FrIce", (0.74, 0.90, 1.0))
GOLD = mat("FrGold", (1.0, 0.70, 0.06)); CLAW = mat("FrClaw", (0.05, 0.04, 0.06))
t = Toy("FrostRoc")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 1.2, 5.0), "Root"); t.bone("Neck", (0, -1.9, 6.7), "Body"); t.bone("Head", (0, -2.6, 8.0), "Neck")
t.bone("Jaw", (0, -4.2, 8.05), "Head"); t.bone("Crest", (0, -2.8, 9.3), "Head"); t.bone("Tail", (0, 2.8, 4.5), "Body")
SH = (1.6, -1.2, 7.0)
wing_bones(t, SH, [4.8, 7.8])
t.seg("Body", TEAL, (0, -2.2, 6.3), (0, 2.9, 4.4), (3.4, 3.4), (2.2, 2.0))
t.seg("Body", TEAL, (0, -2.9, 6.4), (0, -1.6, 6.0), (2.4, 2.8), (3.5, 3.6))
core(t, "Body", (0, -2.93, 6.75), 0.55, "epic")
for i, x in enumerate((-1.05, -0.35, 0.35, 1.05)):                    # breast feathers under the core
    t.seg("Body", ICEW if i % 2 else TEALL, (x, -2.95, 5.9), (x * 1.1, -2.5, 4.1 + abs(x) * 0.4), (0.7, 0.34), (0.12, 0.1))
t.seg("Neck", TEALL, (0, -1.9, 6.8), (0, -2.6, 8.0), (2.4, 2.4), (2.0, 2.0))
for i, a in enumerate((-80, -40, 0, 40, 80)):                         # the ruff
    r = math.radians(a)
    feather(t, "Neck", TEAL if i % 2 else TEALD, (1.1 * math.sin(r), -1.9 + 1.0 * math.cos(r), 7.6), (0.45 * math.sin(r), 0.45 * math.cos(r) + 0.2, -0.8), 2.3, 0.9, True, CRY)
t.seg("Head", TEALL, (0, -2.3, 8.4), (0, -4.2, 8.3), (2.3, 2.2), (1.8, 1.7))
t.seg("Head", GOLD, (0, -4.2, 8.3), (0, -5.4, 8.0), (1.1, 0.9), (0.7, 0.55))
t.seg("Head", GOLD, (0, -5.38, 8.02), (0, -5.58, 7.2), (0.65, 0.5), (0.15, 0.15))
t.seg("Jaw", GOLD, (0, -4.2, 7.82), (0, -5.1, 7.66), (0.85, 0.32), (0.45, 0.18))
eye(t, "Head", 1.0, -3.5, 8.72, 1.0, TEALD, "epic")
for i, a in enumerate((-56, -28, 0, 28, 56)):                         # the crest: five ice plumes
    r = math.radians(a)
    shard(t, "Crest", CRY, CRYL, (0.75 * math.sin(r), -2.9, 9.35 + 0.2 * math.cos(r)), (0.5 * math.sin(r), 0.62, 0.5 * math.cos(r) + 0.3), 3.6 - abs(a) / 56 * 1.0, 0.62)
for n, s in (("L", -1), ("R", 1)):
    x = 1.2 * s
    b2 = leg2(t, "Leg" + n, "Root", (x, 0.9, 4.7), (x, 0.3, 2.6), (x, 0.9, 0.65), (1.8, 1.05, 0.75), TEAL, GOLD)
    for j, dy in enumerate((-0.4, 0.5)):
        t.seg("Leg" + n, ICEW if j else TEALL, (x + 0.75 * s, 0.7 + dy, 4.0), (x + 0.95 * s, 0.6 + dy, 2.2), (0.9, 0.3), (0.12, 0.1), hint=(1, 0, 0))
    t.box(b2, GOLD, (x, 0.6, 0.36), (1.1, 1.3, 0.6))
    for dx in (-0.4, 0, 0.4):
        t.seg(b2, CLAW, (x + dx, 0.0, 0.5), (x + dx * 1.4, -0.85, 0.06), (0.34, 0.34), (0.06, 0.06))
    t.seg(b2, CLAW, (x, 1.25, 0.5), (x, 1.85, 0.06), (0.32, 0.32), (0.06, 0.06))
for i, a in enumerate((-28, -14, 0, 14, 28)):                         # the tail fan
    r = math.radians(a)
    feather(t, "Tail", TEAL if i % 2 else TEALD, (0.9 * math.sin(r), 2.7, 4.5), (math.sin(r) * 0.9, 0.9 * math.cos(r), -0.42), 5.0 - abs(a) / 28 * 0.8, 1.1, True, CRY, th=0.26)
wings(t, SH, [4.8, 7.8], 10.2, 3.6, (TEAL, TEAL, TEALD), TEALD, (TEALD, TEAL), (TEALD, TEAL), CRY, 3.6, 5.0, 4, 6, coverts=(TEALL, TEAL))
f = t.fit(height=13)       # an upright bird: sized by standing height, so its span stays near 28
ob, arm = t.build()
def idle(u):       # standing tall, wings folded down its flanks; the head snaps round to look, the crest lifts
    look = max(-1, min(1, S(1.8, u)))
    d = {"Body": (S(0.6, u), 0, 0, S(0.05 * f, u)), "Neck": (S(2, u, 0.5), 0, 0), "Head": (S(3, u, 1.0), 26 * look, 0), "Crest": (S(5, u, 0, 2), 0, S(3, u, 0, 3)), "Tail": (S(3, u, 1), 0, S(3, u))}
    return fill(flap(d, "", [(0, 60, -50 + S(3, u, 0.8)), (0, 10, 0), (0, 10, 0)]), t)
def walk(u):       # a heavy stalk
    d = {"Body": (S(2, u, 0, 2), 0, S(3, u), S(0.1 * f, u, 0.5, 2)), "Neck": (S(6, u, 0, 2), 0, 0), "Head": (S(-6, u, 0.3, 2), 0, 0), "Crest": (S(7, u, 1, 2), 0, 0), "Tail": (S(4, u, 1, 2), 0, S(4, u)),
         "LegL": (S(20, u), 0, 0), "LegR": (S(-20, u), 0, 0), "LegL2": (bend(26, u, 1.2), 0, 0), "LegR2": (bend(-26, u, 1.2), 0, 0)}
    return fill(flap(d, "", [(0, 60, -50), (0, 10, 0), (0, 10, 0)]), t)
def hover(u):
    d = {"Root": (0, 0, 0, 6 * f + S(0.4 * f, u, 1.9)), "Body": (-10 + S(2, u, 1.2), 0, 0, 0), "Head": (10 + S(2.5, u, 2.4), 0, 0), "Crest": (S(5, u, 0, 2), 0, 0), "Tail": (S(7, u, 1.5), 0, 0),
         "LegL": (30 + S(5, u, 2.0), 0, 0), "LegR": (30 + S(5, u, 2.3), 0, 0), "LegL2": (-34, 0, 0), "LegR2": (-34, 0, 0)}
    return fill(flap(d, "", [S(36, u), S(24, u, 0.7), S(18, u, 1.4)]), t)
def signature(u):  # the reveal: it mantles, wings arched wide and shaking, crest flaring, beak open in a scream
    e = envelope(u)
    d = {"Body": (-16 * e, 0, 0, 0.1 * f * e), "Neck": (-10 * e, 0, 0), "Head": (-14 * e + e * S(4, u, 0, 5), 0, 0), "Jaw": (32 * e, 0, 0), "Crest": (-20 * e + e * S(6, u, 0, 6), 0, e * S(5, u, 0, 4)),
         "Tail": (14 * e, 0, e * S(6, u, 0, 3)), "LegL2": (e * bend(18, u, 0, 3), 0, 0), "LegR2": (e * bend(18, u, math.pi, 3), 0, 0)}
    return fill(flap(d, "", [(0, 60 * (1 - e) - 14 * e, -50 * (1 - e) + 30 * e + e * S(8, u, 0, 4)), (0, 10 * (1 - e), -e * (14 - S(6, u, 0.7, 4))), (0, 10 * (1 - e), -e * (20 - S(6, u, 1.4, 4)))]), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
