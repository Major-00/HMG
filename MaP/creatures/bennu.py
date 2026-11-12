"""Bennu (Rare, Geyser Flats, a hybrid; 15 studs tall). Toy style, on birdkit. The heron of the Egyptian sunrise: slate
blue on long legs, an S-curved neck in five segments, a gold dagger bill, two long crest plumes, and a
glowing gold sun disc that floats and turns above its head on its own bone.
Its move is the sunrise: neck stretched to the sky, wings lifted and opened, the disc rising and spinning."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

SLATE = mat("BnSlate", (0.34, 0.45, 0.66)); SLATED = mat("BnSlateDark", (0.17, 0.24, 0.42)); PALE = mat("BnPale", (0.80, 0.86, 0.96)); GOLD = mat("BnGold", (1.0, 0.76, 0.10), emit=0.2)
SUN = mat("BnSun", (1.0, 0.78, 0.22), studs=False, emit=1.1); LEGG = mat("BnLeg", (0.78, 0.62, 0.25))
b = bird("Bennu", "rare", "hybrid", SLATE, NECK=[PALE, SLATE, PALE, SLATE, PALE], zb=6.3, bw=2.0, bh=1.9, y0=-1.4, y1=1.9,
         NP=[(0, -1.2, 7.0), (0, -2.2, 8.0), (0, -2.6, 9.3), (0, -2.0, 10.5), (0, -1.9, 11.6), (0, -2.5, 12.2)], NW=(0.95, 0.72, 0.62, 0.58, 0.56, 0.56), hw=0.95,
         legs="long", shank=0.28, LEG=LEGG, THIGH=SLATE, WING=SLATE, WING2=SLATED, WEDGE=SLATED, WACC=GOLD, coverts=(PALE, SLATE), wing=dict(xs=[3.6], tip=6.2, chord=2.4, secL=2.5, primL=3.2))
t, ny, nz = b.t, b.ny, b.nz
t.bone("Crest", b.nape, "Head"); t.bone("Sun", (0, ny - 0.2, nz + 2.3), "Head")
for dx in (-0.16, 0.16):
    feather(t, "Crest", SLATED, (dx, b.nape[1], b.nape[2] + 0.1), (dx * 0.6, 0.92, -0.36), 3.2, 0.3, True, GOLD)
t.box("Sun", SUN, (0, ny - 0.2, nz + 2.3), (1.5, 0.14, 1.5))                                   # the sun disc: a square and a diamond make a star
t.seg("Sun", SUN, (0, ny - 0.28, nz + 2.3), (0, ny - 0.12, nz + 2.3), (1.5, 1.5), hint=(1, 0, 1))
beak(b, 2.0, 0.4, 0.42, GOLD, tip=0.15, drop=0.08)
tail_fan(b, (SLATE, SLATED), 3, 1.7, 0.7, GOLD, spread=12, droop=0.2)
f = t.fit(height=15)
ob, arm = t.build()
def sun(u, lift=0.0, turns=1):
    return {"Sun": (0, 360 * turns * u, 0, lift + S(0.1 * f, u, 0, 2))}
def soar(u):       # neck stretched out ahead, legs trailing straight behind
    d = sun(u)
    d["Head"] = (-60 + S(2, u, 2.4), 0, 0)
    for i in range(5):
        d[f"Neck{i+1}"] = (14 + S(1.5, u, 0.5 * i), 0, 0)
    return d
def greet(u):      # the sunrise: neck stretched to the sky, wings lifted and opened, the disc rising and spinning
    e = envelope(u, 2.3)
    k = u * u * (3 - 2 * u)
    d = {"Sun": (0, 720 * k, 0, 1.6 * f * e), "Head": (-30 * e, 0, 0), "Jaw": (10 * e, 0, 0), "Crest": (20 * e, 0, 0), "Body": (-6 * e, 0, 0, 0)}
    for i, a in enumerate((-10, -12, 6, 10, -4)):
        d[f"Neck{i+1}"] = (a * e, 0, 0)
    return flap(d, "", [(-32 * (1 - e), 74 * (1 - e), 50 * e + e * S(4, u, 0, 2)), (0, 6 * (1 - e), 14 * e)])
clips(b, arm, f, greet=greet, idle=sun, walkx=sun, hoverx=soar)
result = done(b, ob, f)
