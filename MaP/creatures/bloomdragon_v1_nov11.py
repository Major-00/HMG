"""Bloom Dragon (Legendary, Meadow, a hybrid; 20 studs nose to tail). Toy style, the beast plan.
A deep emerald dragon with a collar of pink petals round its head, twig horns, wings made of great
petals on vine struts, and a flower bud at the tip of its tail that blooms open in its signature."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

EMER = mat("BdEmerald", (0.04, 0.36, 0.26)); EMERD = mat("BdEmeraldDark", (0.02, 0.19, 0.15)); BELLY = mat("BdBelly", (0.98, 0.86, 0.46))
PINK = mat("BdPink", (1.0, 0.30, 0.60)); PINKL = mat("BdPinkLight", (1.0, 0.66, 0.80)); WHTP = mat("BdWhite", (1.0, 0.94, 0.96))
VINE = mat("BdVine", (0.36, 0.22, 0.10)); LEAF = mat("BdLeaf", (0.55, 0.85, 0.20)); GOLD = mat("BdGold", (1.0, 0.72, 0.10)); CLAW = mat("BdClaw", (0.95, 0.92, 0.80))
t = Toy("BloomDragon")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 3.0, 4.6), "Root")
NP = [(0, -2.9, 6.0), (0, -3.8, 7.2), (0, -4.5, 8.3), (0, -5.0, 9.2)]
last = chain(t, "Neck", NP, (2.0, 1.7, 1.5, 1.4), EMER, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -5.4, 8.7), "Head"); t.bone("Mane", (0, -4.6, 9.6), "Head")
SH = (1.5, -1.6, 6.7)
wing_bones(t, SH, [5.0])
TP = [(0, 3.4, 4.8), (0, 5.2, 4.2), (0, 7.0, 3.6), (0, 8.8, 3.4), (0, 10.4, 3.7), (0, 11.8, 4.1)]
lastT = chain(t, "Tail", TP, (2.0, 1.6, 1.25, 0.95, 0.7, 0.55), EMER, "Body")
for i in range(4):
    t.bone(f"Petal{i+1}", TP[-1], lastT)
t.seg("Body", EMER, (0, -2.8, 4.9), (0, 3.4, 4.7), (3.2, 3.2), (2.8, 2.8))
t.seg("Body", EMER, (0, -3.4, 5.1), (0, -2.2, 4.9), (2.4, 2.8), (3.3, 3.6))
t.seg("Body", BELLY, (0, -2.9, 3.22), (0, 3.0, 3.28), (2.2, 0.4), (1.8, 0.4))
core(t, "Body", (0, -3.42, 5.25), 0.5, "legendary")
for i, y in enumerate((-2.2, -1.0, 0.2, 1.4, 2.6)):                 # leaves down the spine
    t.seg("Body", LEAF, (0, y, 6.4 - 0.05 * i), (0, y + 1.0, 7.3 - 0.12 * i), (0.9, 0.3), (0.1, 0.08))
# head: skull, snout, teeth, jaw, twig horns with a leaf on each
t.seg("Head", EMER, (0, -4.6, 9.6), (0, -6.2, 9.3), (2.0, 1.8), (1.6, 1.4))
t.seg("Head", EMER, (0, -6.2, 9.3), (0, -7.6, 8.9), (1.5, 1.2), (1.1, 0.8))
t.seg("Jaw", EMERD, (0, -5.6, 8.55), (0, -7.3, 8.3), (1.3, 0.4), (0.9, 0.3))
for s in (-1, 1):
    for y in (-6.5, -7.1):
        t.seg("Head", CLAW, (0.55 * s, y, 8.75), (0.55 * s, y - 0.05, 8.35), (0.22, 0.22), (0.06, 0.06))
    t.box("Head", EMERD, (0.35 * s, -7.45, 9.3), (0.3, 0.3, 0.25))      # nostril
    H = [(0.7 * s, -4.8, 10.4), (1.0 * s, -4.0, 11.2), (1.15 * s, -3.0, 11.5), (0.9 * s, -2.3, 12.3)]
    for i, w in enumerate((0.5, 0.42, 0.32)):
        t.seg("Head", VINE, H[i], H[i + 1], (w, w), (w * 0.8 if i < 2 else 0.1, w * 0.8 if i < 2 else 0.1))
    t.seg("Head", LEAF, H[2], (1.9 * s, -2.7, 11.9), (0.5, 0.14), (0.08, 0.05))
eye(t, "Head", 0.92, -5.6, 9.78, 0.85, EMERD, "legendary")
# the petal collar: an outer ring of pink petals and an inner ring of pale ones, on one sway bone
for ring, (n, r0, L, w, m, tm, off) in enumerate(((8, 1.0, 2.7, 1.35, PINK, PINKL, 0), (8, 0.8, 1.6, 0.9, PINKL, WHTP, 22.5))):
    for i in range(n):
        a = math.radians(off + i * 360 / n)
        sx, cz = math.sin(a), math.cos(a)
        petal(t, "Mane", m, tm, (r0 * sx, -4.5 + 0.25 * ring * -1, 9.55 + r0 * cz * 0.9), (sx * 0.84, 0.54 - 0.2 * ring, cz * 0.84), L, w, 0.2, hint=(sx, 0, cz) if abs(cz) < 0.99 else (1, 0, 0), sky=False)
# legs
for name, parent, x, y in (("LegFL", "Body", -1.25, -2.4), ("LegFR", "Body", 1.25, -2.4), ("LegBL", "Root", -1.3, 2.8), ("LegBR", "Root", 1.3, 2.8)):
    ky = y - 0.1 if y < 0 else y + 0.4
    b2 = leg2(t, name, parent, (x, y, 4.1), (x, ky, 2.0), (x, y, 0.5), (1.35, 0.92, 0.85), EMER)
    t.box(b2, EMERD, (x, y - 0.3, 0.3), (1.2, 1.5, 0.6))
    for dx in (-0.38, 0, 0.38):
        t.seg(b2, CLAW, (x + dx, y - 1.0, 0.4), (x + dx * 1.2, y - 1.55, 0.06), (0.28, 0.28), (0.06, 0.06))
# tail: leaves along its top, and the bud: four petals round a gold heart, each on its own bone
for i in (1, 2, 3):
    p = TP[i]
    t.seg(f"Tail{i+1}", LEAF, (0, p[1] + 0.2, p[2] + 0.5), (0, p[1] + 1.1, p[2] + 1.25), (0.7, 0.26), (0.08, 0.06))
tip = TP[-1]
t.box(lastT, GOLD, (tip[0], tip[1] + 0.25, tip[2]), (0.7, 0.7, 0.7))
for i, (ox, oz, hint) in enumerate(((0.32, 0, (1, 0, 0)), (-0.32, 0, (1, 0, 0)), (0, 0.32, None), (0, -0.32, None))):
    petal(t, f"Petal{i+1}", PINK, PINKL, (tip[0] + ox, tip[1], tip[2] + oz), (ox * 0.25, 1, oz * 0.25), 2.1, 1.15, 0.2, hint=hint, sky=False)
# wings: a vine strut for the arm and one for the hand, with great petals for the membrane
for n, s in (("L", -1), ("R", 1)):
    w1, w2 = f"Wing{n}1", f"Wing{n}2"
    t.seg(w1, VINE, (1.5 * s, -1.6, 6.75), (5.0 * s, -1.8, 6.9), (0.7, 0.7), (0.55, 0.55))
    t.seg(w2, VINE, (5.0 * s, -1.8, 6.9), (8.6 * s, -1.2, 6.8), (0.55, 0.55), (0.2, 0.2))
    t.seg(w2, LEAF, (5.0 * s, -1.9, 7.1), (5.4 * s, -2.9, 7.4), (0.5, 0.14), (0.08, 0.05))
    for i, (x, L) in enumerate(((2.0, 5.0), (3.2, 5.4), (4.4, 5.7))):
        petal(t, w1, PINK if i % 2 else PINKL, WHTP if i % 2 else PINK, (x * s, -1.5, 6.78), (0.07 * s, 1, -0.05), L, 1.75, 0.2)
    for i, (x, a, L) in enumerate(((5.3, 10, 5.8), (6.1, 26, 5.5), (6.9, 43, 5.0), (7.7, 60, 4.4), (8.4, 78, 3.7))):
        r = math.radians(a)
        petal(t, w2, PINKL if i % 2 else PINK, PINK if i % 2 else WHTP, (x * s, -1.5 + 0.06 * i, 6.82), (s * math.sin(r), math.cos(r), -0.05), L, 1.6, 0.2)
f = t.fit(length=20)
ob, arm = t.build()
OPEN = ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0))    # how each bud petal opens: (rx, ry) signs
def bud(d, a):
    for i, (rx, ry, _) in enumerate(OPEN):
        d[f"Petal{i+1}"] = (rx * a, ry * a, 0)
    return d
def idle(u):       # wings half raised, the collar breathing, the tail swaying, the bud stirring
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Mane": (S(3, u, 1.2), 0, S(4, u, 0, 1)), "Head": (S(2.5, u, 1.0), S(8, u, 1.6), 0)}
    flap(d, "", [42 + S(3, u, 0.8), -26 + S(3, u, 1.4)])
    bud(d, 6 + S(5, u, 0.5))
    return fill(sway(sway(d, "Tail", 5, u, 7, 1, 0.4), "Neck", 3, u, 2.5), t)
def walk(u):
    A = 16
    d = {"Body": (S(1.2, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Mane": (S(5, u, 1.4, 2), 0, 0), "Head": (S(3, u, 1.4, 2), 0, S(1.5, u, 0.8)),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(26, u, 1.2), 0, 0), "LegFR2": (bend(-26, u, 1.2), 0, 0), "LegBR2": (bend(22, u, 1.5), 0, 0), "LegBL2": (bend(-22, u, 1.5), 0, 0)}
    flap(d, "", [56 + S(4, u, 0.5, 2), -46 + S(4, u, 1.1, 2)])
    bud(d, 5)
    return fill(sway(sway(d, "Tail", 5, u, 10, 2, 0.4), "Neck", 3, u, 2.5, 2, 1.0), t)
def hover(u):
    d = {"Root": (0, 0, 0, 6 * f + S(0.35 * f, u, 1.9)), "Body": (-10 + S(2, u, 1.2), 0, 0, 0), "Mane": (S(6, u, 2.2), 0, 0), "Head": (6 + S(2.5, u, 2.4), 0, 0),
         "LegFL": (30 + S(5, u, 2.0), 0, 0), "LegFR": (30 + S(5, u, 2.3), 0, 0), "LegFL2": (34, 0, 0), "LegFR2": (34, 0, 0),
         "LegBL": (-30 + S(5, u, 2.0), 0, 0), "LegBR": (-30 + S(5, u, 2.4), 0, 0), "LegBL2": (38, 0, 0), "LegBR2": (38, 0, 0)}
    flap(d, "", [S(34, u), S(26, u, 0.7)])
    bud(d, 10 + S(6, u))
    return fill(sway(d, "Tail", 5, u, 7, 1, 0.5), t)
def signature(u):  # the reveal: it rears and roars, wings wide, the collar flaring, and the bud blooms
    e = envelope(u)
    d = {"Body": (-34 * e, 0, 0, 0), "Neck1": (8 * e, 0, 0), "Neck2": (6 * e, 0, 0), "Mane": (-10 * e + e * S(5, u, 0, 4), 0, e * S(8, u, 0, 2)),
         "Head": (-12 * e + e * S(3, u, 0, 4), 0, 0), "Jaw": (30 * e, 0, 0),
         "LegFL": (-38 * e + e * S(12, u, 0, 3), 0, 0), "LegFR": (-30 * e + e * S(-12, u, 0, 3), 0, 0), "LegFL2": (e * (26 + S(12, u, 0.8, 3)), 0, 0), "LegFR2": (e * (26 - S(12, u, 0.8, 3)), 0, 0),
         "LegBL2": (-10 * e, 0, 0), "LegBR2": (-10 * e, 0, 0)}
    flap(d, "", [42 - 14 * e + e * S(8, u, 0, 3), -26 + 28 * e + e * S(6, u, 0.7, 3)])
    bud(d, 6 + 70 * e)
    for i in range(5):
        d[f"Tail{i+1}"] = (9 * e + S(3, u, 0.6 * i, 2), 0, S(6 + 6 * e, u, 0.4 + 0.6 * i))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
result = report(ob)
