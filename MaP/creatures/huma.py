"""Huma (Epic, Windy Highlands, a flier; 16 studs nose to tail). Toy style, on birdkit. The bird of Persian legend
that never lands, so it has no legs at all. Pearl white, with wings that run from pearl through lilac to
violet and magenta, gold edges and a crown of three gold plumes, and two long ribbon tails on three bones each.
Signature: the royal circle. It rises and banks through one full turn, tails streaming, and never sets down."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

PEARL = mat("HuPearl", (0.99, 0.97, 0.93), emit=0.1); VIO = mat("HuViolet", (0.42, 0.14, 0.84)); VIOL = mat("HuLilac", (0.68, 0.42, 0.98)); MAG = mat("HuMagenta", (1.0, 0.28, 0.70)); GOLD = mat("HuGold", (1.0, 0.76, 0.12), emit=0.15)
b = bird("Huma", "epic", "flier", PEARL, zb=5.5, bw=2.2, bh=2.1, y0=-2.0, y1=2.2, NP=[(0, -1.8, 6.1), (0, -2.6, 7.0), (0, -3.1, 7.7)], hw=1.2, legs="none",
         WEDGE=GOLD, WACC=GOLD, coverts=(GOLD, VIOL), wing=dict(xs=[4.4, 7.2], tip=9.4, chord=3.2, secL=3.2, primL=4.4, nprim=6, slabs=(PEARL, VIOL, VIO), sec=(VIOL, VIO), prim=(VIO, MAG)))
t = b.t
T = b.top
t.bone("Crest", T, "Head")
TS = (("A", -0.5), ("B", 0.5))
for c, dx in TS:
    for i in range(3):
        t.bone(f"Tail{c}{i+1}", (dx * (1 + 0.6 * i), b.y1 + 3.2 * i, b.zb - 0.1), "Body" if i == 0 else f"Tail{c}{i}")
for dx in (-0.4, 0, 0.4):                                                 # the crown: three gold plumes, each ending in a magenta drop
    top = (dx * 2.0, T[1] + 0.5, T[2] + 1.7 - abs(dx) * 0.6)
    t.seg("Crest", GOLD, (dx, T[1], T[2] - 0.05), top, (0.14, 0.14), (0.1, 0.1))
    t.seg("Crest", MAG, top, (top[0], top[1] + 0.1, top[2] + 0.5), (0.42, 0.42), (0.08, 0.08))
beak(b, 1.0, 0.45, 0.4, GOLD, hook=0.25)
tail_fan(b, (VIOL, VIO), 3, 3.0, 0.8, GOLD, spread=14)
for c, dx in TS:                                                          # the ribbon tails
    for i in range(3):
        x0, x1, y0, y1 = dx * (1 + 0.6 * i), dx * (1 + 0.6 * (i + 1)), b.y1 + 3.2 * i, b.y1 + 3.2 * (i + 1)
        t.seg(f"Tail{c}{i+1}", (VIOL, VIO, MAG)[i], (x0, y0, b.zb - 0.1), (x1, y1, b.zb - 0.15), (0.9 - 0.2 * i, 0.24), (0.7 - 0.2 * i, 0.2))
    petal(t, f"Tail{c}3", MAG, GOLD, (dx * 2.8, b.y1 + 9.4, b.zb - 0.15), (dx * 0.1, 1, 0), 2.6, 1.4, 0.22)
f = t.fit(length=16)
ob, arm = t.build()
def tails(d, u, a, k=1, spread=0.0):
    for c, ph, sg in (("A", 0.0, -1), ("B", 0.9, 1)):
        for i in range(3):
            d[f"Tail{c}{i+1}"] = (S(a, u, ph + 0.75 * i, k), (spread * sg if i == 0 else 0) + S(a * 0.7, u, ph + 0.75 * i + 1.2, k), 0)
    return d
def signature(u):  # the royal circle: it rises and banks through one full turn, crown raised, tails streaming
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Root": (0, 360 * k, 0, 0), "Body": (-6 * e, 0, 24 * e, 1.5 * f * e), "Head": (4 * e, 0, -20 * e), "Crest": (14 * e + e * S(6, u, 0, 4), 0, 0), "Jaw": (e * bend(14, u, 0, 3), 0, 0)}
    return tails(d, u, 8 + 6 * e, 2, 14 * e)
clips(b, arm, f, signature=signature, hoverx=lambda u: tails({"Crest": (S(5, u, 0, 2), 0, 0)}, u, 8), flightx=lambda u: tails({}, u, 10, 2))
result = done(b, ob, f)
