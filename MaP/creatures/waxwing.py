"""Waxwing (Uncommon, Tundra, a hybrid; 10 studs nose to tail). Toy style, on birdkit. Soft pink-brown with a swept
crest, a black mask, grey wings with red wax tips, a yellow band across its tail, and a red berry it always
carries in its beak, on its own bone. Its move is the toss: it flips the berry up and catches it, twice."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done, stand_fold
start()

PINKG = mat("WxPink", (0.76, 0.54, 0.50)); GREY = mat("WxGrey", (0.42, 0.42, 0.50)); GREYD = mat("WxGreyDark", (0.15, 0.15, 0.20)); BLK = mat("WxBlack", (0.04, 0.04, 0.06))
RED = mat("WxRed", (0.94, 0.07, 0.07)); YEL = mat("WxYellow", (1.0, 0.86, 0.10)); WHT = mat("WxWhite", (0.98, 0.98, 0.96))
b = bird("Waxwing", "uncommon", "hybrid", PINKG, zb=2.7, bw=2.3, bh=2.1, y0=-1.4, y1=1.5, hw=1.15, iris=(0.7, 0.15, 0.1), LEG=GREYD,
         WING=GREY, WING2=GREYD, WEDGE=GREYD, WACC=YEL, coverts=(WHT, GREY), wing=dict(xs=[3.0], tip=5.0, chord=2.3, secL=2.2, primL=2.9))
t, hw, ny, nz, T, SH = b.t, b.hw, b.ny, b.nz, b.top, b.SH
t.bone("Crest", T, "Head")
t.seg("Crest", PINKG, (0, T[1] + 0.1, T[2] - 0.15), (0, T[1] + 1.6, T[2] + 0.8), (0.85, 0.5), (0.1, 0.1))
for s in (-1, 1):
    t.box("Head", BLK, (0.455 * hw * s, ny - 0.35 * hw, nz + 0.26 * hw), (0.06, 1.05, 0.34))        # the mask
    for x in (1.4, 1.8, 2.2, 2.6):                                       # red wax tips along the wing
        t.box(f"Wing{'L' if s < 0 else 'R'}1", RED, (x * s, SH[1] + 1.15, SH[2] + 0.34), (0.3, 0.3, 0.14))
t.box("Head", BLK, (0, b.B[1] + 0.1, b.B[2] - 0.45 * hw), (0.6, 0.3, 0.2))                    # a black chin
e_ = beak(b, 0.55, 0.45, 0.4, GREYD)
t.bone("Berry", (0, e_[1] - 0.1, e_[2] - 0.1), "Head")
t.box("Berry", RED, (0, e_[1] - 0.12, e_[2] - 0.1), (0.5, 0.5, 0.5))
tail_fan(b, (GREY, GREYD), 3, 2.0, 0.75, YEL, spread=12)
f = t.fit(length=10)
ob, arm = t.build()
def greet(u):      # the toss: head back, it flips the berry up and catches it, twice, crest raised
    e = envelope(u, 2.2)
    up = abs(math.sin(2 * math.pi * u))
    return {"Body": (-6 * e, 0, 0, 0), "Neck1": (-14 * e, 0, 0), "Head": (-30 * e + 8 * e * up, 0, 0), "Jaw": (e * 24 * up, 0, 0), "Berry": (0, 0, 0, 1.5 * f * e * up),
            "Crest": (22 * e, 0, 0), "Tail": (e * S(10, u, 0, 4), 0, 0)}
# its own stance (Nov 11): a plump bird sitting upright, chest out
clips(b, arm, f, greet=greet, walk="hop", idle=lambda u: {"Crest": (bend(14, u, 0, 2), 0, 0)}, sstep=1,
      stance={"Body": (-32, 0, 0), "Neck1": (14, 0, 0), "Head": (18, 0, 0), "Tail": (14, 0, 0)}, fold=stand_fold(-32, 0.75)[:2])
result = done(b, ob, f)
