"""Pegasus (Epic, Meadow, a hybrid; 15 studs nose to tail). Toy style, the beast plan. Third build.
Not a horse with wings: a creature that is feathered all over where a horse has hair. An arched neck
carrying a tall crest of sunrise feathers in place of a mane, a plume of long tail feathers in place
of a tail, a feathered ruff and mantle running from the wings onto the neck, shoulders and haunches,
small wings behind the ears and at every ankle, gold hooves and a gold collar round its orb core.
The one creature allowed past the usual ceilings (the developer, Nov 11)."""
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
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.6, 5.6), "Root")
NP = [(0, -2.5, 6.9), (0, -3.0, 8.3), (0, -3.6, 9.6), (0, -4.4, 10.5), (0, -5.3, 10.8)]      # an arched neck
NW = (2.2, 1.8, 1.5, 1.3, 1.2)
last = chain(t, "Neck", NP, NW, WHT, "Body")
for i in range(3):
    t.bone(f"Mane{i+1}", NP[i], f"Neck{i+1}")
hp = lambda x, y, z: (x, y + 0.6, z + 0.3)
t.bone("Head", NP[-1], last); t.bone("Jaw", hp(0, -6.0, 9.75), "Head")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Ear" + n, hp(0.5 * s, -5.45, 10.95), "Head")
SH = (1.35, -1.3, 7.1)
wing_bones(t, SH, [5.0, 8.2])
TP = [(0, 3.8, 6.0), (0, 4.5, 6.5), (0, 5.2, 6.5), (0, 5.8, 6.0)]
chain(t, "Tail", TP, (0.95, 0.85, 0.75, 0.55), WHT, "Body")
# body: a deep chest, a tucked waist, round haunches; pale underside; the gold collar and the orb core
t.seg("Body", WHT, (0, -3.0, 6.0), (0, -1.2, 5.9), (2.2, 2.9), (2.9, 3.5))
t.seg("Body", WHT, (0, -1.2, 5.9), (0, 0.8, 5.95), (2.9, 3.5), (2.5, 2.8))
t.seg("Body", WHT, (0, 0.8, 5.95), (0, 2.0, 6.05), (2.5, 2.8), (2.45, 2.5))
t.seg("Body", WHT, (0, 2.0, 6.0), (0, 3.9, 5.7), (3.0, 3.1), (2.3, 2.2))
t.seg("Body", PALE, (0, -2.6, 4.2), (0, 0.8, 4.5), (2.0, 0.4), (1.6, 0.35))
for s in (-1, 1):
    t.seg("Body", GOLD, (1.2 * s, -2.8, 7.35), (0.0, -3.15, 5.35), (0.44, 0.3), (0.44, 0.3))
core(t, "Body", (0, -3.08, 6.25), 0.48, "epic")
for i, x in enumerate((-0.62, 0, 0.62)):                                  # breast feathers under the core
    t.seg("Body", BLUSH if i == 1 else WHT, (x, -3.1, 5.35), (x, -2.95, 3.95 + abs(x) * 0.5), (0.62, 0.3), (0.1, 0.08))
# the mantle: broad feathers running back from the wing roots along the flanks, and over the haunches
for s in (-1, 1):
    for j in range(3):
        petal(t, "Body", WHT, BLUSH, (1.5 * s, -0.8 + 1.15 * j, 6.75 - 0.22 * j), (0.1 * s, 1, -0.3), 2.9 - 0.2 * j, 1.25, 0.22, hint=(1, 0, 0), sky=False)
    for j in range(2):
        petal(t, "Body", WHT, ROSE if j else BLUSH, (1.5 * s, 2.5 + 0.7 * j, 6.5 - 0.5 * j), (0.12 * s, 0.75, -0.66), 2.5, 1.15, 0.22, hint=(1, 0, 0), sky=False)
# the crest: nine tall sunrise feathers standing along the top of the neck, on three bones; a ruff down its sides
def along(P, s):
    x = s * (len(P) - 1)
    i = min(int(x), len(P) - 2)
    k = x - i
    return i, tuple(P[i][j] + (P[i + 1][j] - P[i][j]) * k for j in range(3))
for i in range(9):
    sg, p = along(NP, 0.97 - 0.93 * i / 8)
    dy, dz = NP[sg + 1][1] - NP[sg][1], NP[sg + 1][2] - NP[sg][2]
    l = math.hypot(dy, dz)
    ny, nz = dz / l, -dy / l                                              # the back of the neck
    w = NW[sg] * 0.5
    p0 = (0.16 * (-1) ** i, p[1] + ny * w * 0.8, p[2] + nz * w * 0.8)
    d = (0, ny * 0.8 + 0.55, nz * 0.8 + 0.1)
    dl = math.hypot(d[1], d[2])
    c = min(2, i // 3)
    feather(t, f"Mane{min(3, sg + 1)}", MC[c], p0, (0, d[1] / dl, d[2] / dl), 3.0 + 1.6 * math.sin(math.pi * i / 8), 1.25, True, MC[c + 1], hint=(1, 0, 0), th=0.32)
for sg in range(4):
    p = tuple((NP[sg][j] + NP[sg + 1][j]) / 2 for j in range(3))
    for s in (-1, 1):
        petal(t, f"Neck{sg+1}", WHT, BLUSH if sg % 2 else GOLD, (NW[sg] * 0.5 * s, p[1] + 0.25, p[2] + 0.2), (0.16 * s, 0.42, -0.9), 2.4 - 0.2 * sg, 1.1, 0.22, hint=(1, 0, 0), sky=False)
# head: carried low on the arched neck; a round cheek, a gold star on the brow, a forelock of two feathers
t.seg("Head", WHT, hp(0, -5.5, 10.75), hp(0, -6.7, 9.75), (1.5, 1.6), (1.2, 1.25))
t.seg("Head", WHT, hp(0, -6.7, 9.75), hp(0, -7.45, 8.8), (1.15, 1.15), (0.95, 0.9))
t.seg("Head", NOSE, hp(0, -7.42, 8.84), hp(0, -7.6, 8.62), (0.95, 0.9), (0.82, 0.72))
t.box("Head", WHT, hp(0, -5.7, 9.95), (1.62, 0.95, 0.95))
t.seg("Jaw", WHT, hp(0, -6.0, 9.6), hp(0, -6.95, 8.5), (0.9, 0.45), (0.72, 0.3))
t.seg("Head", GOLD, hp(0, -6.62, 10.68), hp(0, -6.74, 10.78), (0.5, 0.5), hint=(1, 0.63, 0.77))
for sd, m in ((-1, ROSE), (1, CORAL)):
    feather(t, "Head", m, hp(0.22 * sd, -5.6, 11.25), (0.22 * sd, -0.72, -0.62), 1.9, 0.55, hint=(1, 0, 0))
ex, ey, ez = hp(0.7, -6.2, 10.2)
eye(t, "Head", ex, ey, ez, 0.75, GOLDD, "epic", slant=0.75)
# ears, each with a wing swept back behind it: the winged helm
for n, s in (("L", -1), ("R", 1)):
    t.seg("Ear" + n, WHT, hp(0.5 * s, -5.45, 10.95), hp(0.72 * s, -5.2, 12.05), (0.55, 0.36), (0.08, 0.08))
    t.seg("Ear" + n, BLUSH, hp(0.52 * s, -5.58, 11.1), hp(0.68 * s, -5.38, 11.8), (0.28, 0.14), (0.05, 0.05))
    feather(t, "Ear" + n, WHT, hp(0.82 * s, -5.3, 10.8), (0.4 * s, 0.7, 0.6), 3.4, 0.8, True, GOLD, hint=(1, 0, 0))
    feather(t, "Ear" + n, BLUSH, hp(0.84 * s, -5.3, 10.5), (0.36 * s, 0.85, 0.36), 2.7, 0.7, True, GOLD, hint=(1, 0, 0))
    feather(t, "Ear" + n, ROSE, hp(0.86 * s, -5.3, 10.22), (0.3 * s, 0.95, 0.1), 2.0, 0.6, hint=(1, 0, 0))
# legs: slim, two joints, feathered thighs, blush shins, gold hooves, and a small wing at every ankle
for name, parent, x, y in (("LegFL", "Body", -0.9, -2.2), ("LegFR", "Body", 0.9, -2.2), ("LegBL", "Root", -0.95, 3.0), ("LegBR", "Root", 0.95, 3.0)):
    s = 1 if x > 0 else -1
    hind = y > 0
    b2 = leg2(t, name, parent, (x, y, 4.7), (x, y + (0.35 if hind else -0.05), 2.55), (x, y, 0.65), (1.0, 0.64, 0.5), WHT, BLUSH)
    if hind:
        t.seg(name, WHT, (x, y - 0.4, 5.3), (x, y + 0.25, 3.4), (1.3, 1.9), (0.9, 1.0))
    t.box(b2, GOLD, (x, y - 0.08, 0.32), (0.8, 0.92, 0.64))
    feather(t, b2, WHT, (x + 0.28 * s, y + 0.2, 1.25), (0.45 * s, 0.7, 0.62), 2.9, 0.75, True, GOLD)
    feather(t, b2, BLUSH, (x + 0.28 * s, y + 0.2, 1.02), (0.45 * s, 0.86, 0.28), 2.2, 0.65, True, GOLD)
    feather(t, b2, ROSE, (x + 0.28 * s, y + 0.2, 0.84), (0.4 * s, 0.95, 0.0), 1.5, 0.52)
# tail: a plume of nine long feathers off a raised dock, arching over and falling almost to the ground
for g in range(3):
    for j in (-1, 0, 1):
        p = TP[g + 1]
        d = (0.26 * j, 0.62 - 0.12 * g, -0.6 - 0.22 * g)
        l = math.sqrt(sum(c * c for c in d))
        feather(t, f"Tail{g+1}", MC[g], (0.28 * j, p[1], p[2] + 0.1 - 0.12 * abs(j)), tuple(c / l for c in d), 5.0 - 0.3 * g + (0.7 if j == 0 else 0), 1.0, True, MC[g + 1], th=0.28)
wings(t, SH, [5.0, 8.2], 10.8, 3.6, (WHT, WHT, BLUSH), GOLD, (WHT, BLUSH), (BLUSH, ROSE), GOLD, 3.8, 5.3, 4, 7, coverts=(PALE, BLUSH))
f = t.fit(length=15)
ob, arm = t.build()
def tail(d, u, a, k=1, up=0):
    for i in range(3):
        d[f"Tail{i+1}"] = (up + S(a * 0.6, u, 0.6 * i, k), 0, S(a * (1 + 0.3 * i), u, 0.4 + 0.6 * i))
    return d
def mane(d, u, a, k=1, up=0):
    for i in range(3):
        d[f"Mane{i+1}"] = (-up + S(a, u, 1.0 + 0.7 * i, k), 0, S(a * 0.5, u, 0.4 + 0.7 * i))
    return d
def idle(u):       # wings held high; the crest and plume sway, an ear and its little wing flick, a hoof paws the ground
    flick = bend(1, u, 0, 3) ** 6 * 26
    paw = bend(1, u, 0.5) ** 3
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Neck1": (S(2, u, 0.5), 0, 0), "Neck2": (S(2, u, 1.0), 0, 0), "Neck3": (S(1.5, u, 1.5), 0, 0),
         "Head": (S(4, u, 1.5), S(7, u, 1.6), 0), "EarL": (flick, 0, 0), "EarR": (S(4, u, 2), 0, S(3, u, 2)),
         "LegFR": (-22 * paw, 0, 0), "LegFR2": (40 * paw + paw * S(12, u, 0, 6), 0, 0)}
    flap(d, "", [(0, 16, 60 + S(3, u, 0.8)), (0, 6, -24 + S(3, u, 1.4)), (0, 4, -14 + S(3, u, 2.0))])
    return fill(mane(tail(d, u, 8), u, 3), t)
def walk(u):       # a high-stepping walk, neck nodding, wings tucked up
    A = 18
    d = {"Body": (S(1.2, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Neck1": (S(3, u, 0.8, 2), 0, 0), "Neck2": (S(2, u, 1.1, 2), 0, 0), "Head": (S(5, u, 1.4, 2), 0, 0),
         "EarL": (S(5, u, 2, 2), 0, 0), "EarR": (S(5, u, 2.4, 2), 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(36, u, 1.2), 0, 0), "LegFR2": (bend(-36, u, 1.2), 0, 0), "LegBR2": (bend(24, u, 1.5), 0, 0), "LegBL2": (bend(-24, u, 1.5), 0, 0)}
    flap(d, "", [(0, 30, 64 + S(4, u, 0.5, 2)), (0, 10, -56 + S(4, u, 1.1, 2)), (0, 5, -32 + S(4, u, 1.7, 2))])
    return fill(mane(tail(d, u, 11, 2), u, 5, 2), t)
def hover(u):      # galloping on air: the legs keep cantering under it, crest and plume streaming
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.35 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Neck1": (6, 0, 0), "Neck2": (4, 0, 0), "Head": (-8 + S(2.5, u, 2.4), 0, 0),
         "EarL": (12, 0, 0), "EarR": (12, 0, 0),
         "LegFL": (-20 + S(16, u), 0, 0), "LegFR": (-20 + S(16, u, 1.2), 0, 0), "LegFL2": (40 + S(20, u, 0.6), 0, 0), "LegFR2": (40 + S(20, u, 1.8), 0, 0),
         "LegBL": (24 + S(14, u, 2.0), 0, 0), "LegBR": (24 + S(14, u, 3.0), 0, 0), "LegBL2": (30 + S(16, u, 2.6), 0, 0), "LegBR2": (30 + S(16, u, 3.6), 0, 0)}
    flap(d, "", [S(38, u), S(26, u, 0.7), S(20, u, 1.4)])
    return fill(mane(tail(d, u, 7, 1, 14), u, 5, 1, -6), t)
def signature(u):  # the reveal: it rears, forelegs kicking, wings thrown wide and beating, the crest flaring, the plume fanning up
    e = envelope(u)
    d = {"Body": (-42 * e, 0, 0, 0), "Neck1": (10 * e, 0, 0), "Neck2": (8 * e, 0, 0), "Neck3": (6 * e, 0, 0), "Head": (6 * e + e * S(6, u, 0, 4), 0, 0),
         "Jaw": (18 * e, 0, 0), "EarL": (18 * e, 0, 0), "EarR": (18 * e, 0, 0),
         "LegFL": (-46 * e + e * S(18, u, 0, 3), 0, 0), "LegFR": (-38 * e + e * S(-18, u, 0, 3), 0, 0),
         "LegFL2": (e * (52 + S(24, u, 0.8, 3)), 0, 0), "LegFR2": (e * (52 - S(24, u, 0.8, 3)), 0, 0), "LegBL2": (-12 * e, 0, 0), "LegBR2": (-12 * e, 0, 0)}
    flap(d, "", [(0, 16 - 16 * e, 60 - 34 * e + e * S(14, u, 0, 3)), (0, 6 - 6 * e, -24 + 34 * e + e * S(10, u, 0.7, 3)), (0, 4 - 4 * e, -14 + 22 * e + e * S(8, u, 1.4, 3))])
    return fill(mane(tail(d, u, 6 + 10 * e, 2, 16 * e), u, 3 + 6 * e, 3, 8 * e), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
result = report(ob)
