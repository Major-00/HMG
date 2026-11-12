"""Arctic Tern (Rare, Tundra, a flier; 13 studs nose to tail). Toy style, on birdkit. Pale grey above and white
below, a black cap, a red dagger bill and red feet, narrow dark-tipped wings and a long forked tail.
Its move is the hover and dip: it hangs head down on fast wings, tail fanned, then dips sharply and shakes off."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

GREY = mat("AtGrey", (0.64, 0.73, 0.88)); GREYD = mat("AtGreyDark", (0.28, 0.35, 0.50)); WHT = mat("AtWhite", (0.98, 0.98, 0.97)); BLK = mat("AtBlack", (0.04, 0.04, 0.06)); RED = mat("AtRed", (0.96, 0.12, 0.08))
b = bird("ArcticTern", "rare", "flier", GREY, HEAD=WHT, BELLY=WHT, zb=5.0, bw=1.8, bh=1.6, y0=-1.8, y1=2.0, NP=[(0, -1.6, 5.4), (0, -2.3, 5.6)], hw=1.1, LEG=RED,
         WING=GREY, WING2=WHT, WEDGE=GREYD, WACC=GREYD, wing=dict(xs=[3.4], tip=6.2, chord=2.0, secL=1.7, primL=3.4, prim=(GREY, GREYD)))
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
t.seg("Head", BLK, (0, ny + 0.3 * hw, nz + 0.62 * hw), (0, ny - 0.72 * hw, nz + 0.5 * hw), (hw * 1.03, 0.3), (hw * 0.86, 0.25))     # the black cap
t.seg("Head", BLK, (0, ny + 0.3 * hw, nz + 0.62 * hw), (0, ny + 0.5 * hw, nz + 0.1 * hw), (hw * 1.03, 0.3), (hw * 0.8, 0.2))
beak(b, 1.2, 0.34, 0.32, RED, tip=0.15, drop=0.08)
tail_fan(b, (WHT, GREY), 5, 2.3, 0.5, GREYD, spread=16, wedge=-0.9)
f = t.fit(length=13)
ob, arm = t.build()
def greet(u):      # the hover and dip: head down on fast wings, tail fanned, then a sharp dip and a shake
    e = envelope(u, 2.0)
    dip = max(0.0, 1 - abs(u - 0.62) / 0.1)
    d = {"Body": (30 * e + 40 * dip, 0, dip * S(14, u, 0, 10), f * (0.8 * e - 2.4 * dip)), "Head": (20 * e, 0, 0), "Tail": (-26 * e, 0, e * S(8, u, 0, 6))}
    return flap(d, "", [S(40, u, 0, 5), S(30, u, 0.7, 5)])
clips(b, arm, f, greet=greet, sstep=1)
result = done(b, ob, f)
