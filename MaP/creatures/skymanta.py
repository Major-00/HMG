"""Sky Manta (Epic, Coral Reef, a flier; 19 studs nose to tail tip). Toy style, the drifter plan. Our own:
a manta that flies on its fins. Coral red above and cream below, with glowing gold star-spots across
its back, two curled lobes at the mouth, three slabs to each fin so a wave runs out to the tip,
and a long whip tail. Signature: a slow backward loop, fins rolling, tail streaming."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

CORAL = mat("SmCoral", (1.0, 0.34, 0.20)); CORALD = mat("SmCoralDark", (0.66, 0.12, 0.09)); CREAM = mat("SmCream", (1.0, 0.94, 0.80))
SPOT = mat("SmSpot", (1.0, 0.86, 0.20), studs=False, emit=1.2)
t = Toy("SkyManta")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 5), "Root")
for n, s in (("L", -1), ("R", 1)):
    t.bone("Lobe" + n, (1.1 * s, -3.7, 5.0), "Body")
SH = (1.8, -0.4, 5.0)
wing_bones(t, SH, [5.0, 8.0])
TP = [(0, 3.2, 5.0), (0, 4.8, 5.0), (0, 6.4, 5.0), (0, 8.0, 5.0), (0, 9.4, 5.0), (0, 10.6, 5.0)]
lastT = chain(t, "Tail", TP, (0.6, 0.46, 0.36, 0.28, 0.2, 0.1), CORALD, "Body")
t.seg("Body", CORAL, (0, -3.0, 5.0), (0, 3.3, 5.0), (3.7, 1.5), (1.4, 0.7))
t.seg("Body", CORAL, (0, -3.9, 5.0), (0, -3.0, 5.0), (2.7, 1.0), (3.7, 1.5))
t.seg("Body", CREAM, (0, -3.5, 4.32), (0, 3.0, 4.62), (3.0, 0.4), (1.1, 0.3))
t.seg("Body", CORALD, (0, -2.2, 5.85), (0, 2.6, 5.45), (1.6, 0.5), (0.5, 0.3))
t.box("Body", CORALD, (0, -3.92, 4.85), (1.7, 0.2, 0.5))                                  # the mouth
core(t, "Body", (0, -1.0, 4.2), 0.55, "epic", "down")
eye(t, "Body", 1.82, -2.7, 5.25, 0.8, CORALD, "epic")
for y, x in ((-1.4, 0.9), (-0.2, -0.8), (1.0, 0.5)):                                      # star-spots on the back
    t.box("Body", SPOT, (x, y, 5.78 - 0.08 * (y + 1.4)), (0.4, 0.4, 0.14))
for n, s in (("L", -1), ("R", 1)):
    t.seg("Lobe" + n, CORAL, (1.1 * s, -3.7, 5.0), (1.55 * s, -5.3, 4.65), (0.7, 0.9), (0.35, 0.4))
    t.seg("Lobe" + n, CREAM, (0.9 * s, -3.8, 4.9), (1.3 * s, -5.2, 4.6), (0.3, 0.7), (0.15, 0.3))
    slabs = ((1, 1.8, -0.4, 5.0, 0.0, 6.2, 4.7, 0.75, 0.55, CORAL), (2, 5.0, 0.0, 8.0, 0.7, 4.7, 2.9, 0.55, 0.38, CORAL), (3, 8.0, 0.7, 9.6, 1.4, 2.9, 1.4, 0.38, 0.24, CORALD))
    for i, x0, y0, x1, y1, c0, c1, h0, h1, m in slabs:
        t.seg(f"Wing{n}{i}", m, (x0 * s, y0, 5.0), (x1 * s, y1, 5.0), (c0, h0), (c1, h1))
        t.seg(f"Wing{n}{i}", CREAM, (x0 * s, y0, 5.0 - h0 / 2 - 0.08), (x1 * s, y1, 5.0 - h1 / 2 - 0.08), (c0 * 0.8, 0.16), (c1 * 0.8, 0.16))
    t.seg(f"Wing{n}3", SKYTIP, (9.6 * s, 1.4, 5.0), (10.7 * s, 2.1, 5.0), (1.4, 0.24), (0.2, 0.1))
    for b, x, y in ((f"Wing{n}1", 2.9, -1.4), (f"Wing{n}1", 4.0, 0.8), (f"Wing{n}2", 5.8, -0.4), (f"Wing{n}2", 7.0, 1.2)):
        t.box(b, SPOT, (x * s, y, 5.36), (0.42, 0.42, 0.14))
t.seg(lastT, SPOT, (0, 10.2, 5.0), (0, 11.4, 5.0), (0.7, 0.14), (0.1, 0.1))               # a gold tail fin
f = t.fit(length=19)
ob, arm = t.build()
def fins(d, u, a, k=1, base=0.0):       # a wave that runs out along each fin: each slab a beat behind the last
    return flap(d, "", [base + S(a, u, 0, k), base * 0.6 + S(a * 1.2, u, 0.9, k), S(a * 1.5, u, 1.8, k)])
def tail(d, u, a, k=1):
    for i in range(5):
        d[f"Tail{i+1}"] = (S(a, u, 1.0 + 0.6 * i, k), S(a * 0.6, u, 0.4 + 0.6 * i), 0)
    return d
def hover(u):      # hanging in the air on slow rolling fins
    d = {"Body": (S(3, u, 1.6), 0, 0, -S(0.4 * f, u, 0.6)), "LobeL": (S(8, u, 1), 0, S(6, u, 2)), "LobeR": (S(8, u, 1.4), 0, S(-6, u, 2))}
    return fill(tail(fins(d, u, 20), u, 5), t)
def flight(u):     # a long glide, banking one way then the other
    d = {"Body": (S(3, u, 0, 2), S(5, u), S(16, u, 0.5), S(0.3 * f, u, 0.5, 2)), "LobeL": (S(6, u, 1, 2), 0, 0), "LobeR": (S(6, u, 1.4, 2), 0, 0)}
    return fill(tail(fins(d, u, 12, 2, 6), u, 7, 2), t)
def signature(u):  # the reveal: a slow backward loop, fins rolling wide, tail streaming
    k = u * u * (3 - 2 * u)
    e = envelope(u, 2.0)
    d = {"Body": (-360 * k, 0, 0, 2.5 * f * e), "LobeL": (-16 * e, 0, 12 * e), "LobeR": (-16 * e, 0, -12 * e)}
    return fill(tail(fins(d, u, 20 + 10 * e, 2, 10 * e), u, 6 + 10 * e, 2), t)
clip(arm, "Hover", 30, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
