"""Magma Dragon (Legendary, Geyser Flats, a hybrid; 25 studs nose to tail). Toy style, the beast plan.
Third pass (Nov 11): its own body plan, so it is no longer the Frost Dragon in other colours. A walking
volcano: low, wide and heavy on short splayed legs, a short thick neck carrying a huge head low and
forward, bull horns swept forward, an underbite with two tusks, a crater cone on its shoulders with the
fire showing in it, short broad wings held half folded, and a thick tail dragging a spiked club.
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
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.6, 3.6), "Root")
NP = [(0, -3.0, 5.0), (0, -4.3, 5.4), (0, -5.4, 5.5)]
last = chain(t, "Neck", NP, (2.9, 2.7, 2.5), (BAS, BASL), "Body")
HO, HP, K = (0, -5.0, 9.2), NP[-1], 1.6           # the head is drawn about HO at life size, then grown and set on the neck
h = lambda p: (p[0] * K, HP[1] + (p[1] - HO[1]) * K, HP[2] + (p[2] - HO[2]) * K)
def hseg(b, m, p0, p1, s0, s1=None, hint=None):
    t.seg(b, m, h(p0), h(p1), (s0[0] * K, s0[1] * K), (s1[0] * K, s1[1] * K) if s1 else None, hint)
t.bone("Head", HP, last); t.bone("Jaw", h((0, -5.4, 8.7)), "Head")
SH = (2.3, -0.9, 5.3)
wing_bones(t, SH, [5.6])
TP = [(0, 3.0, 3.7), (0, 4.7, 3.0), (0, 6.4, 2.4), (0, 8.0, 2.1), (0, 9.4, 2.2)]
lastT = chain(t, "Tail", TP, (3.0, 2.4, 1.9, 1.5, 1.2), (BAS, BASL, BAS, BASL), "Body")
# body: a low wide barrel, a deep chest, heavy haunches; the molten belly; glowing cracks down the flanks
t.seg("Body", BAS, (0, -3.0, 3.8), (0, 3.2, 3.6), (4.8, 3.6), (4.0, 3.0))
t.seg("Body", BAS, (0, -3.7, 3.9), (0, -2.4, 3.8), (3.6, 3.2), (4.9, 3.8))
t.seg("Body", BASL, (0, 1.3, 3.8), (0, 3.5, 3.5), (5.0, 3.3), (4.0, 2.6))
for i, y in enumerate((-2.9, -1.4, 0.1, 1.6)):
    t.seg("Body", MAG if i % 2 == 0 else MAGY, (0, y, 1.95), (0, y + 1.35, 1.95), (3.3 - 0.15 * i, 0.5), (3.1 - 0.15 * i, 0.5))
core(t, "Body", (0, -3.72, 3.0), 0.6, "legendary")
for s in (-1, 1):
    for j, (y0, z0, y1, z1) in enumerate(((-2.2, 4.6, -1.5, 3.1), (0.6, 4.7, 1.3, 3.2), (2.0, 4.4, 2.6, 3.1))):
        t.seg("Body", MAG, (2.45 * s, y0, z0), (2.4 * s, y1, z1), (0.3, 0.14), (0.16, 0.14), hint=(1, 0, 0))
# the crater: a cone on the shoulders, the fire showing at its top and running down its sides, a broken rim
CZ = 5.6
t.seg("Body", BASL, (0, -0.9, CZ - 0.3), (0, -0.9, CZ + 2.9), (4.4, 4.4), (2.3, 2.3))
t.box("Body", MAGY, (0, -0.9, CZ + 2.95), (1.9, 1.9, 0.3))
for dx, dy, hh in ((1.0, 1.0, 1.0), (-1.0, 1.0, 0.7), (1.0, -1.0, 0.6), (-1.0, -1.0, 1.1)):
    t.seg("Body", BAS, (dx, -0.9 + dy, CZ + 2.7), (dx * 1.1, -0.9 + dy * 1.1, CZ + 2.9 + hh), (0.7, 0.7), (0.2, 0.2))
for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    t.seg("Body", MAG, (dx * 1.22, -0.9 + dy * 1.22, CZ + 2.75), (dx * 1.95, -0.9 + dy * 1.95, CZ + 0.6), (0.55, 0.12), (0.2, 0.12), hint=(dy, dx, 0))
for i, y in enumerate((1.4, 2.6)):                 # two plates behind the cone
    t.seg("Body", BASL, (0, y, 5.2 - 0.25 * i), (0, y + 0.8, 6.9 - 0.6 * i), (0.7, 1.5), (0.25, 0.3))
    t.box("Body", MAG, (0, y + 0.15, 5.32 - 0.25 * i), (0.82, 1.0, 0.16))
t.box("Neck1", MAG, (0, -3.7, 6.42), (1.0, 0.9, 0.16)); t.box("Neck2", MAG, (0, -4.9, 6.72), (1.0, 0.7, 0.16))
# head: a broad skull and square snout, a nose horn, bull horns swept forward, an underbite with two tusks
hseg("Head", BAS, (0, -4.6, 9.6), (0, -6.2, 9.3), (2.2, 1.8), (1.8, 1.4))
hseg("Head", BASL, (0, -6.2, 9.3), (0, -7.5, 8.95), (1.7, 1.25), (1.4, 0.95))
hseg("Head", HORN, (0, -7.0, 9.3), (0, -7.5, 10.1), (0.5, 0.5), (0.08, 0.08))
hseg("Jaw", BAS, (0, -5.5, 8.45), (0, -7.9, 8.2), (1.75, 0.6), (1.5, 0.5))
hseg("Jaw", MAG, (0, -5.8, 8.78), (0, -7.6, 8.5), (1.2, 0.14), (1.0, 0.14))
for s in (-1, 1):
    hseg("Jaw", CLAW, (0.62 * s, -7.55, 8.45), (0.66 * s, -7.65, 9.3), (0.32, 0.32), (0.06, 0.06))
    hseg("Head", MAGY, (0.45 * s, -7.42, 9.2), (0.45 * s, -7.54, 9.2), (0.24, 0.2))
    H = [(0.95 * s, -4.8, 10.1), (1.9 * s, -5.0, 10.5), (2.3 * s, -6.1, 10.6), (2.1 * s, -7.3, 11.1)]
    for i, w in enumerate((0.85, 0.7, 0.52)):
        hseg("Head", HORN, H[i], H[i + 1], (w, w), (w * 0.8 if i < 2 else 0.1, w * 0.8 if i < 2 else 0.1))
    hseg("Head", MAG, (1.12 * s, -5.0, 9.2), (1.12 * s, -5.9, 8.95), (0.1, 0.18), (0.1, 0.12))
ey = h((0, -5.6, 9.8))
eye(t, "Head", 1.03 * K, ey[1], ey[2], 0.9 * K, BAS, "legendary")
for name, parent, x, y in (("LegFL", "Body", -2.35, -2.3), ("LegFR", "Body", 2.35, -2.3), ("LegBL", "Root", -2.3, 2.5), ("LegBR", "Root", 2.3, 2.5)):
    ky = y - 0.1 if y < 0 else y + 0.4
    s = 1 if x > 0 else -1
    xo = x + 0.45 * s                                # elbows out: short legs set wide
    b2 = leg2(t, name, parent, (x, y, 3.1), (xo, ky, 1.7), (xo, y, 0.6), (2.1, 1.55, 1.4), BAS, BASL)
    t.box(b2, BAS, (xo, y - 0.35, 0.35), (1.9, 2.3, 0.7))
    t.box(name, MAG, (x + 1.12 * s, (y + ky) / 2, 2.5), (0.12, 0.34, 1.0))
    for dx in (-0.55, 0, 0.55):
        t.seg(b2, CLAW, (xo + dx, y - 1.45, 0.45), (xo + dx * 1.2, y - 2.15, 0.06), (0.38, 0.34), (0.06, 0.06))
for i in (0, 1, 2):
    p, q = TP[i], TP[i + 1]
    t.seg(f"Tail{i+1}", BASL, (0, p[1] + 0.3, p[2] + 1.2 - 0.25 * i), (0, p[1] + 1.0, p[2] + 2.3 - 0.5 * i), (0.6, 1.2 - 0.2 * i), (0.2, 0.25))
    t.box(f"Tail{i+1}", MAG, (0, (p[1] + q[1]) / 2 + 0.3, (p[2] + q[2]) / 2 + 1.28 - 0.26 * i), (0.6 - 0.08 * i, 0.7, 0.14))
tip = TP[-1]
t.box(lastT, BASL, (tip[0], tip[1] + 0.7, tip[2]), (2.3, 2.3, 2.3))                              # the tail club
for d in ((0.9, 0.3, 0.3), (-0.9, 0.3, 0.3), (0, 0.4, 0.9), (0, 0.4, -0.9), (0, 1, 0.05)):
    shard(t, lastT, BASL, MAG, (tip[0] + d[0] * 0.8, tip[1] + 0.7 + d[1] * 0.4, tip[2] + d[2] * 0.8), d, 2.1, 0.7)
membrane_wings(t, SH, 5.6, 9.4, BAS, EMB, EMBL, GOLDT, claw=CLAW, Lin=4.6, Lout=5.0, win=2.6, wout=2.2, nin=2, nout=4)
f = t.fit(length=25)
ob, arm = t.build()
REST = [(0, 38, 56), (0, 26, -84)]                  # wings half folded: the arm up and back, the hand hanging behind it
def wing(d, u, a=3, k=1):
    (_, s1, l1), (_, s2, l2) = REST
    return flap(d, "", [(0, s1, l1 + S(a, u, 0.8, k)), (0, s2, l2 + S(a, u, 1.4, k))])
def idle(u):       # slow, heavy breaths, the jaw hanging open on a glow, the club dragging from side to side
    d = {"Body": (S(0.8, u), 0, 0, S(0.07 * f, u)), "Head": (S(2.5, u, 1.0), S(8, u, 1.6), 0), "Jaw": (6 + bend(10, u, 2), 0, 0)}
    wing(d, u)
    return fill(sway(sway(d, "Tail", 4, u, 6, 1, 0.2), "Neck", 2, u, 2.5), t)
def walk(u):       # a heavy roll from side to side on the short legs
    A = 13
    d = {"Body": (S(1.0, u, 0, 2), 0, S(3.5, u), S(0.12 * f, u, 0.5, 2)), "Head": (S(3, u, 1.4, 2), 0, S(-2.5, u, 0.3)), "Jaw": (6, 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(22, u, 1.2), 0, 0), "LegFR2": (bend(-22, u, 1.2), 0, 0), "LegBR2": (bend(18, u, 1.5), 0, 0), "LegBL2": (bend(-18, u, 1.5), 0, 0)}
    wing(d, u, 4, 2)
    return fill(sway(sway(d, "Tail", 4, u, 9, 2, 0.2), "Neck", 2, u, 2.5, 2, 1.0), t)
def hover(u):
    d = {"Root": (0, 0, 0, 6 * f + S(0.5 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Head": (4 + S(2.5, u, 2.4), 0, 0), "Jaw": (8, 0, 0),
         "LegFL": (26 + S(5, u, 2.0), 0, 0), "LegFR": (26 + S(5, u, 2.3), 0, 0), "LegFL2": (30, 0, 0), "LegFR2": (30, 0, 0),
         "LegBL": (-26 + S(5, u, 2.0), 0, 0), "LegBR": (-26 + S(5, u, 2.4), 0, 0), "LegBL2": (34, 0, 0), "LegBR2": (34, 0, 0)}
    flap(d, "", [S(40, u), S(30, u, 0.7)])
    return fill(sway(d, "Tail", 4, u, 7, 1, 0.5), t)
def signature(u):  # the reveal: it rears and roars, wings wide, then slams back down, the club lashing
    e = envelope(u)
    slam = max(0.0, 1 - abs(u - 0.82) / 0.06)
    (_, s1, l1), (_, s2, l2) = REST
    d = {"Body": (-26 * e + 5 * slam, 0, 0, -0.25 * f * slam), "Neck1": (-8 * e, 0, 0), "Neck2": (-8 * e, 0, 0),
         "Head": (-10 * e + e * S(3, u, 0, 4) + 10 * slam, 0, 0), "Jaw": (6 + 36 * e, 0, 0),
         "LegFL": (-30 * e + e * S(12, u, 0, 3), 0, 0), "LegFR": (-22 * e + e * S(-12, u, 0, 3), 0, 0), "LegFL2": (e * (24 + S(12, u, 0.8, 3)), 0, 0), "LegFR2": (e * (24 - S(12, u, 0.8, 3)), 0, 0),
         "LegBL2": (-8 * e, 0, 0), "LegBR2": (-8 * e, 0, 0)}
    flap(d, "", [(0, s1 * (1 - e), l1 - 16 * e + e * S(12, u, 0, 3)), (0, s2 * (1 - e), l2 * (1 - e) + 6 * e + e * S(9, u, 0.7, 3))])
    for i in range(4):
        d[f"Tail{i+1}"] = (8 * e + S(3, u, 0.6 * i, 2), 0, S(6 + 12 * e, u, 0.4 + 0.6 * i, 2))
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature, 1)
takeoff_land(arm, idle, hover)
result = report(ob)
