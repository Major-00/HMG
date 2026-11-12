"""Eagle (Rare, Windy Highlands, a flier). Toy style, the bird plan, in the Lob an Orb! creature style
(option D, approved Nov 11): orb core, browed diamond eye, gold-and-sky feather tips, heroic proportions."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
from toykit import Toy, mat, clip

for o in list(bpy.data.objects):
    if not o.name.startswith("Stage_"):
        bpy.data.objects.remove(o, do_unlink=True)

BROWN = mat("EagleBrown", (0.20, 0.10, 0.045))
DARK = mat("EagleDark", (0.09, 0.045, 0.025))
TAN = mat("EagleTan", (0.62, 0.42, 0.20))
WHITE = mat("EagleWhite", (0.93, 0.93, 0.90))
YELLOW = mat("EagleYellow", (1.0, 0.68, 0.05))
EYE = mat("EagleEye", (1.0, 0.80, 0.10), studs=False)
BLACK = mat("Black", (0.02, 0.02, 0.03), studs=False)
CORE = mat("CoreRare", (0.10, 0.42, 1.0), studs=False, emit=1.2)       # the orb core, in the rarity's colour (Rare: blue)
SOCKET = mat("CoreSocket", (0.05, 0.07, 0.16), studs=False)
SKYEYE = mat("Eye_rare", (0.20, 0.60, 1.0), studs=False, emit=1.0)       # the special eye, in the rarity's colour       # the signature eye
NAVY = mat("EyeNavy", (0.03, 0.05, 0.14), studs=False)
GLINT = mat("Glint", (1, 1, 1), studs=False, emit=0.6)
CLOUD = mat("Cloud", (0.97, 0.98, 1.0), studs=False)
SKYTIP = mat("SkyTip", (0.62, 0.86, 1.0))
GOLD = mat("EagleGold", (1.0, 0.62, 0.06))

Z = 4.0

def eagle(name, core=False, eye=False, tufts=False, tips=False, heroic=False, brow=False, eye_k=1.0):
    W = 1.2 if heroic else 1.0          # wings this much longer
    C = 1.15 if heroic else 1.0         # chest this much deeper
    fx = lambda x: 1.0 + (x - 1.0) * W
    t = Toy(name, scale=1.103)       # 12 studs nose to tail, the Rare size (Nov 11; it was 8.6)
    t.bone("Root", (0, 0, 0))
    t.bone("Body", (0, 0, Z), "Root")
    t.bone("Head", (0, -2.1, Z + 0.5), "Body")
    t.bone("Beak", (0, -3.7, Z + 0.4), "Head")
    t.bone("Tail", (0, 2.5, Z), "Body")
    for n, s in (("L", -1), ("R", 1)):
        t.bone("Leg" + n, (0.7 * s, 0.8, Z - 0.7), "Body")
        t.bone(f"Wing{n}1", (1.0 * s, -0.5, Z + 0.7), "Body")
        t.bone(f"Wing{n}2", (fx(3.6) * s, -0.4, Z + 0.75), f"Wing{n}1")

    t.seg("Body", BROWN, (0, -2.2, Z + 0.1 - (C - 1) * 1.0), (0, 2.6, Z - 0.1), (2.4 * C, 2.3 * C), (1.5, 1.3))
    t.seg("Body", TAN, (0, -2.0, Z - 0.8 - (C - 1) * 2.3), (0, 1.6, Z - 0.72), (1.9 * C, 0.5), (1.2, 0.3))
    if core:   # the orb core: smooth and glowing, set into the breast in a dark socket
        cz = Z - 1.05 - (C - 1) * 2.3    # the breast's underside
        t.seg("Body", SOCKET, (0, -1.45, cz + 0.1), (0, -1.45, cz - 0.1), (1.35, 1.35), (1.15, 1.15))
        t.orb("Body", CORE, (0, -1.45, cz - 0.04), 0.5)   # half sunk: a dome, not a ball
    t.seg("Head", WHITE, (0, -1.9, Z + 0.5), (0, -3.7, Z + 0.9), (2.1, 2.1), (1.6, 1.6))
    if tufts:  # a blocky little cloud for a ruff, and puffs at the ankles and the tail
        for x, y, z, sx, sy, sz in ((0, -1.45, 1.5, 1.1, 0.8, 0.55), (-0.8, -1.4, 1.3, 0.75, 0.8, 0.6), (0.8, -1.4, 1.3, 0.75, 0.8, 0.6),
                                    (-1.15, -1.45, 0.7, 0.55, 0.8, 0.75), (1.15, -1.45, 0.7, 0.55, 0.8, 0.75), (0, -0.95, 1.35, 0.8, 0.6, 0.45)):
            t.box("Head", CLOUD, (x, y, Z + z), (sx, sy, sz))
        for x, y, z, sx, sy, sz in ((0, 2.5, 0.3, 1.5, 0.9, 0.8), (-0.6, 2.8, 0.1, 0.8, 0.8, 0.7), (0.6, 2.8, 0.1, 0.8, 0.8, 0.7)):
            t.box("Tail", CLOUD, (x, y, Z + z), (sx, sy, sz))
    else:
        for x in (-0.65, 0, 0.65):
            t.seg("Head", WHITE, (x, -2.2, Z + 1.35), (x * 1.3, -1.2, Z + 1.75), (0.65, 0.4), (0.1, 0.1))
    t.seg("Head", YELLOW, (0, -3.7, Z + 0.85), (0, -4.7, Z + 0.6), (0.95, 0.75), (0.6, 0.5))
    t.seg("Head", YELLOW, (0, -4.68, Z + 0.62), (0, -4.85, Z - 0.05), (0.55, 0.45), (0.14, 0.14))
    t.seg("Beak", YELLOW, (0, -3.7, Z + 0.35), (0, -4.5, Z + 0.25), (0.7, 0.3), (0.4, 0.2))
    for s in (-1, 1):
        if eye:   # the signature eye: a glowing sky-cyan diamond in a navy socket, with a white glint
            k = eye_k
            t.box("Head", NAVY, (0.87 * s, -3.15, Z + 1.05), (0.12, 0.66 * k, 0.6 * k))
            t.seg("Head", SKYEYE, (0.90 * s, -3.15, Z + 1.05), (0.98 * s, -3.15, Z + 1.05), (0.42 * k, 0.42 * k), hint=(0, 1, 1))
            t.box("Head", GLINT, (0.99 * s, -3.15 - 0.12 * k, Z + 1.05 + 0.12 * k), (0.06, 0.13 * k, 0.13 * k))
            if brow:   # the angled brow is back: it carries the expression
                t.seg("Head", DARK, (0.98 * s, -2.7, Z + 1.5), (0.92 * s, -3.62, Z + 1.24), (0.26, 0.2), hint=(1, 0, 0))
        else:
            t.box("Head", EYE, (0.88 * s, -3.2, Z + 1.05), (0.12, 0.42, 0.36))
            t.box("Head", BLACK, (0.92 * s, -3.3, Z + 1.05), (0.12, 0.2, 0.27))
            t.seg("Head", DARK, (0.98 * s, -2.75, Z + 1.42), (0.92 * s, -3.6, Z + 1.17), (0.26, 0.2), hint=(1, 0, 0))
    t.seg("Tail", BROWN, (0, 2.3, Z), (0, 3.2, Z - 0.05), (1.4, 0.6), (1.2, 0.4))
    for a in (-34, -17, 0, 17, 34):
        r = math.radians(a)
        p0 = (math.sin(r) * 0.5, 2.9, Z - 0.05)
        p1 = (math.sin(r) * 3.3, 2.6 + math.cos(r) * 3.3, Z - 0.25)
        if tips:
            L = lambda k: tuple(p0[i] + (p1[i] - p0[i]) * k for i in range(3))
            t.seg("Tail", WHITE, p0, L(0.58), (0.95, 0.24), (0.86, 0.2))
            t.seg("Tail", GOLD, L(0.58), L(0.76), (0.86, 0.2), (0.82, 0.17))
            t.seg("Tail", SKYTIP, L(0.76), p1, (0.82, 0.17), (0.6, 0.12))
        else:
            t.seg("Tail", WHITE, p0, p1, (0.95, 0.24), (0.75, 0.14))
    for n, s in (("L", -1), ("R", 1)):
        b, x = "Leg" + n, 0.7 * s
        t.seg(b, TAN, (x, 0.8, Z - 0.7), (x, 1.6, Z - 1.4), (0.65, 0.65), (0.45, 0.45))
        if tufts:
            t.box(b, CLOUD, (x, 1.55, Z - 1.3), (0.85, 0.8, 0.55))
        t.seg(b, YELLOW, (x, 1.6, Z - 1.4), (x, 1.3, Z - 1.9), (0.4, 0.4), (0.4, 0.4))
        for dx in (-0.22, 0, 0.22):
            t.seg(b, DARK, (x + dx, 1.25, Z - 1.9), (x + dx * 1.6, 0.85, Z - 2.25), (0.16, 0.16), (0.05, 0.05))
    for n, s in (("L", -1), ("R", 1)):
        w1, w2, zw = f"Wing{n}1", f"Wing{n}2", Z + 0.72
        ch = 1.1 if heroic else 1.0
        t.seg(w1, BROWN, (1.0 * s, -0.5, zw), (fx(3.6) * s, -0.4, zw), (2.6 * ch, 0.5), (2.3 * ch, 0.4))
        t.seg(w1, DARK, (1.0 * s, -1.75 * ch, zw + 0.05), (fx(3.6) * s, -1.5 * ch, zw + 0.05), (0.5, 0.6), (0.45, 0.5))
        t.seg(w2, BROWN, (fx(3.6) * s, -0.4, zw), (fx(5.6) * s, -0.1, zw), (2.3 * ch, 0.4), (1.3, 0.3))
        t.seg(w2, DARK, (fx(3.6) * s, -1.5 * ch, zw + 0.05), (fx(5.6) * s, -0.75, zw + 0.05), (0.45, 0.5), (0.3, 0.35))
        for i, x in enumerate((1.35, 2.0, 2.65, 3.25)):
            p0, p1 = (fx(x) * s, 0.5, zw - 0.05), ((fx(x) + 0.15) * s, 2.7 * (1.12 if heroic else 1), zw - 0.2)
            m = DARK if i % 2 else BROWN
            if tips:
                mid = tuple(p0[j] + (p1[j] - p0[j]) * 0.74 for j in range(3))
                t.seg(w1, m, p0, mid, (0.72 * W, 0.2), (0.5 * W, 0.13))
                t.seg(w1, SKYTIP, mid, p1, (0.5 * W, 0.13), (0.4 * W, 0.1))
            else:
                t.seg(w1, m, p0, p1, (0.72 * W, 0.2), (0.4 * W, 0.1))
        for i, (x, a, L) in enumerate(((3.95, 8, 2.9), (4.4, 22, 2.8), (4.85, 38, 2.6), (5.25, 55, 2.4), (5.55, 74, 2.1))):
            r = math.radians(a)
            L *= 1.15 if heroic else 1
            y0 = 0.45 - 0.14 * i
            d = (s * math.sin(r), math.cos(r), -0.06)
            at = lambda k: (fx(x) * s + d[0] * L * k, y0 + d[1] * L * k, zw - 0.05 + d[2] * L * k)
            if tips:
                t.seg(w2, DARK, at(0), at(0.52), (0.6 * W, 0.2), (0.54 * W, 0.16))
                t.seg(w2, GOLD, at(0.52), at(0.7), (0.54 * W, 0.16), (0.5 * W, 0.14))
                t.seg(w2, SKYTIP, at(0.7), at(1), (0.5 * W, 0.14), (0.16, 0.06))
            else:
                t.seg(w2, DARK, at(0), at(0.68), (0.6, 0.2), (0.5, 0.14))
                t.seg(w2, WHITE, at(0.68), at(1), (0.5, 0.14), (0.16, 0.06))
    return t.build()

S = lambda a, t, ph=0.0, k=1: a * math.sin(2 * math.pi * k * t - ph)
def hover(t):
    f1, f2 = S(34, t), S(26, t, 0.7)
    return {"Body": (-8 + S(2, t, 1.2), 0, 0, S(0.28, t, 1.9)), "Head": (6 + S(2.5, t, 2.4), 0, 0), "Beak": (0, 0, 0),
            "Tail": (S(7, t, 1.5), 0, 0), "LegL": (S(6, t, 2.0), 0, 0), "LegR": (S(6, t, 2.3), 0, 0),
            "WingL1": (0, 0, f1), "WingR1": (0, 0, -f1), "WingL2": (0, 0, f2), "WingR2": (0, 0, -f2)}

def flight(t):  # a glide with a burst of four flaps in the middle
    e = (0.5 - 0.5 * math.cos(2 * math.pi * t)) ** 2
    f1 = -6 + S(4, t) + e * S(30, t, 0, 4)
    f2 = -5 + S(3, t, 0.5) + e * S(24, t, 0.7, 4)
    return {"Body": (S(1.5, t), 0, S(4, t, 0.6), e * S(0.2, t, 1.9, 4)), "Head": (S(2, t, 1.0), S(5, t, 2.0), S(-3, t, 0.6)),
            "Beak": (max(0, S(9, t, 0.3)), 0, 0), "Tail": (S(4, t, 1.0), 0, S(5, t, 0.9)),
            "LegL": (S(3, t), 0, 0), "LegR": (S(3, t, 0.4), 0, 0),
            "WingL1": (0, 0, f1), "WingR1": (0, 0, -f1), "WingL2": (0, 0, f2), "WingR2": (0, 0, -f2)}
ob, arm = eagle("Eagle", core=True, eye=True, tips=True, heroic=True, brow=True, eye_k=0.68)
clip(arm, "Hover", 30, hover)
clip(arm, "Flight", 60, flight)
bb = [v.co for v in ob.data.vertices]
result = {"triangles": ob["triangles"], "blocks": ob["parts"], "bones": ob["bones"],
          "span": round(max(v.x for v in bb) - min(v.x for v in bb), 2), "length": round(max(v.y for v in bb) - min(v.y for v in bb), 2)}
