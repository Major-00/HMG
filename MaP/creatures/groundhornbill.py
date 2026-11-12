"""Ground Hornbill (Common, Geyser Flats, a walker; 9 studs nose to tail). Toy style, on birdkit. Black, with a red
face and a red throat pouch on its own bone, a heavy curved black bill with a casque, and white wing tips.
Its move is the boom: it bows low and the throat pouch swings out and shakes with each deep call."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BLK = mat("GhBlack", (0.05, 0.05, 0.07)); RED = mat("GhRed", (0.94, 0.08, 0.06), emit=0.1); WHT = mat("GhWhite", (0.98, 0.98, 0.95)); BILLB = mat("GhBill", (0.12, 0.12, 0.15)); SHEEN = mat("GhSheen", (0.16, 0.14, 0.24))
b = bird("GroundHornbill", "common", "walker", BLK, zb=3.3, bw=2.5, bh=2.4, y0=-1.6, y1=2.0, NP=[(0, -1.4, 4.0), (0, -2.0, 5.0), (0, -2.2, 5.7)], hw=1.3, iris=(0.96, 0.90, 0.60), shank=0.42,
         LEG=BILLB, WING=BLK, WEDGE=SHEEN, WTIP=WHT, WACC=WHT)
t, hw, ny, nz, B = b.t, b.hw, b.ny, b.nz, b.B
t.bone("Pouch", (0, ny - 0.5 * hw, nz - 0.12 * hw), "Head")
for s in (-1, 1):
    t.box("Head", RED, (0.47 * hw * s, ny - 0.2 * hw, nz + 0.2 * hw), (0.04, 0.95, 0.75))          # the red face
t.seg("Pouch", RED, (0, ny - 0.5 * hw, nz - 0.25 * hw), (0, ny - 0.55 * hw, nz - 1.25 * hw), (0.8, 0.8), (1.05, 1.0))
beak(b, 2.0, 0.6, 0.85, BILLB, hook=0.5, drop=0.25)
t.seg("Head", BILLB, (0, B[1] + 0.1, B[2] + 0.5), (0, B[1] - 0.95, B[2] + 0.3), (0.42, 0.42), (0.3, 0.25))      # the casque
tail_fan(b, (BLK,), 3, 2.4, 0.9, SHEEN, spread=12)
f = t.fit(length=9)
ob, arm = t.build()
def greet(u):      # the boom: it bows low and the throat pouch swings out and shakes with each deep call, three times
    e = envelope(u, 2.3)
    boom = bend(1, u, 0, 3)
    return {"Body": (e * (8 + 8 * boom), 0, 0, 0), "Neck1": (e * (26 * boom - 6), 0, 0), "Neck2": (e * (20 * boom - 6), 0, 0), "Head": (e * 10 * boom, 0, 0), "Jaw": (e * 10 * boom, 0, 0),
            "Pouch": (-e * (20 + 34 * boom) + e * S(4, u, 0, 12), 0, 0), "Tail": (e * 8 * boom, 0, 0), "WingL": (0, 0, -e * 14 * boom), "WingR": (0, 0, e * 14 * boom)}
clips(b, arm, f, greet=greet, idle=lambda u: {"Pouch": (S(8, u, 0, 2), 0, S(4, u, 0.5, 2))}, walkx=lambda u: {"Pouch": (S(14, u, 0.5, 2), 0, 0)}, sstep=1)
result = done(b, ob, f)
