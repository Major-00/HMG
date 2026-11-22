"""Pegasus (Epic, Meadow, a hybrid; 15 studs nose to tail). Toy style, the beast plan. Fourth build:
shape first, nothing added. A clean white horse build (deep chest, tucked waist, round haunches, long
slim legs with a real hind-leg angle, a thick arched neck, a small tapered head), large plain wings
with a few big feathers. Bright white, with blue as its colour and yellow as its second: a crest down
the neck and one thick tail that run blue to yellow, yellow wing edges, collar and hooves.
Ours by the orb core in its collar, the diamond eye and the sky tips."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("PgWhite", (1.0, 1.0, 0.98), emit=0.12); PALE = mat("PgPale", (0.82, 0.90, 1.0))
BLUE = mat("PgBlue", (0.05, 0.42, 1.0), emit=0.15); BLUEL = mat("PgBlueLight", (0.30, 0.70, 1.0), emit=0.15)
YEL = mat("PgYellow", (1.0, 0.82, 0.08), emit=0.15); GOLD = YEL; GOLDD = mat("PgGoldDark", (0.62, 0.38, 0.05))
NOSE = mat("PgNose", (0.80, 0.70, 0.78))
t = Toy("Pegasus")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.8, 6.6), "Root")
NP = [(0, -2.6, 7.9), (0, -3.4, 9.7), (0, -4.5, 11.2), (0, -5.7, 11.9)]      # a thick arched neck
NW = (2.4, 1.9, 1.5, 1.25)
last = chain(t, "Neck", NP, NW, WHT, "Body")
hp = lambda x, y, z: (x, y + 0.2, z + 1.4)
t.bone("Head", NP[-1], last); t.bone("Jaw", hp(0, -6.0, 9.75), "Head"); t.bone("Forelock", hp(0, -5.5, 11.3), "Head")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Ear" + n, hp(0.5 * s, -5.45, 10.95), "Head")
SH = (1.5, -1.5, 8.3)
wing_bones(t, SH, [4.8, 7.8])
TP = [(0, 4.0, 7.0), (0, 4.9, 7.5), (0, 5.9, 7.2), (0, 6.6, 6.0), (0, 6.9, 4.4), (0, 6.6, 2.6)]
chain(t, "Tail", TP, (0.9, 1.3, 1.5, 1.3, 0.9, 0.15), (BLUE, BLUE, BLUEL, YEL, YEL), "Body")
# body: a deep chest, ribs rising to a tucked waist, round haunches; the gold collar and the orb core
t.seg("Body", WHT, (0, -3.1, 6.9), (0, -1.4, 6.7), (2.4, 3.2), (3.1, 3.8))
t.seg("Body", WHT, (0, -1.4, 6.7), (0, 0.9, 6.9), (3.1, 3.8), (2.5, 2.7))
t.seg("Body", WHT, (0, 0.9, 6.9), (0, 2.0, 7.0), (2.5, 2.7), (2.5, 2.5))
t.seg("Body", WHT, (0, 2.0, 6.95), (0, 4.1, 6.6), (3.2, 3.3), (2.4, 2.3))
t.seg("Body", PALE, (0, -2.8, 4.85), (0, -1.0, 4.82), (1.9, 0.4), (2.0, 0.4))
for s in (-1, 1):
    t.seg("Body", GOLD, (1.3 * s, -2.9, 8.35), (0.0, -3.25, 6.2), (0.46, 0.3), (0.46, 0.3))
core(t, "Body", (0, -3.18, 7.15), 0.5, "epic")
# the crest: six big teeth down the back of the neck, rose to gold; a forelock on its own bone
def along(P, s):
    x = s * (len(P) - 1)
    i = min(int(x), len(P) - 2)
    k = x - i
    return i, tuple(P[i][j] + (P[i + 1][j] - P[i][j]) * k for j in range(3))
for i in range(6):
    sg, p = along(NP, 0.95 - 0.88 * i / 5)
    dy, dz = NP[sg + 1][1] - NP[sg][1], NP[sg + 1][2] - NP[sg][2]
    l = math.hypot(dy, dz)
    ny, nz = dz / l, -dy / l
    w = NW[sg] * 0.5 + (NW[sg + 1] - NW[sg]) * 0.25
    p0 = (0, p[1] + ny * w * 0.7, p[2] + nz * w * 0.7)
    d = (ny * 0.75 + 0.5, nz * 0.75 - 0.25)
    dl = math.hypot(*d)
    L = 1.9 + 0.5 * math.sin(math.pi * i / 5)
    t.seg(f"Neck{sg+1}", (BLUE, BLUE, BLUEL, BLUEL, YEL, YEL)[i], p0, (0, p0[1] + d[0] / dl * L, p0[2] + d[1] / dl * L), (1.7, 0.85), (0.3, 0.3), hint=(1, 0, 0))
t.seg("Forelock", BLUE, hp(0, -5.45, 11.35), hp(0, -6.75, 10.75), (0.9, 0.5), (0.2, 0.15))
# head: small and tapered, carried on the arch; a round cheek, a gold star on the brow
t.seg("Head", WHT, hp(0, -5.5, 10.75), hp(0, -6.7, 9.75), (1.5, 1.6), (1.2, 1.25))
t.seg("Head", WHT, hp(0, -6.7, 9.75), hp(0, -7.45, 8.8), (1.15, 1.15), (0.95, 0.9))
t.seg("Head", NOSE, hp(0, -7.42, 8.84), hp(0, -7.6, 8.62), (0.95, 0.9), (0.82, 0.72))
t.box("Head", WHT, hp(0, -5.7, 9.95), (1.62, 0.95, 0.95))
t.seg("Jaw", WHT, hp(0, -6.0, 9.6), hp(0, -6.95, 8.5), (0.9, 0.45), (0.72, 0.3))
t.seg("Head", GOLD, hp(0, -6.62, 10.68), hp(0, -6.74, 10.78), (0.5, 0.5), hint=(1, 0.63, 0.77))
ex, ey, ez = hp(0.7, -6.2, 10.2)
eye(t, "Head", ex, ey, ez, 0.8, GOLDD, "epic", slant=0.75)
for n, s in (("L", -1), ("R", 1)):
    t.seg("Ear" + n, WHT, hp(0.5 * s, -5.45, 10.95), hp(0.74 * s, -5.2, 12.1), (0.6, 0.38), (0.08, 0.08))
    t.seg("Ear" + n, BLUEL, hp(0.52 * s, -5.58, 11.1), hp(0.7 * s, -5.38, 11.85), (0.3, 0.14), (0.05, 0.05))
# legs: long and slim under a strong upper leg; the hind legs angle back to the hock; gold hooves
for n, s in (("L", -1), ("R", 1)):
    x = 1.0 * s
    b2 = leg2(t, "LegF" + n, "Body", (x, -2.3, 5.5), (x, -2.4, 2.9), (x, -2.3, 0.7), (1.25, 0.66, 0.5), WHT)
    t.box(b2, WHT, (x, -2.4, 2.9), (0.82, 0.86, 0.6))
    t.seg(b2, GOLD, (x, -2.3, 0.75), (x, -2.42, 0.0), (0.62, 0.7), (0.92, 1.05))
    x = 1.05 * s
    b2 = leg2(t, "LegB" + n, "Root", (x, 3.1, 5.7), (x, 4.0, 3.1), (x, 3.4, 0.7), (1.2, 0.72, 0.5), WHT)
    t.seg("LegB" + n, WHT, (x, 2.7, 6.5), (x, 3.75, 3.9), (1.45, 2.3), (1.0, 1.1))
    t.box(b2, WHT, (x, 4.02, 3.1), (0.84, 0.9, 0.62))
    t.seg(b2, GOLD, (x, 3.4, 0.75), (x, 3.28, 0.0), (0.62, 0.7), (0.92, 1.05))
# wings: three plain white slabs with a thin gold edge, a few big feathers
wings(t, SH, [4.8, 7.8], 10.2, 3.8, (WHT, WHT, WHT), YEL, (WHT, PALE), (WHT, PALE), YEL, 4.0, 5.4, 3, 5)
f = t.fit(length=15)
ob, arm = t.build()
def tail(d, u, a, k=1, up=0):
    for i in range(5):
        d[f"Tail{i+1}"] = (up + S(a * 0.5, u, 0.55 * i, k), 0, S(a * (0.6 + 0.25 * i), u, 0.4 + 0.55 * i))
    return d
def idle(u):       # wings held high; the tail swishes, an ear flicks, a hoof paws the ground
    flick = bend(1, u, 0, 3) ** 6 * 26
    paw = bend(1, u, 0.5) ** 3
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Neck1": (S(2, u, 0.5), 0, 0), "Neck2": (S(2, u, 1.0), 0, 0), "Neck3": (S(1.5, u, 1.5), 0, 0),
         "Head": (S(4, u, 1.5), S(8, u, 1.6), 0), "Forelock": (S(8, u, 2.2), 0, S(6, u, 1.8)), "EarL": (flick, 0, 0), "EarR": (S(4, u, 2), 0, S(3, u, 2)),
         "LegFR": (-22 * paw, 0, 0), "LegFR2": (40 * paw + paw * S(12, u, 0, 6), 0, 0)}
    flap(d, "", [(0, 16, 60 + S(3, u, 0.8)), (0, 6, -24 + S(3, u, 1.4)), (0, 4, -14 + S(3, u, 2.0))])
    return fill(tail(d, u, 7), t)
def walk(u):       # a high-stepping walk, neck nodding, wings tucked up
    A = 18
    d = {"Body": (S(1.2, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Neck1": (S(3, u, 0.8, 2), 0, 0), "Neck2": (S(2, u, 1.1, 2), 0, 0), "Head": (S(5, u, 1.4, 2), 0, 0),
         "Forelock": (S(10, u, 2, 2), 0, 0), "EarL": (S(5, u, 2, 2), 0, 0), "EarR": (S(5, u, 2.4, 2), 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(38, u, 1.2), 0, 0), "LegFR2": (bend(-38, u, 1.2), 0, 0), "LegBR2": (bend(24, u, 1.5), 0, 0), "LegBL2": (bend(-24, u, 1.5), 0, 0)}
    flap(d, "", [(0, 30, 64 + S(4, u, 0.5, 2)), (0, 10, -56 + S(4, u, 1.1, 2)), (0, 5, -32 + S(4, u, 1.7, 2))])
    return fill(tail(d, u, 9, 2), t)
def hover(u):      # galloping on air: the legs keep cantering under it, the tail streaming out behind
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.35 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Neck1": (6, 0, 0), "Neck2": (4, 0, 0), "Head": (-8 + S(2.5, u, 2.4), 0, 0),
         "Forelock": (-14 + S(6, u, 1), 0, 0), "EarL": (12, 0, 0), "EarR": (12, 0, 0),
         "LegFL": (-20 + S(16, u), 0, 0), "LegFR": (-20 + S(16, u, 1.2), 0, 0), "LegFL2": (40 + S(20, u, 0.6), 0, 0), "LegFR2": (40 + S(20, u, 1.8), 0, 0),
         "LegBL": (24 + S(14, u, 2.0), 0, 0), "LegBR": (24 + S(14, u, 3.0), 0, 0), "LegBL2": (30 + S(16, u, 2.6), 0, 0), "LegBR2": (30 + S(16, u, 3.6), 0, 0)}
    flap(d, "", [S(38, u), S(26, u, 0.7), S(20, u, 1.4)])
    return fill(tail(d, u, 6, 1, 9), t)
def signature(u):  # the reveal: it rears, forelegs kicking, wings thrown wide and beating, the tail lashing
    e = envelope(u)
    d = {"Body": (-42 * e, 0, 0, 0), "Neck1": (10 * e, 0, 0), "Neck2": (8 * e, 0, 0), "Neck3": (6 * e, 0, 0), "Head": (6 * e + e * S(6, u, 0, 4), 0, 0),
         "Forelock": (e * S(14, u, 0, 4), 0, 0), "Jaw": (18 * e, 0, 0), "EarL": (18 * e, 0, 0), "EarR": (18 * e, 0, 0),
         "LegFL": (-46 * e + e * S(18, u, 0, 3), 0, 0), "LegFR": (-38 * e + e * S(-18, u, 0, 3), 0, 0),
         "LegFL2": (e * (52 + S(24, u, 0.8, 3)), 0, 0), "LegFR2": (e * (52 - S(24, u, 0.8, 3)), 0, 0), "LegBL2": (-12 * e, 0, 0), "LegBR2": (-12 * e, 0, 0)}
    flap(d, "", [(0, 16 - 16 * e, 60 - 34 * e + e * S(14, u, 0, 3)), (0, 6 - 6 * e, -24 + 34 * e + e * S(10, u, 0.7, 3)), (0, 4 - 4 * e, -14 + 22 * e + e * S(8, u, 1.4, 3))])
    return fill(tail(d, u, 5 + 8 * e, 2, 5 * e), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
takeoff_land(arm, idle, hover)
result = report(ob)
