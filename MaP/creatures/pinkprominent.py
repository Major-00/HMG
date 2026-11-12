"""Pink Prominent (Rare, Tundra, a flier; 13 studs nose to tail). Toy style; not a bird: a moth plan. After the
real moth Hyparpax aurora: a fuzzy yellow thorax, a pink head with two feathery yellow feelers, a ringed
pink and yellow abdomen, broad forewings banded pink, yellow, pink, and smaller cream hindwings.
Its move is the lamp dance: it flies a tight circle, banking, wings beating fast, feelers sweeping."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

PINK = mat("PpPink", (1.0, 0.40, 0.66)); PINKD = mat("PpPinkDark", (0.84, 0.16, 0.48)); YEL = mat("PpYellow", (1.0, 0.84, 0.20)); CREAM = mat("PpCream", (1.0, 0.93, 0.82)); DARK = mat("PpDark", (0.24, 0.10, 0.18))
t = Toy("PinkProminent")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 3.0), "Root"); t.bone("Head", (0, -1.2, 3.0), "Body"); t.bone("Ant", (0, -1.9, 3.5), "Head")
t.bone("Abd1", (0, 0.9, 3.0), "Body"); t.bone("Abd2", (0, 2.2, 2.85), "Abd1"); t.bone("Legs", (0, 0, 2.1), "Body")
SH = (0.9, -0.5, 3.6)
wing_bones(t, SH, [1.2])                           # Wing?1 the forewing, Wing?2 the hindwing, hinged beside it
# thorax with its fuzz, the orb core under it; head; feathery feelers
t.seg("Body", YEL, (0, -1.2, 3.0), (0, 0.9, 3.0), (2.2, 2.0), (2.0, 1.8))
for i, (dx, y) in enumerate(((-0.55, -0.8), (0.55, -0.8), (0, -0.3), (-0.5, 0.3), (0.5, 0.3))):
    t.seg("Body", PINK if i == 2 else YEL, (dx, y, 3.95), (dx * 1.25, y + 0.2, 4.45), (0.55, 0.55), (0.14, 0.14))
core(t, "Body", (0, -0.1, 1.98), 0.4, "rare", "down")
t.seg("Head", PINK, (0, -1.2, 3.0), (0, -2.1, 2.9), (1.6, 1.5), (1.2, 1.1))
eye(t, "Head", 0.72, -1.65, 3.1, 0.75, PINKD, "rare")
for s in (-1, 1):
    petal(t, "Ant", YEL, PINK, (0.4 * s, -1.9, 3.5), (0.55 * s, -0.5, 0.67), 3.0, 1.2, 0.16, sky=False)
    for y in (-0.7, 0.0, 0.7):
        t.seg("Legs", DARK, (0.6 * s, y, 2.15), (0.9 * s, y + 0.5, 1.5), (0.28, 0.28), (0.14, 0.14))
# abdomen: pink, yellow, a pink tip
t.seg("Abd1", PINK, (0, 0.9, 3.0), (0, 2.2, 2.85), (1.8, 1.7), (1.6, 1.5))
t.seg("Abd2", YEL, (0, 2.2, 2.85), (0, 3.3, 2.65), (1.6, 1.5), (1.15, 1.05))
t.seg("Abd2", PINK, (0, 3.3, 2.65), (0, 4.2, 2.5), (1.15, 1.05), (0.4, 0.4))
# wings: long banded blades fanned from the shoulder, sky-tipped
def blade(bone, p0, d, L, w, cols, th=0.18):
    at = lambda k: tuple(p0[i] + d[i] * L * k for i in range(3))
    ks, ws, ms = (0, 0.36, 0.6, 0.84, 1), (w * 0.42, w, w * 0.95, w * 0.62, 0.14), cols + (SKYTIP,)
    for i in range(4):
        t.seg(bone, ms[i], at(ks[i]), at(ks[i + 1]), (ws[i], th), (ws[i + 1], th * 0.8))
for n, s in (("L", -1), ("R", 1)):
    w1, w2 = f"Wing{n}1", f"Wing{n}2"
    for i, (a, L) in enumerate(((22, 5.3), (4, 5.6), (-14, 5.3), (-32, 4.4))):
        r = math.radians(a)
        blade(w1, ((SH[0] + 0.15) * s, SH[1] + 0.1 * i, SH[2] + 0.06 * i), (s * math.cos(r), -math.sin(r), 0), L, 2.5, (PINK, YEL, PINKD))
    for i, (a, L) in enumerate(((-48, 3.9), (-66, 3.6), (-84, 3.0))):
        r = math.radians(a)
        blade(w2, (1.2 * s, SH[1] + 0.3, SH[2] - 0.1 - 0.06 * i), (s * math.cos(r), -math.sin(r), 0), L, 2.1, (CREAM, PINK, PINK))
f = t.fit(length=13)
ob, arm = t.build()
def hover(u):      # a moth's flutter: two quick beats a loop, the body bobbing with each, the abdomen hanging
    d = {"Body": (-14 + S(3, u, 1.2, 2), 0, 0, S(0.4 * f, u, 1.0, 2)), "Head": (10 + S(3, u, 2.0, 2), S(8, u), 0), "Ant": (S(8, u, 0, 2), 0, S(6, u)),
         "Abd1": (-10 + S(5, u, 0.5, 2), 0, 0), "Abd2": (-8 + S(5, u, 1.1, 2), 0, 0), "Legs": (S(6, u), 0, 0)}
    return fill(flap(d, "", [10 + S(42, u, 0, 2), -8 + S(26, u, 0.8, 2)]), t)
def flight(u):     # a fluttering zigzag: it rolls and yaws from side to side, four beats a loop
    d = {"Body": (-6 + S(3, u, 0, 4), S(10, u, 1.57), S(14, u), S(0.5 * f, u, 0, 2)), "Head": (6, S(-8, u, 1.57), S(-10, u)), "Ant": (S(8, u, 0, 4), 0, S(8, u)),
         "Abd1": (-6 + S(4, u, 0.5, 4), S(8, u, 2.2), 0), "Abd2": (-5, S(8, u, 2.8), 0), "Legs": (10, 0, 0)}
    return fill(flap(d, "", [8 + S(40, u, 0, 4), -6 + S(24, u, 0.8, 4)]), t)
def greet(u):      # the lamp dance: one tight banked circle, rising and falling, wings beating fast, feelers sweeping
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.4)
    d = {"Root": (0, 360 * k, 0, e * 1.3 * f * (0.5 - 0.5 * math.cos(4 * math.pi * u))), "Body": (-12 + S(3, u, 0, 6), 0, -22 * e, 0), "Head": (10, e * 14, 0), "Ant": (S(12, u, 0, 6), 0, e * S(14, u, 0, 3)),
         "Abd1": (-10 + S(5, u, 0.5, 6), 10 * e, 0), "Abd2": (-8, 10 * e, 0), "Legs": (S(8, u, 0, 3), 0, 0)}
    return fill(flap(d, "", [10 + S(42, u, 0, 6), -8 + S(26, u, 0.8, 6)]), t)
clip(arm, "Hover", 30, hover, 1); clip(arm, "Flight", 60, flight, 1); clip(arm, "Greet", 60, greet, 1)
result = report(ob); result["kind"], result["f"] = "flier", round(f, 3)
