"""Albatross (Rare, Coral Reef, a flier; 10 studs nose to tail, about 30 across). Toy style, on birdkit. White, with
very long narrow dark wings on three slabs, a dark brow and a long pale hooked bill. It is sized by its
wingspan: at the roster length of 14 its wings would be over 40 studs across.
Its Flight is a long glide that barely moves its wings. Its move is the sky call: head thrown back, bill clapping, wings held in a stiff V."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

WHT = mat("AlWhite", (0.98, 0.98, 0.96)); DARK = mat("AlDark", (0.20, 0.21, 0.28)); BILL = mat("AlBill", (1.0, 0.82, 0.64)); BILLT = mat("AlBillTip", (0.96, 0.60, 0.30)); PINK = mat("AlLeg", (0.92, 0.72, 0.70))
b = bird("Albatross", "rare", "flier", WHT, zb=5.0, bw=2.3, bh=2.1, y0=-2.0, y1=2.2, NP=[(0, -1.8, 5.5), (0, -2.6, 5.8)], hw=1.35, LEG=PINK, BROW=DARK,
         WING=DARK, WEDGE=DARK, WACC=WHT, wing=dict(xs=[4.8, 8.8], tip=12.0, chord=2.2, secL=1.5, primL=2.4, nprim=4, slabs=(WHT, DARK, DARK)))
t = b.t
beak(b, 1.9, 0.6, 0.6, BILL, hook=0.5, hookm=BILLT, drop=0.05)
tail_fan(b, (WHT, DARK), 3, 1.5, 0.8, DARK, spread=12)
f = t.fit(length=10)
ob, arm = t.build()
def glide(u):      # a long glide, banking slowly one way then the other, the wings all but still
    d = {"Body": (S(1.5, u), 0, S(14, u, 0.6), S(0.3 * f, u, 1.9)), "Head": (S(2, u, 1.0), S(5, u, 2.0), S(-10, u, 0.6))}
    return flap(d, "", [-3 + S(3, u), -2 + S(2, u, 0.5), S(2, u, 1.0)])
def greet(u):      # the sky call: head thrown back, bill clapping, wings held in a stiff V, rocking
    e = envelope(u, 2.3)
    d = {"Body": (-14 * e, 0, e * S(8, u, 0, 2), 0), "Neck1": (-30 * e, 0, 0), "Head": (-40 * e, 0, 0), "Jaw": (e * bend(18, u, 0, 10), 0, 0), "Tail": (10 * e, 0, 0)}
    return flap(d, "", [10 * e + (1 - e) * S(36, u), 6 * e + (1 - e) * S(28, u, 0.7), 4 * e + (1 - e) * S(20, u, 1.4)])
clips(b, arm, f, greet=greet, flightx=glide, sstep=1)
result = done(b, ob, f)
