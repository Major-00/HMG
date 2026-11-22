"""Magpie (Uncommon, Meadow, a hybrid; 9 studs nose to tail). Toy style, on birdkit. Black and white with blue
wings, white shoulders and a very long graduated tail with a violet sheen. Second pass (Nov 11): its own
stance, so it is not the Raven's outline: a small round body standing upright and high on its legs, the
long tail cocked up behind it.
Its move is the thief: it hops round in a full circle, pecking at its own orb core as if to steal it."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done, stand_fold
start()

BLK = mat("MgBlack", (0.04, 0.04, 0.07)); WHT = mat("MgWhite", (0.98, 0.98, 0.95)); BLUE = mat("MgBlue", (0.08, 0.28, 0.92)); VIO = mat("MgViolet", (0.36, 0.16, 0.78)); GREY = mat("MgGrey", (0.16, 0.16, 0.20))
b = bird("Magpie", "uncommon", "hybrid", BLK, BELLY=WHT, zb=3.6, bw=1.9, bh=2.1, y0=-1.3, y1=1.4, hw=1.15, iris=(0.9, 0.9, 1.0), LEG=GREY,
         WING=BLUE, WEDGE=BLK, WACC=BLK, coverts=(WHT, WHT), wing=dict(xs=[3.0], tip=4.9, chord=2.4, secL=2.2, primL=2.7, sec=(BLUE, BLK), prim=(WHT, BLUE)))
t = b.t
for s in (-1, 1):
    t.box("Body", WHT, (b.bw * 0.5 * s, 0.2, b.zb - 0.4), (0.12, 2.0, 1.0))
beak(b, 1.0, 0.5, 0.5, GREY)
tail_fan(b, (BLK, VIO), 5, 5.8, 0.75, BLUE, spread=9, wedge=0.5, th=0.4)
f = t.fit(length=9)
ob, arm = t.build()
def greet(u):      # the thief: it hops round in a full circle, pecking down at its own orb core, tail flicking
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.4)
    peck = bend(1, u, math.pi, 4)
    return {"Root": (0, 360 * k, 0, e * 0.3 * f * bend(1, u, 0, 4)), "Body": (e * 6, 0, 0, 0), "Neck1": (e * 30 * peck, 0, 0), "Neck2": (e * 24 * peck, 0, 0),
            "Head": (e * 34 * peck, 0, 0), "Jaw": (e * 16 * peck, 0, 0), "Tail": (e * (14 + S(10, u, 0, 4)), 0, 0)}
clips(b, arm, f, greet=greet, walk="hop", stance={"Body": (-26, 0, 0), "Neck1": (12, 0, 0), "Head": (14, 0, 0), "Tail": (42, 0, 0)}, fold=stand_fold(-26, 0.75)[:2])
result = done(b, ob, f)
