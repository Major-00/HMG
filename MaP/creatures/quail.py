"""Quail (Common, Meadow, a walker; 6 studs nose to tail). Toy style, on birdkit. Plump and slate blue with brown
wings, a black face under a rust cap, and a curled black topknot plume on its own bone.
Its move is the dust bath: it sinks down and shimmies, wings flicking, plume bobbing."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

SLATE = mat("QuSlate", (0.36, 0.46, 0.64)); BROWN = mat("QuBrown", (0.52, 0.30, 0.15)); CREAM = mat("QuCream", (0.96, 0.88, 0.68)); BLK = mat("QuBlack", (0.05, 0.05, 0.07))
WHT = mat("QuWhite", (0.98, 0.98, 0.95)); RUST = mat("QuRust", (0.66, 0.24, 0.10)); GREY = mat("QuGrey", (0.30, 0.30, 0.34))
b = bird("Quail", "common", "walker", SLATE, HEAD=BLK, BELLY=CREAM, zb=2.3, y0=-1.4, y1=1.5, bw=2.5, bh=2.4, NP=[(0, -1.1, 2.9), (0, -1.6, 3.7)], hw=1.2, core_k=0.85,
         iris=(1.0, 0.75, 0.3), WING=BROWN, WEDGE=RUST, WTIP=BROWN, WACC=WHT, shank=0.3)
t, hw, ny, nz = b.t, b.hw, b.ny, b.nz
T = b.top
t.bone("Plume", T, "Head")
t.seg("Head", RUST, (0, ny + 0.28 * hw, nz + 0.66 * hw), (0, ny - 0.6 * hw, nz + 0.58 * hw), (hw * 0.9, 0.22), (hw * 0.72, 0.2))
for s in (-1, 1):
    t.box("Head", WHT, (0.48 * hw * s, ny - 0.15 * hw, nz + 0.52 * hw), (0.08, 0.9, 0.14))
t.seg("Plume", BLK, T, (0, T[1] - 0.25, T[2] + 0.8), (0.18, 0.18), (0.26, 0.3))
t.seg("Plume", BLK, (0, T[1] - 0.25, T[2] + 0.8), (0, T[1] - 0.95, T[2] + 1.1), (0.26, 0.3), (0.5, 0.55))
t.seg("Plume", BLK, (0, T[1] - 0.95, T[2] + 1.1), (0, T[1] - 1.25, T[2] + 0.9), (0.5, 0.55), (0.12, 0.12))
for x, z in ((-0.55, -0.55), (0, -0.75), (0.55, -0.55)):
    t.box("Body", CREAM, (x, b.y0 - 0.47, b.zb + z), (0.36, 0.1, 0.3))
beak(b, 0.55, 0.5, 0.45, GREY)
tail_fan(b, (SLATE,), 3, 1.2, 0.75, BLK, spread=18, droop=0.3)
f = t.fit(length=6)
ob, arm = t.build()
def greet(u):      # the dust bath: it sinks down and shimmies from side to side, wings flicking in turn, plume bobbing
    e = envelope(u, 2.4)
    return {"Body": (8 * e, 0, e * S(16, u, 0, 6), -0.55 * f * e), "Neck1": (-10 * e, 0, 0), "Head": (-6 * e, e * S(14, u, 0, 3), 0), "Plume": (e * S(22, u, 0, 6), 0, 0),
            "Tail": (-14 * e, 0, e * S(12, u, 0, 6)), "WingL": (0, 0, -e * (20 + S(18, u, 0, 6))), "WingR": (0, 0, e * (20 + S(18, u, math.pi, 6)))}
clips(b, arm, f, greet=greet, idle=lambda u: {"Plume": (S(10, u, 0, 2), 0, S(5, u, 1, 2))}, walkx=lambda u: {"Plume": (S(16, u, 0, 2), 0, 0)}, sstep=1)
result = done(b, ob, f)
