"""Ice Wyvern (Rare, Tundra, a hybrid; 13 studs nose to tail). Toy style. Lean and low, with two legs
only: it walks on its hind legs and the wrists of its wings, which fold up above it like sails.
Dark violet-navy with bright cyan wing membranes and ice crystals for horns, spine and tail blade.
Its move is the wing crawl (its Walk); its greeting rears up and screeches with the wings thrown wide."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

NAVY = mat("IwNavy", (0.14, 0.10, 0.44)); NAVYD = mat("IwNavyDark", (0.06, 0.04, 0.22)); BELLY = mat("IwBelly", (0.70, 0.76, 1.0))
CYAN = mat("IwCyan", (0.05, 0.66, 0.95)); CYANL = mat("IwCyanLight", (0.30, 0.84, 1.0)); PALE = mat("IwPale", (0.82, 0.95, 1.0))
t = Toy("IceWyvern")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.0, 2.7), "Root")
NP = [(0, -2.0, 3.6), (0, -2.9, 4.6), (0, -3.7, 5.4), (0, -4.5, 5.9)]
last = chain(t, "Neck", NP, (1.5, 1.25, 1.1, 1.0), NAVY, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -4.9, 5.75), "Head")
SH = (1.2, -1.4, 3.6)
wing_bones(t, SH, [4.8])
TP = [(0, 2.4, 2.8), (0, 4.0, 2.5), (0, 5.5, 2.2), (0, 6.9, 2.1), (0, 8.1, 2.3), (0, 9.1, 2.6)]
lastT = chain(t, "Tail", TP, (1.7, 1.35, 1.05, 0.8, 0.6, 0.45), NAVY, "Body")
t.seg("Body", NAVY, (0, -1.8, 2.9), (0, 2.5, 2.75), (2.2, 2.2), (1.9, 1.8))
t.seg("Body", NAVY, (0, -2.4, 3.1), (0, -1.4, 2.9), (1.6, 1.8), (2.3, 2.4))
for i, y in enumerate((-1.7, -0.5, 0.7)):
    t.seg("Body", BELLY, (0, y, 1.78), (0, y + 1.2, 1.78), (1.6 - 0.1 * i, 0.4), (1.5 - 0.1 * i, 0.4))
core(t, "Body", (0, -2.42, 3.1), 0.36, "rare")
for i, y in enumerate((-1.2, 0.0, 1.2)):                              # crystals down the spine
    shard(t, "Body", CRY, CRYL, (0, y, 3.9), (0, 0.5, 0.86), 1.5 - 0.15 * i, 0.5)
t.seg("Head", NAVY, (0, -4.2, 6.15), (0, -5.5, 5.95), (1.5, 1.3), (1.1, 0.9))
t.seg("Head", NAVY, (0, -5.5, 5.95), (0, -6.5, 5.72), (1.0, 0.8), (0.6, 0.45))
t.seg("Jaw", BELLY, (0, -4.9, 5.6), (0, -6.3, 5.42), (0.9, 0.3), (0.5, 0.2))
for s in (-1, 1):
    shard(t, "Head", CRY, CRYL, (0.5 * s, -4.3, 6.6), (0.3 * s, 0.82, 0.5), 2.6, 0.5)                 # horns
    t.seg("Head", PALE, (0.36 * s, -6.1, 5.62), (0.36 * s, -6.12, 5.3), (0.16, 0.16), (0.04, 0.04))     # fangs
shard(t, "Head", CRY, CRYL, (0, -6.2, 6.0), (0, -0.4, 0.9), 0.9, 0.34)                              # nose spike
eye(t, "Head", 0.68, -4.95, 6.3, 0.62, NAVYD, "rare")
for n, s in (("L", -1), ("R", 1)):
    b2 = leg2(t, "Leg" + n, "Root", (1.1 * s, 1.6, 2.7), (1.1 * s, 1.1, 1.45), (1.1 * s, 1.7, 0.45), (1.25, 0.82, 0.7), NAVY, NAVYD)
    t.box(b2, NAVYD, (1.1 * s, 1.4, 0.26), (1.0, 1.4, 0.52))
    for dx in (-0.28, 0.28):
        t.seg(b2, PALE, (1.1 * s + dx, 0.75, 0.36), (1.1 * s + dx * 1.2, 0.2, 0.06), (0.28, 0.26), (0.06, 0.06))
for i in (1, 2, 3):
    p = TP[i]
    shard(t, f"Tail{i+1}", CRY, CRYL, (0, p[1] + 0.2, p[2] + 0.45 - 0.08 * i), (0, 0.55, 0.84), 1.2 - 0.18 * i, 0.4)
for dz in (0.75, -0.6):                                               # the tail blade
    shard(t, lastT, CRY, CRYL, (0, 8.9, 2.6), (0, 0.8, dz), 1.9, 0.5)
membrane_wings(t, SH, 4.8, 9.0, NAVYD, mat("IwCyanDeep", (0.03, 0.42, 0.88)), CYAN, CYANL, claw=PALE, Lin=3.6, Lout=5.2, win=2.0, wout=1.9, nin=2, nout=4)
f = t.fit(length=13)
ob, arm = t.build()
GY, GZ, GH = -22, -46, 126           # on the ground: the arm swung forward and down to the wrist, the hand folded up
def ground(d, sw=(0, 0), up=(0, 0), e=0.0):
    for n, s, i in (("R", 1, 0), ("L", -1, 1)):
        d[f"Wing{n}1"] = (0, s * (GY * (1 - e) + sw[i]), s * (GZ * (1 - e) + 22 * e + up[i]))
        d[f"Wing{n}2"] = (0, 0, s * (GH * (1 - e) - 8 * e))
    return d
def idle(u):       # crouched on its wrists, wings folded up like sails; the neck weaves, the tail sways
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.0), S(12, u, 1.6), 0), "Jaw": (bend(8, u, 2), 0, 0)}
    ground(d, up=(S(1.5, u, 0.8), S(1.5, u, 0.8)))
    return fill(sway(sway(d, "Tail", 5, u, 8, 1, 0.4), "Neck", 3, u, 3), t)
def walk(u):       # the wing crawl: a wrist reaches forward as the opposite leg steps
    d = {"Body": (S(1, u, 0, 2), S(4, u), S(3, u), S(0.06 * f, u, 0.5, 2)), "Head": (S(3, u, 1.4, 2), S(-6, u), 0),
         "LegL": (S(20, u), 0, 0), "LegR": (S(-20, u), 0, 0), "LegL2": (bend(24, u, 1.2), 0, 0), "LegR2": (bend(-24, u, 1.2), 0, 0)}
    ground(d, sw=(S(-15, u), S(15, u)), up=(bend(11, u, -1.2), bend(-11, u, -1.2)))
    return fill(sway(sway(d, "Tail", 5, u, 11, 1, 0.4), "Neck", 3, u, 2.5, 2, 1.0), t)
def hover(u):
    d = {"Root": (0, 0, 0, 5 * f + S(0.35 * f, u, 1.9)), "Body": (-10 + S(2, u, 1.2), 0, 0, 0), "Head": (6 + S(2.5, u, 2.4), 0, 0),
         "LegL": (44 + S(5, u, 2.0), 0, 0), "LegR": (44 + S(5, u, 2.4), 0, 0), "LegL2": (20, 0, 0), "LegR2": (20, 0, 0)}
    flap(d, "", [S(36, u), S(28, u, 0.7)])
    return fill(sway(d, "Tail", 5, u, 8, 1, 0.5), t)
def greet(u):      # it rears up on its hind legs and screeches, wings thrown wide and shaking
    e = envelope(u, 2.0)
    d = {"Body": (-40 * e, 0, 0, 0), "Neck1": (8 * e, 0, 0), "Neck2": (8 * e, 0, 0), "Head": (-6 * e + e * S(4, u, 0, 6), 0, 0), "Jaw": (34 * e, 0, 0), "LegL2": (-10 * e, 0, 0), "LegR2": (-10 * e, 0, 0)}
    ground(d, up=(e * S(8, u, 0, 5), e * S(8, u, 0, 5)), e=e)
    for i in range(5):
        d[f"Tail{i+1}"] = (6 * e + S(3, u, 0.6 * i, 2), 0, S(6 + 6 * e, u, 0.4 + 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Greet", 60, greet)
takeoff_land(arm, idle, hover)
result = report(ob)
