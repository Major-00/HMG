"""Flying Squid (Uncommon, Coral Reef, a walker; 10 studs tall). Toy style; not a bird: a plan of its own.
It stands upright: a coral-red cone with an arrowhead of two pink fins at its tip, a head with two big
eyes, and it walks on its six arms, with two long tentacles carried in front like hands.
Its move is the jet: it crouches, shoots up, fans its arms out flat like a kite and glides down."""
import bpy, math, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import toykit; importlib.reload(toykit)
import style; importlib.reload(style)
from toykit import Toy, mat, clip
from style import *
start()

RED = mat("FsRed", (0.94, 0.20, 0.14)); REDD = mat("FsRedDark", (0.62, 0.07, 0.10)); CREAM = mat("FsCream", (1.0, 0.88, 0.76)); PINK = mat("FsPink", (1.0, 0.52, 0.62)); SPOT = mat("FsSpot", (0.46, 0.04, 0.10))
t = Toy("FlyingSquid")
t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0, 2.3), "Root"); t.bone("Mantle", (0, 0.1, 3.3), "Body"); t.bone("Mantle2", (0, 0.3, 6.0), "Mantle")
ARMS = (30, 90, 150, 210, 270, 330)               # where each arm stands, round from the front
for n, s in (("L", -1), ("R", 1)):
    t.bone("Fin" + n, (0.5 * s, 0.4, 6.9), "Mantle2")
    t.bone("Tent" + n, (0.85 * s, -0.55, 2.1), "Body")
# head, eyes, funnel
t.seg("Body", RED, (0, 0, 1.9), (0, 0, 3.4), (1.9, 1.8), (2.0, 1.9))
eye(t, "Body", 1.0, -0.3, 2.75, 0.85, REDD, "uncommon", (1.0, 0.92, 0.55))
t.seg("Body", CREAM, (0, -0.9, 2.25), (0, -1.45, 2.0), (0.65, 0.55), (0.42, 0.36))
# mantle: a collar, the cone, a cream front, dark spots; the orb core on its front
t.seg("Mantle", CREAM, (0, 0.1, 3.25), (0, 0.1, 3.75), (2.55, 2.45), (2.4, 2.3))
t.seg("Mantle", RED, (0, 0.1, 3.3), (0, 0.3, 6.0), (2.3, 2.2), (1.6, 1.5))
t.seg("Mantle", CREAM, (0, -1.02, 3.9), (0, -0.5, 5.9), (1.3, 0.16), (0.8, 0.16))
core(t, "Mantle", (0, -0.9, 4.45), 0.42, "uncommon")
t.seg("Mantle2", RED, (0, 0.3, 6.0), (0, 0.45, 8.4), (1.6, 1.5), (0.25, 0.25))
for s in (-1, 1):
    for z, k in ((4.3, 0.55), (5.3, 0.45)):
        hw = 1.15 - (z - 3.3) * 0.13
        t.box("Mantle", SPOT, ((hw + 0.02) * s, 0.35, z), (0.12, k, k))
    fin = "Fin" + ("R" if s > 0 else "L")
    t.seg(fin, PINK, (0.4 * s, 0.4, 7.0), (1.9 * s, 0.4, 6.7), (2.3, 0.2), (1.5, 0.18), hint=(0, 1, 0))
    t.seg(fin, SKYTIP, (1.9 * s, 0.4, 6.7), (2.7 * s, 0.4, 6.45), (1.5, 0.18), (0.3, 0.1), hint=(0, 1, 0))
    tn = "Tent" + ("R" if s > 0 else "L")
    t.seg(tn, REDD, (0.85 * s, -0.55, 2.1), (1.3 * s, -1.6, 1.2), (0.42, 0.42), (0.3, 0.3))
    t.seg(tn, REDD, (1.3 * s, -1.6, 1.2), (1.4 * s, -2.5, 0.5), (0.3, 0.3), (0.26, 0.26))
    feather(t, tn, PINK, (1.4 * s, -2.5, 0.5), (0, -0.98, -0.16), 1.2, 0.8, th=0.2)
# six arms to walk on: out, down, and a curl at the tip
for i, a in enumerate(ARMS):
    r = math.radians(a)
    ox, oy = math.sin(r), -math.cos(r)
    b = f"Arm{i+1}"
    t.bone(b, (0.6 * ox, 0.6 * oy, 2.0), "Root")
    m = RED if i % 2 == 0 else REDD
    t.seg(b, m, (0.6 * ox, 0.6 * oy, 2.0), (1.5 * ox, 1.5 * oy, 1.3), (0.72, 0.72), (0.56, 0.56))
    t.seg(b, m, (1.5 * ox, 1.5 * oy, 1.3), (1.9 * ox, 1.9 * oy, 0.3), (0.56, 0.56), (0.4, 0.4))
    t.seg(b, CREAM, (1.9 * ox, 1.9 * oy, 0.3), (2.5 * ox, 2.5 * oy, 0.12), (0.4, 0.3), (0.12, 0.1))
f = t.fit(height=10)
ob, arm = t.build()
def arms(d, lift):                                 # lift(i): how far arm i swings up and outward, in degrees
    for i, a in enumerate(ARMS):
        r = math.radians(a)
        d[f"Arm{i+1}"] = (-lift(i) * math.cos(r), 0, lift(i) * math.sin(r))
    return d
def fins(d, a):
    d["FinR"] = (0, 0, a); d["FinL"] = (0, 0, -a)
    return d
def idle(u):       # swaying on its arms, the fins rippling, the tentacles curling
    d = {"Body": (S(1.5, u), 0, S(2, u, 0.7), S(0.07 * f, u)), "Mantle": (S(3, u, 0.5), 0, S(4, u, 0.6)), "Mantle2": (S(3, u, 1.1), 0, S(4, u, 1.2)),
         "TentL": (S(12, u, 0.5), 0, 0), "TentR": (S(12, u, 1.6), 0, 0)}
    return fill(arms(fins(d, S(14, u, 0, 2)), lambda i: S(4, u, i)), t)
def walk(u):       # three arms step while three stand, the cone nodding back with each step
    d = {"Body": (S(3, u, 0, 2), 0, S(4, u), S(0.12 * f, u, 0.5, 2)), "Mantle": (6 + S(4, u, 0.6, 2), 0, S(3, u, 0.6)), "Mantle2": (5 + S(4, u, 1.2, 2), 0, 0),
         "TentL": (S(16, u), 0, 0), "TentR": (S(-16, u), 0, 0)}
    return fill(arms(fins(d, S(10, u, 0, 2)), lambda i: bend(24, u, 0 if i % 2 == 0 else math.pi)), t)
def greet(u):      # the jet: a crouch, then up; the arms fan out flat like a kite and it glides down, fins beating
    e = envelope(u, 2.0)
    crouch = max(0.0, math.sin(math.pi * min(1.0, u / 0.16)))
    d = {"Root": (0, 0, 0, 3.0 * f * e - 0.3 * f * crouch), "Body": (e * S(4, u, 0, 3), 0, e * S(8, u, 0, 2), 0), "Mantle": (-8 * e, 0, e * S(6, u, 0.6, 2)), "Mantle2": (-6 * e, 0, e * S(6, u, 1.2, 2)),
         "TentL": (-46 * e, 0, 0), "TentR": (-46 * e, 0, 0)}
    return fill(arms(fins(d, e * S(24, u, 0, 5)), lambda i: 58 * e + e * S(7, u, i, 4) - 10 * crouch), t)
clip(arm, "Idle", 60, idle); clip(arm, "Walk", 32, walk); clip(arm, "Greet", 60, greet, 1)
result = report(ob); result["kind"], result["f"] = "walker", round(f, 3)
