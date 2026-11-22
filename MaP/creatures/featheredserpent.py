"""Feathered Serpent (Legendary, Jungle Ruins, a flier; 23 studs nose to tail). Toy style. A long serpent in
eight segments that swims through the air in a travelling wave: deep teal scales, gold belly plates,
a ruff of red, gold and turquoise feathers round its head, a feather crest down its spine, red and gold
wings on the second segment, and a fan of long tail feathers.
Signature: it rears up like a cobra, ruff flared and shaking, wings high, jaws wide."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

TEAL = mat("FsTeal", (0.0, 0.40, 0.50)); TEALL = mat("FsTealLight", (0.04, 0.62, 0.68)); TEALD = mat("FsTealDark", (0.0, 0.18, 0.25)); GOLD = mat("FsGold", (1.0, 0.72, 0.08))
RED = mat("FsRed", (0.94, 0.10, 0.12)); REDD = mat("FsRedDark", (0.50, 0.04, 0.08)); TURQ = mat("FsTurquoise", (0.10, 0.88, 0.82)); FANG = mat("FsFang", (0.97, 0.95, 0.88))
N = 8
P = [(0, -3.0 + 2.2 * i, 6.0 + 0.5 * math.sin(0.9 * i)) for i in range(N + 1)]
W = (1.9, 2.25, 2.3, 2.1, 1.8, 1.5, 1.2, 0.9, 0.6)
t = Toy("FeatheredSerpent")
t.bone("Root", (0, 0, 0))
last = chain(t, "Seg", P, W, [TEAL if i % 2 == 0 else TEALL for i in range(N)], "Root")
t.bone("Head", P[0], "Seg1"); t.bone("Jaw", (0, -3.6, 5.45), "Head"); t.bone("Crest", (0, -3.2, 6.3), "Head"); t.bone("Tail", P[-1], last)
SH = (1.25, 0.3, 6.95)
wing_bones(t, SH, [5.0], parent="Seg2")
for i in range(N):                                                    # gold belly plates, a crest feather on every segment
    w = (W[i] + W[i + 1]) / 2
    a, b = P[i], P[i + 1]
    t.seg(f"Seg{i+1}", GOLD, (0, a[1] + 0.15, a[2] - W[i] / 2 - 0.05), (0, b[1] - 0.15, b[2] - W[i + 1] / 2 - 0.05), (W[i] * 0.62, 0.4), (W[i + 1] * 0.62, 0.4))
    m = (RED, GOLD, TURQ)[i % 3]
    feather(t, f"Seg{i+1}", m, (0, a[1] + 0.9, (a[2] + b[2]) / 2 + w / 2 - 0.1), (0, 0.62, 0.78), 2.3 - 0.16 * i, 0.9 - 0.05 * i, True, (GOLD, RED, RED)[i % 3], hint=(1, 0, 0), th=0.26)
core(t, "Seg1", (0, -1.9, 6.0 - 1.1 - 0.28), 0.5, "legendary", "down")
# head: a wedge skull, a long snout, gold jaw with fangs and a forked tongue
t.seg("Head", TEAL, (0, -3.0, 6.25), (0, -4.8, 6.1), (2.4, 2.0), (1.9, 1.5))
t.seg("Head", TEALL, (0, -4.8, 6.1), (0, -6.3, 5.9), (1.8, 1.3), (1.25, 0.8))
t.seg("Jaw", GOLD, (0, -3.6, 5.3), (0, -6.1, 5.32), (1.7, 0.5), (1.05, 0.35))
for s in (-1, 1):
    t.seg("Head", FANG, (0.5 * s, -5.9, 5.6), (0.5 * s, -5.95, 5.0), (0.24, 0.24), (0.05, 0.05))
    t.seg("Jaw", RED, (0.0, -6.0, 5.42), (0.3 * s, -7.0, 5.3), (0.26, 0.1), (0.06, 0.05))
    t.box("Head", TEALD, (0.45 * s, -6.15, 6.25), (0.3, 0.3, 0.22))
eye(t, "Head", 1.05, -4.5, 6.55, 0.9, TEALD, "legendary")
# the ruff: a ring of ten feathers round the back of the head, on its own bone
for i in range(10):
    a = math.radians(18 + i * 36)
    sx, cz = math.sin(a), math.cos(a)
    m, tm = ((RED, GOLD), (GOLD, RED), (TURQ, GOLD))[i % 3]
    petal(t, "Crest", m, tm, (1.05 * sx, -3.1, 6.2 + 0.95 * cz), (sx * 0.8, 0.6, cz * 0.8), 3.4, 1.4, 0.22, hint=(sx, 0, cz) if abs(cz) < 0.99 else (1, 0, 0))
for i, a in enumerate((-40, -20, 0, 20, 40)):                         # the tail fan
    r = math.radians(a)
    e = P[-1]
    feather(t, "Tail", (RED, GOLD, TURQ, GOLD, RED)[i], (0.25 * math.sin(r), e[1] - 0.2, e[2]), (math.sin(r), math.cos(r), 0.05), 4.8 - abs(a) / 40 * 1.0, 0.95, True, (GOLD, RED, RED, RED, GOLD)[i], th=0.26)
wings(t, SH, [5.0], 8.6, 3.2, (RED, RED), REDD, (RED, GOLD), (GOLD, RED), TURQ, 3.2, 4.6, 4, 6, coverts=(GOLD, TURQ))
f = t.fit(length=23)
ob, arm = t.build()
def wave(d, u, a, k=1, side=0.5):
    """A travelling wave down the body. The head counters the first segment so it stays level."""
    for i in range(N):
        d[f"Seg{i+1}"] = (S(a * (0.6 if i == 0 else 1), u, 0.8 * i, k), S(a * side, u, 0.8 * i + 1.5, k), 0)
    d["Head"] = (-d["Seg1"][0], -d["Seg1"][1], 0)
    return d
def hover(u):      # hanging in the air, the body rippling from head to tail
    d = {"Root": (0, 0, 0, S(0.4 * f, u, 1.9)), "Crest": (S(4, u, 1), 0, S(4, u, 0, 2)), "Tail": (S(8, u, 6.2), 0, S(8, u, 5))}
    wave(d, u, 9)
    d["Head"] = (d["Head"][0] + S(3, u, 2), d["Head"][1] + S(8, u), 0)
    return fill(flap(d, "", [S(34, u), S(26, u, 0.7)]), t)
def flight(u):     # swimming forward: a faster, deeper wave, wings held out with a burst of flaps
    e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 2
    d = {"Root": (0, 0, 0, S(0.5 * f, u, 0.5, 2)), "Crest": (10 + S(4, u, 0, 2), 0, 0), "Tail": (S(10, u, 6.2, 2), 0, S(8, u, 5, 2)), "Jaw": (bend(10, u, 0.3), 0, 0)}
    wave(d, u, 13, 2, 0.35)
    return fill(flap(d, "", [-4 + S(4, u) + e * S(28, u, 0, 4), -3 + e * S(20, u, 0.7, 4)]), t)
def signature(u):  # the reveal: it rears like a cobra, ruff flared and shaking, wings high, jaws wide
    e = envelope(u)
    d = {"Root": (0, 0, 0, 3.2 * f * e), "Jaw": (34 * e, 0, 0), "Crest": (-22 * e + e * S(7, u, 0, 6), 0, e * S(8, u, 0, 4)), "Tail": (e * S(14, u, 0, 4), 0, e * S(12, u, 1, 4))}
    wave(d, u, 9 * (1 - e) + 3 * e, 2)
    cob = (-34, -30, -16, 6, 26, 30, 22, 14)
    for i in range(N):
        d[f"Seg{i+1}"] = (d[f"Seg{i+1}"][0] + cob[i] * e, d[f"Seg{i+1}"][1], 0)
    d["Head"] = (30 * e + e * S(4, u, 0, 4), e * S(10, u, 0, 2), 0)
    return fill(flap(d, "", [20 * e + S(22, u, 0, 3), 26 * e + S(16, u, 0.7, 3)]), t)
clip(arm, "Hover", 30, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
