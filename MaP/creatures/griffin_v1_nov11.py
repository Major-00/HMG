"""Griffin (Epic, Windy Highlands, a hybrid; 16 studs nose to tail). Toy style, the beast plan, in the
Lob an Orb! creature style: eagle in front (white head, hooked beak, talons), lion behind (tan body,
paws, tufted tail), ear tufts, wings raised when it stands."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
from toykit import Toy, mat, clip

for o in list(bpy.data.objects):
    if not o.name.startswith("Stage_"):
        bpy.data.objects.remove(o, do_unlink=True)

TAN = mat("GrifTan", (0.80, 0.50, 0.14))
TAND = mat("GrifTanDark", (0.50, 0.27, 0.07))
CREAM = mat("GrifCream", (0.95, 0.90, 0.78))
WHITE = mat("GrifWhite", (0.96, 0.96, 0.94))
WING = mat("GrifWing", (0.42, 0.21, 0.07))
WINGD = mat("GrifWingDark", (0.20, 0.09, 0.035))
ACCENT = mat("GrifAccent", (1.0, 0.33, 0.06))
SKYTIP = mat("SkyTip", (0.62, 0.86, 1.0))
YELLOW = mat("GrifYellow", (1.0, 0.66, 0.05))
TALON = mat("GrifTalon", (0.07, 0.05, 0.05))
CORE = mat("CoreEpic", (0.36, 0.06, 1.0), studs=False, emit=0.8)
SOCKET = mat("CoreSocket", (0.05, 0.07, 0.16), studs=False)
SKYEYE = mat("SkyEye", (0.10, 0.85, 1.0), studs=False, emit=1.0)
NAVY = mat("EyeNavy", (0.03, 0.05, 0.14), studs=False)
GLINT = mat("Glint", (1, 1, 1), studs=False, emit=0.6)

t = Toy("Griffin", scale=16 / 14.95)
t.bone("Root", (0, 0, 0))
t.bone("Body", (0, 2.6, 4.4), "Root")            # pivots at the hips, so it can rear up
t.bone("Neck", (0, -3.0, 6.6), "Body")
t.bone("Head", (0, -3.9, 8.5), "Neck")
t.bone("Jaw", (0, -5.6, 8.3), "Head")
for n, s in (("L", -1), ("R", 1)):
    t.bone("LegF" + n, (1.3 * s, -2.6, 4.3), "Body")   # front legs lift with the body
    t.bone("LegB" + n, (1.3 * s, 2.6, 4.0), "Root")    # hind legs stay planted
    t.bone(f"Wing{n}1", (1.4 * s, -1.6, 6.6), "Body")
    t.bone(f"Wing{n}2", (5.2 * s, -1.4, 6.7), f"Wing{n}1")
TP = [(0, 3.4, 4.8), (0, 5.0, 4.2), (0, 6.4, 4.4), (0, 7.4, 5.4)]
for i in range(3):
    t.bone(f"Tail{i+1}", TP[i], "Body" if i == 0 else f"Tail{i}")

# lion body, deep feathered eagle chest, bib of pointed feathers, the orb core on the breast
t.seg("Body", TAN, (0, -2.4, 5.0), (0, 3.5, 4.6), (3.2, 3.4), (2.6, 2.8))
t.seg("Body", CREAM, (0, -3.7, 5.3), (0, -1.6, 5.1), (3.6, 4.4), (3.4, 3.7))
for i, x in enumerate((-1.35, -0.68, 0, 0.68, 1.35)):
    t.seg("Body", WHITE if i % 2 else CREAM, (x, -3.85, 6.3 - abs(x) * 0.2), (x, -3.95, 3.9 + abs(x) * 0.35), (0.72, 0.35), (0.12, 0.1))
t.seg("Body", SOCKET, (0, -3.62, 5.75), (0, -3.82, 5.75), (1.5, 1.5), (1.3, 1.3))
t.orb("Body", CORE, (0, -3.78, 5.75), 0.56)
# neck, head, ruff, ear tufts, hooked beak, jaw
t.seg("Neck", WHITE, (0, -3.1, 6.5), (0, -3.9, 8.5), (2.5, 2.5), (2.0, 2.0))
t.seg("Head", WHITE, (0, -3.3, 9.0), (0, -5.6, 8.8), (2.3, 2.3), (1.8, 1.8))
for x in (-0.7, 0, 0.7):
    t.seg("Head", CREAM, (x, -3.5, 9.9), (x * 1.3, -2.5, 10.3), (0.7, 0.45), (0.1, 0.1))
for s in (-1, 1):
    t.seg("Head", TAND, (0.85 * s, -3.6, 10.0), (1.25 * s, -3.0, 11.6), (0.75, 0.5), (0.1, 0.1))     # ear tufts
    t.box("Head", NAVY, (1.0 * s, -4.7, 9.05), (0.12, 0.5, 0.46))
    t.seg("Head", SKYEYE, (1.03 * s, -4.7, 9.05), (1.11 * s, -4.7, 9.05), (0.3, 0.3), hint=(0, 1, 1))
    t.box("Head", GLINT, (1.12 * s, -4.79, 9.14), (0.06, 0.1, 0.1))
    t.seg("Head", WINGD, (1.12 * s, -4.15, 9.52), (1.05 * s, -5.25, 9.22), (0.3, 0.24), hint=(1, 0, 0))   # brow
t.seg("Head", YELLOW, (0, -5.6, 8.8), (0, -6.8, 8.5), (1.1, 0.9), (0.7, 0.6))
t.seg("Head", YELLOW, (0, -6.78, 8.52), (0, -6.95, 7.75), (0.62, 0.5), (0.15, 0.15))
t.seg("Jaw", YELLOW, (0, -5.6, 8.25), (0, -6.5, 8.1), (0.8, 0.35), (0.45, 0.2))
# front legs: feathered, then yellow, with dark talons; hind legs: lion thighs and paws
for n, s in (("L", -1), ("R", 1)):
    b, x = "LegF" + n, 1.3 * s
    t.seg(b, CREAM, (x, -2.6, 4.5), (x, -2.6, 2.0), (1.25, 1.25), (0.9, 0.9))
    t.seg(b, YELLOW, (x, -2.6, 2.0), (x, -2.7, 0.5), (0.7, 0.7), (0.7, 0.7))
    t.box(b, YELLOW, (x, -2.95, 0.3), (1.0, 1.3, 0.6))
    for dx in (-0.36, 0, 0.36):
        t.seg(b, TALON, (x + dx, -3.5, 0.42), (x + dx * 1.3, -4.15, 0.06), (0.28, 0.28), (0.06, 0.06))
    b = "LegB" + n
    t.seg(b, TAN, (x, 2.6, 4.3), (x, 2.9, 1.8), (1.4, 1.8), (1.0, 1.1))
    t.seg(b, TAN, (x, 2.9, 1.8), (x, 2.6, 0.5), (0.9, 0.9), (0.9, 0.9))
    t.box(b, TAND, (x, 2.3, 0.3), (1.15, 1.5, 0.6))
# tail: three segments and a dark tuft
TW = [0.75, 0.62, 0.52, 0.45]
for i in range(3):
    t.seg(f"Tail{i+1}", TAN, TP[i], TP[i + 1], (TW[i], TW[i]), (TW[i + 1], TW[i + 1]))
t.seg("Tail3", TAND, (0, 7.3, 5.3), (0, 7.7, 5.9), (0.5, 0.5), (1.1, 1.1))
t.seg("Tail3", TAND, (0, 7.7, 5.9), (0, 8.0, 6.8), (1.1, 1.1), (0.12, 0.12))
# wings: two slabs a side; feathers with an accent band and sky tips
def feather(bone, m, p0, d, L, w, long):
    at = lambda k: tuple(p0[i] + d[i] * L * k for i in range(3))
    if long:
        t.seg(bone, m, at(0), at(0.52), (w, 0.22), (w * 0.9, 0.17))
        t.seg(bone, ACCENT, at(0.52), at(0.7), (w * 0.9, 0.17), (w * 0.84, 0.15))
        t.seg(bone, SKYTIP, at(0.7), at(1), (w * 0.84, 0.15), (0.18, 0.07))
    else:
        t.seg(bone, m, at(0), at(0.74), (w, 0.2), (w * 0.72, 0.14))
        t.seg(bone, SKYTIP, at(0.74), at(1), (w * 0.72, 0.14), (w * 0.5, 0.1))
for n, s in (("L", -1), ("R", 1)):
    w1, w2, zw = f"Wing{n}1", f"Wing{n}2", 6.7
    t.seg(w1, WING, (1.4 * s, -1.5, zw), (5.2 * s, -1.4, zw), (3.2, 0.55), (2.9, 0.45))
    t.seg(w1, WINGD, (1.4 * s, -3.0, zw + 0.05), (5.2 * s, -2.75, zw + 0.05), (0.6, 0.7), (0.5, 0.6))
    t.seg(w2, WING, (5.2 * s, -1.4, zw), (8.4 * s, -1.0, zw), (2.9, 0.45), (1.5, 0.32))
    t.seg(w2, WINGD, (5.2 * s, -2.75, zw + 0.05), (8.4 * s, -1.7, zw + 0.05), (0.5, 0.6), (0.32, 0.38))
    for i, x in enumerate((1.9, 2.75, 3.6, 4.45)):
        feather(w1, WINGD if i % 2 else WING, (x * s, -0.1, zw - 0.05), (0.05 * s, 1, -0.06), 3.3, 0.95, False)
    for i, (x, a, L) in enumerate(((5.6, 6, 4.0), (6.25, 18, 3.9), (6.9, 32, 3.7), (7.5, 47, 3.4), (8.0, 62, 3.1), (8.35, 78, 2.7))):
        r = math.radians(a)
        feather(w2, WINGD, (x * s, 0.0 - 0.12 * i, zw - 0.05), (s * math.sin(r), math.cos(r), -0.06), L, 0.8, True)

ob, arm = t.build()

S = lambda a, t, ph=0.0, k=1: a * math.sin(2 * math.pi * k * t - ph)
def wings(up, fold, d=None):       # up: the inner slab's lift; fold: the outer slab against it (degrees)
    d = d if d is not None else {}
    d.update({"WingL1": (0, 0, -up), "WingR1": (0, 0, up), "WingL2": (0, 0, -fold), "WingR2": (0, 0, fold)})
    return d
def tail(t, a, k=1, d=None):
    d = d if d is not None else {}
    for i in range(3):
        d[f"Tail{i+1}"] = (S(a * 0.5, t, 0.6 * i, k), 0, S(a, t, 0.4 + 0.6 * i))
    return d
def idle(t):       # standing proud: wings half raised, head looking about, tail swaying
    d = {"Root": (0, 0, 0, 0), "Body": (S(0.5, t), 0, 0, S(0.06, t)), "Neck": (S(2, t, 0.5), 0, 0), "Head": (S(2.5, t, 1.0), S(7, t, 1.6), 0), "Jaw": (0, 0, 0),
         "LegFL": (0, 0, 0), "LegFR": (0, 0, 0), "LegBL": (0, 0, 0), "LegBR": (0, 0, 0)}
    return tail(t, 9, 1, wings(46 + S(3, t, 0.8), -34 + S(3, t, 1.4), d))
def walk(t):
    A = 16
    d = {"Root": (0, 0, 0, 0), "Body": (S(1.2, t, 0, 2), 0, S(1.5, t), S(0.14, t, 0.5, 2)), "Neck": (S(3, t, 0.8, 2), 0, 0), "Head": (S(3, t, 1.4, 2), 0, S(1.5, t, 0.8)), "Jaw": (0, 0, 0),
         "LegFL": (S(A, t), 0, 0), "LegBR": (S(A, t, 0.3), 0, 0), "LegFR": (S(-A, t), 0, 0), "LegBL": (S(-A, t, 0.3), 0, 0)}
    return tail(t, 13, 2, wings(58 + S(4, t, 0.5, 2), -62 + S(4, t, 1.1, 2), d))
def hover(t):      # one flap a loop, tips trailing; legs tucked, tail streaming
    d = {"Root": (0, 0, 0, 5.5 + S(0.35, t, 1.9)), "Body": (-10 + S(2, t, 1.2), 0, 0, 0), "Neck": (4, 0, 0), "Head": (6 + S(2.5, t, 2.4), 0, 0), "Jaw": (0, 0, 0),
         "LegFL": (38 + S(5, t, 2.0), 0, 0), "LegFR": (38 + S(5, t, 2.3), 0, 0), "LegBL": (-34 + S(5, t, 2.0), 0, 0), "LegBR": (-34 + S(5, t, 2.4), 0, 0)}
    return tail(t, 8, 1, wings(S(36, t), S(27, t, 0.7), d))
def signature(t):  # the reveal pose: it rears up, wings thrown wide, head high, beak open
    e = min(1.0, max(0.0, math.sin(math.pi * t) * 1.7))
    e = e * e * (3 - 2 * e)
    d = {"Root": (0, 0, 0, 0), "Body": (-36 * e, 0, 0, 0), "Neck": (10 * e, 0, 0), "Head": (-14 * e + e * S(3, t, 0, 4), 0, 0), "Jaw": (24 * e, 0, 0),
         "LegFL": (-38 * e + e * S(14, t, 0, 3), 0, 0), "LegFR": (-30 * e + e * S(-14, t, 0, 3), 0, 0), "LegBL": (0, 0, 0), "LegBR": (0, 0, 0)}
    return tail(t, 6 + 10 * e, 2, wings(46 - 22 * e + e * S(8, t, 0, 3), -34 + 30 * e + e * S(6, t, 0.7, 3), d))
clip(arm, "Idle", 60, idle)
clip(arm, "Walk", 32, walk)
clip(arm, "Hover", 30, hover)
clip(arm, "Signature", 60, signature)
bb = [v.co for v in ob.data.vertices]
result = {"triangles": ob["triangles"], "blocks": ob["parts"], "bones": ob["bones"],
          "length": round(max(v.y for v in bb) - min(v.y for v in bb), 2), "span": round(max(v.x for v in bb) - min(v.x for v in bb), 2),
          "height": round(max(v.z for v in bb), 2)}
