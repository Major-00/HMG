"""Loon (Common, Tundra, a walker; 7 studs nose to tail). Toy style, on birdkit. Long and low: a black head with a
red eye, a black back chequered with white squares, a white breast, a dagger bill, webbed feet set far back.
Its move is the dance: it rears up tall and treads on the spot, wings beating, wailing."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("LoBlack", (0.05, 0.06, 0.09)); WHT = mat("LoWhite", (0.98, 0.98, 0.96)); GREY = mat("LoGrey", (0.26, 0.29, 0.36)); GREYD = mat("LoGreyDark", (0.14, 0.15, 0.19))
b = bird("Loon", "common", "walker", BLK, BELLY=WHT, zb=1.9, bw=2.4, bh=1.9, y0=-1.9, y1=2.2, NP=[(0, -1.7, 2.4), (0, -2.3, 3.2), (0, -2.5, 3.8)], hw=1.1,
         iris=(0.96, 0.10, 0.08), leg_y=1.2, feet="web", shank=0.36, LEG=GREYD, WING=BLK, WEDGE=BLK, WTIP=BLK, WACC=WHT)
t = b.t
for ix in (-0.7, 0, 0.7):                                                # the chequered back
    for y in (-0.7, 0.3, 1.3):
        k = (y - b.y0) / (b.y1 - b.y0)
        t.box("Body", WHT, (ix * (1 - 0.3 * k), y, b.zb + b.bh / 2 - k * (0.25 + 0.17 * b.bh)), (0.52, 0.52, 0.12))
t.box("Body", WHT, (0, b.y0 - 0.5, b.zb - 0.5), (b.bw * 0.62, 0.1, 0.6))                      # the white breast
for s in (-1, 1):
    for j in range(3):                                                    # a striped necklace
        t.box("Neck2", WHT, (0.52 * s, b.NP[1][1] - 0.1 + 0.22 * j - 0.1, b.NP[1][2] + 0.3), (0.08, 0.1, 0.5))
beak(b, 1.5, 0.4, 0.4, GREY, tip=0.15, drop=0.05)
tail_fan(b, (BLK,), 3, 0.9, 0.7, WHT, spread=14)
f = t.fit(length=7)
ob, arm = t.build()
def greet(u):      # the dance: it rears up tall and treads on the spot, wings out and beating, wailing
    e = envelope(u, 2.2)
    return {"Body": (-58 * e, 0, e * S(4, u, 0, 4), 0.9 * f * e), "Neck1": (16 * e, 0, 0), "Neck2": (14 * e, 0, 0), "Head": (20 * e, 0, 0), "Jaw": (e * (10 + S(10, u, 0, 2)), 0, 0),
            "WingL": (0, 0, -e * (55 + S(25, u, 0, 6))), "WingR": (0, 0, e * (55 + S(25, u, 0, 6))), "LegL": (e * S(30, u, 0, 8), 0, 0), "LegR": (e * S(-30, u, 0, 8), 0, 0), "Tail": (20 * e, 0, 0)}
clips(b, arm, f, greet=greet, walk="waddle", sstep=1)
result = done(b, ob, f)
