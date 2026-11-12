"""Pelican (Uncommon, Coral Reef, a walker; 11 studs nose to tail). Toy style, the bird plan. A big pale-pink
bird with black wing tips, an S-curved neck and a very long bill over a deep orange pouch.
Its move is the gulp: the pouch gapes wide as it scoops, then the head tosses back and it swallows."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

PINKW = mat("PeBody", (1.0, 0.88, 0.84)); WHT = mat("PeWhite2", (0.99, 0.97, 0.95)); BLK = mat("PeBlack", (0.06, 0.06, 0.09)); POUCH = mat("PePouch", (1.0, 0.55, 0.06))
BILL = mat("PeBill", (1.0, 0.82, 0.32)); TIP = mat("PeTip", (1.0, 0.36, 0.36)); ORG = mat("PeOrange", (1.0, 0.50, 0.08))
t = Toy("Pelican")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.5, 3.0), "Root")
NP = [(0, -1.6, 3.9), (0, -2.2, 5.0), (0, -2.0, 6.0), (0, -2.4, 6.7)]
last = chain(t, "Neck", NP, (1.4, 1.1, 1.0, 0.95), PINKW, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.2, 6.6), "Head"); t.bone("Tail", (0, 2.4, 3.1), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.5 * s, -1.0, 3.9), "Body"); t.bone("Leg" + n, (0.75 * s, 0.6, 1.9), "Root")
t.seg("Body", PINKW, (0, -1.8, 3.2), (0, 2.4, 3.0), (2.9, 2.8), (2.0, 1.9))
t.seg("Body", PINKW, (0, -2.3, 3.4), (0, -1.3, 3.2), (2.0, 2.3), (2.9, 3.0))
t.seg("Body", WHT, (0, -1.6, 1.75), (0, 2.0, 2.0), (2.2, 0.4), (1.6, 0.4))
core(t, "Body", (0, -2.32, 3.4), 0.34, "uncommon")
t.seg("Head", PINKW, (0, -2.1, 6.9), (0, -3.2, 6.8), (1.3, 1.2), (1.1, 1.0))
for dx in (-0.25, 0.25):                                              # a small crest
    t.seg("Head", WHT, (dx, -2.2, 7.3), (dx * 1.6, -1.3, 7.75), (0.4, 0.25), (0.08, 0.08))
t.seg("Head", BILL, (0, -3.2, 6.85), (0, -6.5, 6.2), (0.95, 0.4), (0.62, 0.25))
t.seg("Head", TIP, (0, -6.48, 6.2), (0, -6.75, 5.85), (0.55, 0.3), (0.15, 0.12))
t.seg("Jaw", POUCH, (0, -3.2, 6.3), (0, -6.4, 5.88), (0.95, 1.35), (0.5, 0.3))
eye(t, "Head", 0.6, -2.75, 7.0, 0.5, BLK, "uncommon", (1.0, 0.9, 0.3))
for dx in (-0.5, 0, 0.5):
    feather(t, "Tail", WHT, (dx, 2.3, 3.1), (dx * 0.35, 0.97, 0.0), 1.7 - abs(dx) * 0.5, 0.75, True, BLK)
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.52 * s, -1.1, 3.7), (1.35 * s, 2.2, 3.3), 1.8, PINKW, WHT, BLK, WHT, 3, 2.2)
    x, b = 0.75 * s, "Leg" + n
    t.seg(b, PINKW, (x, 0.6, 2.1), (x, 0.6, 1.3), (1.0, 1.0), (0.6, 0.6))
    t.seg(b, ORG, (x, 0.6, 1.3), (x, 0.5, 0.2), (0.42, 0.42), (0.42, 0.42))
    t.seg(b, ORG, (x, 0.75, 0.13), (x, -1.0, 0.1), (0.55, 0.26), (1.4, 0.16))
f = t.fit(length=11)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(14, u, 0.8), 0), "Jaw": (bend(8, u, 1.5), 0, 0), "Tail": (S(3, u, 1), 0, S(5, u, 0, 2)),
         "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(sway(d, "Neck", 3, u, 3), t)
def walk(u):       # a rolling waddle, the bill swinging
    d = {"Body": (S(2, u, 0, 2), 0, S(6, u), S(0.08 * f, u, 0.5, 2)), "Neck1": (S(5, u, 0, 2), 0, 0), "Neck2": (S(4, u, 0.5, 2), 0, 0), "Head": (S(-6, u, 0.3, 2), S(-8, u), 0),
         "Jaw": (bend(6, u, 0, 2), 0, 0), "Tail": (S(4, u, 1, 2), 0, S(6, u)), "LegL": (S(22, u), 0, 0), "LegR": (S(-22, u), 0, 0)}
    return fill(d, t)
def greet(u):      # the gulp: it scoops low with the pouch gaping, tosses its head back, and swallows
    e = envelope(u, 2.0)
    scoop = math.sin(math.pi * min(1.0, max(0.0, u / 0.5))) if u < 0.5 else 0.0
    toss = math.sin(math.pi * min(1.0, max(0.0, (u - 0.45) / 0.5))) if u > 0.45 else 0.0
    d = {"Body": (e * (10 * scoop - 8 * toss), 0, 0, 0), "Neck1": (e * (26 * scoop - 20 * toss), 0, 0), "Neck2": (e * (16 * scoop - 16 * toss), 0, 0), "Neck3": (e * (8 * scoop - 10 * toss), 0, e * toss * S(8, u, 0, 6)),
         "Head": (e * (14 * scoop - 34 * toss), 0, 0), "Jaw": (e * (52 * scoop + 10 * toss * bend(1, u, 0, 6)), 0, 0), "Tail": (e * S(8, u, 0, 4), 0, 0),
         "WingL": (0, 0, -e * 18 * toss), "WingR": (0, 0, e * 18 * toss)}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet)
result = report(ob)
