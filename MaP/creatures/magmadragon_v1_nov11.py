"""Magma Dragon (Legendary, Geyser Flats, a hybrid; 25 studs nose to tail). Toy style, the beast plan. Black
basalt with the fire showing through: a glowing molten belly, glowing cracks along its flanks, neck and
tail, basalt plates down its spine, heavy curled horns, ember-red wings and a spiked tail club.
Signature: it rears, roars, and slams back down."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

BAS = mat("MdBasalt", (0.10, 0.09, 0.10)); BASL = mat("MdBasaltLight", (0.24, 0.21, 0.21)); HORN = mat("MdHorn", (0.36, 0.28, 0.24))
MAG = mat("MdMagma", (1.0, 0.30, 0.01), studs=False, emit=1.0); MAGY = mat("MdMagmaYellow", (1.0, 0.70, 0.10), studs=False, emit=1.2)
EMB = mat("MdEmber", (0.86, 0.16, 0.03)); EMBL = mat("MdEmberLight", (1.0, 0.48, 0.05)); GOLDT = mat("MdGoldTip", (1.0, 0.78, 0.16)); CLAW = mat("MdClaw", (0.88, 0.78, 0.62))
t = Toy("MagmaDragon")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 3.0, 4.6), "Root")
NP = [(0, -2.9, 6.0), (0, -3.8, 7.2), (0, -4.5, 8.3), (0, -5.0, 9.2)]
last = chain(t, "Neck", NP, (2.5, 2.1, 1.8, 1.7), (BAS, BASL, BAS), "Body")
HP, K = NP[-1], 1.35
h = lambda p: (p[0] * K, HP[1] + (p[1] - HP[1]) * K, HP[2] + (p[2] - HP[2]) * K)
def hseg(b, m, p0, p1, s0, s1=None, hint=None):
    t.seg(b, m, h(p0), h(p1), (s0[0] * K, s0[1] * K), (s1[0] * K, s1[1] * K) if s1 else None, hint)
t.bone("Head", HP, last); t.bone("Jaw", h((0, -5.4, 8.7)), "Head")
SH = (1.8, -1.6, 6.9)
wing_bones(t, SH, [6.8])
TP = [(0, 3.4, 4.8), (0, 5.2, 4.2), (0, 7.0, 3.6), (0, 8.8, 3.4), (0, 10.4, 3.7), (0, 11.8, 4.1)]
lastT = chain(t, "Tail", TP, (2.4, 1.9, 1.5, 1.15, 0.9, 0.75), (BAS, BASL, BAS, BASL, BAS), "Body")
# body: a heavy barrel and chest; the molten belly; glowing cracks; basalt plates down the spine
t.seg("Body", BAS, (0, -2.8, 4.9), (0, 3.4, 4.7), (3.7, 3.5), (3.2, 3.0))
t.seg("Body", BAS, (0, -3.4, 5.1), (0, -2.2, 4.9), (2.7, 3.0), (3.8, 3.9))
t.seg("Body", BASL, (0, 1.5, 4.9), (0, 3.7, 4.6), (3.95, 3.3), (3.3, 2.7))
for i, y in enumerate((-2.7, -1.25, 0.2, 1.65)):
    t.seg("Body", MAG if i % 2 == 0 else MAGY, (0, y, 3.1), (0, y + 1.3, 3.1), (2.6 - 0.12 * i, 0.5), (2.4 - 0.12 * i, 0.5))
core(t, "Body", (0, -3.42, 5.3), 0.55, "legendary")
for s in (-1, 1):
    for j, (y0, z0, y1, z1) in enumerate(((-2.0, 5.6, -1.2, 4.3), (-0.6, 5.9, 0.3, 4.5), (0.9, 5.7, 1.8, 4.4))):
        t.seg("Body", MAG, (1.88 * s, y0, z0), (1.84 * s, y1, z1), (0.26, 0.12), (0.14, 0.12), hint=(1, 0, 0))
for i, y in enumerate((-2.3, -1.0, 0.3, 1.6, 2.8)):
    t.seg("Body", BASL, (0, y, 6.5 - 0.06 * i), (0, y + 0.7, 8.1 - 0.3 * i), (0.6, 1.5 - 0.1 * i), (0.25, 0.3))
    t.box("Body", MAG, (0, y + 0.15, 6.62 - 0.06 * i), (0.72, 1.0, 0.16))
for i in range(3):
    a, b = NP[i], NP[i + 1]
    t.box(f"Neck{i+1}", MAG, (0, (a[1] + b[1]) / 2 + 0.75, (a[2] + b[2]) / 2 + 0.7), (0.9, 0.18, 0.5))
# head: a broad skull and square snout, a glowing mouth, heavy curled horns, a chin spike
hseg("Head", BAS, (0, -4.6, 9.6), (0, -6.2, 9.3), (2.1, 1.8), (1.7, 1.4))
hseg("Head", BASL, (0, -6.2, 9.3), (0, -7.6, 8.95), (1.6, 1.25), (1.3, 0.95))
hseg("Jaw", BAS, (0, -5.6, 8.5), (0, -7.4, 8.3), (1.4, 0.45), (1.1, 0.35))
hseg("Jaw", MAG, (0, -5.8, 8.78), (0, -7.2, 8.6), (1.0, 0.14), (0.8, 0.14))
for s in (-1, 1):
    hseg("Head", CLAW, (0.6 * s, -7.0, 8.8), (0.6 * s, -7.05, 8.3), (0.26, 0.26), (0.06, 0.06))
    hseg("Head", MAGY, (0.42 * s, -7.5, 9.25), (0.42 * s, -7.62, 9.25), (0.24, 0.2))
    H = [(0.8 * s, -4.7, 10.4), (1.6 * s, -3.6, 11.1), (2.1 * s, -2.4, 10.6), (2.0 * s, -1.9, 9.6)]
    for i, w in enumerate((0.85, 0.68, 0.5)):
        hseg("Head", HORN, H[i], H[i + 1], (w, w), (w * 0.8 if i < 2 else 0.1, w * 0.8 if i < 2 else 0.1))
    hseg("Head", MAG, (1.06 * s, -5.0, 9.2), (1.06 * s, -5.9, 8.95), (0.1, 0.18), (0.1, 0.12))
ey = h((0, -5.6, 9.8))
eye(t, "Head", 0.98 * K, ey[1], ey[2], 0.9 * K, BAS, "legendary")
for name, parent, x, y in (("LegFL", "Body", -1.5, -2.4), ("LegFR", "Body", 1.5, -2.4), ("LegBL", "Root", -1.55, 2.8), ("LegBR", "Root", 1.55, 2.8)):
    ky = y - 0.1 if y < 0 else y + 0.4
    s = 1 if x > 0 else -1
    b2 = leg2(t, name, parent, (x, y, 4.1), (x, ky, 2.0), (x, y, 0.5), (1.75, 1.2, 1.1), BAS, BASL)
    t.box(b2, BAS, (x, y - 0.3, 0.3), (1.5, 1.8, 0.6))
    t.box(name, MAG, (x + 0.9 * s, (y + ky) / 2, 3.1), (0.12, 0.3, 1.2))
    for dx in (-0.4, 0, 0.4):
        t.seg(b2, CLAW, (x + dx, y - 1.15, 0.4), (x + dx * 1.2, y - 1.8, 0.06), (0.32, 0.3), (0.06, 0.06))
for i in (1, 2, 3):
    p = TP[i]
    t.box(f"Tail{i+1}", MAG, (0, p[1] + 0.8, p[2] + 0.62 - 0.1 * i), (0.6 - 0.08 * i, 1.0, 0.14))
tip = TP[-1]
t.box(lastT, BASL, (tip[0], tip[1] + 0.5, tip[2]), (1.7, 1.7, 1.7))                              # the tail club
for d in ((0.9, 0.3, 0.3), (-0.9, 0.3, 0.3), (0, 0.4, 0.9), (0, 0.4, -0.9), (0, 1, 0.05)):
    shard(t, lastT, BASL, MAG, (tip[0] + d[0] * 0.5, tip[1] + 0.5, tip[2] + d[2] * 0.5), d, 1.9, 0.6)
membrane_wings(t, SH, 6.8, 12.2, BAS, EMB, EMBL, GOLDT, claw=CLAW, Lin=6.2, Lout=6.8, win=2.7, wout=2.4, nin=3, nout=5)
f = t.fit(length=25)
ob, arm = t.build()
def idle(u):       # wings raised; slow, heavy breaths, the jaw hanging open on a glow, the club swinging low
    d = {"Body": (S(0.8, u), 0, 0, S(0.08 * f, u)), "Head": (S(2.5, u, 1.0), S(9, u, 1.6), 0), "Jaw": (6 + bend(10, u, 2), 0, 0)}
    flap(d, "", [(0, 12, 50 + S(3, u, 0.8)), (0, 5, -24 + S(3, u, 1.4))])
    return fill(sway(sway(d, "Tail", 5, u, 7, 1, 0.4), "Neck", 3, u, 2.5), t)
def walk(u):
    A = 15
    d = {"Body": (S(1.2, u, 0, 2), 0, S(2, u), S(0.14 * f, u, 0.5, 2)), "Head": (S(3, u, 1.4, 2), 0, S(1.5, u, 0.8)), "Jaw": (6, 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(24, u, 1.2), 0, 0), "LegFR2": (bend(-24, u, 1.2), 0, 0), "LegBR2": (bend(20, u, 1.5), 0, 0), "LegBL2": (bend(-20, u, 1.5), 0, 0)}
    flap(d, "", [(0, 26, 60 + S(4, u, 0.5, 2)), (0, 8, -50 + S(4, u, 1.1, 2))])
    return fill(sway(sway(d, "Tail", 5, u, 10, 2, 0.4), "Neck", 3, u, 2.5, 2, 1.0), t)
def hover(u):
    d = {"Root": (0, 0, 0, 6 * f + S(0.4 * f, u, 1.9)), "Body": (-10 + S(2, u, 1.2), 0, 0, 0), "Head": (6 + S(2.5, u, 2.4), 0, 0), "Jaw": (8, 0, 0),
         "LegFL": (30 + S(5, u, 2.0), 0, 0), "LegFR": (30 + S(5, u, 2.3), 0, 0), "LegFL2": (34, 0, 0), "LegFR2": (34, 0, 0),
         "LegBL": (-30 + S(5, u, 2.0), 0, 0), "LegBR": (-30 + S(5, u, 2.4), 0, 0), "LegBL2": (38, 0, 0), "LegBR2": (38, 0, 0)}
    flap(d, "", [S(36, u), S(28, u, 0.7)])
    return fill(sway(d, "Tail", 5, u, 7, 1, 0.5), t)
def signature(u):  # the reveal: it rears and roars, wings wide, then slams back down, the club lashing
    e = envelope(u)
    slam = max(0.0, 1 - abs(u - 0.82) / 0.06)
    d = {"Body": (-34 * e + 5 * slam, 0, 0, -0.25 * f * slam), "Neck1": (8 * e, 0, 0), "Neck2": (6 * e, 0, 0),
         "Head": (-12 * e + e * S(3, u, 0, 4) + 10 * slam, 0, 0), "Jaw": (6 + 34 * e, 0, 0),
         "LegFL": (-36 * e + e * S(12, u, 0, 3), 0, 0), "LegFR": (-28 * e + e * S(-12, u, 0, 3), 0, 0), "LegFL2": (e * (26 + S(12, u, 0.8, 3)), 0, 0), "LegFR2": (e * (26 - S(12, u, 0.8, 3)), 0, 0),
         "LegBL2": (-10 * e, 0, 0), "LegBR2": (-10 * e, 0, 0)}
    flap(d, "", [(0, 12 - 12 * e, 50 - 26 * e + e * S(12, u, 0, 3)), (0, 5 - 5 * e, -24 + 30 * e + e * S(9, u, 0.7, 3))])
    for i in range(5):
        d[f"Tail{i+1}"] = (10 * e + S(3, u, 0.6 * i, 2), 0, S(6 + 10 * e, u, 0.4 + 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature, 1)
takeoff_land(arm, idle, hover)
result = report(ob)
