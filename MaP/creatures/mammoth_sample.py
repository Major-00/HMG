"""The toy-style sample (Nov 11): a woolly mammoth, built to prove the method. Not a game creature."""
import bpy, math, random, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
from toykit import Toy, mat, clip

for o in list(bpy.data.objects):
    if not o.name.startswith("Stage_"):
        bpy.data.objects.remove(o, do_unlink=True)
if "ToyStud" in bpy.data.images:
    bpy.data.images.remove(bpy.data.images["ToyStud"])

FUR = mat("Fur", (0.40, 0.045, 0.05))
FURD = mat("FurDark", (0.23, 0.02, 0.03))
FURL = mat("FurLight", (0.55, 0.10, 0.07))
TUSK = mat("Tusk", (0.90, 0.92, 0.95))
EYE = mat("Eye", (1.0, 0.72, 0.05), studs=False)
BLACK = mat("Black", (0.02, 0.02, 0.03), studs=False)

t = Toy("Mammoth")
t.bone("Root", (0, 1, 0))
t.bone("Body", (0, 1, 8), "Root")
t.bone("Head", (0, -4.2, 10), "Body")
T = [(0, -8.9, 6.8), (0, -9.3, 5.4), (0, -9.5, 4.1), (0, -9.6, 2.9), (0, -9.8, 1.9), (0, -10.3, 1.2), (0, -11.1, 1.0)]
TW = [2.3, 2.0, 1.75, 1.5, 1.3, 1.1, 0.95]
for i in range(6):
    t.bone(f"Trunk{i+1}", T[i], "Head" if i == 0 else f"Trunk{i}")
t.bone("EarL", (-2.9, -4.8, 11.6), "Head"); t.bone("EarR", (2.9, -4.8, 11.6), "Head")
LEGS = {"LegFL": (-2.1, -2.6), "LegFR": (2.1, -2.6), "LegBL": (-2.0, 4.6), "LegBR": (2.0, 4.6)}
for n, (x, y) in LEGS.items():
    t.bone(n, (x, y, 5.4), "Root")
t.bone("Tail", (0, 6.5, 9.6), "Body")
t.bone("HairL", (-3.3, 1, 10), "Body"); t.bone("HairR", (3.3, 1, 10), "Body")
t.bone("HairB", (0, 6.6, 9.5), "Body"); t.bone("Chest", (0, -4.7, 8), "Body")

# body: one tapered block, high at the shoulder, sloping to the rump, with a hump
t.seg("Body", FUR, (0, -4.6, 8.9), (0, 1.0, 8.6), (7.0, 8.6), (6.8, 8.2))
t.seg("Body", FUR, (0, 1.0, 8.6), (0, 6.6, 7.4), (6.8, 8.2), (5.8, 6.0))
t.seg("Body", FUR, (0, -4.2, 13.3), (0, 0.5, 12.9), (5.0, 1.4), (4.0, 0.5))
# head, dome, tufts, trunk base
t.seg("Head", FUR, (0, -3.8, 10.6), (0, -8.4, 9.4), (5.8, 6.6), (4.4, 5.0))
t.seg("Head", FUR, (0, -4.2, 13.7), (0, -7.6, 12.4), (4.4, 1.6), (3.0, 0.8))
for x, y, h in ((0, -5.4, 1.9), (-1.1, -4.8, 1.3), (1.1, -4.8, 1.3)):
    t.seg("Head", FURD, (x, y, 14.0), (x, y + 0.5, 14.0 + h), (1.1, 1.1), (0.1, 0.1))
t.seg("Head", FUR, (0, -8.2, 8.6), T[0], (3.2, 3.0), (TW[0], TW[0]))
for i in range(6):
    t.seg(f"Trunk{i+1}", FURD if i == 5 else FUR, T[i], T[i + 1], (TW[i], TW[i]), (TW[i + 1], TW[i + 1]))
# tusks: rigid with the head
K = [(1.8, -8.4, 7.4), (2.7, -9.8, 5.0), (3.5, -12.0, 3.6), (3.7, -14.4, 3.9), (3.1, -16.2, 5.6), (2.1, -17.0, 8.0), (1.1, -16.8, 10.2)]
KW = [1.3, 1.25, 1.15, 1.0, 0.8, 0.55, 0.2]
for s in (-1, 1):
    for i in range(6):
        a, b = K[i], K[i + 1]
        t.seg("Head", TUSK, (a[0] * s, a[1], a[2]), (b[0] * s, b[1], b[2]), (KW[i], KW[i]), (KW[i + 1], KW[i + 1]))
    # ear, eye, pupil, brow
    t.seg("EarL" if s < 0 else "EarR", FURD, (2.95 * s, -4.9, 11.6), (3.35 * s, -4.5, 8.9), (2.4, 0.4), (1.3, 0.3), hint=(1, 0, 0))
    t.box("Head", EYE, (2.46 * s, -6.9, 10.9), (0.2, 1.0, 0.8))
    t.box("Head", BLACK, (2.52 * s, -7.15, 10.9), (0.2, 0.42, 0.62))
    t.seg("Head", FURD, (2.62 * s, -6.1, 11.8), (2.5 * s, -7.7, 11.25), (0.45, 0.3), hint=(1, 0, 0))
# legs and toenails
for n, (x, y) in LEGS.items():
    t.seg(n, FUR, (x, y, 5.8), (x, y, 0), (2.6, 2.6), (2.8, 2.8))
    for dx in (-0.85, 0, 0.85):
        t.box(n, TUSK, (x + dx, y - 1.5, 0.38), (0.6, 0.28, 0.75))
# tail
t.seg("Tail", FUR, (0, 6.5, 9.7), (0, 7.2, 7.4), (1.0, 0.8), (0.6, 0.5))
t.seg("Tail", FURD, (0, 7.2, 7.4), (0, 7.5, 5.8), (0.9, 0.7), (0.1, 0.1))

# hair: long flat pointed strips, hanging like a skirt, three shades
R = random.Random(7)
SH = [FUR, FURD, FURL, FUR, FURD]
def strip(bone, top, length, width, hint, m=None):
    t.seg(bone, m or R.choice(SH), top, (top[0], top[1], top[2] - length), (width, 0.4), (0.14, 0.12), hint=hint)
for s in (-1, 1):
    bone = "HairL" if s < 0 else "HairR"
    y = -4.3
    while y < 6.3:
        hw = 3.5 - 0.5 * (y + 4.5) / 11 + 0.22
        w = R.uniform(0.8, 1.25)
        top = R.uniform(9.2, 10.6)
        strip(bone, (hw * s, y, top), top - R.uniform(0.9, 2.4), w, (1, 0, 0))
        if R.random() < 0.6:   # a shorter one on top, for depth
            strip(bone, ((hw + 0.3) * s, y + 0.3, R.uniform(10.5, 11.5)), R.uniform(3.0, 4.5), w * 0.8, (1, 0, 0))
        y += w * 0.8
    # cheeks: rigid with the head
    for y in (-4.6, -5.5, -6.3, -7.1):
        strip("Head", (2.55 * s, y, R.uniform(8.6, 9.4)), R.uniform(2.6, 4.0), 0.85, (1, 0, 0))
x = -2.7
while x < 2.8:
    w = R.uniform(0.8, 1.2)
    strip("HairB", (x, 6.8, R.uniform(8.6, 9.8)), R.uniform(6.2, 7.6), w, None)
    strip("Chest", (x, -4.85, R.uniform(7.2, 8.2)), R.uniform(4.6, 5.8), w, None)
    x += w * 0.85
for x in (-1.2, 0, 1.2):   # chin
    strip("Head", (x, -8.0, 7.2), R.uniform(1.6, 2.4), 0.8, None)

ob, arm = t.build()

S = lambda a, t, ph=0.0, k=1: a * math.sin(2 * math.pi * k * t - ph)
def idle(t):
    d = {"Body": (S(0.6, t), 0, 0, S(0.08, t)), "Head": (S(3, t, 0.6), 0, S(1, t, 1.2)), "Tail": (0, 0, S(8, t, 0.4)),
         "EarL": (0, 0, -3 + S(6, t, 0, 2)), "EarR": (0, 0, 3 - S(6, t, 0, 2)),
         "HairL": (0, 0, S(2.2, t, 1.0)), "HairR": (0, 0, S(2.2, t, 1.3)), "HairB": (S(2.5, t, 1.5), 0, 0), "Chest": (S(2.5, t, 0.8), 0, 0)}
    for i in range(6):
        d[f"Trunk{i+1}"] = (S(4.5, t, 0.9 + 0.55 * i), 0, S(3, t, 0.3 + 0.5 * i))
    return d
def walk(t):
    A = 13
    d = {"Body": (S(1.2, t, 0, 2), 0, S(1.6, t), S(0.16, t, 0.5, 2)), "Head": (S(4.5, t, 1.0, 2), 0, S(1.5, t, 0.8)),
         "LegFL": (S(A, t), 0, 0), "LegBR": (S(A, t, 0.3), 0, 0), "LegFR": (S(-A, t), 0, 0), "LegBL": (S(-A, t, 0.3), 0, 0),
         "Tail": (S(4, t, 0, 2), 0, S(13, t, 0.6)), "EarL": (0, 0, -4 + S(7, t, 0.5, 2)), "EarR": (0, 0, 4 - S(7, t, 0.5, 2)),
         "HairL": (S(2, t, 1, 2), 0, S(4.5, t, 1.2, 2)), "HairR": (S(2, t, 1, 2), 0, S(-4.5, t, 1.2, 2)),
         "HairB": (S(6, t, 1.6, 2), 0, 0), "Chest": (S(6, t, 1.0, 2), 0, 0)}
    for i in range(6):
        d[f"Trunk{i+1}"] = (S(7, t, 1.2 + 0.6 * i, 2), 0, S(5, t, 0.4 + 0.55 * i))
    return d
clip(arm, "Idle", 60, idle)
clip(arm, "Walk", 32, walk)
result = {"triangles": ob["triangles"], "parts": ob["parts"], "bones": ob["bones"],
          "axes": [list(map(lambda v: round(v, 2), r)) for r in arm.data.bones["Body"].matrix_local.to_3x3()]}
