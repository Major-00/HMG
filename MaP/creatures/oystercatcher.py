"""Oystercatcher (Common, Coral Reef, a walker; 8 studs nose to tail). Toy style, on birdkit. Black above and white
below, a red eye, pink legs and a long straight orange-red bill.
Its move is the piping run: bill pointed straight down, it runs on the spot, piping, swinging from side to side."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("OyBlack", (0.05, 0.05, 0.08)); WHT = mat("OyWhite", (0.98, 0.98, 0.96)); ORG = mat("OyOrange", (1.0, 0.34, 0.04)); PINK = mat("OyPink", (0.99, 0.55, 0.62))
b = bird("Oystercatcher", "common", "walker", BLK, BELLY=WHT, zb=2.9, bw=2.0, bh=1.9, y0=-1.5, y1=1.8, hw=1.1, iris=(0.96, 0.10, 0.05), LEG=PINK, THIGH=WHT, shank=0.3,
         WING=BLK, WEDGE=BLK, WTIP=BLK, WACC=WHT)
t = b.t
for s in (-1, 1):
    t.box("Body", WHT, (b.bw * 0.5 * s, 0.4, b.zb - 0.6), (0.12, 2.2, 0.7))
beak(b, 2.3, 0.4, 0.42, ORG, tip=0.35, drop=0.05)
tail_fan(b, (WHT, BLK), 3, 1.4, 0.7, BLK, spread=14)
f = t.fit(length=8)
ob, arm = t.build()
def greet(u):      # the piping run: neck hunched, bill pointed straight down, running on the spot and swinging from side to side
    e = envelope(u, 2.3)
    return {"Root": (0, e * S(24, u), 0, 0), "Body": (10 * e, 0, e * S(5, u, 0, 6), e * S(0.06 * f, u, 0, 6)), "Neck1": (20 * e, 0, 0), "Neck2": (16 * e, 0, 0), "Head": (34 * e + e * S(4, u, 0, 8), 0, 0),
            "Jaw": (e * bend(14, u, 0, 10), 0, 0), "LegL": (e * S(30, u, 0, 6), 0, 0), "LegR": (e * S(-30, u, 0, 6), 0, 0), "Tail": (-10 * e, 0, 0)}
clips(b, arm, f, greet=greet, sstep=1)
result = done(b, ob, f)
