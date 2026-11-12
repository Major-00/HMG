"""Secretary Bird (Rare, Geyser Flats, a walker; 15 studs tall). Toy style, the bird plan. Pale grey on very
long legs, with black thigh feathers like shorts, an orange-red face, a crest of long black quills on its
own bone and two long tail feathers. Its move is the stomp: a leg drawn up high and slammed down, again and again."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

GREY = mat("SeGrey", (0.72, 0.77, 0.84)); GREYD = mat("SeGreyDark", (0.42, 0.47, 0.56)); BLK = mat("SeBlack", (0.05, 0.05, 0.08)); FACE = mat("SeFace", (1.0, 0.36, 0.08))
BEAKG = mat("SeBeak", (0.80, 0.84, 0.92)); LEGP = mat("SeLeg", (0.96, 0.70, 0.60)); WHT = mat("SeWhite", (0.98, 0.98, 0.96))
t = Toy("SecretaryBird")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0.3, 7.0), "Root")
NP = [(0, -1.3, 8.0), (0, -1.8, 9.2), (0, -2.0, 10.2), (0, -2.3, 10.9)]
last = chain(t, "Neck", NP, (1.1, 0.85, 0.75, 0.72), GREY, "Body")
t.bone("Head", NP[-1], last); t.bone("Jaw", (0, -3.1, 10.85), "Head"); t.bone("Crest", (0, -1.95, 11.3), "Head"); t.bone("Tail", (0, 1.9, 6.9), "Body")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Wing" + n, (1.1 * s, -0.9, 7.8), "Body")
t.seg("Body", GREY, (0, -1.5, 7.4), (0, 2.0, 6.8), (2.1, 2.0), (1.4, 1.3))
t.seg("Body", GREY, (0, -2.0, 7.6), (0, -1.0, 7.4), (1.5, 1.7), (2.1, 2.2))
core(t, "Body", (0, -2.02, 7.6), 0.3, "rare")
t.seg("Head", GREY, (0, -2.0, 11.1), (0, -3.1, 11.0), (1.1, 1.1), (0.9, 0.85))
for s in (-1, 1):
    t.box("Head", FACE, (0.5 * s, -2.85, 11.05), (0.12, 0.85, 0.7))
t.seg("Head", FACE, (0, -3.1, 11.0), (0, -3.3, 10.98), (0.9, 0.8), (0.75, 0.62))
t.seg("Head", BEAKG, (0, -3.3, 10.98), (0, -3.9, 10.8), (0.6, 0.5), (0.4, 0.34))
t.seg("Head", BLK, (0, -3.88, 10.82), (0, -4.02, 10.45), (0.38, 0.3), (0.1, 0.1))
t.seg("Jaw", BEAKG, (0, -3.1, 10.72), (0, -3.7, 10.62), (0.5, 0.2), (0.26, 0.12))
eye(t, "Head", 0.56, -2.75, 11.2, 0.42, BLK, "rare")
for i, dx in enumerate((-0.5, -0.3, -0.1, 0.1, 0.3, 0.5)):           # the quill crest
    p0 = (dx, -1.9, 11.35)
    d = (dx * 1.0, 0.8, 0.5 - abs(dx) * 0.5)
    pm = tuple(p0[j] + d[j] * 1.9 for j in range(3)); p1 = tuple(p0[j] + d[j] * 2.9 for j in range(3))
    t.seg("Crest", BLK, p0, pm, (0.14, 0.14), (0.14, 0.14))
    t.seg("Crest", BLK, pm, p1, (0.5, 0.16), (0.1, 0.08))
for dx in (-0.25, 0.25):                                             # two long tail feathers, three short ones
    feather(t, "Tail", GREY, (dx, 1.9, 6.9), (dx * 0.2, 0.8, -0.6), 6.2, 0.6, True, BLK, th=0.22)
for dx in (-0.6, 0, 0.6):
    feather(t, "Tail", GREYD, (dx, 1.9, 6.95), (dx * 0.35, 0.92, -0.25), 2.4, 0.75, True, BLK)
for n, s in (("L", -1), ("R", 1)):
    folded_wing(t, "Wing" + n, s, (1.12 * s, -1.0, 7.6), (1.0 * s, 1.9, 7.2), 1.5, GREY, GREYD, BLK, WHT, 3, 2.2)
    x = 0.55 * s
    b2 = leg2(t, "Leg" + n, "Root", (x, 0.4, 6.6), (x, 0.9, 3.7), (x, 0.4, 0.3), (1.15, 0.36, 0.3), BLK, LEGP)
    for dx in (-0.3, 0, 0.3):
        t.seg(b2, LEGP, (x, 0.4, 0.25), (x + dx, -0.5, 0.08), (0.24, 0.2), (0.08, 0.08))
f = t.fit(height=15)
ob, arm = t.build()
def idle(u):
    d = {"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(18, u, 0.8), 0), "Crest": (S(5, u, 0, 2), 0, S(3, u, 0, 3)), "Tail": (S(3, u, 1), 0, S(4, u)),
         "WingL": (0, 0, S(3, u, 1)), "WingR": (0, 0, S(-3, u, 1.4))}
    return fill(sway(d, "Neck", 3, u, 2.5), t)
def walk(u):       # long, measured strides, the head held level
    d = {"Body": (S(1.5, u, 0, 2), 0, S(2, u), S(0.1 * f, u, 0.5, 2)), "Neck1": (S(5, u, 0, 2), 0, 0), "Head": (S(-5, u, 0.3, 2), 0, 0), "Crest": (S(6, u, 1, 2), 0, 0), "Tail": (S(3, u, 1, 2), 0, S(5, u)),
         "LegL": (S(24, u) - bend(10, u, 1.2), 0, 0), "LegR": (S(-24, u) - bend(-10, u, 1.2), 0, 0), "LegL2": (bend(46, u, 1.2), 0, 0), "LegR2": (bend(-46, u, 1.2), 0, 0)}
    return fill(d, t)
def greet(u):      # the stomp: a leg drawn up high and slammed down, one then the other, crest flared, wings out for balance
    e = envelope(u, 2.4)
    def up(ph):
        x = (u * 3 + ph) % 1.0
        return (x / 0.75) ** 2 if x < 0.75 else max(0.0, 1 - (x - 0.75) / 0.08)
    a, b = e * up(0), e * up(0.5)
    d = {"Body": (6 * e + 4 * (a + b), 0, e * S(3, u, 0, 3), -0.12 * f * e * (1 - max(a, b))), "Neck1": (-8 * e, 0, 0), "Head": (14 * e, 0, 0), "Jaw": (e * bend(16, u, 0, 6), 0, 0),
         "Crest": (-26 * e + e * S(6, u, 0, 6), 0, 0), "Tail": (-10 * e, 0, e * S(6, u, 0, 3)),
         "LegL": (-64 * a, 0, 0), "LegL2": (96 * a, 0, 0), "LegR": (-64 * b, 0, 0), "LegR2": (96 * b, 0, 0),
         "WingL": (0, 0, -e * (26 + S(8, u, 0, 6))), "WingR": (0, 0, e * (26 + S(8, u, 0, 6)))}
    return fill(d, t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet, 1)
result = report(ob)
