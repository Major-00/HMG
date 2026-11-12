"""Bird of Paradise (Rare, Jungle Ruins, a hybrid; 14 studs nose to tail). Toy style, on birdkit. Velvet black with a
glowing electric-blue breast shield, two long tail wires ending in blue discs, and a cape of seven black
blue-edged plumes, each on its own bone. Second pass (Nov 11): its own outline, so it is not the Raven's:
the cape stands half raised round its shoulders like a ruff even at rest, the tail wires arch up and over,
and it stands low and forward, as if about to display.
Its move is the skirt dance: the cape flares up into a fan round its head and it bounces from side to side."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("BpBlack", (0.03, 0.03, 0.05)); BLUE = mat("BpBlue", (0.04, 0.72, 1.0), emit=0.35); BLUED = mat("BpBlueDark", (0.05, 0.24, 0.78)); GREY = mat("BpGrey", (0.22, 0.22, 0.28))
b = bird("BirdOfParadise", "rare", "hybrid", BLK, zb=2.7, bw=2.3, bh=2.1, y0=-1.5, y1=1.6, hw=1.1, LEG=GREY,
         WING=BLK, WING2=BLUED, WEDGE=BLK, WACC=BLUE, wing=dict(xs=[3.2], tip=5.2, chord=2.2, secL=2.0, primL=2.6))
t = b.t
AS = (-90, -60, -30, 0, 30, 60, 90)
for i, a in enumerate(AS):
    r = math.radians(a)
    p = (0.5 * b.bw * math.sin(r), b.y0 + 0.5, b.zb + 0.5 * b.bh * math.cos(r))
    t.bone(f"Skirt{i+1}", p, "Body")
    petal(t, f"Skirt{i+1}", BLK, BLUE, p, (0.3 * math.sin(r), 0.92, 0.3 * math.cos(r)), 3.8, 1.5, 0.2, hint=(math.sin(r), 0, math.cos(r)) if abs(math.cos(r)) < 0.99 else (1, 0, 0))
for s in (-1, 1):                                                         # the breast shield, either side of the core and over it
    t.box("Body", BLUE, (0.62 * s, b.y0 - 0.5, b.zb + 0.25), (0.6, 0.1, 1.3))
    W = [(0.3 * s, b.y1, b.zb - 0.1), (0.7 * s, b.y1 + 2.2, b.zb + 1.6), (1.1 * s, b.y1 + 4.2, b.zb + 2.1), (1.4 * s, b.y1 + 5.4, b.zb + 1.3)]     # the tail wires, arching up and over
    for i in range(3):
        t.seg("Tail", BLK, W[i], W[i + 1], (0.14, 0.14), (0.14, 0.14))
    t.box("Tail", BLUE, (W[3][0], W[3][1] + 0.1, W[3][2] - 0.35), (0.75, 0.14, 0.75))
t.box("Body", BLUE, (0, b.y0 - 0.5, b.zb + 0.98), (1.84, 0.1, 0.3))
beak(b, 0.7, 0.4, 0.36, GREY)
tail_fan(b, (BLK,), 3, 1.6, 0.75, BLUED, spread=14)
f = t.fit(length=14)
ob, arm = t.build()
def skirt(d, k, u=0.0, sh=0.0):
    for i, a in enumerate(AS):
        r = math.radians(a)
        d[f"Skirt{i+1}"] = (math.cos(r) * 70 * k + sh * S(3, u, i, 8), -math.sin(r) * 70 * k, 0)
    return d
def greet(u):      # the skirt dance: the cape flares into a fan round its head and it bounces from side to side
    e = envelope(u, 2.5)
    d = {"Root": (0, 0, 0, e * bend(0.3 * f, u, 0, 4)), "Body": (-10 * e, 0, e * S(12, u, 0, 2), 0), "Neck1": (-8 * e, 0, 0), "Head": (6 * e, 0, e * S(-10, u, 0, 2)),
         "Jaw": (e * bend(14, u, 0, 4), 0, 0), "Tail": (e * 24 + e * S(10, u, 0, 4), 0, 0)}
    return skirt(d, REST + (1 - REST) * e, u, e)
REST = 0.5                                                                # how far the cape stands open at rest
clips(b, arm, f, greet=greet, walk="hop", sstep=1, idle=lambda u: skirt({}, REST + 0.06 * math.sin(2 * math.pi * u), u, 0.4), walkx=lambda u: skirt({}, REST, u, 0.6),
      hoverx=lambda u: skirt({}, 0.25, u, 1.0), stance={"Body": (9, 0, 0), "Neck1": (-6, 0, 0), "Head": (-4, 0, 0), "Tail": (8, 0, 0)})
result = done(b, ob, f)
