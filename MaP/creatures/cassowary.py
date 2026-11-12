"""Cassowary (Common, Jungle Ruins, a walker; 8 studs tall). Toy style, on birdkit. A shaggy black body on thick grey
legs, a bright blue neck and head, two red wattles on their own bone and a tall horn casque.
Its move is the boom and kick: head to the ground and wattles shaking, then up, and one fast forward kick."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("CsBlack", (0.05, 0.05, 0.08)); BLUE = mat("CsBlue", (0.08, 0.34, 0.96)); RED = mat("CsRed", (0.94, 0.07, 0.07)); CASQ = mat("CsCasque", (0.56, 0.45, 0.28)); GREY = mat("CsGrey", (0.44, 0.44, 0.42)); DARK = mat("CsBill", (0.16, 0.16, 0.18))
b = bird("Cassowary", "common", "walker", BLK, NECK=BLUE, HEAD=BLUE, zb=4.4, bw=2.6, bh=2.6, y0=-1.6, y1=2.0, NP=[(0, -1.3, 5.2), (0, -1.8, 6.4), (0, -1.9, 7.4), (0, -2.1, 8.1)],
         NW=(1.15, 0.88, 0.76, 0.72), hw=1.0, iris=(0.95, 0.75, 0.2), legs="long", shank=0.5, LEG=GREY, THIGH=BLK, WING=BLK, WEDGE=BLK, WTIP=BLK, WACC=BLK)
t, ny, nz = b.t, b.ny, b.nz
t.bone("Wattle", (0, ny - 0.4, nz - 0.3), "Head")
t.seg("Head", CASQ, (0, ny - 0.5, nz + 0.6), (0, ny - 0.05, nz + 1.8), (0.3, 1.1), (0.2, 0.45))        # the casque
for s in (-1, 1):
    t.seg("Wattle", RED, (0.2 * s, ny - 0.5, nz - 0.35), (0.26 * s, ny - 0.62, nz - 1.5), (0.3, 0.3), (0.42, 0.38))
beak(b, 0.9, 0.5, 0.45, DARK)
tail_fan(b, (BLK,), 3, 1.6, 1.0, BLK, spread=18, droop=0.6)
f = t.fit(height=8)
ob, arm = t.build()
def greet(u):      # the boom and kick: head to the ground, wattles shaking; then up, and one fast forward kick
    low = math.sin(math.pi * min(1.0, u / 0.55)) if u < 0.55 else 0.0
    kick = max(0.0, 1 - abs(u - 0.76) / 0.1)
    return {"Body": (14 * low - 8 * kick, 0, 0, 0), "Neck1": (30 * low, 0, 0), "Neck2": (26 * low, 0, 0), "Neck3": (16 * low, 0, 0), "Head": (-10 * low, 0, 0), "Jaw": (10 * low, 0, 0),
            "Wattle": (low * S(22, u, 0, 10), 0, low * S(8, u, 1, 10)), "LegR": (-62 * kick, 0, 0), "LegR2": (20 * kick, 0, 0)}
clips(b, arm, f, greet=greet, idle=lambda u: {"Wattle": (S(10, u, 0, 2), 0, S(5, u, 0.5, 2))}, walkx=lambda u: {"Wattle": (S(16, u, 0.5, 2), 0, 0)}, sstep=1)
result = done(b, ob, f)
