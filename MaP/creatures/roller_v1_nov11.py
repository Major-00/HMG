"""Roller (Uncommon, Geyser Flats, a hybrid; 11 studs nose to tail). Toy style, on birdkit. The lilac-breasted roller:
an olive-green head with a white brow, a lilac throat and breast, a turquoise body, royal blue flight
feathers and two long tail streamers. Its move is the roll: it climbs, then dives rocking hard from side to side."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

LILAC = mat("RlLilac", (0.76, 0.50, 0.94)); TURQ = mat("RlTurquoise", (0.06, 0.80, 0.86)); ROYAL = mat("RlRoyal", (0.08, 0.22, 0.88)); OLIVE = mat("RlOlive", (0.48, 0.72, 0.28)); WHT = mat("RlWhite", (0.98, 0.98, 0.95))
TAN = mat("RlTan", (0.82, 0.56, 0.32)); DARK = mat("RlBill", (0.12, 0.12, 0.15))
b = bird("Roller", "uncommon", "hybrid", TURQ, NECK=LILAC, HEAD=OLIVE, zb=2.9, bw=2.0, bh=1.9, y0=-1.5, y1=1.7, hw=1.15, iris=(0.4, 0.22, 0.1),
         WING=TURQ, WING2=ROYAL, WEDGE=ROYAL, WACC=TURQ, coverts=(TAN, TURQ), wing=dict(xs=[3.6], tip=6.0, chord=2.5, secL=2.5, primL=3.3, prim=(ROYAL, TURQ)))
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
for s in (-1, 1):
    t.box("Body", LILAC, (0.62 * s, b.y0 - 0.5, b.zb + 0.2), (0.58, 0.1, 1.6))                     # the lilac breast
    t.box("Head", WHT, (0.47 * hw * s, ny - 0.3 * hw, nz + 0.58 * hw), (0.08, 0.8, 0.14))            # a white brow
    feather(t, "Tail", ROYAL, (0.45 * s, b.y1, b.zb - 0.1), (0.12 * s, 0.99, 0), 4.2, 0.32, True, TURQ)   # the streamers
beak(b, 0.9, 0.5, 0.5, DARK, hook=0.2)
tail_fan(b, (TURQ, ROYAL), 3, 2.2, 0.7, ROYAL, spread=12)
f = t.fit(length=11)
ob, arm = t.build()
def greet(u):      # the roll: it climbs, then dives rocking hard from side to side, the head held level
    e = envelope(u, 2.0)
    d = {"Root": (0, 0, 0, 3.2 * f * e), "Body": (e * S(24, u), 0, e * S(80, u, 0, 3), 0), "Head": (-10 * e, 0, -e * S(40, u, 0, 3)), "Tail": (e * S(10, u, 0, 3), 0, 0),
         "LegL": (48 * e, 0, 0), "LegR": (48 * e, 0, 0)}
    return flap(d, "", [(-32 * (1 - e), 74 * (1 - e), e * (10 + S(30, u, 0, 4))), (0, 6 * (1 - e), e * S(22, u, 0.7, 4))])
clips(b, arm, f, greet=greet, walk="hop", sstep=1)
result = done(b, ob, f)
