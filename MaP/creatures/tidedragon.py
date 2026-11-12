"""Tide Dragon (Mythic, Coral Reef, a flier; 29 studs nose to tail). Toy style. A winged sea dragon coloured
like a koi, so it blazes against the blue reef: a long pearl-white body in eight segments with
vermilion patches, gold belly plates, a sail of fins down its spine, coral-pink branching antlers,
two long gold whiskers, great fin-wings on the second segment, paddle fins further back and a tail fan.
It swims through the air. Signature: it rears up tall, sail and fins flared, whiskers lashing, and roars."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

PEARL = mat("TdPearl", (0.99, 0.97, 0.92), emit=0.1); VERM = mat("TdVermilion", (1.0, 0.28, 0.08), emit=0.1); VERMD = mat("TdVermilionDark", (0.70, 0.13, 0.04))
GOLD = mat("TdGold", (1.0, 0.74, 0.10), emit=0.1); FINL = mat("TdFinLight", (1.0, 0.70, 0.32)); CORALP = mat("TdCoralPink", (1.0, 0.42, 0.56)); FANG = mat("TdFang", (0.98, 0.96, 0.90))
N = 8
P = [(0, -3.0 + 2.6 * i, 6.0 + 0.6 * math.sin(0.8 * i)) for i in range(N + 1)]
W = (2.4, 3.0, 3.2, 3.0, 2.6, 2.1, 1.6, 1.1, 0.7)
KOI = (PEARL, VERM, PEARL, PEARL, VERM, PEARL, VERM, PEARL)
t = Toy("TideDragon")
t.bone("Root", (0, 0, 0))
last = chain(t, "Seg", P, W, KOI, "Root")
t.bone("Head", P[0], "Seg1"); t.bone("Jaw", (0, -3.8, 5.3), "Head"); t.bone("Tail", P[-1], last)
for n, s in (("L", -1), ("R", 1)):
    t.bone("Whisk" + n, (0.9 * s, -6.6, 5.7), "Head"); t.bone("Fin" + n, (1.2 * s, P[4][1] + 1.0, P[4][2] - 0.6), "Seg5")
SH = (1.7, -0.2, 6.7)
wing_bones(t, SH, [6.0], parent="Seg2")
for i in range(N):                                                    # gold belly plates and the sail
    a, b = P[i], P[i + 1]
    w = (W[i] + W[i + 1]) / 2
    t.seg(f"Seg{i+1}", GOLD, (0, a[1] + 0.15, a[2] - W[i] / 2 - 0.05), (0, b[1] - 0.15, b[2] - W[i + 1] / 2 - 0.05), (W[i] * 0.62, 0.45), (W[i + 1] * 0.62, 0.45))
    petal(t, f"Seg{i+1}", VERM if i % 2 == 0 else GOLD, GOLD if i % 2 == 0 else VERM, (0, a[1] + 0.5, (a[2] + b[2]) / 2 + w / 2 - 0.15), (0, 0.45, 0.89), 3.6 - 0.26 * i, 2.3 - 0.1 * i, 0.24, hint=(1, 0, 0))
core(t, "Seg1", (0, -1.7, 6.0 - 1.35 - 0.3), 0.6, "mythic", "down")
# head: pearl skull, vermilion snout, jaw with fangs, branching coral antlers, cheek fins, whiskers
t.seg("Head", PEARL, (0, -3.0, 6.35), (0, -5.2, 6.15), (3.0, 2.5), (2.4, 1.9))
t.seg("Head", VERM, (0, -5.2, 6.15), (0, -7.1, 5.9), (2.2, 1.6), (1.6, 1.0))
t.seg("Jaw", PEARL, (0, -3.8, 5.15), (0, -6.9, 5.2), (2.1, 0.6), (1.4, 0.4))
for s in (-1, 1):
    t.seg("Head", FANG, (0.65 * s, -6.7, 5.6), (0.65 * s, -6.75, 4.9), (0.3, 0.3), (0.06, 0.06))
    A = [(0.9 * s, -3.6, 7.5), (1.5 * s, -2.6, 9.0), (1.3 * s, -1.6, 10.4)]
    t.seg("Head", CORALP, A[0], A[1], (0.6, 0.6), (0.45, 0.45))
    t.seg("Head", CORALP, A[1], A[2], (0.45, 0.45), (0.12, 0.12))
    t.seg("Head", CORALP, A[1], (2.6 * s, -2.2, 9.9), (0.4, 0.4), (0.1, 0.1))
    t.seg("Head", CORALP, (1.2 * s, -3.1, 8.2), (1.0 * s, -4.3, 9.0), (0.36, 0.36), (0.1, 0.1))
    petal(t, "Head", VERM, GOLD, (1.4 * s, -3.8, 6.2), (0.75 * s, 0.6, -0.25), 3.0, 1.7, 0.2, hint=(0, 0, 1))
    Wk = [(0.9 * s, -6.6, 5.7), (1.9 * s, -7.4, 5.0), (2.5 * s, -6.6, 3.9), (2.4 * s, -5.2, 3.2)]
    for i, w in enumerate((0.3, 0.24, 0.18)):
        t.seg("Whisk" + ("L" if s < 0 else "R"), GOLD, Wk[i], Wk[i + 1], (w, w), (w * 0.8 if i < 2 else 0.06, w * 0.8 if i < 2 else 0.06))
    fb = "Fin" + ("L" if s < 0 else "R")                               # paddle fins further back
    for j, (dy, L) in enumerate(((0, 3.2), (0.9, 2.6))):
        petal(t, fb, VERM if j == 0 else FINL, GOLD, (1.2 * s, P[4][1] + 1.0 + dy, P[4][2] - 0.6), (0.8 * s, 0.5, -0.33), L, 1.6, 0.2)
eye(t, "Head", 1.32, -4.9, 6.65, 1.1, VERMD, "mythic")
for i, a in enumerate((-44, -22, 0, 22, 44)):                         # the tail fan
    r = math.radians(a)
    e = P[-1]
    petal(t, "Tail", VERM if i % 2 == 0 else FINL, GOLD, (0.3 * math.sin(r), e[1] - 0.2, e[2]), (math.sin(r), math.cos(r), 0.05), 5.4 - abs(a) / 44 * 1.2, 2.0, 0.24)
membrane_wings(t, SH, 6.0, 11.0, VERMD, VERM, FINL, GOLD, Lin=5.6, Lout=6.6, win=2.7, wout=2.4, nin=3, nout=5)
f = t.fit(length=29)
ob, arm = t.build()
def wave(d, u, a, k=1, side=0.5):
    for i in range(N):
        d[f"Seg{i+1}"] = (S(a * (0.6 if i == 0 else 1), u, 0.8 * i, k), S(a * side, u, 0.8 * i + 1.5, k), 0)
    d["Head"] = (-d["Seg1"][0], -d["Seg1"][1], 0)
    return d
def extras(d, u, a, k=1):
    d["WhiskL"] = (S(a, u, 1, k), S(a * 0.8, u, 2, k), 0); d["WhiskR"] = (S(a, u, 1.5, k), S(-a * 0.8, u, 2, k), 0)
    d["FinL"] = (S(a, u, 3, k), 0, S(-a * 1.4, u, 3.5, k)); d["FinR"] = (S(a, u, 3, k), 0, S(a * 1.4, u, 3.5, k))
    d["Tail"] = (S(a * 0.8, u, 6.2, k), S(a, u, 5, k), 0)
    return d
def hover(u):      # hanging in the air, the long body rippling from head to tail
    d = {"Root": (0, 0, 0, S(0.4 * f, u, 1.9))}
    wave(d, u, 8)
    d["Head"] = (d["Head"][0] + S(3, u, 2), d["Head"][1] + S(8, u), 0)
    return fill(extras(flap(d, "", [S(32, u), S(26, u, 0.7)]), u, 9), t)
def flight(u):     # swimming forward: a deeper, faster wave, fin-wings held wide with a burst of strokes
    e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 2
    d = {"Root": (0, 0, 0, S(0.5 * f, u, 0.5, 2)), "Jaw": (bend(10, u, 0.3), 0, 0)}
    wave(d, u, 12, 2, 0.35)
    return fill(extras(flap(d, "", [-4 + S(4, u) + e * S(26, u, 0, 4), -3 + e * S(20, u, 0.7, 4)]), u, 10, 2), t)
def signature(u):  # the reveal: it rears up tall, fins flared, whiskers lashing, and roars
    e = envelope(u)
    d = {"Root": (0, 0, 0, 3.6 * f * e), "Jaw": (36 * e, 0, 0)}
    wave(d, u, 8 * (1 - e) + 3 * e, 2)
    cob = (-36, -30, -16, 6, 26, 30, 22, 14)
    for i in range(N):
        d[f"Seg{i+1}"] = (d[f"Seg{i+1}"][0] + cob[i] * e, d[f"Seg{i+1}"][1], 0)
    d["Head"] = (32 * e + e * S(4, u, 0, 4), e * S(10, u, 0, 2), 0)
    return fill(extras(flap(d, "", [22 * e + S(20, u, 0, 3), 26 * e + S(16, u, 0.7, 3)]), u, 9 + 14 * e, 3), t)
clip(arm, "Hover", 30, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
