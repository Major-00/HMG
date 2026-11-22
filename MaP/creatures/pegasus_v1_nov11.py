"""Pegasus (Epic, Meadow, a hybrid; 15 studs nose to tail). Toy style, the beast plan.
A white winged horse with a sunrise mane and tail (rose and gold strips), gold hooves, and broad
gold-edged white wings on three slabs."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

WHT = mat("PgWhite", (0.97, 0.96, 0.92)); PALE = mat("PgPale", (0.84, 0.88, 0.94)); GOLD = mat("PgGold", (1.0, 0.72, 0.12)); GOLDD = mat("PgGoldDark", (0.62, 0.38, 0.05))
ROSE = mat("PgRose", (1.0, 0.42, 0.55)); NOSE = mat("PgNose", (0.80, 0.62, 0.66))
t = Toy("Pegasus")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 2.6, 5.4), "Root")
NP = [(0, -2.7, 6.6), (0, -3.6, 8.0), (0, -4.2, 9.2)]
last = chain(t, "Neck", NP, (1.9, 1.5, 1.3), WHT, "Body")
t.bone("Mane", (0, -3.0, 8.4), "Neck1"); t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -4.9, 8.4), "Head")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Ear" + n, (0.45 * s, -3.9, 10.1), "Head")
SH = (1.3, -1.4, 6.9)
wing_bones(t, SH, [4.4, 7.2])
TP = [(0, 3.4, 5.6), (0, 4.2, 5.4), (0, 4.8, 4.6)]
chain(t, "Tail", TP, (0.9, 0.75, 0.6), WHT, "Body")
t.seg("Body", WHT, (0, -2.6, 5.6), (0, 3.0, 5.5), (2.6, 2.8), (2.5, 2.6))
t.seg("Body", WHT, (0, -3.2, 5.8), (0, -2.2, 5.6), (2.0, 2.6), (2.7, 3.2))
t.seg("Body", WHT, (0, 2.2, 5.7), (0, 3.5, 5.3), (2.6, 2.7), (2.1, 2.0))
core(t, "Body", (0, -3.22, 5.95), 0.45, "epic")
# mane: rose and gold strips down the back of the neck, falling to both sides; a forelock
for i in range(7):
    k = i / 6
    p0 = (0, -3.9 + 2.0 * k, 9.7 - 2.9 * k)
    s = -1 if i % 2 else 1
    t.seg("Mane", ROSE if i % 2 else GOLD, p0, (0.95 * s, p0[1] + 0.7, p0[2] - 2.0), (0.8, 0.3), (0.14, 0.1), hint=(0, 1, 0))
t.seg("Head", WHT, (0, -3.9, 9.5), (0, -5.2, 8.9), (1.4, 1.5), (1.1, 1.2))
t.seg("Head", WHT, (0, -5.2, 8.9), (0, -6.3, 8.3), (1.1, 1.15), (0.95, 0.9))
t.seg("Head", NOSE, (0, -6.25, 8.32), (0, -6.5, 8.2), (0.95, 0.9), (0.85, 0.75))
t.seg("Jaw", WHT, (0, -5.0, 8.35), (0, -6.1, 7.85), (0.85, 0.4), (0.75, 0.3))
for i, dx in enumerate((-0.3, 0.3)):
    t.seg("Head", GOLD if i else ROSE, (dx, -4.2, 10.0), (dx * 1.5, -5.1, 9.2), (0.55, 0.25), (0.1, 0.08))
for n, s in (("L", -1), ("R", 1)):
    t.seg("Ear" + n, WHT, (0.45 * s, -3.9, 10.1), (0.62 * s, -3.7, 10.95), (0.45, 0.3), (0.08, 0.08))
eye(t, "Head", 0.66, -4.55, 9.35, 0.7, GOLDD, "epic")
# legs: two joints each, gold hooves, a tuft at each fetlock
for name, parent, x, y in (("LegFL", "Body", -0.85, -2.3), ("LegFR", "Body", 0.85, -2.3), ("LegBL", "Root", -0.85, 2.6), ("LegBR", "Root", 0.85, 2.6)):
    ky = y if y < 0 else y + 0.3
    b2 = leg2(t, name, parent, (x, y, 4.5), (x, ky, 2.4), (x, y - 0.05, 0.6), (1.0, 0.68, 0.56), WHT)
    t.box(b2, GOLD, (x, y - 0.1, 0.3), (0.82, 0.92, 0.6))
    t.seg(b2, ROSE, (x, y + 0.3, 1.0), (x, y + 0.75, 0.35), (0.5, 0.25), (0.1, 0.08))
# tail: long strips off a short dock
for i in range(7):
    b = "Tail1" if i < 3 else "Tail2"
    dx = (i % 3 - 1) * 0.3
    p0 = (dx, 3.9 + 0.12 * i, 5.4 - 0.1 * i)
    t.seg(b, ROSE if i % 2 else GOLD, p0, (dx * 2.2, p0[1] + 1.5, p0[2] - 3.4 - 0.15 * (i % 3)), (0.7, 0.3), (0.12, 0.1))
wings(t, SH, [4.4, 7.2], 9.0, 3.0, (WHT, WHT, PALE), GOLD, (WHT, PALE), (WHT, PALE), GOLD, 3.3, 4.3, 4, 6)
f = t.fit(length=15)
ob, arm = t.build()
def tail(d, u, a, k=1):
    d["Tail1"] = (S(a * 0.6, u, 0, k), 0, S(a, u, 0.4)); d["Tail2"] = (S(a * 0.6, u, 0.6, k), 0, S(a * 1.3, u, 1.0))
    return d
def idle(u):       # wings half raised; a tail swish, an ear flick, a hoof pawing the ground
    flick = bend(1, u, 0, 3) ** 6 * 24
    paw = bend(1, u, 0.5) ** 3
    d = {"Body": (S(0.5, u), 0, 0, S(0.06 * f, u)), "Neck1": (S(2, u, 0.5), 0, 0), "Neck2": (S(2, u, 1.0), 0, 0), "Mane": (S(3, u, 1.2), 0, S(2, u, 0.4)),
         "Head": (S(3, u, 1.5), S(7, u, 1.6), 0), "EarL": (flick, 0, 0), "EarR": (0, 0, S(3, u, 2)),
         "LegFR": (-22 * paw, 0, 0), "LegFR2": (40 * paw + paw * S(12, u, 0, 6), 0, 0)}
    return fill(tail(flap(d, "", [46 + S(3, u, 0.8), -30 + S(3, u, 1.4), -20 + S(3, u, 2.0)]), u, 9), t)
def walk(u):
    A = 18
    d = {"Body": (S(1.2, u, 0, 2), 0, S(1.5, u), S(0.14 * f, u, 0.5, 2)), "Neck1": (S(4, u, 0.8, 2), 0, 0), "Mane": (S(5, u, 1.4, 2), 0, 0), "Head": (S(4, u, 1.4, 2), 0, 0),
         "LegFL": (S(A, u), 0, 0), "LegBR": (S(A, u, 0.3), 0, 0), "LegFR": (S(-A, u), 0, 0), "LegBL": (S(-A, u, 0.3), 0, 0),
         "LegFL2": (bend(30, u, 1.2), 0, 0), "LegFR2": (bend(-30, u, 1.2), 0, 0), "LegBR2": (bend(24, u, 1.5), 0, 0), "LegBL2": (bend(-24, u, 1.5), 0, 0)}
    return fill(tail(flap(d, "", [58 + S(4, u, 0.5, 2), -52 + S(4, u, 1.1, 2), -34 + S(4, u, 1.7, 2)]), u, 12, 2), t)
def hover(u):      # galloping on air: the legs keep cantering under it
    d = {"Root": (0, 0, 0, 5.5 * f + S(0.35 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Neck1": (5, 0, 0), "Mane": (S(6, u, 2.2), 0, 0), "Head": (4 + S(2.5, u, 2.4), 0, 0),
         "LegFL": (-20 + S(16, u), 0, 0), "LegFR": (-20 + S(16, u, 1.2), 0, 0), "LegFL2": (40 + S(20, u, 0.6), 0, 0), "LegFR2": (40 + S(20, u, 1.8), 0, 0),
         "LegBL": (24 + S(14, u, 2.0), 0, 0), "LegBR": (24 + S(14, u, 3.0), 0, 0), "LegBL2": (30 + S(16, u, 2.6), 0, 0), "LegBR2": (30 + S(16, u, 3.6), 0, 0)}
    return fill(tail(flap(d, "", [S(34, u), S(22, u, 0.7), S(18, u, 1.4)]), u, 8), t)
def signature(u):  # the reveal: it rears, forelegs kicking, wings spread wide, mane tossing
    e = envelope(u)
    d = {"Body": (-40 * e, 0, 0, 0), "Neck1": (12 * e, 0, 0), "Neck2": (8 * e, 0, 0), "Mane": (e * S(8, u, 0, 3), 0, e * S(6, u, 0.5, 3)), "Head": (-6 * e + e * S(5, u, 0, 4), 0, 0),
         "Jaw": (16 * e, 0, 0), "EarL": (14 * e, 0, 0), "EarR": (14 * e, 0, 0),
         "LegFL": (-44 * e + e * S(16, u, 0, 3), 0, 0), "LegFR": (-36 * e + e * S(-16, u, 0, 3), 0, 0),
         "LegFL2": (e * (50 + S(22, u, 0.8, 3)), 0, 0), "LegFR2": (e * (50 - S(22, u, 0.8, 3)), 0, 0), "LegBL2": (-12 * e, 0, 0), "LegBR2": (-12 * e, 0, 0)}
    return fill(tail(flap(d, "", [46 - 16 * e + e * S(8, u, 0, 3), -30 + 32 * e + e * S(6, u, 0.7, 3), -20 + 26 * e + e * S(6, u, 1.4, 3)]), u, 6 + 10 * e, 2), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Hover", 30, hover); clip(arm, "Signature", 60, signature)
result = report(ob)
