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
SKYEYE = mat("Eye_epic", (0.53, 0.16, 1.0), studs=False, emit=1.0)   # the special eye, in the rarity's colour
NAVY = mat("EyeNavy", (0.03, 0.05, 0.14), studs=False)
GLINT = mat("Glint", (1, 1, 1), studs=False, emit=0.6)

t = Toy("Griffin", scale=16 / 16.3)
t.bone("Root", (0, 0, 0))
t.bone("Body", (0, 2.6, 4.4), "Root")            # pivots at the hips, so it can rear up
t.bone("Neck", (0, -3.0, 6.6), "Body")
t.bone("Mane", (0, -3.0, 7.4), "Neck")
t.bone("Head", (0, -3.9, 8.5), "Neck")
t.bone("Jaw", (0, -5.6, 8.3), "Head")
WX = (1.4, 4.0, 6.6, 8.4)                        # shoulder, elbow, wrist, tip
for n, s in (("L", -1), ("R", 1)):
    t.bone("Ear" + n, (0.85 * s, -3.6, 10.0), "Head")
    t.bone("LegF" + n, (1.3 * s, -2.6, 4.3), "Body")        # front legs lift with the body
    t.bone(f"LegF{n}2", (1.3 * s, -2.6, 2.0), "LegF" + n)   # ... and bend at the knee
    t.bone("LegB" + n, (1.3 * s, 2.6, 4.0), "Root")         # hind legs stay planted
    t.bone(f"LegB{n}2", (1.3 * s, 2.9, 1.8), "LegB" + n)
    t.bone(f"Wing{n}1", (WX[0] * s, -1.6, 6.6), "Body")
    t.bone(f"Wing{n}2", (WX[1] * s, -1.5, 6.7), f"Wing{n}1")
    t.bone(f"Wing{n}3", (WX[2] * s, -1.2, 6.7), f"Wing{n}2")
TP = [(0, 3.4, 4.8), (0, 5.0, 4.2), (0, 6.4, 4.4), (0, 7.4, 5.4)]
for i in range(3):
    t.bone(f"Tail{i+1}", TP[i], "Body" if i == 0 else f"Tail{i}")

def feather(bone, m, p0, d, L, w, long, hint=None):
    at = lambda k: tuple(p0[i] + d[i] * L * k for i in range(3))
    if long:   # base, accent band, sky tip
        t.seg(bone, m, at(0), at(0.52), (w, 0.22), (w * 0.9, 0.17), hint=hint)
        t.seg(bone, ACCENT, at(0.52), at(0.7), (w * 0.9, 0.17), (w * 0.84, 0.15), hint=hint)
        t.seg(bone, SKYTIP, at(0.7), at(1), (w * 0.84, 0.15), (0.18, 0.07), hint=hint)
    else:
        t.seg(bone, m, at(0), at(0.74), (w, 0.2), (w * 0.72, 0.14), hint=hint)
        t.seg(bone, SKYTIP, at(0.74), at(1), (w * 0.72, 0.14), (w * 0.5, 0.1), hint=hint)

# lion body with haunches, a ridge of feathers down the spine, a deep eagle chest, the bib, the orb core
t.seg("Body", TAN, (0, -2.4, 5.0), (0, 3.5, 4.6), (3.2, 3.4), (2.6, 2.8))
t.seg("Body", TAN, (0, 1.3, 4.9), (0, 3.7, 4.5), (3.5, 3.0), (3.1, 2.6))
for i, y in enumerate((-1.3, -0.1, 1.1, 2.3)):
    t.seg("Body", TAND if i % 2 else CREAM, (0, y, 6.6 - 0.1 * i), (0, y + 1.25, 7.55 - 0.22 * i), (1.0, 0.45), (0.1, 0.1))
t.seg("Body", CREAM, (0, -3.7, 5.3), (0, -1.6, 5.1), (3.6, 4.4), (3.4, 3.7))
for i, x in enumerate((-1.35, -0.68, 0, 0.68, 1.35)):
    t.seg("Body", WHITE if i % 2 else CREAM, (x, -3.85, 6.3 - abs(x) * 0.2), (x, -3.95, 3.9 + abs(x) * 0.35), (0.72, 0.35), (0.12, 0.1))
t.seg("Body", SOCKET, (0, -3.62, 5.75), (0, -3.82, 5.75), (1.5, 1.5), (1.3, 1.3))
t.orb("Body", CORE, (0, -3.78, 5.75), 0.56)
# neck and its mane: two rows of pointed feathers round the sides and back, on their own sway bone
t.seg("Neck", WHITE, (0, -3.1, 6.5), (0, -3.9, 8.5), (2.5, 2.5), (2.0, 2.0))
for row, (r0, r1, z0, z1, mats) in enumerate(((1.3, 2.25, 7.9, 6.2, (CREAM, WHITE)), (1.55, 2.55, 7.0, 5.1, (TAN, TAND)))):
    for i, a in enumerate(range(75 + 15 * row, 286, 30)):
        r = math.radians(a)
        sx, sy = math.sin(r), -math.cos(r)
        t.seg("Mane", mats[i % 2], (r0 * sx, -3.3 + r0 * sy, z0), (r1 * sx, -3.3 + r1 * sy, z1), (1.0, 0.32), (0.12, 0.1), hint=(0, 0, 1))
# head: crest of three long feathers, ears on hinges, cheek feathers, cere, hooked beak, jaw
t.seg("Head", WHITE, (0, -3.3, 9.0), (0, -5.6, 8.8), (2.3, 2.3), (1.8, 1.8))
for x in (-0.6, 0, 0.6):
    feather("Head", CREAM, (x, -3.7, 10.0), (x * 0.25, 0.82, 0.52), 2.9 - abs(x), 0.6, True)
for n, s in (("L", -1), ("R", 1)):
    t.seg("Ear" + n, TAND, (0.85 * s, -3.6, 10.0), (1.3 * s, -3.0, 11.9), (0.8, 0.5), (0.1, 0.1))
    t.seg("Ear" + n, CREAM, (0.9 * s, -3.75, 10.2), (1.2 * s, -3.3, 11.3), (0.4, 0.2), (0.06, 0.06))
    for j in range(2):
        t.seg("Head", CREAM, (1.12 * s, -4.3 + 0.5 * j, 8.55 - 0.25 * j), (1.5 * s, -3.2 + 0.5 * j, 7.9 - 0.3 * j), (0.6, 0.25), (0.1, 0.1), hint=(1, 0, 0))
    t.box("Head", NAVY, (1.0 * s, -4.7, 9.05), (0.12, 0.5, 0.46))
    t.seg("Head", SKYEYE, (1.03 * s, -4.7, 9.05), (1.11 * s, -4.7, 9.05), (0.3, 0.3), hint=(0, 1, 1))
    t.box("Head", GLINT, (1.12 * s, -4.79, 9.14), (0.06, 0.1, 0.1))
    t.seg("Head", WINGD, (1.12 * s, -4.15, 9.52), (1.05 * s, -5.25, 9.22), (0.3, 0.24), hint=(1, 0, 0))   # brow
t.seg("Head", TAND, (0, -5.5, 9.3), (0, -6.1, 9.2), (1.2, 0.3), (0.9, 0.25))      # cere
t.seg("Head", YELLOW, (0, -5.6, 8.8), (0, -6.8, 8.5), (1.1, 0.9), (0.7, 0.6))
t.seg("Head", YELLOW, (0, -6.78, 8.52), (0, -6.95, 7.75), (0.62, 0.5), (0.15, 0.15))
t.seg("Jaw", YELLOW, (0, -5.6, 8.25), (0, -6.5, 8.1), (0.8, 0.35), (0.45, 0.2))
# front legs: feathered thigh with trouser feathers, yellow shin, foot, three talons and a back talon
for n, s in (("L", -1), ("R", 1)):
    b, b2, x = "LegF" + n, f"LegF{n}2", 1.3 * s
    t.seg(b, CREAM, (x, -2.6, 4.5), (x, -2.6, 2.0), (1.25, 1.25), (0.9, 0.9))
    for j, dy in enumerate((-0.45, 0.45)):
        t.seg(b, WHITE if j else CREAM, (x + 0.55 * s, -2.6 + dy, 3.4), (x + 0.75 * s, -2.6 + dy, 1.7), (0.7, 0.25), (0.1, 0.1), hint=(1, 0, 0))
    t.seg(b2, YELLOW, (x, -2.6, 2.0), (x, -2.7, 0.5), (0.7, 0.7), (0.7, 0.7))
    t.box(b2, YELLOW, (x, -2.95, 0.3), (1.0, 1.3, 0.6))
    for dx in (-0.36, 0, 0.36):
        t.seg(b2, TALON, (x + dx, -3.5, 0.42), (x + dx * 1.3, -4.15, 0.06), (0.28, 0.28), (0.06, 0.06))
    t.seg(b2, TALON, (x, -2.3, 0.4), (x, -1.75, 0.06), (0.28, 0.28), (0.06, 0.06))
    # hind legs: lion haunch, shin, paw with claws, a hock tuft
    b, b2 = "LegB" + n, f"LegB{n}2"
    t.seg(b, TAN, (x, 2.5, 4.4), (x, 2.9, 1.8), (1.5, 2.1), (1.0, 1.1))
    t.seg(b, TAND, (x, 3.75, 2.6), (x, 4.3, 2.0), (0.5, 0.5), (0.08, 0.08))
    t.seg(b2, TAN, (x, 2.9, 1.8), (x, 2.6, 0.5), (0.9, 0.9), (0.9, 0.9))
    t.box(b2, TAND, (x, 2.3, 0.3), (1.15, 1.5, 0.6))
    for dx in (-0.36, 0, 0.36):
        t.seg(b2, TALON, (x + dx, 1.6, 0.35), (x + dx, 1.3, 0.08), (0.22, 0.22), (0.06, 0.06))
# tail: three segments, a dark tuft and three feather blades
TW = [0.75, 0.62, 0.52, 0.45]
for i in range(3):
    t.seg(f"Tail{i+1}", TAN, TP[i], TP[i + 1], (TW[i], TW[i]), (TW[i + 1], TW[i + 1]))
t.seg("Tail3", TAND, (0, 7.3, 5.3), (0, 7.75, 5.95), (0.5, 0.5), (1.1, 1.1))
for dx in (-0.38, 0, 0.38):
    feather("Tail3", TAND, (dx * 0.6, 7.7, 5.9), (dx, 0.62, 0.72), 2.3, 0.55, True)
# wings: three slabs a side (arm, forearm, hand), a row of pale coverts lying on top, flight feathers
# behind, long primaries off the hand, and a thumb claw at the wrist
WIN = mat("GrifWingInner", (0.66, 0.38, 0.10))
for n, s in (("L", -1), ("R", 1)):
    w1, w2, w3, zw = f"Wing{n}1", f"Wing{n}2", f"Wing{n}3", 6.7
    slabs = ((w1, WIN, WX[0], WX[1], -1.55, -1.5, 3.3, 3.1), (w2, WING, WX[1], WX[2], -1.5, -1.2, 3.1, 2.6), (w3, WINGD, WX[2], WX[3], -1.2, -0.9, 2.6, 1.3))
    for b, m, x0, x1, y0, y1, c0, c1 in slabs:
        t.seg(b, m, (x0 * s, y0, zw), (x1 * s, y1, zw), (c0, 0.55), (c1, 0.4))
        t.seg(b, WINGD, (x0 * s, y0 - c0 / 2 + 0.1, zw + 0.06), (x1 * s, y1 - c1 / 2 + 0.1, zw + 0.06), (0.6, 0.7), (0.45, 0.55))
    t.seg(w3, TALON, (WX[2] * s, -2.6, zw + 0.1), ((WX[2] + 0.25) * s, -3.5, zw + 0.35), (0.4, 0.4), (0.06, 0.06))     # thumb claw
    for i, x in enumerate((1.75, 2.4, 3.05, 3.65)):          # coverts on the arm
        t.seg(w1, CREAM if i % 2 else TAN, (x * s, -1.0, zw + 0.32), ((x + 0.1) * s, 0.9, zw + 0.2), (0.62, 0.2), (0.3, 0.1))
    for i, x in enumerate((4.3, 4.95, 5.6, 6.2)):            # ... and the forearm
        t.seg(w2, CREAM if i % 2 else TAN, (x * s, -0.9, zw + 0.3), ((x + 0.12) * s, 0.8, zw + 0.2), (0.6, 0.2), (0.28, 0.1))
    for i, x in enumerate((1.8, 2.55, 3.3)):
        feather(w1, WING if i % 2 else WIN, (x * s, 0.0, zw - 0.05), (0.04 * s, 1, -0.06), 3.5, 1.0, False)
    for i, x in enumerate((4.3, 5.05, 5.8)):
        feather(w2, WINGD if i % 2 else WING, (x * s, 0.05, zw - 0.05), (0.1 * s, 1, -0.06), 3.7, 0.95, False)
    for i, (x, a, L) in enumerate(((6.75, 12, 4.3), (7.2, 26, 4.2), (7.65, 41, 3.9), (8.05, 57, 3.5), (8.35, 74, 3.0))):
        r = math.radians(a)
        feather(w3, WINGD, (x * s, 0.05 - 0.14 * i, zw - 0.05), (s * math.sin(r), math.cos(r), -0.06), L, 0.8, True)

ob, arm = t.build()

S = lambda a, t, ph=0.0, k=1: a * math.sin(2 * math.pi * k * t - ph)
def wings(up, fold, tip, d):    # degrees: the arm's lift, the forearm against it, the hand against that
    d.update({"WingL1": (0, 0, -up), "WingR1": (0, 0, up), "WingL2": (0, 0, -fold), "WingR2": (0, 0, fold), "WingL3": (0, 0, -tip), "WingR3": (0, 0, tip)})
    return d
def tail(t, a, k, d):
    for i in range(3):
        d[f"Tail{i+1}"] = (S(a * 0.5, t, 0.6 * i, k), 0, S(a, t, 0.4 + 0.6 * i))
    return d
def base(d):                    # every clip keys every bone, so they blend cleanly
    for b in ("Root", "Body", "Neck", "Mane", "Head", "Jaw", "EarL", "EarR", "LegFL", "LegFR", "LegBL", "LegBR", "LegFL2", "LegFR2", "LegBL2", "LegBR2"):
        d.setdefault(b, (0, 0, 0, 0) if b in ("Root", "Body") else (0, 0, 0))
    return d
bend = lambda a, t, ph=0.0, k=1: max(0.0, S(a, t, ph, k))
def idle(t):       # standing proud: wings half raised, head looking about, an ear flicking, tail swaying
    flick = max(0.0, S(1, t, 0, 3)) ** 6 * 22
    d = {"Body": (S(0.5, t), 0, 0, S(0.06, t)), "Neck": (S(2, t, 0.5), 0, 0), "Mane": (S(2.5, t, 1.2), 0, S(1.5, t, 0.4)),
         "Head": (S(2.5, t, 1.0), S(8, t, 1.6), 0), "EarL": (flick, 0, 0), "EarR": (0, 0, S(3, t, 2))}
    return base(tail(t, 9, 1, wings(46 + S(3, t, 0.8), -30 + S(3, t, 1.4), -22 + S(3, t, 2.0), d)))
def walk(t):
    A = 17
    d = {"Body": (S(1.2, t, 0, 2), 0, S(1.5, t), S(0.14, t, 0.5, 2)), "Neck": (S(3, t, 0.8, 2), 0, 0), "Mane": (S(4, t, 1.4, 2), 0, 0),
         "Head": (S(3, t, 1.4, 2), 0, S(1.5, t, 0.8)), "EarL": (S(4, t, 2, 2), 0, 0), "EarR": (S(4, t, 2.3, 2), 0, 0),
         "LegFL": (S(A, t), 0, 0), "LegBR": (S(A, t, 0.3), 0, 0), "LegFR": (S(-A, t), 0, 0), "LegBL": (S(-A, t, 0.3), 0, 0),
         "LegFL2": (bend(26, t, 1.2), 0, 0), "LegFR2": (bend(-26, t, 1.2), 0, 0), "LegBR2": (bend(22, t, 1.5), 0, 0), "LegBL2": (bend(-22, t, 1.5), 0, 0)}
    return base(tail(t, 13, 2, wings(58 + S(4, t, 0.5, 2), -52 + S(4, t, 1.1, 2), -34 + S(4, t, 1.7, 2), d)))
def hover(t):      # one flap a loop, each slab a beat behind the last; legs tucked, tail streaming
    d = {"Root": (0, 0, 0, 5.5 + S(0.35, t, 1.9)), "Body": (-10 + S(2, t, 1.2), 0, 0, 0), "Neck": (4, 0, 0), "Mane": (S(5, t, 2.2), 0, 0),
         "Head": (6 + S(2.5, t, 2.4), 0, 0), "EarL": (10, 0, 0), "EarR": (10, 0, 0),
         "LegFL": (30 + S(5, t, 2.0), 0, 0), "LegFR": (30 + S(5, t, 2.3), 0, 0), "LegFL2": (34, 0, 0), "LegFR2": (34, 0, 0),
         "LegBL": (-34 + S(5, t, 2.0), 0, 0), "LegBR": (-34 + S(5, t, 2.4), 0, 0), "LegBL2": (38, 0, 0), "LegBR2": (38, 0, 0)}
    return base(tail(t, 8, 1, wings(S(34, t), S(22, t, 0.7), S(18, t, 1.4), d)))
def signature(t):  # the reveal pose: it rears up, wings thrown wide, head high, beak open, talons raking
    e = min(1.0, max(0.0, math.sin(math.pi * t) * 1.7))
    e = e * e * (3 - 2 * e)
    d = {"Body": (-36 * e, 0, 0, 0), "Neck": (10 * e, 0, 0), "Mane": (-8 * e + e * S(4, t, 0, 3), 0, 0), "Head": (-14 * e + e * S(3, t, 0, 4), 0, 0),
         "Jaw": (24 * e, 0, 0), "EarL": (16 * e, 0, 0), "EarR": (16 * e, 0, 0),
         "LegFL": (-38 * e + e * S(14, t, 0, 3), 0, 0), "LegFR": (-30 * e + e * S(-14, t, 0, 3), 0, 0),
         "LegFL2": (e * (24 + S(12, t, 0.8, 3)), 0, 0), "LegFR2": (e * (24 - S(12, t, 0.8, 3)), 0, 0), "LegBL2": (-10 * e, 0, 0), "LegBR2": (-10 * e, 0, 0)}
    return base(tail(t, 6 + 10 * e, 2, wings(46 - 20 * e + e * S(8, t, 0, 3), -30 + 30 * e + e * S(6, t, 0.7, 3), -22 + 26 * e + e * S(6, t, 1.4, 3), d)))
clip(arm, "Idle", 60, idle)
clip(arm, "Walk", 32, walk)
clip(arm, "Hover", 30, hover)
clip(arm, "Signature", 60, signature)
import style; importlib.reload(style); style.takeoff_land(arm, idle, hover)
bb = [v.co for v in ob.data.vertices]
result = {"triangles": ob["triangles"], "blocks": ob["parts"], "bones": ob["bones"],
          "length": round(max(v.y for v in bb) - min(v.y for v in bb), 2), "span": round(max(v.x for v in bb) - min(v.x for v in bb), 2),
          "height": round(max(v.z for v in bb), 2)}
