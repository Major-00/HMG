"""Frigatebird (Uncommon, Coral Reef, a hybrid; 11 studs nose to tail). Toy style, on birdkit. Glossy black, with long
narrow wings, a long hooked bill, a deeply forked tail, and a red throat pouch on its own bone.
Its move is the balloon: the red pouch swells out of its breast, head thrown back, bill rattling, wings spread and quivering."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("FgBlack", (0.04, 0.04, 0.07)); SHEEN = mat("FgSheen", (0.13, 0.10, 0.32)); RED = mat("FgRed", (0.96, 0.08, 0.08), emit=0.15); GREY = mat("FgBill", (0.56, 0.59, 0.66)); GREYD = mat("FgLeg", (0.20, 0.20, 0.24))
b = bird("Frigatebird", "uncommon", "hybrid", BLK, zb=2.6, bw=1.9, bh=1.8, y0=-1.6, y1=1.9, hw=1.05, iris=(0.88, 0.88, 0.94), LEG=GREYD, shank=0.26,
         WING=BLK, WING2=SHEEN, WEDGE=SHEEN, WACC=SHEEN, wing=dict(xs=[4.4], tip=8.0, chord=2.2, secL=2.0, primL=3.6))
t = b.t
t.bone("Pouch", (0, b.y0 + 0.2, b.zb + 4.5), "Body")
t.box("Pouch", RED, (0, b.y0 - 0.05, b.zb + 1.15), (1.5, 1.2, 1.3))
t.box("Pouch", RED, (0, b.y0 - 0.2, b.zb + 1.1), (1.1, 1.0, 1.0))
beak(b, 1.8, 0.4, 0.4, GREY, hook=0.45, drop=0.05)
tail_fan(b, (BLK, SHEEN), 4, 2.0, 0.5, SHEEN, spread=12, wedge=-1.0)
f = t.fit(length=11)
ob, arm = t.build()
# its own stance (Nov 11): sunning, as frigatebirds do: low on its short legs, the long wings held half open and drooping to the ground
SUN = [(-10, 36, -14), (0, 28, -16)]
def greet(u):      # the balloon: the red pouch swells out of its breast, head thrown back, bill rattling, wings spread and quivering
    e = envelope(u, 2.4)
    d = {"Pouch": (-25 * e + e * S(2, u, 0, 6), 0, 0), "Body": (-12 * e, 0, 0, 0), "Neck1": (-20 * e, 0, 0), "Neck2": (-16 * e, 0, 0), "Head": (-24 * e + e * S(4, u, 0, 8), e * S(10, u, 0, 2), 0),
         "Jaw": (e * bend(16, u, 0, 10), 0, 0)}
    return flap(d, "", [(SUN[0][0] * (1 - e), SUN[0][1] * (1 - e), SUN[0][2] * (1 - e) + 14 * e + e * S(5, u, 0, 10)), (0, SUN[1][1] * (1 - e), SUN[1][2] * (1 - e) + e * (-10 + S(5, u, 1, 10)))])
clips(b, arm, f, greet=greet, sstep=1, stance={"Body": (-8, 0, 0), "Neck1": (10, 0, 0), "Head": (4, 0, 0)}, fold=SUN)
result = done(b, ob, f)
