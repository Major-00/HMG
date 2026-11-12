"""Magpie (Uncommon, Meadow, a hybrid; 9 studs nose to tail). Toy style, on birdkit. Black and white with blue
wings, white shoulders and a very long graduated tail with a violet sheen.
Its move is the thief: it hops round in a full circle, pecking at its own orb core as if to steal it."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("MgBlack", (0.04, 0.04, 0.07)); WHT = mat("MgWhite", (0.98, 0.98, 0.95)); BLUE = mat("MgBlue", (0.08, 0.28, 0.92)); VIO = mat("MgViolet", (0.36, 0.16, 0.78)); GREY = mat("MgGrey", (0.16, 0.16, 0.20))
b = bird("Magpie", "uncommon", "hybrid", BLK, BELLY=WHT, zb=3.0, bw=2.0, bh=2.0, y0=-1.5, y1=1.7, hw=1.1, iris=(0.9, 0.9, 1.0), LEG=GREY,
         WING=BLUE, WEDGE=BLK, WACC=BLK, coverts=(WHT, WHT), wing=dict(xs=[3.4], tip=5.6, chord=2.5, secL=2.5, primL=3.0, sec=(BLUE, BLK), prim=(WHT, BLUE)))
t = b.t
for s in (-1, 1):
    t.box("Body", WHT, (b.bw * 0.5 * s, 0.2, b.zb - 0.4), (0.12, 2.0, 1.0))
beak(b, 1.0, 0.5, 0.5, GREY)
tail_fan(b, (BLK, VIO), 5, 5.2, 0.7, BLUE, spread=10, wedge=0.45)
f = t.fit(length=9)
ob, arm = t.build()
def greet(u):      # the thief: it hops round in a full circle, pecking down at its own orb core, tail flicking
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.4)
    peck = bend(1, u, math.pi, 4)
    return {"Root": (0, 360 * k, 0, e * 0.3 * f * bend(1, u, 0, 4)), "Body": (e * 6, 0, 0, 0), "Neck1": (e * 30 * peck, 0, 0), "Neck2": (e * 24 * peck, 0, 0),
            "Head": (e * 34 * peck, 0, 0), "Jaw": (e * 16 * peck, 0, 0), "Tail": (e * (14 + S(10, u, 0, 4)), 0, 0)}
clips(b, arm, f, greet=greet, walk="hop")
result = done(b, ob, f)
