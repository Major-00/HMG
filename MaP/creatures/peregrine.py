"""Peregrine Falcon (Rare, Windy Highlands, a flier; 12 studs nose to tail). Toy style, on birdkit. Slate above,
cream below with dark bars, a black hood with cream cheeks, a yellow hooked beak, narrow pointed wings.
Its move is the stoop: the wings fold back, it tips over and dives, then throws them open and pulls up."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

SLATE = mat("PfSlate", (0.28, 0.36, 0.54)); SLATED = mat("PfSlateDark", (0.13, 0.17, 0.30)); CREAM = mat("PfCream", (0.98, 0.93, 0.78)); BLK = mat("PfBlack", (0.05, 0.05, 0.08)); YEL = mat("PfYellow", (1.0, 0.80, 0.10))
b = bird("Peregrine", "rare", "flier", SLATE, HEAD=BLK, BELLY=CREAM, zb=5.0, bw=2.0, bh=1.9, y0=-1.8, y1=2.0, NP=[(0, -1.6, 5.5), (0, -2.3, 5.7)], hw=1.3, LEG=YEL,
         WING=SLATE, WING2=SLATED, WEDGE=SLATED, WACC=CREAM, wing=dict(xs=[3.2], tip=5.6, chord=2.2, secL=1.9, primL=3.4))
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
for s in (-1, 1):
    t.box("Head", CREAM, (0.44 * hw * s, ny + 0.05 * hw, nz - 0.02 * hw), (0.1, 0.55, 0.5))        # cream cheeks behind the black moustache
for y in (-0.1, 0.6, 1.3):                                               # bars across the belly
    t.box("Body", SLATED, (0, y, b.zb - b.bh / 2 - 0.36 + 0.05 * y), (b.bw * 0.6, 0.2, 0.1))
beak(b, 0.7, 0.6, 0.55, YEL, hook=0.4, hookm=SLATED)
tail_fan(b, (SLATE, SLATED), 5, 2.6, 0.6, CREAM, spread=10)
f = t.fit(length=12)
ob, arm = t.build()
def greet(u):      # the stoop: wings folded back, it tips over and dives, then throws them open and pulls up
    e = envelope(u, 1.9)
    d = {"Body": (62 * e, 0, 0, -2.6 * f * e), "Head": (-30 * e, 0, 0), "Tail": (-10 * e, 0, 0)}
    return flap(d, "", [(0, 70 * e, -12 * e + (1 - e) * S(36, u)), (0, 10 * e, (1 - e) * S(28, u, 0.7))])
clips(b, arm, f, greet=greet)
result = done(b, ob, f)
