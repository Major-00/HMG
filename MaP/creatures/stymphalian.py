"""Stymphalian Bird (Epic, Geyser Flats, a hybrid; 16 studs tall). Toy style, on birdkit. The metal bird of Greek myth:
a tall, long-necked bird in mint-green patina, with a long curved brass beak, brass legs, a crest of brass
blades, wings whose feathers are brass blades, and a tail of five long blades, each on its own bone.
Signature: it rattles its metal feathers, then throws its wings wide and fans every blade upright with a scream."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

MINT = mat("StMint", (0.42, 0.86, 0.72)); MINTD = mat("StMintDark", (0.14, 0.50, 0.46)); BRASS = mat("StBrass", (1.0, 0.74, 0.22), emit=0.15); BRASSD = mat("StBrassDark", (0.70, 0.44, 0.10))
b = bird("StymphalianBird", "epic", "hybrid", MINT, NECK=[MINTD, MINT, MINTD, MINT], zb=6.0, bw=2.4, bh=2.3, y0=-1.6, y1=2.0,
         NP=[(0, -1.4, 6.8), (0, -2.2, 8.0), (0, -2.5, 9.3), (0, -2.2, 10.4), (0, -2.6, 11.0)], NW=(1.2, 0.95, 0.85, 0.8, 0.8), hw=1.2, legs="long", shank=0.36, LEG=BRASSD, THIGH=MINTD,
         WEDGE=BRASSD, WACC=MINT, coverts=(BRASSD, MINT), wing=dict(xs=[4.2, 6.8], tip=8.8, chord=3.0, secL=3.0, primL=4.2, nprim=6, slabs=(MINT, MINTD, MINTD), sec=(BRASS, BRASSD), prim=(BRASS, BRASSD)))
t, B, T = b.t, b.B, b.top
t.bone("Crest", T, "Head")
for i in range(5):
    t.bone(f"Fan{i+1}", (0, b.y1 - 0.1, b.zb + 0.1), "Body")
t.seg("Head", BRASS, (0, B[1] + 0.02, B[2]), (0, B[1] - 1.6, B[2] - 0.25), (0.6, 0.6), (0.4, 0.4))            # the long curved beak
t.seg("Head", BRASS, (0, B[1] - 1.6, B[2] - 0.25), (0, B[1] - 2.9, B[2] - 1.1), (0.4, 0.4), (0.08, 0.08))
t.seg("Jaw", BRASSD, (0, B[1], B[2] - 0.36), (0, B[1] - 1.5, B[2] - 0.55), (0.48, 0.2), (0.26, 0.12))
for i, a in enumerate((70, 50, 30, 10, -10)):                            # the crest of blades
    r = math.radians(a)
    p0 = (0, T[1] - 0.5 + 0.22 * i, T[2] - 0.05)
    t.seg("Crest", BRASS, p0, (0, p0[1] + 2.2 * math.cos(r), p0[2] + 2.2 * math.sin(r)), (0.5, 0.14), (0.05, 0.05), hint=(1, 0, 0))
for i in range(5):                                                       # the tail blades
    r = math.radians((i - 2) * 5)
    d = (math.sin(r), math.cos(r), -0.08)
    p0 = (0.3 * (i - 2), b.y1 - 0.1, b.zb + 0.1)
    pm = tuple(p0[j] + d[j] * 2.6 for j in range(3)); p1 = tuple(p0[j] + d[j] * 4.6 for j in range(3))
    t.seg(f"Fan{i+1}", BRASSD, p0, pm, (0.7, 0.2), (0.95, 0.2))
    t.seg(f"Fan{i+1}", BRASS, pm, p1, (0.95, 0.2), (0.06, 0.06))
f = t.fit(height=16)
ob, arm = t.build()
def signature(u):  # it rattles its metal feathers, then throws its wings wide and fans every blade upright with a scream
    e1 = math.sin(math.pi * min(1.0, u / 0.45)) if u < 0.45 else 0.0
    e2 = envelope(max(0.0, (u - 0.4) / 0.6), 1.9) if u > 0.4 else 0.0
    op = min(1.0, 0.35 * e1 + e2)
    d = {"Body": (-12 * e2, 0, 0, 0), "Neck1": (-10 * e2, 0, 0), "Neck2": (-8 * e2, 0, 0), "Head": (-16 * e2 + e1 * S(3, u, 0, 14), 0, 0), "Jaw": (30 * e2, 0, 0),
         "Crest": (24 * e2 + e1 * S(8, u, 0, 14), 0, 0)}
    for i in range(5):
        d[f"Fan{i+1}"] = (84 * e2, 0, (i - 2) * 30 * e2 + e1 * S(4, u, i, 14))
    return flap(d, "", [(-32 * (1 - op), 74 * (1 - op), 36 * e2 + e1 * S(6, u, 0, 14) + e2 * S(4, u, 0, 6)), (0, 6 * (1 - op), 12 * e2 + e1 * S(6, u, 1, 14)), (0, 4 * (1 - op), 8 * e2 + e1 * S(6, u, 2, 14))])
clips(b, arm, f, signature=signature, sstep=1)
result = done(b, ob, f)
