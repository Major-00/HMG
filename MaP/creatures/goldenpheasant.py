"""Golden Pheasant (Rare, Meadow, a hybrid; 11 studs nose to tail). Toy style, on birdkit. A red body under a
blue back, a swept gold crest, a cape of orange black-banded feathers on its own bone, and a very long buff tail.
Its move is the cape display: it turns side on and sweeps the cape round across its face."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done, stand_fold
start()

RED = mat("GpRed", (0.93, 0.10, 0.07)); GOLD = mat("GpGold", (1.0, 0.80, 0.10)); ORG = mat("GpOrange", (1.0, 0.50, 0.05)); BLK = mat("GpBlack", (0.05, 0.05, 0.07)); BLUE = mat("GpBlue", (0.08, 0.24, 0.82))
BUFF = mat("GpBuff", (0.88, 0.64, 0.30)); BROWN = mat("GpBrown", (0.36, 0.20, 0.10)); TAN = mat("GpTan", (0.92, 0.56, 0.24)); YEL = mat("GpLeg", (0.92, 0.76, 0.30))
b = bird("GoldenPheasant", "rare", "hybrid", RED, HEAD=TAN, NECK=ORG, zb=3.0, bw=2.0, bh=2.0, y0=-1.5, y1=1.7, hw=1.1, LEG=YEL,
         WING=BLUE, WING2=BROWN, WEDGE=BLUE, WACC=GOLD, coverts=(BLUE, RED), wing=dict(xs=[3.4], tip=5.6, chord=2.5, secL=2.5, primL=3.0))
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
t.bone("Crest", b.top, "Head"); t.bone("Cape", b.nape, "Head")
t.seg("Body", BLUE, (0, b.y0 + 0.3, b.zb + b.bh / 2 + 0.04), (0, 0.4, b.zb + b.bh * 0.42), (b.bw * 0.8, 0.14), (b.bw * 0.7, 0.14))     # blue back, gold rump
t.seg("Body", GOLD, (0, 0.4, b.zb + b.bh * 0.42), (0, b.y1, b.zb + b.bh * 0.28), (b.bw * 0.7, 0.14), (b.bw * 0.5, 0.14))
for dx in (-0.3, 0, 0.3):
    feather(t, "Crest", GOLD, (dx, b.top[1] - 0.3, b.top[2]), (dx * 0.3, 0.95, 0.28), 2.1 - abs(dx), 0.6)
for a in (-75, -50, -25, 0, 25, 50, 75):                                  # the cape
    r = math.radians(a)
    feather(t, "Cape", ORG, (0.5 * hw * math.sin(r), ny + 0.3 * hw * math.cos(r), nz + 0.35 * hw), (0.55 * math.sin(r), 0.35 * math.cos(r) + 0.05, -0.78), 2.3, 0.8, True, BLK)
beak(b, 0.6, 0.45, 0.42, YEL)
tail_fan(b, (BROWN, BUFF), 3, 3.4, 0.75, RED, spread=16)
tail_fan(b, (BUFF,), 2, 6.5, 0.6, BROWN, spread=4, th=0.24)
f = t.fit(length=11)
ob, arm = t.build()
def greet(u):      # the cape display: it turns side on, bows, and sweeps the cape round across its face, one side then the other
    e = envelope(u, 2.4)
    return {"Root": (0, e * S(30, u), 0, 0), "Body": (e * 8, 0, e * S(8, u), 0), "Neck1": (e * 10, 0, 0), "Head": (e * 4, e * S(30, u), 0),
            "Cape": (-24 * e + e * S(5, u, 0, 6), e * S(26, u), e * S(44, u)), "Crest": (10 * e, 0, 0), "Tail": (e * 14, e * S(-20, u), 0)}
# its own stance (Nov 11): a proud strut, chest up, the long tail trailing low behind it
clips(b, arm, f, greet=greet, idle=lambda u: {"Cape": (S(3, u, 1), 0, S(4, u, 0.5))},
      stance={"Body": (-14, 0, 0), "Neck1": (6, 0, 0), "Head": (8, 0, 0), "Tail": (-11, 0, 0)}, fold=stand_fold(-14, 0.8)[:2])
result = done(b, ob, f)
