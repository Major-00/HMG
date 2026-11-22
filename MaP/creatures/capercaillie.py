"""Capercaillie (Uncommon, Windy Highlands, a walker; 9 studs nose to tail). Toy style, on birdkit. A big black
grouse with a blue sheen on its breast, brown wings, a red brow, an ivory hooked beak, and a tail of ten
white-banded feathers on five bones. Its move is the display: tail fanned upright, beak to the sky, clicking."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

SLATE = mat("CpcSlate", (0.10, 0.12, 0.18)); SHEEN = mat("CpcSheen", (0.07, 0.24, 0.55)); BROWN = mat("CpcBrown", (0.40, 0.23, 0.10)); WHT = mat("CpcWhite", (0.98, 0.98, 0.95))
RED = mat("CpcRed", (0.94, 0.08, 0.06)); IVORY = mat("CpcIvory", (0.93, 0.89, 0.70)); BLK = mat("CpcBlack", (0.04, 0.04, 0.06))
b = bird("Capercaillie", "uncommon", "walker", SLATE, zb=3.0, bw=2.6, bh=2.6, y0=-1.6, y1=1.8, hw=1.2, iris=(0.5, 0.25, 0.1), shank=0.4,
         WING=BROWN, WEDGE=SLATE, WTIP=BROWN, WACC=WHT)
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
for i in range(5):
    t.bone(f"Fan{i+1}", (0, b.y1 - 0.1, b.zb + 0.1), "Body")
for s in (-1, 1):
    t.box("Body", SHEEN, (0.66 * s, b.y0 - 0.5, b.zb + 0.2), (0.56, 0.1, 1.7))                    # the sheen on its breast
    t.box("Wing" + ("L" if s < 0 else "R"), WHT, (b.bw * 0.57 * s, b.y0 + 0.9, b.zb + 0.55), (0.14, 0.5, 0.5))
    t.box("Head", RED, (0.47 * hw * s, ny - 0.3 * hw, nz + 0.6 * hw), (0.1, 0.55, 0.22))          # the red brow
for dx in (-0.25, 0, 0.25):                                              # the beard
    t.seg("Head", SLATE, (dx, ny - 0.5 * hw, nz - 0.25 * hw), (dx * 1.3, ny - 0.55 * hw, nz - 0.95 * hw), (0.3, 0.3), (0.06, 0.06))
beak(b, 0.8, 0.6, 0.6, IVORY, hook=0.35)
for i in range(5):
    for j, da in enumerate((-9, 9)):
        r = math.radians((i - 2) * 4 + da)
        feather(t, f"Fan{i+1}", BLK, (0, b.y1 - 0.1, b.zb + 0.1 + 0.06 * j), (math.sin(r), math.cos(r), -0.05), 3.0, 0.85, True, WHT, th=0.22)
f = t.fit(length=9)
ob, arm = t.build()
def fan(d, e, u, shake=0.0):
    for i in range(5):
        d[f"Fan{i+1}"] = (84 * e + (1 - e) * S(1.5, u, 0.3 * i), 0, (i - 2) * 36 * e + shake * S(2.5, u, 0.8 * i, 8))
    return d
def greet(u):      # the display: tail fanned upright, neck stretched, beak to the sky, clicking, stamping
    e = envelope(u, 2.4)
    d = {"Body": (-8 * e, 0, 0, 0), "Neck1": (-18 * e, 0, 0), "Neck2": (-14 * e, 0, 0), "Head": (-22 * e + e * S(4, u, 0, 8), 0, 0), "Jaw": (e * bend(20, u, 0, 8), 0, 0),
         "WingL": (0, 0, -12 * e), "WingR": (0, 0, 12 * e), "LegL": (e * bend(12, u, 0, 4), 0, 0), "LegR": (e * bend(12, u, math.pi, 4), 0, 0)}
    return fan(d, e, u, e)
clips(b, arm, f, greet=greet, idle=lambda u: fan({}, 0, u), walkx=lambda u: fan({}, 0, u), sstep=1)
result = done(b, ob, f)
