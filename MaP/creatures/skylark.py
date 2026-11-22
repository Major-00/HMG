"""Skylark (Common, Windy Highlands, a walker; 7 studs nose to tail). Toy style, on birdkit. Streaky brown with a
cream belly, a small rust crest and white outer tail feathers.
Its move is the song: it flutters straight up about its own height on whirring wings, singing, and drops back."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BROWN = mat("SkBrown", (0.64, 0.46, 0.25)); DARK = mat("SkDark", (0.34, 0.22, 0.12)); CREAM = mat("SkCream", (0.97, 0.90, 0.72)); RUST = mat("SkRust", (0.74, 0.36, 0.13))
WHT = mat("SkWhite", (0.98, 0.98, 0.95)); HORN = mat("SkHorn", (0.78, 0.64, 0.42)); PINK = mat("SkLeg", (0.88, 0.62, 0.52))
b = bird("Skylark", "common", "walker", BROWN, BELLY=CREAM, zb=2.5, bw=1.9, bh=1.8, y0=-1.4, y1=1.6, hw=1.05, iris=(0.35, 0.2, 0.1), LEG=PINK, shank=0.26,
         WING=BROWN, WEDGE=DARK, WTIP=DARK, WACC=CREAM)
t = b.t
t.bone("Crest", b.top, "Head")
for dx in (-0.22, 0, 0.22):
    t.seg("Crest", RUST, (dx, b.top[1], b.top[2] - 0.05), (dx * 1.4, b.top[1] + 0.75, b.top[2] + 0.7 - abs(dx)), (0.34, 0.26), (0.06, 0.06))
for x, z in ((-0.45, 0.78), (0.45, 0.78), (-0.3, -0.5), (0.3, -0.5), (0, -0.75)):       # streaks on the breast
    t.box("Body", DARK, (x, b.y0 - 0.47, b.zb + z), (0.16, 0.1, 0.34))
beak(b, 0.6, 0.36, 0.3, HORN)
tail_fan(b, (WHT, DARK, BROWN, DARK, WHT), 5, 2.0, 0.6, CREAM, spread=16)
f = t.fit(length=7)
ob, arm = t.build()
def greet(u):      # the song: it flutters straight up on whirring wings, beak open, crest raised, and drops back
    e = envelope(u, 2.2)
    return {"Root": (0, 0, 0, 2.2 * f * e + 0.15 * f * e * S(1, u, 0, 6)), "Body": (-20 * e, 0, 0, 0), "Neck1": (-10 * e, 0, 0), "Head": (-14 * e, 0, 0), "Jaw": (e * bend(28, u, 0, 8), 0, 0),
            "Crest": (22 * e, 0, 0), "Tail": (-20 * e + e * S(8, u, 0, 6), 0, 0), "WingL": (0, 0, -e * (50 + S(40, u, 0, 9))), "WingR": (0, 0, e * (50 + S(40, u, 0, 9))),
            "LegL": (30 * e, 0, 0), "LegR": (30 * e, 0, 0)}
clips(b, arm, f, greet=greet, walk="hop", sstep=1)
result = done(b, ob, f)
