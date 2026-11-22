"""Phoenix (Mythic, Geyser Flats, a flier; 30 studs nose to tail). Toy style, the bird plan. A bird of flame:
crimson at the shoulders running through orange to gold at its head and wing tips, a crest of curling
flame plumes, and three very long tail streamers, each on four bones so they ripple behind it.
Signature: the rebirth. It folds in on itself, then bursts upward, wings thrown wide, tail fanned."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

CRIM = mat("PhCrimson", (0.92, 0.07, 0.05), emit=0.2); ORG = mat("PhOrange", (1.0, 0.42, 0.03), emit=0.25); GOLD = mat("PhGold", (1.0, 0.76, 0.10), emit=0.25)
YELL = mat("PhYellow", (1.0, 0.93, 0.45), emit=0.35); BEAK = mat("PhBeak", (0.72, 0.42, 0.05)); CLAW = mat("PhClaw", (0.30, 0.16, 0.05))
t = Toy("Phoenix")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 6), "Root")
NP = [(0, -2.2, 6.9), (0, -3.1, 7.9), (0, -3.7, 8.6)]
last = chain(t, "Neck", NP, (1.7, 1.35, 1.25), ORG, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -4.9, 8.55), "Head"); t.bone("Crest", (0, -3.7, 9.5), "Head")
SH = (1.5, -1.0, 6.9)
wing_bones(t, SH, [4.4, 7.0])
TS = {"A": (-0.7, 9.6), "B": (0.0, 12.4), "C": (0.7, 9.6)}             # three tail streamers: x offset, length
for c, (dx, L) in TS.items():
    for i in range(4):
        t.bone(f"Tail{c}{i+1}", (dx * (1 + 0.5 * i), 2.6 + L * i / 4, 5.8 - 0.1 * i), "Body" if i == 0 else f"Tail{c}{i}")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Leg" + n, (0.7 * s, 0.8, 5.0), "Body")
t.seg("Body", CRIM, (0, -2.4, 6.3), (0, 2.7, 5.8), (2.8, 2.7), (1.8, 1.6))
t.seg("Body", ORG, (0, -3.0, 6.2), (0, -2.0, 6.1), (2.0, 2.3), (2.9, 2.9))
t.seg("Body", GOLD, (0, -2.4, 4.9), (0, 2.4, 4.95), (2.3, 0.6), (1.4, 0.45))
core(t, "Body", (0, -1.2, 4.55), 0.6, "mythic", "down")
t.seg("Head", GOLD, (0, -3.4, 8.85), (0, -4.9, 8.7), (1.6, 1.6), (1.3, 1.25))
t.seg("Head", BEAK, (0, -4.9, 8.75), (0, -5.8, 8.5), (0.85, 0.75), (0.5, 0.42))
t.seg("Head", BEAK, (0, -5.78, 8.52), (0, -5.95, 7.95), (0.48, 0.4), (0.12, 0.12))
t.seg("Jaw", BEAK, (0, -4.9, 8.4), (0, -5.55, 8.28), (0.65, 0.26), (0.3, 0.14))
eye(t, "Head", 0.78, -4.3, 9.05, 0.75, CRIM, "mythic")
for i, dx in enumerate((-0.7, -0.35, 0, 0.35, 0.7)):                   # the crest: five curling flame plumes
    k = 1 - abs(dx) * 0.4
    Q = [(dx * 0.5, -3.7, 9.5), (dx * 0.9, -2.9, 9.5 + 1.6 * k), (dx * 1.1, -1.8, 9.5 + 2.4 * k), (dx * 1.2, -0.7, 9.5 + 2.2 * k), (dx * 1.3, 0.0, 9.5 + 1.4 * k)]
    for j, (m, w) in enumerate(((CRIM, 0.7), (ORG, 0.64), (YELL, 0.54), (SKYTIP, 0.42))):
        t.seg("Crest", m, Q[j], Q[j + 1], (w, 0.22), (w * 0.85 if j < 3 else 0.12, 0.18 if j < 3 else 0.06))
for c, (dx, L) in TS.items():                                          # the streamers: flat ribbons with a flame eye at the tip
    for i in range(4):
        x0, x1 = dx * (1 + 0.5 * i), dx * (1 + 0.5 * (i + 1))
        y0, y1 = 2.6 + L * i / 4, 2.6 + L * (i + 1) / 4
        w0, w1 = 1.1 - 0.2 * i, 1.1 - 0.2 * (i + 1)
        t.seg(f"Tail{c}{i+1}", (CRIM, ORG, GOLD, YELL)[i], (x0, y0, 5.8 - 0.1 * i), (x1, y1, 5.7 - 0.1 * i), (w0, 0.26), (max(0.3, w1), 0.2))
    petal(t, f"Tail{c}4", ORG, CRIM, (dx * 3.0, 2.6 + L - 0.3, 5.4), (dx * 0.12, 1, 0), 3.2 if c == "B" else 2.6, 1.9 if c == "B" else 1.6, 0.24)
wings(t, SH, [4.4, 7.0], 9.0, 3.7, (CRIM, ORG, GOLD), GOLD, (ORG, GOLD), (GOLD, YELL), CRIM, 3.8, 4.8, 4, 7, coverts=(GOLD, ORG))
for n, s in (("L", -1), ("R", 1)):
    x, b = 0.7 * s, "Leg" + n
    t.seg(b, GOLD, (x, 0.8, 5.0), (x, 1.7, 4.3), (0.6, 0.6), (0.45, 0.45))
    for dx in (-0.3, 0.3):
        t.seg(b, CLAW, (x, 1.7, 4.3), (x + dx, 1.05, 3.8), (0.26, 0.26), (0.06, 0.06))
f = t.fit(length=30)
ob, arm = t.build()
def tails(d, u, a, k=1, spread=0.0, up=0.0):
    for c, ph, sg in (("A", 0.0, -1), ("B", 0.7, 0), ("C", 1.4, 1)):
        for i in range(4):
            d[f"Tail{c}{i+1}"] = ((up if i == 0 else 0) + S(a, u, ph + 0.75 * i, k), (spread * sg if i == 0 else 0) + S(a * 0.7, u, ph + 0.75 * i + 1.2, k), 0)
    return d
def hover(u):      # beating slowly, the crest flickering, the streamers rippling behind
    d = {"Body": (-8 + S(2, u, 1.2), 0, 0, S(0.4 * f, u, 1.9)), "Neck1": (S(2, u, 1), 0, 0), "Head": (6 + S(3, u, 2.4), S(8, u), 0), "Crest": (S(6, u, 0, 2), 0, S(4, u, 0, 3)),
         "LegL": (S(6, u, 2.0), 0, 0), "LegR": (S(6, u, 2.3), 0, 0)}
    return fill(tails(flap(d, "", [S(34, u), S(24, u, 0.7), S(18, u, 1.4)]), u, 8), t)
def flight(u):     # a long glide, tipping from side to side, with a burst of flaps
    e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 2
    d = {"Body": (S(1.5, u), 0, S(8, u, 0.6), e * S(0.3 * f, u, 1.9, 4)), "Head": (S(2, u, 1.0), S(5, u, 2.0), S(-6, u, 0.6)), "Jaw": (bend(10, u, 0.3), 0, 0), "Crest": (8 + S(5, u, 0, 2), 0, 0)}
    return fill(tails(flap(d, "", [-5 + S(4, u) + e * S(28, u, 0, 4), -4 + S(3, u, 0.5) + e * S(20, u, 0.7, 4), -3 + e * S(16, u, 1.4, 4)]), u, 10, 2), t)
def signature(u):  # the rebirth: it folds in on itself and sinks, then bursts upward, wings thrown wide, tail fanned, crying out
    fold = math.sin(math.pi * min(1.0, u / 0.4)) if u < 0.4 else 0.0
    burst = envelope(max(0.0, (u - 0.35) / 0.65), 1.9) if u > 0.35 else 0.0
    d = {"Body": (26 * fold - 30 * burst, 0, 0, f * (-1.6 * fold + 3.4 * burst)), "Neck1": (20 * fold - 10 * burst, 0, 0), "Neck2": (16 * fold - 8 * burst, 0, 0),
         "Head": (24 * fold - 12 * burst + burst * S(4, u, 0, 6), 0, 0), "Jaw": (34 * burst, 0, 0), "Crest": (10 * fold - 24 * burst + burst * S(8, u, 0, 6), 0, 0),
         "LegL": (-30 * burst, 0, 0), "LegR": (-30 * burst, 0, 0)}
    flap(d, "", [(0, -30 * fold, -62 * fold + 40 * burst + burst * S(10, u, 0, 4)), (0, -10 * fold, -24 * fold + 16 * burst + burst * S(8, u, 0.7, 4)), (0, 0, -16 * fold + 10 * burst + burst * S(8, u, 1.4, 4))])
    return fill(tails(d, u, 6 + 8 * burst, 2, 26 * burst, -20 * fold + 22 * burst), t)
clip(arm, "Hover", 30, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
