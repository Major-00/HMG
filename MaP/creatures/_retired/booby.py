"""Booby (Common, Coral Reef, a walker; 8 studs nose to tail). Toy style, on birdkit. The red-footed booby, chosen over
the blue-footed one because the reef floor is blue: white with brown wings, a pale bill with a pink base,
and big bright red webbed feet. Its move is the foot dance: it lifts each red foot high in turn to show
it, then points its bill to the sky with its wings turned out."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
import birdkit; importlib.reload(birdkit)
from toykit import Toy, mat, clip
from style import *
from birdkit import bird, beak, tail_fan, clips, done
start()

WHT = mat("BoWhite", (0.98, 0.98, 0.96)); BROWN = mat("BoBrown", (0.36, 0.24, 0.16)); BILL = mat("BoBill", (0.80, 0.78, 0.88)); PINKB = mat("BoPink", (1.0, 0.60, 0.66)); RED = mat("BoRed", (0.96, 0.10, 0.10), emit=0.1)
b = bird("Booby", "common", "walker", WHT, zb=2.9, bw=2.2, bh=2.1, y0=-1.6, y1=1.9, NP=[(0, -1.4, 3.6), (0, -2.0, 4.6), (0, -2.2, 5.3)], hw=1.15, iris=(0.95, 0.85, 0.4),
         LEG=RED, feet="web", shank=0.45, WING=BROWN, WEDGE=BROWN, WTIP=BROWN, WACC=WHT)
t, B = b.t, b.B
beak(b, 1.5, 0.6, 0.55, BILL, tip=0.2, drop=0.1)
t.seg("Head", PINKB, (0, B[1] + 0.03, B[2] + 0.02), (0, B[1] - 0.28, B[2] - 0.01), (0.68, 0.62), (0.62, 0.56))
tail_fan(b, (BROWN,), 3, 1.8, 0.7, WHT, spread=10, wedge=0.3)
f = t.fit(length=8)
ob, arm = t.build()
def greet(u):      # the foot dance: each red foot lifted high in turn; then the bill to the sky, wings turned out, tail cocked
    a = bend(1, u, 0, 3) if u < 0.62 else 0.0
    c = bend(1, u, math.pi, 3) if u < 0.62 else 0.0
    sky = math.sin(math.pi * min(1.0, max(0.0, (u - 0.6) / 0.4)))
    return {"Body": (0, 0, 9 * a - 9 * c, 0), "LegL": (-48 * a, 0, -10 * a), "LegR": (-48 * c, 0, 10 * c), "Neck1": (-16 * sky, 0, 0), "Neck2": (-14 * sky, 0, 0), "Head": (-34 * sky, 0, 0),
            "Jaw": (sky * bend(12, u, 0, 10), 0, 0), "WingL": (-20 * sky, 0, -40 * sky), "WingR": (-20 * sky, 0, 40 * sky), "Tail": (26 * sky, 0, 0)}
clips(b, arm, f, greet=greet, walk="waddle", sstep=1)
result = done(b, ob, f)
