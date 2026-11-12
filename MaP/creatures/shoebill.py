"""Shoebill (Uncommon, Jungle Ruins, a walker; 10 studs tall). Toy style, on birdkit. Blue-grey and upright on long
dark legs, a big head with a pale staring eye, and a huge clog of a bill with a hooked tip.
It barely moves. Its move is the stare and lunge: a long still stare, one sudden strike, then a clatter of the bill."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

BGREY = mat("SbGrey", (0.44, 0.55, 0.70)); BGREYD = mat("SbGreyDark", (0.25, 0.33, 0.47)); HORN = mat("SbHorn", (0.88, 0.77, 0.50)); HORND = mat("SbHornDark", (0.50, 0.40, 0.24)); LEGD = mat("SbLeg", (0.20, 0.22, 0.28))
b = bird("Shoebill", "uncommon", "walker", BGREY, zb=5.0, bw=2.6, bh=2.6, y0=-1.5, y1=2.0, NP=[(0, -1.2, 5.8), (0, -1.6, 7.0), (0, -1.7, 8.0)], NW=(1.5, 1.25, 1.2), hw=1.7,
         iris=(0.96, 0.93, 0.60), eye_k=0.8, legs="long", shank=0.4, LEG=LEGD, BROW=BGREYD, WING=BGREY, WEDGE=BGREYD, WTIP=BGREYD, WACC=BGREY)
t, B, T = b.t, b.B, b.top
t.seg("Head", HORN, (0, B[1] + 0.02, B[2]), (0, B[1] - 2.4, B[2] - 0.5), (1.5, 1.3), (1.2, 0.8))               # the clog bill
t.seg("Head", HORND, (0, B[1] - 2.38, B[2] - 0.48), (0, B[1] - 2.65, B[2] - 1.25), (1.1, 0.7), (0.2, 0.2))
for y, x in ((-0.6, 0.3), (-1.3, -0.25), (-1.9, 0.2)):
    t.box("Head", HORND, (x, B[1] + y, B[2] + 0.6 + 0.12 * y), (0.34, 0.34, 0.1))
t.seg("Jaw", HORN, (0, B[1], B[2] - 0.75), (0, B[1] - 2.2, B[2] - 1.0), (1.4, 0.5), (1.0, 0.35))
for dx in (-0.25, 0.25):                                                 # a tuft at the back of the head
    t.seg("Head", BGREYD, (dx, b.nape[1], b.nape[2] + 0.2), (dx * 1.5, b.nape[1] + 0.9, b.nape[2] + 0.7), (0.4, 0.3), (0.06, 0.06))
tail_fan(b, (BGREYD,), 3, 1.4, 0.9, BGREY, spread=14, droop=0.3)
f = t.fit(height=10)
ob, arm = t.build()
def greet(u):      # the stare and lunge: a long still stare, head slowly tilting; one sudden strike; then a clatter of the bill
    stare = math.sin(math.pi * min(1.0, u / 0.5)) if u < 0.5 else 0.0
    lunge = max(0.0, 1 - abs(u - 0.62) / 0.07)
    clat = bend(22, u, 0, 14) if 0.72 < u < 0.95 else 0.0
    return {"Head": (0, 0, 16 * stare), "Body": (34 * lunge, 0, 0, 0), "Neck1": (40 * lunge, 0, 0), "Neck2": (30 * lunge, 0, 0), "Jaw": (30 * lunge + clat, 0, 0)}
clips(b, arm, f, greet=greet, look=7, sstep=1)
result = done(b, ob, f)
