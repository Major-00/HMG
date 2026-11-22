"""Frost Dragon (Legendary, Tundra, a hybrid; 22 studs nose to tail). Toy style, the beast plan. Heavy
and four-legged, so it never reads as the lean two-legged Ice Wyvern. Bright glacier blue with a
white belly (it must stand out on snow), violet wing membranes, and a crown of ice: five crystal
horns on their own bone, crystals down the spine and on the shoulders, and a crystal mace on the tail.
Signature: it rears and roars, wings wide, crown shaking, the mace swinging up."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BLUE = mat("FdBlue", (0.06, 0.38, 0.92)); BLUED = mat("FdBlueDark", (0.03, 0.18, 0.55)); BLUEL = mat("FdBlueLight", (0.28, 0.62, 1.0)); BELLY = mat("FdBelly", (0.95, 0.97, 1.0))
VIO = mat("FdViolet", (0.42, 0.24, 0.95)); VIOL = mat("FdVioletLight", (0.66, 0.50, 1.0)); CLAW = mat("FdClaw", (0.95, 0.97, 1.0))
t = Toy("FrostDragon")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 3.0, 4.6), "Root")
NP = [(0, -2.9, 6.0), (0, -3.8, 7.2), (0, -4.5, 8.3), (0, -5.0, 9.2)]
last = chain(t, "Neck", NP, (2.5, 2.1, 1.8, 1.7), (BLUE, BLUEL, BLUE), "Body")
HP, K = NP[-1], 1.35
h = lambda p: (p[0] * K, HP[1] + (p[1] - HP[1]) * K, HP[2] + (p[2] - HP[2]) * K)
def hseg(b, m, p0, p1, s0, s1=None, hint=None):
    t.seg(b, m, h(p0), h(p1), (s0[0] * K, s0[1] * K), (s1[0] * K, s1[1] * K) if s1 else None, hint)
t.bone("Head", HP, last); t.bone("Jaw", h((0, -5.4, 8.7)), "Head"); t.bone("Crown", h((0, -4.6, 10.2)), "Head")
SH = (1.8, -1.6, 6.9)
wing_bones(t, SH, [7.0])
TP = [(0, 3.4, 4.8), (0, 5.2, 4.2), (0, 7.0, 3.6), (0, 8.8, 3.4), (0, 10.4, 3.7), (0, 11.8, 4.1)]
lastT = chain(t, "Tail", TP, (2.4, 1.9, 1.5, 1.15, 0.9, 0.75), (BLUE, BLUEL, BLUE, BLUEL, BLUE), "Body")
# body: a heavy barrel, deep chest, big haunches, white belly plates
t.seg("Body", BLUE, (0, -2.8, 4.9), (0, 3.4, 4.7), (3.7, 3.5), (3.2, 3.0))
t.seg("Body", BLUE, (0, -3.4, 5.1), (0, -2.2, 4.9), (2.7, 3.0), (3.8, 3.9))
t.seg("Body", BLUEL, (0, 1.5, 4.9), (0, 3.7, 4.6), (3.95, 3.3), (3.3, 2.7))
for i, y in enumerate((-2.7, -1.25, 0.2, 1.65)):
    t.seg("Body", BELLY, (0, y, 3.1), (0, y + 1.5, 3.1), (2.7 - 0.12 * i, 0.5), (2.5 - 0.12 * i, 0.5))
core(t, "Body", (0, -3.42, 5.3), 0.55, "legendary")
for i, y in enumerate((-2.2, -0.9, 0.4, 1.7, 2.9)):                   # crystals down the spine, tallest over the shoulders
    shard(t, "Body", CRY, CRYL, (0, y, 6.5 - 0.06 * i), (0, 0.45, 0.89), 2.4 - 0.3 * i, 0.75 - 0.06 * i)
for s in (-1, 1):                                                     # a cluster on each shoulder
    for j, (dy, L) in enumerate(((-0.5, 1.9), (0.3, 1.5), (0.9, 1.1))):
        shard(t, "Body", CRY, CRYL, (1.8 * s, -2.2 + dy, 6.1), (0.62 * s, 0.25 * (j - 1), 0.75), L, 0.55)
# head: a broad skull, a square snout, white jaw, fangs, cheek fins; the crown of five crystal horns
hseg("Head", BLUE, (0, -4.6, 9.6), (0, -6.2, 9.3), (2.1, 1.8), (1.7, 1.4))
hseg("Head", BLUEL, (0, -6.2, 9.3), (0, -7.6, 8.95), (1.6, 1.25), (1.3, 0.95))
hseg("Jaw", BELLY, (0, -5.6, 8.55), (0, -7.4, 8.35), (1.4, 0.45), (1.1, 0.35))
for s in (-1, 1):
    hseg("Head", CLAW, (0.6 * s, -7.0, 8.8), (0.6 * s, -7.05, 8.3), (0.26, 0.26), (0.06, 0.06))
    p0 = h((1.0 * s, -5.0, 9.2))
    petal(t, "Head", VIO, VIOL, p0, (0.7 * s, 0.6, -0.35), 2.6, 1.5, 0.18, hint=(0, 0, 1))
    shard(t, "Jaw", CRY, CRYL, h((0.4 * s, -6.6, 8.3)), (0.1 * s, 0.3, -0.95), 1.1, 0.4)
ey = h((0, -5.6, 9.8))
eye(t, "Head", 0.98 * K, ey[1], ey[2], 0.9 * K, BLUED, "legendary")
for i, (x, L, w, up) in enumerate(((-1.0, 4.4, 0.85, 0.42), (-0.5, 3.4, 0.7, 0.75), (0, 3.9, 0.8, 0.95), (0.5, 3.4, 0.7, 0.75), (1.0, 4.4, 0.85, 0.42))):
    shard(t, "Crown", CRY, CRYL, h((x * 0.8, -4.7, 10.3 - abs(x) * 0.35)), (x * 0.45, 0.85, up), L, w)
# legs: thick, with white claws
for name, parent, x, y in (("LegFL", "Body", -1.5, -2.4), ("LegFR", "Body", 1.5, -2.4), ("LegBL", "Root", -1.55, 2.8), ("LegBR", "Root", 1.55, 2.8)):
    ky = y - 0.1 if y < 0 else y + 0.4
    b2 = leg2(t, name, parent, (x, y, 4.1), (x, ky, 2.0), (x, y, 0.5), (1.75, 1.2, 1.1), BLUE, BLUED)
    t.box(b2, BLUED, (x, y - 0.3, 0.3), (1.5, 1.8, 0.6))
    for dx in (-0.4, 0, 0.4):
        t.seg(b2, CLAW, (x + dx, y - 1.15, 0.4), (x + dx * 1.2, y - 1.8, 0.06), (0.32, 0.3), (0.06, 0.06))
# tail: crystals along the top, and the mace: four crystals round its tip
for i in (1, 2, 3):
    p = TP[i]
    shard(t, f"Tail{i+1}", CRY, CRYL, (0, p[1] + 0.3, p[2] + 0.6 - 0.1 * i), (0, 0.5, 0.86), 1.7 - 0.25 * i, 0.55 - 0.05 * i)
tip = TP[-1]
for d in ((0.75, 0.55, 0.3), (-0.75, 0.55, 0.3), (0, 0.6, 0.85), (0, 0.6, -0.75), (0, 1, 0.05)):
    shard(t, lastT, CRY, CRYL, (tip[0], tip[1] - 0.2, tip[2]), d, 2.3, 0.7)
membrane_wings(t, SH, 7.0, 13.0, BLUED, VIO, VIOL, BELLY, claw=CLAW, Lin=6.4, Lout=7.2, win=2.7, wout=2.4, nin=3, nout=5)
f = t.fit(length=22)
ob, arm = t.build()
def idle(u):       # wings raised, slow heavy breathing; the crown glints as the head turns, the mace sways
    d = {"Body": (S(0.6, u), 0, 0, S(0.07 * f, u)), "Crown": (S(3, u, 1.2), 0, S(3, u, 0, 2)), "Head": (S(2.5, u, 1.0), S(9, u, 1.6), 0), "Jaw": (bend(8, u, 2), 0, 0)}
    flap(d, "", [(0, 12, 50 + S(3, u, 0.8)), (0, 5, -24 + S(3, u, 1.4))])
    return fill(sway(sway(d, "Tail", 5, u, 7, 1, 0.4), "Neck", 3, u, 2.5), t)
def walk(u):
    A = 15
    d = {"Body": (S(1.2, u, 0, 2), 0, S(2, u), S(0.14 * f, u, 0.5, 2)), "Crown": (S(4, u, 1.4, 2), 0, 0), "Head": (S(3, u, 1.4, 2), 0, S(1.5, u, 0.8)),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(24, u, 1.2), 0, 0), "LegFR2": (bend(-24, u, 1.2), 0, 0), "LegBR2": (bend(20, u, 1.5), 0, 0), "LegBL2": (bend(-20, u, 1.5), 0, 0)}
    flap(d, "", [(0, 26, 60 + S(4, u, 0.5, 2)), (0, 8, -50 + S(4, u, 1.1, 2))])
    return fill(sway(sway(d, "Tail", 5, u, 10, 2, 0.4), "Neck", 3, u, 2.5, 2, 1.0), t)
def hover(u):
    d = {"Root": (0, 0, 0, 6 * f + S(0.4 * f, u, 1.9)), "Body": (-10 + S(2, u, 1.2), 0, 0, 0), "Crown": (S(5, u, 2.2), 0, 0), "Head": (6 + S(2.5, u, 2.4), 0, 0),
         "LegFL": (30 + S(5, u, 2.0), 0, 0), "LegFR": (30 + S(5, u, 2.3), 0, 0), "LegFL2": (34, 0, 0), "LegFR2": (34, 0, 0),
         "LegBL": (-30 + S(5, u, 2.0), 0, 0), "LegBR": (-30 + S(5, u, 2.4), 0, 0), "LegBL2": (38, 0, 0), "LegBR2": (38, 0, 0)}
    flap(d, "", [S(36, u), S(28, u, 0.7)])
    return fill(sway(d, "Tail", 5, u, 7, 1, 0.5), t)
def signature(u):  # the reveal: it rears and roars, wings wide and beating, the crown shaking, the mace swinging up
    e = envelope(u)
    d = {"Body": (-32 * e, 0, 0, 0), "Neck1": (8 * e, 0, 0), "Neck2": (6 * e, 0, 0), "Crown": (-10 * e + e * S(6, u, 0, 6), 0, e * S(6, u, 0, 4)),
         "Head": (-12 * e + e * S(3, u, 0, 4), 0, 0), "Jaw": (34 * e, 0, 0),
         "LegFL": (-36 * e + e * S(12, u, 0, 3), 0, 0), "LegFR": (-28 * e + e * S(-12, u, 0, 3), 0, 0), "LegFL2": (e * (26 + S(12, u, 0.8, 3)), 0, 0), "LegFR2": (e * (26 - S(12, u, 0.8, 3)), 0, 0),
         "LegBL2": (-10 * e, 0, 0), "LegBR2": (-10 * e, 0, 0)}
    flap(d, "", [(0, 12 - 12 * e, 50 - 26 * e + e * S(12, u, 0, 3)), (0, 5 - 5 * e, -24 + 30 * e + e * S(9, u, 0.7, 3))])
    for i in range(5):
        d[f"Tail{i+1}"] = (14 * e + S(3, u, 0.6 * i, 2), 0, S(6 + 8 * e, u, 0.4 + 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
