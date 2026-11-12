"""Bloom Dragon (Legendary, Meadow, a hybrid; 20 studs nose to tail). Toy style, the beast plan.
Third pass (Nov 11): its own body plan, so it is no longer the Frost Dragon in other colours. A flower
on a stem: a slim emerald dragon standing tall on long slender legs, a long neck rising like a stalk to
a head in a double collar of pink petals, four butterfly wings of great petals held up over its back,
and a tail that curls up like a fern with a flower bud at its tip, which blooms in its signature."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

EMER = mat("BdEmerald", (0.04, 0.36, 0.26)); EMERD = mat("BdEmeraldDark", (0.02, 0.19, 0.15)); EMERL = mat("BdEmeraldLight", (0.10, 0.56, 0.34)); BELLY = mat("BdBelly", (0.98, 0.86, 0.46))
PINK = mat("BdPink", (1.0, 0.30, 0.60)); PINKL = mat("BdPinkLight", (1.0, 0.66, 0.80)); WHTP = mat("BdWhite", (1.0, 0.94, 0.96)); MAG = mat("BdMagenta", (0.78, 0.08, 0.42))
VINE = mat("BdVine", (0.36, 0.22, 0.10)); LEAF = mat("BdLeaf", (0.55, 0.85, 0.20)); GOLD = mat("BdGold", (1.0, 0.72, 0.10)); CLAW = mat("BdClaw", (0.95, 0.92, 0.80))
t = Toy("BloomDragon")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.2, 6.0), "Root")
NP = [(0, -2.0, 7.0), (0, -2.9, 8.5), (0, -3.1, 10.0), (0, -3.5, 11.3), (0, -4.4, 12.2)]
last = chain(t, "Neck", NP, (1.7, 1.45, 1.3, 1.2, 1.15), (EMER, EMERL, EMER, EMERL), "Body")
HO, HP, K = (0, -5.0, 9.2), NP[-1], 1.12          # the head is drawn about HO at life size, then grown and set on the neck
h = lambda p: (p[0] * K, HP[1] + (p[1] - HO[1]) * K, HP[2] + (p[2] - HO[2]) * K)
def hseg(b, m, p0, p1, s0, s1=None, hint=None):
    t.seg(b, m, h(p0), h(p1), (s0[0] * K, s0[1] * K), (s1[0] * K, s1[1] * K) if s1 else None, hint)
t.bone("Head", HP, last); t.bone("Jaw", h((0, -5.4, 8.7)), "Head"); t.bone("Mane", h((0, -4.6, 9.6)), "Head")
SH = (1.0, -1.0, 7.3)
wing_bones(t, SH, [1.3])                           # Wing?1 the forewing, Wing?2 the hindwing, hinged beside it
TP = [(0, 2.9, 6.0), (0, 4.6, 5.6), (0, 6.3, 5.6), (0, 7.8, 6.3), (0, 8.8, 7.6), (0, 9.0, 9.2)]
lastT = chain(t, "Tail", TP, (1.5, 1.2, 0.95, 0.75, 0.6, 0.5), (EMER, EMERL, EMER, EMERL, EMER), "Body")
for i in range(4):
    t.bone(f"Petal{i+1}", TP[-1], lastT)
# body: a slim barrel, a chest, light haunches, belly plates, leaves and buds down the spine
t.seg("Body", EMER, (0, -2.2, 6.1), (0, 2.8, 5.9), (2.4, 2.5), (2.0, 2.1))
t.seg("Body", EMER, (0, -2.8, 6.4), (0, -1.6, 6.1), (1.9, 2.3), (2.5, 2.9))
t.seg("Body", EMERL, (0, 1.2, 6.0), (0, 3.1, 5.7), (2.6, 2.4), (2.1, 1.9))
for i, y in enumerate((-2.1, -0.9, 0.3, 1.5)):
    t.seg("Body", BELLY, (0, y, 4.78), (0, y + 1.25, 4.78), (1.7 - 0.1 * i, 0.4), (1.55 - 0.1 * i, 0.4))
core(t, "Body", (0, -2.82, 6.15), 0.45, "legendary")
for i, y in enumerate((0.2, 1.2, 2.2)):
    t.seg("Body", PINK if i % 2 else LEAF, (0, y, 7.2 - 0.08 * i), (0, y + 0.9, 8.05 - 0.14 * i), (0.8, 0.28), (0.1, 0.08))
# head: skull, snout, fangs, jaw, twig horns with a leaf on each, cheek leaves
hseg("Head", EMER, (0, -4.6, 9.6), (0, -6.2, 9.3), (2.0, 1.8), (1.6, 1.4))
hseg("Head", EMERL, (0, -6.2, 9.3), (0, -7.6, 8.9), (1.5, 1.2), (1.1, 0.8))
hseg("Jaw", BELLY, (0, -5.6, 8.55), (0, -7.3, 8.3), (1.3, 0.4), (0.9, 0.3))
for s in (-1, 1):
    hseg("Head", CLAW, (0.55 * s, -6.9, 8.78), (0.55 * s, -6.95, 8.3), (0.24, 0.24), (0.06, 0.06))
    H = [(0.7 * s, -4.8, 10.4), (1.0 * s, -4.0, 11.2), (1.15 * s, -3.0, 11.5), (0.9 * s, -2.3, 12.3)]
    for i, w in enumerate((0.5, 0.42, 0.32)):
        hseg("Head", VINE, H[i], H[i + 1], (w, w), (w * 0.8 if i < 2 else 0.1, w * 0.8 if i < 2 else 0.1))
    hseg("Head", LEAF, H[2], (1.9 * s, -2.7, 11.9), (0.5, 0.14), (0.08, 0.05))
    hseg("Head", LEAF, (1.0 * s, -5.2, 9.1), (1.75 * s, -4.3, 8.5), (0.7, 0.2), (0.1, 0.08), hint=(1, 0, 0))
ey = h((0, -5.6, 9.78))
eye(t, "Head", 0.93 * K, ey[1], ey[2], 0.85 * K, EMERD, "legendary")
# the petal collar: an outer ring of pink petals and an inner ring of pale ones, on one sway bone
for ring, (n, r0, L, w, m, tm, off) in enumerate(((8, 1.0, 3.2, 1.6, PINK, PINKL, 0), (8, 0.8, 1.9, 1.05, PINKL, WHTP, 22.5))):
    for i in range(n):
        a = math.radians(off + i * 360 / n)
        sx, cz = math.sin(a), math.cos(a)
        petal(t, "Mane", m, tm, h((r0 * sx, -4.5 - 0.25 * ring, 9.55 + r0 * cz * 0.9)), (sx * 0.84, 0.54 - 0.2 * ring, cz * 0.84), L * K, w * K, 0.22, hint=(sx, 0, cz) if abs(cz) < 0.99 else (1, 0, 0), sky=False)
# legs: long and slender, a small dark hoof with two claws
for name, parent, x, y in (("LegFL", "Body", -0.95, -1.8), ("LegFR", "Body", 0.95, -1.8), ("LegBL", "Root", -1.0, 2.4), ("LegBR", "Root", 1.0, 2.4)):
    ky = y - 0.25 if y < 0 else y + 0.75
    b2 = leg2(t, name, parent, (x, y, 5.4), (x, ky, 2.9), (x, y, 0.5), (1.15, 0.78, 0.62), EMER, EMERL)
    t.box(b2, EMERD, (x, y - 0.2, 0.28), (0.85, 1.15, 0.56))
    for dx in (-0.22, 0.22):
        t.seg(b2, CLAW, (x + dx, y - 0.7, 0.36), (x + dx * 1.2, y - 1.15, 0.06), (0.26, 0.26), (0.06, 0.06))
# tail: curls up like a fern, a leaf on each joint, and the bud standing at its tip: two rings of petals round a gold heart
for i in (1, 2, 3):
    p = TP[i]
    t.seg(f"Tail{i+1}", LEAF if i % 2 else PINK, (0, p[1] + 0.2, p[2] - 0.35), (0, p[1] + 1.0, p[2] - 1.15 + 0.08 * i), (0.7 - 0.08 * i, 0.24), (0.08, 0.06))
tip = TP[-1]
t.box(lastT, GOLD, (tip[0], tip[1], tip[2] + 0.3), (0.85, 0.85, 0.85))
for i, (ox, oy, hint) in enumerate(((0.4, 0, (1, 0, 0)), (-0.4, 0, (1, 0, 0)), (0, 0.4, (0, 1, 0)), (0, -0.4, (0, 1, 0)))):
    petal(t, f"Petal{i+1}", PINK, PINKL, (tip[0] + ox, tip[1] + oy, tip[2]), (ox * 0.25, oy * 0.25, 1), 2.7, 1.5, 0.2, hint=hint, sky=False)
    petal(t, f"Petal{i+1}", PINKL, WHTP, (tip[0] + ox * 0.5, tip[1] + oy * 0.5, tip[2] + 0.1), (ox * 0.2, oy * 0.2, 1), 1.7, 0.95, 0.2, hint=hint, sky=False)
# wings: four butterfly wings of great petals. Forewing: three long petals fanned out and forward on a vine
# rib; hindwing: three shorter ones fanned out and back; a pale petal and a gold spot where they meet
for n, s in (("L", -1), ("R", 1)):
    w1, w2 = f"Wing{n}1", f"Wing{n}2"
    for i, (a, L, m) in enumerate(((34, 8.0, PINK), (13, 8.8, MAG), (-8, 7.6, PINK))):
        r = math.radians(a)
        petal(t, w1, m, PINKL, ((SH[0] + 0.2) * s, SH[1], SH[2] + 0.07 * i), (s * math.cos(r), -math.sin(r), 0), L, 3.0, 0.2)
    r = math.radians(34)
    t.seg(w1, VINE, (SH[0] * s, SH[1], SH[2] + 0.3), ((SH[0] + 5.6 * math.cos(r)) * s, SH[1] - 5.6 * math.sin(r) - 0.9, SH[2] + 0.3), (0.55, 0.5), (0.18, 0.18))
    for i, (a, L, m) in enumerate(((-30, 6.2, MAG), (-52, 5.8, PINK), (-74, 4.9, MAG))):
        r = math.radians(a)
        petal(t, w2, m, PINKL, ((SH[0] + 0.5) * s, SH[1] + 0.3, SH[2] - 0.08 - 0.07 * i), (s * math.cos(r), -math.sin(r), 0), L, 2.6, 0.2)
    petal(t, w1, WHTP, PINKL, ((SH[0] + 1.0) * s, SH[1] - 0.2, SH[2] + 0.3), (s * 0.98, -0.2, 0), 3.4, 1.7, 0.18, sky=False)
    petal(t, w2, WHTP, PINKL, ((SH[0] + 1.0) * s, SH[1] + 0.8, SH[2] + 0.12), (s * 0.75, 0.66, 0), 2.6, 1.4, 0.18, sky=False)
    t.box(w1, GOLD, ((SH[0] + 0.5) * s, SH[1], SH[2] + 0.42), (0.7, 0.7, 0.3))
f = t.fit(length=20)
ob, arm = t.build()
OPEN = ((0, -1), (0, 1), (-1, 0), (1, 0))    # how each bud petal opens: (rx, rz) signs
def bud(d, a):
    for i, (rx, rz) in enumerate(OPEN):
        d[f"Petal{i+1}"] = (rx * a, 0, rz * a)
    return d
UP, LOW = 60, -34                            # at rest: forewings up over the back, hindwings spread below them
def idle(u):       # wings slowly opening and closing like a butterfly's, the collar breathing, the bud opening a little and closing
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Mane": (S(4, u, 1.2), 0, S(5, u, 0, 1)), "Head": (S(2.5, u, 1.0), S(8, u, 1.6), 0), "Jaw": (bend(6, u, 2), 0, 0)}
    flap(d, "", [(0, 0, UP + S(9, u, 0.8)), (0, 0, LOW + S(6, u, 1.6))])
    bud(d, 16 + S(14, u, 0.5))
    return fill(sway(sway(d, "Tail", 5, u, 4, 1, 0.4), "Neck", 4, u, 1.6), t)
def walk(u):
    A = 15
    d = {"Body": (S(1.0, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Mane": (S(5, u, 1.4, 2), 0, 0), "Head": (S(3, u, 1.4, 2), 0, S(1.5, u, 0.8)),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(26, u, 1.2), 0, 0), "LegFR2": (bend(-26, u, 1.2), 0, 0), "LegBR2": (bend(22, u, 1.5), 0, 0), "LegBL2": (bend(-22, u, 1.5), 0, 0)}
    flap(d, "", [(0, 0, UP + 8 + S(4, u, 0.5, 2)), (0, 0, LOW + S(4, u, 1.1, 2))])
    bud(d, 8)
    return fill(sway(sway(d, "Tail", 5, u, 5, 2, 0.4), "Neck", 4, u, 1.8, 2, 1.0), t)
def hover(u):
    d = {"Root": (0, 0, 0, 6 * f + S(0.35 * f, u, 1.9)), "Body": (-10 + S(2, u, 1.2), 0, 0, 0), "Mane": (S(6, u, 2.2), 0, 0), "Head": (8 + S(2.5, u, 2.4), 0, 0),
         "LegFL": (30 + S(5, u, 2.0), 0, 0), "LegFR": (30 + S(5, u, 2.3), 0, 0), "LegFL2": (34, 0, 0), "LegFR2": (34, 0, 0),
         "LegBL": (-30 + S(5, u, 2.0), 0, 0), "LegBR": (-30 + S(5, u, 2.4), 0, 0), "LegBL2": (38, 0, 0), "LegBR2": (38, 0, 0)}
    flap(d, "", [10 + S(40, u), -12 + S(18, u, 0.9)])
    bud(d, 14 + S(10, u))
    return fill(sway(d, "Tail", 5, u, 4, 1, 0.5), t)
def signature(u):  # the reveal: it rears on its long legs, the neck arching, wings snapping open flat, the collar shaking, and the bud blooms
    e = envelope(u)
    d = {"Body": (-24 * e, 0, 0, 0), "Neck1": (6 * e, 0, 0), "Neck2": (6 * e, 0, 0), "Neck3": (5 * e, 0, 0), "Neck4": (4 * e, 0, 0),
         "Mane": (-10 * e + e * S(6, u, 0, 5), 0, e * S(10, u, 0, 3)),
         "Head": (-6 * e + e * S(3, u, 0, 4), 0, 0), "Jaw": (30 * e, 0, 0),
         "LegFL": (-34 * e + e * S(12, u, 0, 3), 0, 0), "LegFR": (-26 * e + e * S(-12, u, 0, 3), 0, 0), "LegFL2": (e * (26 + S(12, u, 0.8, 3)), 0, 0), "LegFR2": (e * (26 - S(12, u, 0.8, 3)), 0, 0),
         "LegBL2": (-8 * e, 0, 0), "LegBR2": (-8 * e, 0, 0)}
    flap(d, "", [(0, 0, UP - 44 * e + e * S(10, u, 0, 3)), (0, 0, LOW + 22 * e + e * S(8, u, 0.7, 3))])
    bud(d, 16 + 62 * e + e * S(5, u, 0, 4))
    for i in range(5):
        d[f"Tail{i+1}"] = (7 * e + S(2, u, 0.6 * i, 2), 0, S(4 + 3 * e, u, 0.4 + 0.6 * i))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
