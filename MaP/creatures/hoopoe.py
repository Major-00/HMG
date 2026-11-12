"""Hoopoe (Uncommon, Meadow, a hybrid; 9 studs nose to tail). Toy style, on birdkit. Peach, with black and white
barred wings, a long thin curved bill, and a crest of five black-banded feathers, each on its own bone.
Its move is the crown: the crest fans open from front to back as it bows and calls three times."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done, stand_fold
start()

PEACH = mat("HoPeach", (0.97, 0.60, 0.33)); BLK = mat("HoBlack", (0.05, 0.05, 0.07)); WHT = mat("HoWhite", (0.98, 0.98, 0.95)); BILL = mat("HoBill", (0.20, 0.17, 0.18)); GREY = mat("HoGrey", (0.40, 0.38, 0.40))
b = bird("Hoopoe", "uncommon", "hybrid", PEACH, zb=2.9, bw=1.9, bh=1.8, y0=-1.5, y1=1.7, hw=1.05, iris=(0.35, 0.2, 0.12), LEG=GREY,
         WING=BLK, WING2=WHT, WEDGE=BLK, WACC=WHT, coverts=(WHT, BLK), wing=dict(xs=[3.4], tip=5.8, chord=2.5, secL=2.5, primL=3.2))
t, hw, ny, nz, B = b.t, b.hw, b.ny, b.nz, b.B
for i in range(5):
    t.bone(f"Crest{i+1}", (0, ny - 0.45 * hw + 0.17 * hw * i, nz + 0.6 * hw), "Head")
    feather(t, f"Crest{i+1}", PEACH, (0, ny - 0.45 * hw + 0.17 * hw * i, nz + 0.6 * hw), (0, 0.93, 0.36), 2.3 - 0.12 * abs(i - 2), 0.6, True, BLK, hint=(1, 0, 0))
t.seg("Head", BILL, (0, B[1] + 0.02, B[2]), (0, B[1] - 1.5, B[2] - 0.15), (0.3, 0.3), (0.2, 0.2))            # the long curved bill
t.seg("Head", BILL, (0, B[1] - 1.5, B[2] - 0.15), (0, B[1] - 2.7, B[2] - 0.75), (0.2, 0.2), (0.06, 0.06))
t.seg("Jaw", BILL, (0, B[1], B[2] - 0.2), (0, B[1] - 1.4, B[2] - 0.32), (0.24, 0.12), (0.12, 0.08))
tail_fan(b, (BLK,), 3, 2.4, 0.75, WHT, spread=14)
f = t.fit(length=9)
ob, arm = t.build()
def crest(d, k):
    for i in range(5):
        d[f"Crest{i+1}"] = ((100 - 20 * i) * k, 0, 0)
    return d
def greet(u):      # the crown: the crest fans open as it bows and calls three times
    e = envelope(u, 2.4)
    bow = bend(1, u, 0, 3)
    d = {"Body": (e * 10 * bow, 0, 0, 0), "Neck1": (e * 14 * bow, 0, 0), "Neck2": (e * 8 * bow, 0, 0), "Head": (e * 10 * bow, 0, 0), "Jaw": (e * 14 * bow, 0, 0), "Tail": (e * 8 * bow, 0, 0)}
    return crest(d, 0.3 + e * (0.52 + 0.18 * bow))
# its own stance (Nov 11): leaning forward to probe the ground, bill down, tail up, the crest part open
clips(b, arm, f, greet=greet, idle=lambda u: crest({}, 0.3 + 0.3 * bend(1, u, 0, 2) ** 4), walkx=lambda u: crest({}, 0.3),
      stance={"Body": (13, 0, 0), "Neck1": (10, 0, 0), "Head": (16, 0, 0), "Tail": (12, 0, 0)}, fold=stand_fold(13, 0.7)[:2])
result = done(b, ob, f)
