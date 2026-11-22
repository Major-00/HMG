"""Hoatzin (Common, Jungle Ruins, a walker; 8 studs nose to tail). Toy style, on birdkit. Maroon, with a buff neck,
a small bright blue face with a red eye, a punk crest of rust spikes on its own bone, a long tail and a
claw on the bend of each wing. Its move is the climb: reared up, wings reaching and clawing in turn."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

MAROON = mat("HzMaroon", (0.52, 0.19, 0.13)); BUFF = mat("HzBuff", (0.94, 0.74, 0.44)); BLUE = mat("HzBlue", (0.14, 0.56, 1.0)); RUST = mat("HzRust", (0.84, 0.38, 0.10)); DARK = mat("HzDark", (0.24, 0.11, 0.09))
b = bird("Hoatzin", "common", "walker", MAROON, NECK=BUFF, HEAD=BLUE, BELLY=BUFF, zb=2.8, bw=2.3, bh=2.2, y0=-1.5, y1=1.8, NP=[(0, -1.3, 3.5), (0, -1.9, 4.6), (0, -2.1, 5.3)],
         NW=(0.95, 0.72, 0.66), hw=0.95, iris=(0.94, 0.10, 0.08), WING=MAROON, WEDGE=DARK, WTIP=DARK, WACC=BUFF)
t, T = b.t, b.top
t.bone("Crest", T, "Head")
for i, a in enumerate((-44, -22, 0, 22, 44)):                            # the punk crest
    r = math.radians(a)
    p1 = (0.75 * math.sin(r), T[1] + 0.5, T[2] + 1.5 * math.cos(r) * 0.95 + 0.1)
    pm = tuple(T[j] * 0.4 + p1[j] * 0.6 for j in range(3))
    t.seg("Crest", RUST, (0.3 * math.sin(r), T[1] - 0.1 + 0.1 * i - 0.2, T[2] - 0.05), pm, (0.3, 0.26), (0.24, 0.2))
    t.seg("Crest", DARK, pm, p1, (0.24, 0.2), (0.05, 0.05))
for n, s in (("L", -1), ("R", 1)):
    t.seg("Wing" + n, BUFF, (b.bw * 0.57 * s, b.y0 + 0.5, b.zb + 0.95), (b.bw * 0.64 * s, b.y0 - 0.25, b.zb + 1.3), (0.22, 0.22), (0.05, 0.05))     # a wing claw
beak(b, 0.5, 0.5, 0.5, DARK)
tail_fan(b, (DARK, MAROON), 5, 3.4, 0.75, BUFF, spread=14)
f = t.fit(length=8)
ob, arm = t.build()
def greet(u):      # the climb: reared up, wings reaching forward and clawing in turn, crest shaking
    e = envelope(u, 2.2)
    alt = S(1, u, 0, 3)
    return {"Body": (-22 * e, 0, e * 8 * alt, 0.15 * f * e), "Neck1": (10 * e, 0, 0), "Head": (10 * e, 0, -8 * e * alt), "Crest": (e * S(14, u, 0, 6), 0, 0), "Tail": (20 * e, 0, 0),
            "WingL": (-e * (30 + 30 * alt), 0, -e * 45), "WingR": (-e * (30 - 30 * alt), 0, e * 45), "LegL": (e * bend(20, u, 0, 3), 0, 0), "LegR": (e * bend(20, u, math.pi, 3), 0, 0)}
clips(b, arm, f, greet=greet, idle=lambda u: {"Crest": (S(6, u, 0, 2), 0, S(4, u, 1, 2))})
result = done(b, ob, f)
