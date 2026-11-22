"""Pegasus (Epic, Meadow, a hybrid; 15 studs nose to tail). Toy style, the beast plan. Second pass.
A white winged horse in sunrise colours: a full mane and a high, flowing tail that run rose to coral to
gold, wings that blush from white at the shoulder to rose primaries with a gold band, gold hooves,
a gold collar round its orb core, and a small pair of wings at each ankle."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("PgWhite", (0.97, 0.96, 0.92)); PALE = mat("PgPale", (0.80, 0.86, 0.96)); BLUSH = mat("PgBlush", (1.0, 0.78, 0.84))
ROSE = mat("PgRose", (1.0, 0.36, 0.52)); CORAL = mat("PgCoral", (1.0, 0.52, 0.26)); GOLD = mat("PgGold", (1.0, 0.72, 0.12)); GOLDD = mat("PgGoldDark", (0.62, 0.38, 0.05))
NOSE = mat("PgNose", (0.80, 0.62, 0.66))
MC = [ROSE, CORAL, GOLD, BLUSH]
t = Toy("Pegasus")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.6, 5.4), "Root")
NP = [(0, -2.7, 6.6), (0, -3.6, 8.0), (0, -4.2, 9.2)]
last = chain(t, "Neck", NP, (1.9, 1.5, 1.3), WHT, "Body")
t.bone("Mane1", (0, -2.2, 7.6), "Neck1"); t.bone("Mane2", (0, -3.2, 9.0), "Neck2")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -4.9, 8.4), "Head")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Ear" + n, (0.5 * s, -3.9, 10.1), "Head")
SH = (1.3, -1.4, 6.9)
wing_bones(t, SH, [4.4, 7.2])
TP = [(0, 3.5, 5.7), (0, 4.3, 5.75), (0, 5.0, 5.3), (0, 5.5, 4.5)]
chain(t, "Tail", TP, (0.9, 0.8, 0.7, 0.5), WHT, "Body")
# body: barrel, deep chest, round haunches, pale belly, a gold collar framing the orb core
t.seg("Body", WHT, (0, -2.6, 5.6), (0, 3.0, 5.5), (2.6, 2.8), (2.5, 2.6))
t.seg("Body", WHT, (0, -3.2, 5.9), (0, -2.2, 5.6), (2.1, 2.8), (2.8, 3.3))
t.seg("Body", WHT, (0, 1.6, 5.75), (0, 3.7, 5.3), (2.9, 3.0), (2.2, 2.1))
t.seg("Body", PALE, (0, -2.4, 4.22), (0, 2.8, 4.28), (1.9, 0.4), (1.7, 0.4))
for s in (-1, 1):
    t.seg("Body", GOLD, (1.2 * s, -2.95, 7.0), (0.0, -3.42, 5.25), (0.42, 0.3), (0.42, 0.3))
core(t, "Body", (0, -3.3, 6.0), 0.45, "epic")
# mane: big locks falling to either side down the neck, a crest of short tufts along its top, a forelock
for i in range(8):
    k = i / 7
    p0 = (0, -3.7 + 2.15 * k, 10.0 - 3.0 * k)
    sd = -1 if i % 2 == 0 else 1
    p1 = (1.3 * sd, p0[1] + 0.9, p0[2] - 2.4)
    pm = tuple(p0[j] + (p1[j] - p0[j]) * 0.6 for j in range(3))
    b = "Mane2" if i < 4 else "Mane1"
    c = min(2, i * 3 // 8)
    t.seg(b, MC[c], p0, pm, (1.05, 0.34), (0.7, 0.24), hint=(1, 0, 0))
    t.seg(b, MC[c + 1], pm, p1, (0.7, 0.24), (0.12, 0.08), hint=(1, 0, 0))
for i in range(5):
    k = (i + 0.5) / 5
    p = (0, -3.65 + 2.1 * k, 10.05 - 2.95 * k)
    t.seg("Mane2" if i < 3 else "Mane1", GOLD if i % 2 else ROSE, p, (0, p[1] + 0.6, p[2] + 0.8), (0.5, 0.75), (0.12, 0.12))
for sd, m in ((-1, ROSE), (1, CORAL)):
    t.seg("Head", m, (0.3 * sd, -4.1, 10.2), (0.6 * sd, -5.3, 9.35), (0.62, 0.3), (0.1, 0.08))
# head
t.seg("Head", WHT, (0, -3.9, 9.5), (0, -5.2, 8.9), (1.5, 1.6), (1.2, 1.3))
t.seg("Head", WHT, (0, -5.2, 8.9), (0, -6.3, 8.3), (1.2, 1.25), (1.0, 0.95))
t.seg("Head", NOSE, (0, -6.25, 8.32), (0, -6.5, 8.2), (1.0, 0.95), (0.88, 0.78))
t.seg("Jaw", WHT, (0, -5.0, 8.35), (0, -6.1, 7.85), (0.9, 0.42), (0.78, 0.3))
t.box("Head", GOLD, (0, -4.85, 9.82), (0.42, 0.42, 0.2))                   # a gold star on the brow
for n, s in (("L", -1), ("R", 1)):
    t.seg("Ear" + n, WHT, (0.5 * s, -3.9, 10.1), (0.75 * s, -3.65, 11.25), (0.55, 0.36), (0.08, 0.08))
    t.seg("Ear" + n, BLUSH, (0.52 * s, -4.05, 10.25), (0.7 * s, -3.85, 10.95), (0.28, 0.14), (0.05, 0.05))
eye(t, "Head", 0.7, -4.6, 9.35, 0.72, GOLDD, "epic")
# legs: two joints, gold hooves, and a pair of little wings at each ankle
for name, parent, x, y in (("LegFL", "Body", -0.85, -2.3), ("LegFR", "Body", 0.85, -2.3), ("LegBL", "Root", -0.85, 2.6), ("LegBR", "Root", 0.85, 2.6)):
    s = 1 if x > 0 else -1
    ky = y if y < 0 else y + 0.3
    b2 = leg2(t, name, parent, (x, y, 4.5), (x, ky, 2.4), (x, y - 0.05, 0.6), (1.05, 0.7, 0.58), WHT)
    t.box(b2, GOLD, (x, y - 0.1, 0.3), (0.86, 0.96, 0.6))
    feather(t, b2, WHT, (x + 0.3 * s, y + 0.2, 1.05), (0.5 * s, 0.7, 0.6), 1.7, 0.55)
    feather(t, b2, GOLD, (x + 0.3 * s, y + 0.2, 0.85), (0.5 * s, 0.85, 0.2), 1.25, 0.45)
# tail: carried high off a short dock, then nine long locks cascading, rose to coral to gold
for i in range(9):
    g = i // 3
    base = TP[g + 1]
    dx = (i % 3 - 1) * 0.34
    p0 = (dx, base[1] - 0.1, base[2] + 0.1)
    p1 = (dx * 2.4, base[1] + 1.3 + 0.2 * (i % 3), base[2] - 3.0 - 0.25 * (i % 2))
    pm = tuple(p0[j] + (p1[j] - p0[j]) * 0.55 for j in range(3))
    t.seg(f"Tail{g+1}", MC[g], p0, pm, (0.78, 0.36), (0.55, 0.24))
    t.seg(f"Tail{g+1}", MC[g + 1], pm, p1, (0.55, 0.24), (0.1, 0.08))
wings(t, SH, [4.4, 7.2], 9.6, 3.2, (WHT, WHT, BLUSH), GOLD, (WHT, BLUSH), (BLUSH, ROSE), GOLD, 3.4, 4.7, 4, 6, coverts=(PALE, BLUSH))
f = t.fit(length=15)
ob, arm = t.build()
def tail(d, u, a, k=1):
    for i in range(3):
        d[f"Tail{i+1}"] = (S(a * 0.6, u, 0.6 * i, k), 0, S(a * (1 + 0.3 * i), u, 0.4 + 0.6 * i))
    return d
def mane(d, u, a, k=1):
    d["Mane1"] = (S(a, u, 1.2, k), 0, S(a * 0.6, u, 0.4)); d["Mane2"] = (S(a * 1.2, u, 1.8, k), 0, S(a * 0.8, u, 1.0))
    return d
def idle(u):       # wings held high; a tail swish, an ear flick, a hoof pawing the ground
    flick = bend(1, u, 0, 3) ** 6 * 24
    paw = bend(1, u, 0.5) ** 3
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Neck1": (S(2, u, 0.5), 0, 0), "Neck2": (S(2, u, 1.0), 0, 0),
         "Head": (S(3, u, 1.5), S(7, u, 1.6), 0), "EarL": (flick, 0, 0), "EarR": (0, 0, S(3, u, 2)),
         "LegFR": (-22 * paw, 0, 0), "LegFR2": (40 * paw + paw * S(12, u, 0, 6), 0, 0)}
    flap(d, "", [(0, 16, 60 + S(3, u, 0.8)), (0, 6, -24 + S(3, u, 1.4)), (0, 4, -14 + S(3, u, 2.0))])
    return fill(mane(tail(d, u, 9), u, 3), t)
def walk(u):
    A = 18
    d = {"Body": (S(1.2, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Neck1": (S(4, u, 0.8, 2), 0, 0), "Head": (S(4, u, 1.4, 2), 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(30, u, 1.2), 0, 0), "LegFR2": (bend(-30, u, 1.2), 0, 0), "LegBR2": (bend(24, u, 1.5), 0, 0), "LegBL2": (bend(-24, u, 1.5), 0, 0)}
    flap(d, "", [(0, 30, 64 + S(4, u, 0.5, 2)), (0, 10, -56 + S(4, u, 1.1, 2)), (0, 5, -32 + S(4, u, 1.7, 2))])
    return fill(mane(tail(d, u, 12, 2), u, 5, 2), t)
def hover(u):      # galloping on air: the legs keep cantering under it, mane and tail streaming
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.35 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Neck1": (5, 0, 0), "Head": (4 + S(2.5, u, 2.4), 0, 0),
         "LegFL": (-20 + S(16, u), 0, 0), "LegFR": (-20 + S(16, u, 1.2), 0, 0), "LegFL2": (40 + S(20, u, 0.6), 0, 0), "LegFR2": (40 + S(20, u, 1.8), 0, 0),
         "LegBL": (24 + S(14, u, 2.0), 0, 0), "LegBR": (24 + S(14, u, 3.0), 0, 0), "LegBL2": (30 + S(16, u, 2.6), 0, 0), "LegBR2": (30 + S(16, u, 3.6), 0, 0)}
    flap(d, "", [S(38, u), S(26, u, 0.7), S(20, u, 1.4)])
    d = mane(tail(d, u, 8), u, 6)
    d["Tail1"] = (d["Tail1"][0] + 22, 0, d["Tail1"][2])
    return fill(d, t)
def signature(u):  # the reveal: it rears, forelegs kicking, wings thrown wide and beating, mane tossing
    e = envelope(u)
    d = {"Body": (-42 * e, 0, 0, 0), "Neck1": (12 * e, 0, 0), "Neck2": (8 * e, 0, 0), "Head": (-6 * e + e * S(6, u, 0, 4), 0, 0),
         "Jaw": (18 * e, 0, 0), "EarL": (14 * e, 0, 0), "EarR": (14 * e, 0, 0),
         "LegFL": (-46 * e + e * S(18, u, 0, 3), 0, 0), "LegFR": (-38 * e + e * S(-18, u, 0, 3), 0, 0),
         "LegFL2": (e * (52 + S(24, u, 0.8, 3)), 0, 0), "LegFR2": (e * (52 - S(24, u, 0.8, 3)), 0, 0), "LegBL2": (-12 * e, 0, 0), "LegBR2": (-12 * e, 0, 0)}
    flap(d, "", [(0, 16 - 16 * e, 60 - 34 * e + e * S(14, u, 0, 3)), (0, 6 - 6 * e, -24 + 34 * e + e * S(10, u, 0.7, 3)), (0, 4 - 4 * e, -14 + 22 * e + e * S(8, u, 1.4, 3))])
    return fill(mane(tail(d, u, 6 + 12 * e, 2), u, 3 + 7 * e, 3), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
result = report(ob)
