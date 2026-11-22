"""Sky Whale (hidden, Mythic, a flier; 28 studs nose to fluke). Toy style, the drifter plan. Our own: a great
winged whale the blue of the daytime sky, white underneath with pale grooves, little clouds riding on
its back and gold star-spots. It flies on long fin-wings of three slabs with feathered trailing edges,
its tail rising and falling in a slow wave. Signature: the breach. It rears nose to the sky, jaw wide in
song, fins thrown up, then falls back with a slap of its fluke."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

SKY = mat("SwhSky", (0.14, 0.48, 0.96)); SKYD = mat("SwhSkyDark", (0.05, 0.22, 0.62)); FINL = mat("SwhFinLight", (0.42, 0.72, 1.0)); BELLY = mat("SwhBelly", (0.98, 0.98, 1.0))
GROOVE = mat("SwhGroove", (0.68, 0.82, 1.0)); CLOUD = mat("SwhCloud", (0.99, 0.99, 1.0)); STAR = mat("SwhStar", (1.0, 0.88, 0.35), studs=False, emit=1.2)
t = Toy("SkyWhale")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 6.4), "Root"); t.bone("Jaw", (0, -5.3, 5.0), "Body")
T = [(0, 1.0, 6.4), (0, 5.0, 6.5), (0, 8.5, 6.7), (0, 11.0, 6.9)]
TW = ((5.6, 4.8), (3.8, 3.2), (2.2, 1.8), (1.2, 0.9))
for i in range(3):
    t.bone(f"Tail{i+1}", T[i], "Body" if i == 0 else f"Tail{i}")
t.bone("Fluke", T[3], "Tail3")
SH = (3.0, -3.0, 6.2)
wing_bones(t, SH, [6.5, 9.5])
t.seg("Body", SKY, (0, -9.0, 6.2), (0, -5.0, 6.4), (4.4, 3.8), (6.0, 5.2))
t.seg("Body", SKY, (0, -5.0, 6.4), (0, 1.0, 6.4), (6.0, 5.2), (5.6, 4.8))
for i in range(3):
    t.seg(f"Tail{i+1}", SKY if i % 2 == 0 else SKYD, T[i], T[i + 1], TW[i], TW[i + 1])
t.seg("Body", BELLY, (0, -4.6, 3.75), (0, 1.0, 3.95), (5.0, 0.5), (4.4, 0.5))
for x in (-1.5, -0.5, 0.5, 1.5):                                         # the belly grooves
    t.seg("Body", GROOVE, (x, -4.4, 3.5), (x, 0.4, 3.72), (0.34, 0.2), (0.3, 0.2))
t.seg("Jaw", BELLY, (0, -5.3, 4.5), (0, -9.2, 4.95), (5.2, 1.4), (3.8, 0.9))
core(t, "Body", (0, -2.0, 3.42), 0.7, "mythic", "down")
eye(t, "Body", 2.66, -7.2, 6.5, 1.2, SKYD, "mythic")
t.seg("Body", SKYD, (0, -3.0, 9.1), (0, 0.6, 8.9), (1.4, 0.5), (0.6, 0.3))                       # a low ridge
for (x, y, z, sx, sy, sz) in ((-1.0, -5.6, 9.3, 2.2, 2.0, 1.2), (1.2, -1.6, 9.5, 2.6, 2.2, 1.4), (-0.6, 2.4, 8.9, 1.8, 1.6, 1.0)):   # clouds on its back
    t.box("Body" if y < 1 else "Tail1", CLOUD, (x, y, z), (sx, sy, sz))
for x, y, z in ((2.2, -6.2, 8.5), (-2.4, -3.2, 8.9), (2.5, -0.2, 8.6), (-1.9, -7.4, 8.1)):
    t.box("Body", STAR, (x, y, z), (0.44, 0.44, 0.16))
for s in (-1, 1):                                                         # the fluke
    t.seg("Fluke", SKYD, (0.3 * s, 10.8, 6.9), (3.2 * s, 12.8, 7.0), (2.3, 0.5), (0.9, 0.3))
    t.seg("Fluke", SKYTIP, (3.2 * s, 12.8, 7.0), (4.2 * s, 13.6, 7.0), (0.9, 0.3), (0.2, 0.1))
for n, s in (("L", -1), ("R", 1)):                                        # fin-wings: three slabs, feathers along the trailing edge
    slabs = ((1, 3.0, -3.0, 6.5, -2.3, 4.6, 3.7, 0.9, 0.7, SKY), (2, 6.5, -2.3, 9.5, -1.2, 3.7, 2.6, 0.7, 0.5, SKY), (3, 9.5, -1.2, 11.2, 0.0, 2.6, 1.3, 0.5, 0.3, SKYD))
    for i, x0, y0, x1, y1, c0, c1, h0, h1, m in slabs:
        b = f"Wing{n}{i}"
        t.seg(b, m, (x0 * s, y0, 6.2), (x1 * s, y1, 6.2), (c0, h0), (c1, h1))
        t.seg(b, BELLY, (x0 * s, y0, 6.2 - h0 / 2 - 0.08), (x1 * s, y1, 6.2 - h1 / 2 - 0.08), (c0 * 0.8, 0.16), (c1 * 0.8, 0.16))
        for j in range(3 if i < 3 else 2):
            x = x0 + (x1 - x0) * (j + 0.5) / 3
            feather(t, b, FINL if j % 2 else SKY, (x * s, y0 + (y1 - y0) * (j + 0.5) / 3 + c0 / 2 - 0.4, 6.15), (0.12 * s * i, 1, -0.04), 3.0 - 0.5 * i, (x1 - x0) / 3 * 1.05)
    t.seg(f"Wing{n}3", SKYTIP, (11.2 * s, 0.0, 6.2), (12.2 * s, 0.9, 6.2), (1.3, 0.3), (0.2, 0.1))
f = t.fit(length=28)
ob, arm = t.build()
def fins(d, u, a, k=1, base=0.0):
    return flap(d, "", [base + S(a, u, 0, k), base * 0.6 + S(a * 1.2, u, 0.9, k), S(a * 1.5, u, 1.8, k)])
def tail(d, u, a, k=1, base=0.0):
    for i in range(3):
        d[f"Tail{i+1}"] = (base + S(a, u, 1.0 + 0.8 * i, k), 0, 0)
    d["Fluke"] = (base + S(a * 1.6, u, 3.4, k), 0, 0)
    return d
def hover(u):      # drifting: slow rolling fins, the tail rising and falling behind
    d = {"Body": (S(2.5, u, 1.6), 0, 0, -S(0.4 * f, u, 0.6)), "Jaw": (4 + S(3, u, 1), 0, 0)}
    return fill(tail(fins(d, u, 14), u, 7), t)
def flight(u):     # swimming forward, banking gently one way then the other
    d = {"Body": (S(3, u, 0, 2), S(3, u), S(10, u, 0.5), S(0.4 * f, u, 0.5, 2)), "Jaw": (4, 0, 0)}
    return fill(tail(fins(d, u, 10, 2, 5), u, 11, 2), t)
def signature(u):  # the breach: nose to the sky, jaw wide in song, fins thrown up; then it falls back with a slap of the fluke
    e = envelope(u, 1.6)
    slap = max(0.0, 1 - abs(u - 0.86) / 0.08)
    d = {"Body": (-46 * e + 8 * slap, 0, e * S(6, u, 0, 1), 3.0 * f * e), "Jaw": (4 + 30 * e, 0, 0)}
    fins(d, u, 8 + 6 * e, 2, 24 * e)
    tail(d, u, 6, 2, 14 * e - 34 * slap)
    return fill(d, t)
clip(arm, "Hover", 60, hover); clip(arm, "Flight", 60, flight); clip(arm, "Signature", 60, signature)
result = report(ob)
