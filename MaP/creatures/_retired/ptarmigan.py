"""Ptarmigan (Common, Tundra, a walker; 7 studs nose to tail). Toy style, on birdkit. Caught half way into its
winter coat, so it shows on snow: a warm brown body flecked with white, white wings, belly and feathered
snowshoe feet, a red comb over each eye, a black tail.
Its move is the fluff: it sinks, pulls its head in, puffs its wings out and shivers."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BROWN = mat("PtBrown", (0.58, 0.36, 0.19)); BROWND = mat("PtBrownDark", (0.30, 0.18, 0.10)); WHT = mat("PtWhite", (0.98, 0.98, 0.96)); RED = mat("PtRed", (0.94, 0.08, 0.06)); BLK = mat("PtBlack", (0.05, 0.05, 0.07))
b = bird("Ptarmigan", "common", "walker", BROWN, BELLY=WHT, THIGH=WHT, LEG=WHT, shank=0.55, zb=2.3, bw=2.5, bh=2.4, y0=-1.4, y1=1.5, NP=[(0, -1.1, 2.9), (0, -1.7, 4.0)], hw=1.35, core_k=0.8,
         iris=(0.35, 0.2, 0.1), WING=WHT, WEDGE=WHT, WTIP=WHT, WACC=BROWND)
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
for i, (x, y) in enumerate(((-0.6, -0.9), (0.5, -0.5), (-0.2, 0.0), (0.6, 0.5), (-0.5, 0.9), (0.1, 1.2))):     # flecks down its back
    t.box("Body", WHT if i % 2 == 0 else BROWND, (x, y, b.zb + b.bh / 2 - 0.12 * (y + 1.4)), (0.42, 0.42, 0.1))
for s in (-1, 1):
    t.box("Head", RED, (0.47 * hw * s, ny - 0.3 * hw, nz + 0.6 * hw), (0.1, 0.55, 0.24))
for s in (-1, 1):
    t.box("Head", WHT, (0.47 * hw * s, ny + 0.0 * hw, nz + 0.05 * hw), (0.06, 0.7, 0.3))                    # a white cheek
beak(b, 0.55, 0.5, 0.45, BLK)
tail_fan(b, (BLK,), 3, 1.3, 0.75, WHT, spread=16, droop=0.2)
f = t.fit(length=7)
ob, arm = t.build()
def greet(u):      # the fluff: it sinks down, pulls its head back into its shoulders, puffs its wings out and shivers
    e = envelope(u, 2.4)
    sh = e * S(1, u, 0, 10)
    return {"Body": (6 * e, 0, 4 * sh, -0.5 * f * e), "Neck1": (-34 * e, 0, 0), "Head": (30 * e, 0, 0), "Tail": (-20 * e, 0, 0),
            "WingL": (0, 0, -26 * e - 4 * sh), "WingR": (0, 0, 26 * e + 4 * sh)}
clips(b, arm, f, greet=greet, sstep=1)
result = done(b, ob, f)
