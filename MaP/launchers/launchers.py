"""launchers.py: the launcher roster as models (Nov 12), built on batkit. Launchers are looks: they carry no
power. Run in Blender:
    import sys; sys.path.insert(0, "/Users/majorm/HMG/MaP/launchers"); import launchers
    launchers.build_all()        # every launcher, in a row
    launchers.shot("row1")       # a review render into MaP/_review/launchers/"""
import bpy, math, random, importlib, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import batkit; importlib.reload(batkit)
from batkit import Bat, mat

OUT = "/Users/majorm/HMG/MaP/_review/launchers"

def _R(prof, z):
    """The radius of a lathe profile at height z."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return prof[-1][0]

def _around(prof, z, a, out=0.0):
    r = _R(prof, z) + out
    return Vector((math.cos(a) * r, math.sin(a) * r, z))

def _normal(prof, z, a):
    slope = (_R(prof, z + 0.04) - _R(prof, z - 0.04)) / 0.08
    return Vector((math.cos(a), math.sin(a), -slope)).normalized()

GOLD = lambda: mat("L_Gold", (1.0, 0.70, 0.16), rough=0.28, metal=0.8)

# ---------------------------------------------------------------- 1. Spikeheart (first pass, kept for reference)
def spikeheart_v2():
    """A cut-stone club studded with silver pyramids."""
    b = Bat("Spikeheart")
    DARK = mat("L_Charcoal", (0.085, 0.08, 0.11), rough=0.5)
    SIL = mat("L_Silver", (0.82, 0.80, 0.88), rough=0.22, metal=0.75)
    TAN = mat("L_WrapTan", (0.86, 0.70, 0.52), rough=0.7)
    BLK = mat("L_Black", (0.025, 0.025, 0.035), rough=0.4)
    PUR = mat("L_TasselPurple", (0.42, 0.18, 0.86), rough=0.6)
    b.tassel(BLK, PUR)
    b.grip(TAN, 0.0, 1.32)
    b.lathe([(0.15, 1.30), (0.20, 1.35), (0.20, 1.46), (0.16, 1.52)], BLK, 16)
    # the head: eight sides, every other ring turned, so it breaks into hammered facets
    head = [(0.17, 1.50), (0.25, 1.85), (0.36, 2.30), (0.46, 2.75), (0.53, 3.20), (0.55, 3.62), (0.47, 3.98), (0.28, 4.22), (0, 4.30)]
    SEG = 8
    b.lathe(head, DARK, SEG, flat=True, facet=True)
    # a four-sided silver pyramid on a small plinth in the middle of the facets
    def spike(base, d, k):
        M = Matrix.Translation(base) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
        b.lathe([(0.19 * k, -0.03), (0, 0.34 * k)], SIL, 4, M, flat=True, spin=math.pi / 4)
    for k in range(2, len(head) - 2):
        z = (head[k][1] + head[k + 1][1]) / 2
        for i in range(SEG // 2):
            a = 2 * math.pi * (2 * i + (k % 2)) / SEG + math.pi / SEG * 0.5
            base = _around(head, z, a, -0.05)
            spike(base, (_normal(head, z, a) + Vector((0, 0, 0.12))).normalized(), 0.82 + 0.06 * k)
    b.lathe([(0.2, 4.2), (0, 4.66)], SIL, 4, flat=True, spin=math.pi / 4)
    return b.build()

# ---------------------------------------------------------------- 2. Curseblade
def curseblade_v2():
    """(first pass, smooth; kept for reference) A sealed blade: an ink-dark sheath bound in a violet lattice, gold fittings, a guard under it."""
    b = Bat("Curseblade")
    INK = mat("L_SheathInk", (0.055, 0.045, 0.085), rough=0.35)
    VIO = mat("L_Violet", (0.48, 0.22, 0.88), rough=0.5)
    GLOW = mat("L_VioletGlow", (0.66, 0.38, 1.0), emit=1.4)
    G = GOLD()
    WOOD = mat("L_DarkWood", (0.30, 0.17, 0.10), rough=0.6)
    b.tassel(G, VIO)
    b.lathe([(0.10, -0.01), (0.15, 0.0), (0.15, 0.09), (0.12, 0.12)], G, 16)
    b.grip(VIO, 0.1, 1.22, r=0.112, bands=8)
    b.lathe([(0.12, 1.2), (0.16, 1.23), (0.16, 1.30), (0.13, 1.32)], G, 16)
    b.lathe([(0.14, 1.31), (0.36, 1.33), (0.40, 1.37), (0.36, 1.41), (0.14, 1.43)], G, 20, sy=0.72)
    sx, sy = 1.0, 0.6
    sheath = [(0.17, 1.42), (0.205, 1.5), (0.205, 3.0), (0.19, 4.15), (0.165, 4.3)]
    b.lathe(sheath, INK, 20, sx=sx, sy=sy)
    for z0, z1 in ((1.46, 1.6), (3.86, 3.96), (4.06, 4.2)):
        b.lathe([(_R(sheath, z0) + 0.012, z0), (_R(sheath, z0) + 0.032, z0 + 0.02), (_R(sheath, z1) + 0.032, z1 - 0.02), (_R(sheath, z1) + 0.012, z1)], G, 20, sx=sx, sy=sy)
    # the lattice: four cords, two each way, so the faces show a row of diamonds
    Z0, Z1, RATE = 1.66, 3.8, 5.87          # each cord turns twice
    for sign in (1, -1):
        for start in (0.0, math.pi):
            pts = []
            for k in range(49):
                z = Z0 + (Z1 - Z0) * k / 48
                a = sign * (z - Z0) * RATE + start + math.pi / 2
                r = _R(sheath, z) + 0.01
                pts.append((math.cos(a) * r * sx, math.sin(a) * r * sy, z))
            b.tube(pts, 0.026, VIO, 5)
    # a glowing seal in every other diamond on each face, a gold stud in the rest
    step = math.pi / RATE / 2
    n = int((Z1 - Z0) / step)
    for k in range(1, n, 2):
        z = Z0 + k * step
        for side in (1, -1):
            if (k // 2) % 2 == 0:
                b.ball((0, side * (_R(sheath, z) * sy + 0.012), z), 0.05, GLOW, (8, 5), scale=(1, 0.5, 1.3))
            else:
                b.ball((0, side * (_R(sheath, z) * sy + 0.008), z), 0.03, G, (6, 4))
    b.lathe([(0.11, 4.28), (0.115, 4.6), (0.09, 4.74), (0, 4.78)], WOOD, 12)
    return b.build()

# ---------------------------------------------------------------- 3. Stormclub
def stormclub_v2():
    """An ivory club with a gold crown and gold lightning inlaid down its sides."""
    b = Bat("Stormclub")
    IVORY = mat("L_Ivory", (0.93, 0.90, 0.86), rough=0.4)
    G = GOLD()
    BOLT = mat("L_BoltGold", (1.0, 0.74, 0.10), emit=0.5)
    YEL = mat("L_TasselYellow", (1.0, 0.78, 0.12), rough=0.6)
    b.tassel(G, YEL)
    b.lathe([(0.10, -0.01), (0.15, 0.0), (0.15, 0.08), (0.12, 0.11)], G, 16)
    b.grip(IVORY, 0.09, 1.3, bands=7)
    b.lathe([(0.13, 1.28), (0.19, 1.32), (0.24, 1.42), (0.19, 1.5), (0.17, 1.56)], G, 18)
    head = [(0.17, 1.54), (0.25, 1.95), (0.36, 2.55), (0.45, 3.1), (0.49, 3.5), (0.46, 3.8)]
    b.lathe(head, IVORY, 22)
    b.lathe([(0.46, 3.74), (0.52, 3.8), (0.50, 3.9), (0.32, 4.2), (0.13, 4.5), (0, 4.74)], G, 22)
    # each bolt is a flat zigzag band lying on the club: wide at the crown, a point at the grip
    for i in range(4):
        a0 = 2 * math.pi * i / 4 + 0.35
        zs = [1.78, 2.14, 2.30, 2.74, 2.90, 3.30, 3.44, 3.76]
        swing = [0.0, -0.20, 0.10, -0.24, 0.12, -0.26, 0.10, -0.05]
        width = [0.0, 0.10, 0.11, 0.14, 0.15, 0.18, 0.19, 0.20]
        pts = [_around(head, z, a0 + s, 0.0) for z, s in zip(zs, swing)]
        nrm = [_normal(head, z, a0 + s) for z, s in zip(zs, swing)]
        b.strip(pts, nrm, width, 0.05, BOLT)
        # a small fork off the middle
        fz, fa = [2.9, 3.02, 3.16], [a0 + 0.12, a0 + 0.36, a0 + 0.30]
        b.strip([_around(head, z, a, 0.0) for z, a in zip(fz, fa)], [_normal(head, z, a) for z, a in zip(fz, fa)], [0.10, 0.08, 0.0], 0.05, BOLT)
    return b.build()

# ---------------------------------------------------------------- 4. Emberclub
def emberclub_v2():
    """Cracked basalt over a lava core, with horns of flame."""
    b = Bat("Emberclub")
    ROCK = mat("L_Basalt", (0.095, 0.08, 0.085), rough=0.75)
    LAVA = mat("L_Lava", (1.0, 0.30, 0.03), emit=1.0)
    FLAME = mat("L_Flame", (1.0, 0.36, 0.04), emit=0.7)
    TIP = mat("L_FlameTip", (1.0, 0.66, 0.12), emit=0.8)
    RED = mat("L_WrapRed", (0.62, 0.13, 0.10), rough=0.7)
    IRON = mat("L_Iron", (0.10, 0.09, 0.10), rough=0.4, metal=0.5)
    BRZ = mat("L_Bronze", (0.72, 0.40, 0.16), rough=0.35, metal=0.7)
    b.tassel(BRZ, RED)
    b.lathe([(0.10, -0.01), (0.15, 0.0), (0.15, 0.08), (0.12, 0.11)], IRON, 16)
    b.grip(RED, 0.09, 1.25, bands=6)
    b.lathe([(0.13, 1.23), (0.2, 1.28), (0.2, 1.4), (0.17, 1.46)], IRON, 16)
    head = [(0.17, 1.44), (0.26, 1.85), (0.40, 2.45), (0.50, 3.05), (0.54, 3.5), (0.50, 3.9), (0.36, 4.2), (0, 4.34)]
    b.lathe([(r * 0.88, z) for r, z in head], LAVA, 18)
    # basalt plates scattered over the core, no two alike, sized to their room: the lava shows in the cracks
    rnd = random.Random(7)
    spots = []
    for _ in range(64):
        best, bd = None, -1
        for _ in range(40):
            z = rnd.uniform(1.62, 4.28); a = rnd.uniform(0, 2 * math.pi)
            if rnd.random() > _R(head, z) / 0.54:      # fewer tries where the club is thin, so plates spread evenly
                continue
            p = _around(head, z, a)
            d = min([(p - q[0]).length for q in spots] or [9])
            if d > bd:
                best, bd = (p, z, a), d
        spots.append(best)
    for p, z, a in spots:
        near = sorted((p - q[0]).length for q in spots if q[0] is not p)
        size = 0.5 * (near[0] + near[1]) / 2 * 1.22
        up = _normal(head, z, a)
        b.ball(p * 1.0 - up * 0.02, 1.0, ROCK, (rnd.choice((5, 5, 6, 7)), 4),
               scale=(size * rnd.uniform(0.9, 1.15), size * rnd.uniform(0.9, 1.15), 0.085 + 0.03 * rnd.random()), up=up, flat=True, spin=rnd.uniform(0, 6.28))
    def flame(root, out, height, r):
        pts = [root, root + out * 0.6 + Vector((0, 0, height * 0.22)), root + out * 0.85 + Vector((0, 0, height * 0.6)), root + out * 0.55 + Vector((0, 0, height))]
        b.tube(pts[:3], [r, r * 0.85, r * 0.5], FLAME, 7)
        b.tube(pts[2:], [r * 0.5, 0], TIP, 7)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.2
        root = _around(head, 3.15 + 0.3 * (i % 2), a, -0.08)
        flame(root, Vector((math.cos(a), math.sin(a), 0)) * 0.44, 0.8 + 0.2 * (i % 2), 0.14)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        root = _around(head, 4.12, a, -0.12)
        flame(root, Vector((math.cos(a), math.sin(a), 0)) * 0.14, 0.62 + 0.12 * i, 0.12)
    return b.build()

# ================================================================ Spikeheart, the cut-stone direction (Nov 12)
# The developer's read of the first four: the smooth ones look bland, the faceted Spikeheart looks great. So
# this is the direction: every surface cut into facets, flat shaded, nothing turned smooth. Three takes on it.
def _cut_head(b, prof, mats, segs, rnd, jitter=0.07):
    """A faceted head: rings of `segs` points, every other ring turned half a step, each point nudged so no
    two facets match (hammered stone). Each triangle takes one of `mats` at random. Returns the triangles as
    (centre, normal, size) for placing things on them, by row."""
    rings = []
    for k, (r, z) in enumerate(prof):
        if r <= 1e-6:
            rings.append([Vector((0, 0, z))]); continue
        off = math.pi / segs if k % 2 else 0.0
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs + off
            rr = r * (1 + rnd.uniform(-jitter, jitter)) if 0 < k < len(prof) - 1 else r
            ring.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z + (rnd.uniform(-0.04, 0.04) if 0 < k < len(prof) - 1 else 0))))
        rings.append(ring)
    rows = []
    for k, (A, B) in enumerate(zip(rings, rings[1:])):
        tris = []
        for i in range(segs):
            j = (i + 1) % segs
            if len(B) == 1:
                tris.append((A[i], A[j], B[0]))
            elif k % 2 == 0:
                tris += [(A[i], A[j], B[i]), (A[j], B[j], B[i])]
            else:
                tris += [(A[i], A[j], B[j]), (A[i], B[j], B[i])]
        row = []
        for t in tris:
            m = rnd.choices(mats, weights=[5, 3, 1][:len(mats)])[0]
            b._add([tuple(v) for v in t], [(0, 1, 2)], m, smooth=False)
            c = (t[0] + t[1] + t[2]) / 3
            n = (t[1] - t[0]).cross(t[2] - t[0]).normalized()
            if n.dot(Vector((c.x, c.y, 0))) < 0:
                n = -n
            row.append((c, n, min((t[0] - c).length, (t[1] - c).length, (t[2] - c).length)))
        rows.append(row)
    return rows

def _pyramid(b, c, n, size, m_spike, m_plate, height=1.9, spin=0.0, m_spike2=None, m_line=None):
    """A four-sided spike on a small square plate, set on a facet. m_line: a pale rim under the plate (the drawn look)."""
    M = Matrix.Translation(c - n * 0.06) @ Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
    if m_line:
        b.lathe([(size * 1.34, 0.0), (size * 1.34, 0.045), (size * 1.12, 0.06)], m_line, 4, M, flat=True, spin=math.pi / 4 + spin)
    b.lathe([(size * 1.12, 0.0), (size * 1.12, 0.075), (size * 0.96, 0.09)], m_plate, 4, M, flat=True, spin=math.pi / 4 + spin)
    # the spike's four faces alternate between two silvers, so it reads as a pyramid from any side, even
    # point-on, whatever the light (all one silver, a spike aimed at the camera looked like a pit)
    r, h, a0 = size * 0.9, size * height, math.pi / 4 + spin
    ring = [(math.cos(a0 + i * math.pi / 2) * r, math.sin(a0 + i * math.pi / 2) * r, 0.06) for i in range(4)]
    for i in range(4):
        b._add([ring[i], ring[(i + 1) % 4], (0, 0, h)], [(0, 1, 2)], m_spike if i % 2 == 0 else (m_spike2 or m_spike), M, smooth=False)

def _cut_grip(b, m_a, m_b, z0, z1, n=9, r=0.118):
    """A wrapped grip in the same cut language: short six-sided wraps, every other one turned and a shade apart."""
    h = (z1 - z0) / n
    for k in range(n):
        za = z0 + k * h
        b.lathe([(r * 0.93, za), (r * 1.06, za + h * 0.5), (r * 0.93, za + h)], m_a if k % 2 == 0 else m_b, 6, flat=True, spin=(math.pi / 6 if k % 2 else 0))

def _cut_tassel(b, m_ring, m_tassel, m_dark):
    b.torus((0, 0, -0.14), 0.135, 0.045, m_ring, normal=(0, 1, 0), segs=(8, 4), flat=True)
    b.lathe([(0, -0.30), (0.075, -0.36), (0, -0.42)], m_ring, 6, flat=True)
    b.lathe([(0.055, -0.40), (0.105, -0.47), (0.09, -0.52)], m_dark, 6, flat=True)
    b.lathe([(0.09, -0.52), (0.17, -0.84), (0, -0.90)], m_tassel, 6, flat=True, spin=math.pi / 6)

def spikeheart(take="B"):
    """A: the cut-stone club, refined. B: the same with a glowing heart gem set in its face. C: banded in steel
    with a crown of spikes."""
    b = Bat("Spikeheart" if take == "B" else "Spikeheart_" + take)   # B is the one chosen (Nov 12); A and C are kept as code only
    rnd = random.Random({"A": 5, "B": 5, "C": 9}[take])
    # set for the game, not for Blender: Studio's daylight lifts dark colours (the first values read lavender there)
    # drawn look (Nov 12): near-black stone stepping up to a violet third tone, a pale line round every fitting
    S1 = mat("L_Stone1", (0.008, 0.007, 0.018), rough=0.5)
    S2 = mat("L_Stone2", (0.024, 0.018, 0.052), rough=0.45)
    S3 = mat("L_Stone3", (0.085, 0.045, 0.21), rough=0.4)
    LINE = mat("L_Line", (0.80, 0.62, 1.0), rough=0.5)
    SIL = mat("L_Silver", (0.93, 0.90, 0.98), rough=0.3, metal=0.15)
    SIL2 = mat("L_Silver2", (0.66, 0.63, 0.80), rough=0.3, metal=0.15)
    STEEL = mat("L_Steel", (0.36, 0.34, 0.46), rough=0.4, metal=0.2)
    PLATE = mat("L_SpikePlate", (0.15, 0.14, 0.21), rough=0.45, metal=0.2)   # darker than any spike face, so a spike seen point-on reads as raised
    TAN = mat("L_WrapTan", (0.88, 0.73, 0.55), rough=0.7)
    TAN2 = mat("L_WrapTan2", (0.74, 0.58, 0.42), rough=0.7)
    BLK = mat("L_Black", (0.03, 0.03, 0.045), rough=0.4)
    PUR = mat("L_TasselPurple", (0.45, 0.2, 0.9), rough=0.55)
    PUR2 = mat("L_TasselPurple2", (0.30, 0.12, 0.66), rough=0.55)
    HEART = mat("L_HeartGlow", (0.56, 0.18, 1.0), emit=0.9)
    _cut_tassel(b, BLK, PUR, PUR2)
    b.lathe([(0.10, -0.02), (0.16, 0.0), (0.16, 0.07), (0.125, 0.10)], BLK, 8, flat=True)
    _cut_grip(b, TAN, TAN2, 0.09, 1.31)
    b.lathe([(0.14, 1.29), (0.215, 1.34), (0.215, 1.45), (0.17, 1.52)], BLK, 8, flat=True, spin=math.pi / 8)
    for z in (1.34, 1.45):      # a pale line round the collar, top and bottom
        b.lathe([(0.213, z - 0.014), (0.232, z), (0.213, z + 0.014)], LINE, 8, flat=True, spin=math.pi / 8)
    b.lathe([(0.158, 0.02), (0.175, 0.035), (0.158, 0.05)], LINE, 8, flat=True)
    head = [(0.18, 1.50), (0.27, 1.86), (0.39, 2.30), (0.50, 2.74), (0.57, 3.18), (0.59, 3.60), (0.50, 3.96), (0.30, 4.22), (0, 4.32)]
    SEG = 8
    rows = _cut_head(b, head, [S1, S2, S3], SEG, rnd)
    gem_at = None
    for k, row in enumerate(rows):
        if k < 2 or k >= len(rows) - 1:
            continue
        ups = [t for i, t in enumerate(row) if i % 2 == 0]       # the facets that point up: one a side
        for i, (c, n, size) in enumerate(ups):
            if (i + k) % 2:
                continue
            if take == "B" and k == 4 and gem_at is None and abs(math.atan2(c.y, c.x) + math.pi / 2) < 0.6:
                gem_at = (c, n, size); continue
            if take == "C" and k in (3, 5):
                continue                                           # the bands go here
            d = (n + Vector((0, 0, 0.1))).normalized()
            _pyramid(b, c, d, size * rnd.uniform(0.62, 0.74), SIL, PLATE, height=rnd.uniform(1.7, 2.2), spin=rnd.uniform(-0.3, 0.3), m_spike2=SIL2, m_line=LINE)
    if take == "B":
        # the heart: a cut violet gem in a steel bezel on the club's face, and a violet spark at the crown
        c, n, size = gem_at if gem_at else rows[4][0]
        M = Matrix.Translation(c - n * 0.02) @ Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
        b.lathe([(0.31, -0.01), (0.31, 0.035), (0.25, 0.05)], LINE, 6, M, flat=True)
        b.lathe([(0.25, 0.0), (0.25, 0.06), (0.2, 0.08)], STEEL, 6, M, flat=True)
        b.lathe([(0.19, 0.05), (0.13, 0.15), (0, 0.19)], HEART, 6, M, flat=True, facet=False)
        b.lathe([(0.25, 4.20), (0.25, 4.245), (0.2, 4.26)], LINE, 4, flat=True, spin=math.pi / 4)
        b.lathe([(0.2, 4.22), (0.2, 4.28), (0.15, 4.3)], STEEL, 4, flat=True, spin=math.pi / 4)
        b.lathe([(0.14, 4.28), (0, 4.74)], HEART, 4, flat=True, spin=math.pi / 4)
    else:
        b.lathe([(0.22, 4.22), (0.22, 4.28), (0.17, 4.3)], STEEL, 4, flat=True, spin=math.pi / 4)
        b.lathe([(0.16, 4.28), (0, 4.8)], SIL, 4, flat=True, spin=math.pi / 4)
    if take == "C":
        # two steel hoops with rivets, and four small spikes round the big one on top
        for z in (2.52, 3.40):
            r = _R(head, z) * 0.98
            b.lathe([(r, z - 0.13), (r + 0.1, z - 0.09), (r + 0.1, z + 0.09), (r, z + 0.13)], STEEL, 8, flat=True, spin=math.pi / 8)
            for i in range(8):
                a = 2 * math.pi * i / 8 + math.pi / 8
                b.lathe([(0.06, 0), (0, 0.07)], SIL, 4, Matrix.Translation(Vector((math.cos(a), math.sin(a), 0)) * (r + 0.085) + Vector((0, 0, z)))
                        @ Vector((0, 0, 1)).rotation_difference(Vector((math.cos(a), math.sin(a), 0))).to_matrix().to_4x4(), flat=True)
        for i in range(4):
            a = 2 * math.pi * i / 4 + math.pi / 4
            _pyramid(b, _around(head, 4.08, a, 0.0), Vector((math.cos(a), math.sin(a), 1.0)).normalized(), 0.11, SIL, STEEL, height=2.2)
    return b.build()

# ================================================================ 2. Curseblade, cut (Nov 12)
def curseblade():
    """A slim blade cut like a gem: an ink-dark core with violet bevels, a glowing edge down both sides, a row
    of inlaid seals on each flat, gold fittings. Drawn look (Nov 12): a bright line runs down every ridge and
    round every fitting, the flats go near black and the bevels step up in three tones, so it reads as inked."""
    b = Bat("Curseblade")
    rnd = random.Random(4)
    INK1 = mat("L_Ink1", (0.006, 0.005, 0.018), rough=0.4)
    INK2 = mat("L_Ink2", (0.016, 0.012, 0.040), rough=0.4)
    BEV1 = mat("L_Bevel1", (0.10, 0.035, 0.32), rough=0.35)
    BEV2 = mat("L_Bevel2", (0.24, 0.09, 0.62), rough=0.3)
    LINE = mat("L_Line", (0.80, 0.62, 1.0), rough=0.5)
    GLINE = mat("L_GoldLine", (1.0, 0.86, 0.42), rough=0.4)
    EDGE = mat("L_EdgeGlow", (0.56, 0.18, 1.0), emit=0.9)
    SEAL = mat("L_SealGlow", (0.62, 0.26, 1.0), emit=0.9)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_Gold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    V1 = mat("L_GripViolet1", (0.30, 0.11, 0.62), rough=0.6)
    V2 = mat("L_GripViolet2", (0.19, 0.06, 0.42), rough=0.6)
    PUR = mat("L_TasselPurple", (0.45, 0.2, 0.9), rough=0.55)
    PUR2 = mat("L_TasselPurple2", (0.30, 0.12, 0.66), rough=0.55)
    _cut_tassel(b, G1, PUR, PUR2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G1, 6, flat=True)
    _cut_grip(b, V1, V2, 0.10, 1.27, n=9, r=0.115)
    b.lathe([(0.125, 1.25), (0.175, 1.28), (0.175, 1.33), (0.14, 1.35)], G2, 6, flat=True, spin=math.pi / 6)
    # the guard: a flat six-sided gold plate, cut at the rim, long across the blade's width
    b.lathe([(0.15, 1.33), (0.40, 1.345), (0.47, 1.39), (0.40, 1.435), (0.15, 1.45)], G1, 6, sx=1.0, sy=0.5, flat=True)
    for sx in (1, -1):
        b.lathe([(0.075, 0), (0, 0.16)], G2, 4, Matrix.Translation((sx * 0.45, 0, 1.39)) @ Matrix.Rotation(sx * -math.pi / 2, 4, "Y"), flat=True)
    # the blade: six-sided in section (two edges, four shoulders), station by station, every face a facet
    stations = [(1.44, 0.150, 0.085), (1.74, 0.205, 0.100), (2.20, 0.225, 0.105), (2.66, 0.215, 0.100), (3.12, 0.240, 0.102),
                (3.58, 0.250, 0.098), (4.02, 0.225, 0.088), (4.40, 0.170, 0.070), (4.70, 0.095, 0.045)]
    rings = []
    for k, (z, w, t) in enumerate(stations):
        w *= 1 + (rnd.uniform(-0.05, 0.05) if 0 < k < len(stations) - 1 else 0)
        ws = w * 0.5
        rings.append([Vector((w, 0, z)), Vector((ws, t, z)), Vector((-ws, t, z)), Vector((-w, 0, z)), Vector((-ws, -t, z)), Vector((ws, -t, z))])
    tip = Vector((0, 0, 4.95))
    for k, (A, B) in enumerate(zip(rings, rings[1:])):
        for i in range(6):
            j = (i + 1) % 6
            flat_face = i in (1, 4)                       # between the two shoulders: the blade's flat
            m1, m2 = ((INK1, INK2) if (k % 2 == 0) else (INK2, INK1)) if flat_face else ((BEV1, BEV2) if (k + i) % 2 == 0 else (BEV2, BEV1))
            if (k + i) % 2 == 0:
                b._add([tuple(A[i]), tuple(A[j]), tuple(B[i])], [(0, 1, 2)], m1, smooth=False)
                b._add([tuple(A[j]), tuple(B[j]), tuple(B[i])], [(0, 1, 2)], m2, smooth=False)
            else:
                b._add([tuple(A[i]), tuple(A[j]), tuple(B[j])], [(0, 1, 2)], m1, smooth=False)
                b._add([tuple(A[i]), tuple(B[j]), tuple(B[i])], [(0, 1, 2)], m2, smooth=False)
    last = rings[-1]
    for i in range(6):
        b._add([tuple(last[i]), tuple(last[(i + 1) % 6]), tuple(tip)], [(0, 1, 2)], BEV2 if i % 2 else BEV1, smooth=False)
    # the gem edge: a thin glowing bar, diamond in section, down both edges and meeting at the point
    for side in (0, 3):
        pts = [r[side] + Vector((0.012 if side == 0 else -0.012, 0, 0)) for r in rings] + [tip + Vector((0, 0, 0.04))]
        b.tube(pts, [0.03] * (len(pts) - 1) + [0], EDGE, 4)
    # the drawn lines: a thin bright bar down each of the four shoulder ridges, meeting at the point
    for i in (1, 2, 4, 5):
        sy = 1 if i in (1, 2) else -1
        pts = [r[i] + Vector((0, sy * 0.004, 0)) for r in rings] + [tip]
        b.tube(pts, [0.011] * (len(pts) - 1) + [0], LINE, 3, flat=True)
    # a pale gold line round the guard's rim
    b.lathe([(0.468, 1.376), (0.486, 1.39), (0.468, 1.404)], GLINE, 6, sx=1.0, sy=0.5, flat=True)
    # gold collars, cut to the blade's section
    def collar(z0, z1, m):
        st = lambda z: next(((w0 + (w1 - w0) * (z - z0s) / (z1s - z0s)) for (z0s, w0, _), (z1s, w1, _) in zip(stations, stations[1:]) if z0s <= z <= z1s), 0.2)
        w = st((z0 + z1) / 2)
        b.lathe([(w + 0.02, z0), (w + 0.06, z0 + 0.03), (w + 0.06, z1 - 0.03), (w + 0.02, z1)], m, 6, sx=1.0, sy=0.56, flat=True)
        for z in (z0 + 0.03, z1 - 0.03):
            b.lathe([(w + 0.058, z - 0.012), (w + 0.072, z), (w + 0.058, z + 0.012)], GLINE, 6, sx=1.0, sy=0.56, flat=True)
    collar(1.44, 1.66, G1)
    collar(3.50, 3.64, G2)
    # the seals: flat-cut studs down the middle of each flat, violet and gold in turn
    zs = [1.92 + 0.3 * i for i in range(5)] + [3.86, 4.14]
    for n, z in enumerate(zs):
        t = next(((t0 + (t1 - t0) * (z - z0s) / (z1s - z0s)) for (z0s, _, t0), (z1s, _, t1) in zip(stations, stations[1:]) if z0s <= z <= z1s), 0.1)
        for sy in (1, -1):
            M = Matrix.Translation((0, sy * (t - 0.006), z)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X") @ Matrix.Diagonal((1.0, 1.7, 1.0, 1.0))
            glow = n % 2 == 0
            if glow:    # a pale outline round each glowing seal
                b.lathe([(0.098, -0.004), (0.098, 0.006), (0.07, 0.01)], LINE, 4, M, flat=True)
            b.lathe([(0.075 if glow else 0.045, 0), (0, 0.05 if glow else 0.032)], SEAL if glow else G1, 4, M, flat=True)   # a cut diamond, long up the blade
    return b.build()

# ================================================================ 3. Stormclub, drawn (Nov 12)
def stormclub_v3_dome():
    """A cut ivory club under a gold crown, with glowing lightning down its four sides. Drawn look on a pale body:
    the lines are dark (each bolt lies on a navy band a little wider than itself), the fittings are lined in pale gold."""
    b = Bat("Stormclub")
    rnd = random.Random(11)
    IV1 = mat("L_Ivory1", (0.90, 0.86, 0.78), rough=0.5)
    IV2 = mat("L_Ivory2", (0.66, 0.63, 0.66), rough=0.5)
    IV3 = mat("L_Ivory3", (0.36, 0.38, 0.56), rough=0.5)
    NAVY = mat("L_StormNavy", (0.010, 0.014, 0.05), rough=0.5)
    NAVY2 = mat("L_StormNavy2", (0.03, 0.045, 0.14), rough=0.5)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_Gold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    GLINE = mat("L_GoldLine", (1.0, 0.86, 0.42), rough=0.4)
    BOLT = mat("L_BoltGlow", (1.0, 0.80, 0.16), emit=0.9)
    YEL = mat("L_TasselYellow", (1.0, 0.72, 0.10), rough=0.55)
    YEL2 = mat("L_TasselYellow2", (0.80, 0.50, 0.05), rough=0.55)
    _cut_tassel(b, G1, YEL, YEL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G1, 6, flat=True)
    _cut_grip(b, NAVY2, NAVY, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.225, 1.33), (0.225, 1.45), (0.17, 1.52)], G2, 8, flat=True, spin=math.pi / 8)
    for z in (1.33, 1.45):
        b.lathe([(0.223, z - 0.014), (0.243, z), (0.223, z + 0.014)], GLINE, 8, flat=True, spin=math.pi / 8)
    head = [(0.18, 1.50), (0.26, 1.90), (0.36, 2.36), (0.45, 2.82), (0.51, 3.26), (0.53, 3.62), (0.49, 3.86)]
    _cut_head(b, head, [IV1, IV2, IV3], 8, rnd, jitter=0.035)
    b.lathe([(0.0, 3.84), (0.49, 3.86)], IV2, 8, flat=True)
    # the bolts: a flat zigzag on each side, wide at the crown and a point at the grip, glowing, on a navy band
    for i in range(4):
        a0 = 2 * math.pi * i / 4 + 0.35
        zs = [1.80, 2.16, 2.30, 2.74, 2.88, 3.30, 3.42, 3.80]
        swing = [0.0, -0.22, 0.12, -0.26, 0.14, -0.28, 0.12, -0.04]
        width = [0.0, 0.10, 0.11, 0.14, 0.15, 0.18, 0.19, 0.21]
        pts = [_around(head, z, a0 + sw, 0.02) for z, sw in zip(zs, swing)]
        nrm = [_normal(head, z, a0 + sw) for z, sw in zip(zs, swing)]
        b.strip(pts, nrm, [w + 0.085 if w else 0.0 for w in width], 0.03, NAVY)
        b.strip(pts, nrm, width, 0.062, BOLT)
        fz, fa = [2.88, 3.02, 3.18], [a0 + 0.14, a0 + 0.40, a0 + 0.34]
        fp = [_around(head, z, a, 0.02) for z, a in zip(fz, fa)]; fn = [_normal(head, z, a) for z, a in zip(fz, fa)]
        b.strip(fp, fn, [0.17, 0.15, 0.0], 0.03, NAVY)
        b.strip(fp, fn, [0.09, 0.07, 0.0], 0.062, BOLT)
    # the crown: a cut gold cap, lined at its rim, with a glowing point
    b.lathe([(0.47, 3.76), (0.57, 3.84), (0.55, 3.94), (0.36, 4.20), (0.17, 4.44)], G1, 8, flat=True, facet=True)
    b.lathe([(0.565, 3.826), (0.59, 3.84), (0.565, 3.854)], GLINE, 8, flat=True)
    b.lathe([(0.20, 4.40), (0.20, 4.46), (0.15, 4.48)], G2, 4, flat=True, spin=math.pi / 4)
    b.lathe([(0.225, 4.385), (0.225, 4.42), (0.20, 4.43)], GLINE, 4, flat=True, spin=math.pi / 4)
    b.lathe([(0.14, 4.46), (0, 4.96)], BOLT, 4, flat=True, spin=math.pi / 4)
    return b.build()

# ================================================================ 3. Stormclub, the bolt (Nov 12)
def _bolt(b, pts, t, tones, edge, line, M=None, edge_r=0.03):
    """A cut lightning bolt: pts = [(x, z, half_width), ...] up its zigzag; in section a diamond (two edges and
    a ridge on each face, `t` proud). Facets alternate through `tones`; the two edges glow; a pale line runs
    down each ridge. A half-width of 0 ends in a point."""
    st = []
    for x, z, w in pts:
        st.append((Vector((x - w, 0, z)), Vector((x, t if w else 0, z)), Vector((x + w, 0, z)), Vector((x, -t if w else 0, z))))
    n = 0
    for A, B in zip(st, st[1:]):
        for i in range(4):
            j = (i + 1) % 4
            for tri in ((A[i], A[j], B[i]), (A[j], B[j], B[i])):
                if (tri[1] - tri[0]).cross(tri[2] - tri[0]).length < 1e-7:
                    continue
                b._add([tuple(v) for v in tri], [(0, 1, 2)], tones[n % len(tones)], M, smooth=False)
                n += 1
            n += 1
    for side, sx in ((0, -1), (2, 1)):
        b.tube([s_[side] + Vector((sx * 0.01, 0, 0)) for s_ in st], [edge_r] * (len(st) - 1) + [0.0], edge, 4, M=M)
    for side, sy in ((1, 1), (3, -1)):
        b.tube([s_[side] + Vector((0, sy * 0.004, 0)) for s_ in st], [0.013] * (len(st) - 1) + [0.0], line, 3, M=M)

def stormclub():
    """The head is the storm: a giant cut lightning bolt bursting up out of a dark storm cloud, nothing else on it
    (forks and loose sparks were tried and read as clutter). No crown or dome (that read as Spikeheart again)."""
    b = Bat("Stormclub")
    N1 = mat("L_Cloud1", (0.008, 0.010, 0.035), rough=0.5)
    N2 = mat("L_Cloud2", (0.028, 0.040, 0.13), rough=0.5)
    N3 = mat("L_Cloud3", (0.12, 0.17, 0.48), rough=0.5)
    CL = mat("L_CloudLine", (0.62, 0.78, 1.0), rough=0.5)
    GA = mat("L_BoltGold1", (1.0, 0.66, 0.06), rough=0.35)
    GB = mat("L_BoltGold2", (0.86, 0.40, 0.03), rough=0.35)
    GC = mat("L_BoltGold3", (1.0, 0.88, 0.34), rough=0.35)
    GLINE = mat("L_GoldLine", (1.0, 0.95, 0.70), rough=0.4)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_Gold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    BOLT = mat("L_BoltGlow", (1.0, 0.86, 0.22), emit=0.9)
    YEL = mat("L_TasselYellow", (1.0, 0.72, 0.10), rough=0.55)
    YEL2 = mat("L_TasselYellow2", (0.80, 0.50, 0.05), rough=0.55)
    _cut_tassel(b, G1, YEL, YEL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G1, 6, flat=True)
    _cut_grip(b, N2, N1, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], G2, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 6, flat=True, spin=math.pi / 6)
    # the storm cloud: cut lumps, near black below and stepping up to storm blue on top, each big lump lined pale underneath
    lumps = [((0.00, 0.00, 1.68), 0.34, N1), ((0.30, 0.02, 1.76), 0.25, N2), ((-0.30, -0.02, 1.76), 0.25, N2),
             ((0.02, 0.24, 1.80), 0.21, N3), ((-0.02, -0.24, 1.80), 0.21, N3)]
    for k, (c, r, m) in enumerate(lumps):
        b.ball(c, r, m, seg=(6, 4), scale=(1, 0.9, 0.82), flat=True, spin=0.5 * k)
    b.lathe([(0.27, 1.455), (0.32, 1.48), (0.27, 1.505)], CL, 6, flat=True)      # one pale line under the cloud
    # the bolt: long runs one way, short jogs back, a point at the top
    main = [(0.02, 1.80, 0.20), (0.36, 2.74, 0.34), (-0.20, 2.92, 0.30), (0.26, 3.82, 0.28), (-0.16, 3.98, 0.22), (0.10, 4.98, 0.0)]
    _bolt(b, main, 0.16, [GA, GB, GC, GA, GB], BOLT, GLINE)
    return b.build()

# ================================================================ 4. Emberclub, the flame (Nov 12)
def _flame(b, stations, tip, rows, segs=6, spin=0.0):
    """A cut flame: rings of `segs` points round a leaning centreline, stations = [(x, y, z, r), ...], every
    other ring turned half a step, closing to `tip`. rows[k] = (tone_a, tone_b) for the band above ring k."""
    rings = []
    for k, (x, y, z, r) in enumerate(stations):
        off = spin + (math.pi / segs if k % 2 else 0.0)
        rings.append([Vector((x + math.cos(2 * math.pi * i / segs + off) * r, y + math.sin(2 * math.pi * i / segs + off) * r, z)) for i in range(segs)])
    for k, (A, B) in enumerate(zip(rings, rings[1:])):
        ta, tb = rows[k]
        for i in range(segs):
            j = (i + 1) % segs
            if k % 2 == 0:
                b._add([tuple(A[i]), tuple(A[j]), tuple(B[i])], [(0, 1, 2)], ta, smooth=False)
                b._add([tuple(A[j]), tuple(B[j]), tuple(B[i])], [(0, 1, 2)], tb, smooth=False)
            else:
                b._add([tuple(A[i]), tuple(A[j]), tuple(B[j])], [(0, 1, 2)], ta, smooth=False)
                b._add([tuple(A[i]), tuple(B[j]), tuple(B[i])], [(0, 1, 2)], tb, smooth=False)
    ta, tb = rows[len(rings) - 1]
    last = rings[-1]
    for i in range(segs):
        b._add([tuple(last[i]), tuple(last[(i + 1) % segs]), tuple(tip)], [(0, 1, 2)], ta if i % 2 == 0 else tb, smooth=False)
    return rings

def _flame_lines(b, stations, rings, tip, which, m, r):
    """The drawn edges of a flame: a bar up each ridge in `which` (ring point indices), flickering with the rings' half steps."""
    for i in which:
        pts = []
        for k, ring in enumerate(rings):
            c = Vector((stations[k][0], stations[k][1], stations[k][2]))
            pts.append(ring[i] + (ring[i] - c).normalized() * 0.008)
        b.tube(pts + [Vector(tip)], [r] * len(pts) + [0.0], m, 4)

def emberclub_v3_flame():
    """One cut flame rising out of a charred basalt cup, drawn like Curseblade and Spikeheart: the flame is a burning
    coal (near black at its root, stepping through red and orange to a glowing yellow point) with three glowing
    edges and three pale lines running up it; the cup carries outlined lava gems. One small tongue at its side."""
    b = Bat("Emberclub")
    rnd = random.Random(21)
    C1 = mat("L_Char1", (0.010, 0.007, 0.008), rough=0.6)
    C2 = mat("L_Char2", (0.030, 0.018, 0.018), rough=0.6)
    C3 = mat("L_Char3", (0.11, 0.040, 0.030), rough=0.55)
    LINE = mat("L_EmberLine", (1.0, 0.72, 0.36), rough=0.5)
    K0 = mat("L_Flame0", (0.035, 0.006, 0.006), rough=0.5)
    K1 = mat("L_Flame0b", (0.16, 0.012, 0.008), rough=0.5)
    FL = mat("L_FlameLine", (1.0, 0.90, 0.60), rough=0.5)
    BR = mat("L_EmberBrass", (1.0, 0.56, 0.10), rough=0.35)
    R1 = mat("L_Flame1", (0.62, 0.03, 0.015), rough=0.45)
    R2 = mat("L_Flame2", (0.92, 0.10, 0.02), rough=0.45)
    O1 = mat("L_Flame3", (1.0, 0.27, 0.02), rough=0.45)
    O2 = mat("L_Flame4", (1.0, 0.45, 0.04), rough=0.45)
    Y1 = mat("L_Flame5", (1.0, 0.64, 0.07), rough=0.45)
    GLOW = mat("L_FlameGlow", (1.0, 0.80, 0.18), emit=0.9)
    LAVA = mat("L_LavaGlow", (1.0, 0.42, 0.05), emit=0.9)
    RED = mat("L_WrapRed", (0.50, 0.06, 0.04), rough=0.6)
    RED2 = mat("L_WrapRed2", (0.30, 0.03, 0.03), rough=0.6)
    _cut_tassel(b, C2, R2, R1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], C2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, RED, RED2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], C2, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], LINE, 6, flat=True, spin=math.pi / 6)
    # the cup: hammered basalt, open at the top
    cup = [(0.17, 1.43), (0.30, 1.66), (0.45, 1.98), (0.52, 2.30), (0.47, 2.46)]
    _cut_head(b, cup, [C1, C2, C3], 8, rnd, jitter=0.04)
    b.lathe([(0.455, 2.445), (0.50, 2.47), (0.455, 2.495)], LINE, 8, flat=True)       # a pale ember line round the rim
    b.lathe([(0.0, 2.42), (0.46, 2.46)], C1, 8, flat=True)
    # round the cup: four cut lava gems, each on a pale plate, and a small brass stud between each pair
    for i in range(8):
        a0 = 2 * math.pi * i / 8 + 0.2
        gem = i % 2 == 0
        z = 2.06 if gem else 2.16
        c = _around(cup, z, a0, 0.0); n = _normal(cup, z, a0)
        yy = (Vector((0, 0, 1)) - n * n.z).normalized(); xx = yy.cross(n).normalized()      # the gem's long axis runs up the cup
        M = Matrix.Translation(c - n * 0.015) @ Matrix((xx, yy, n)).transposed().to_4x4()
        if gem:
            b.lathe([(0.15, 0.0), (0.15, 0.04), (0.115, 0.05)], LINE, 4, M @ Matrix.Diagonal((1.0, 1.5, 1.0, 1.0)), flat=True)
            b.lathe([(0.11, 0.03), (0, 0.11)], LAVA, 4, M @ Matrix.Diagonal((1.0, 1.5, 1.0, 1.0)), flat=True)
        else:
            b.lathe([(0.055, 0.02), (0, 0.07)], BR, 4, M @ Matrix.Diagonal((1.0, 1.5, 1.0, 1.0)), flat=True)
    # the flame: leans one way then curls back to its point; a burning coal, dark at the root
    main = [(0.0, 0, 2.40, 0.36), (0.03, 0, 2.74, 0.47), (0.08, 0, 3.14, 0.43), (0.12, 0, 3.56, 0.34), (0.10, 0, 3.96, 0.24), (0.00, 0, 4.36, 0.15), (-0.14, 0, 4.70, 0.075)]
    tip = Vector((-0.30, 0, 5.02))
    rings = _flame(b, main, tip, [(K0, K1), (K1, R1), (R1, R2), (R2, O1), (O1, O2), (O2, Y1), (Y1, Y1)])
    _flame_lines(b, main, rings, tip, (0, 2, 4), GLOW, 0.028)
    _flame_lines(b, main, rings, tip, (1, 3, 5), FL, 0.012)
    # one small tongue at its side, with one glowing edge
    side = [(-0.30, 0.0, 2.44, 0.13), (-0.44, 0.0, 2.72, 0.17), (-0.52, 0.0, 3.04, 0.12), (-0.50, 0.0, 3.32, 0.06)]
    stip = Vector((-0.42, 0, 3.56))
    srings = _flame(b, side, stip, [(K1, R1), (R2, O1), (O1, O2), (O2, Y1)], segs=5)
    _flame_lines(b, side, srings, stip, (0, 2), GLOW, 0.018)
    return b.build()

# ================================================================ 5. Icespire, the crystal (Nov 12)
def _crystal(b, base, axis, length, r, rows, glow=None, line=None, glow_i=(0, 2, 4), line_i=(1, 3, 5), spin=0.0, glow_r=0.026, tip_off=(0.0, 0.0)):
    """A cut ice crystal: a six-sided shaft from `base` along `axis`, narrow at the root, widest a third up,
    ending in a six-faced point (set a little off centre by tip_off). rows = five (tone_a, tone_b) pairs, root
    to point: each band's faces are cut on the diagonal into the pair, so the colour steps up the crystal the
    way Emberclub's flame does. Glowing bars up the ridges in glow_i, pale lines up those in line_i."""
    M = Matrix.Translation(Vector(base)) @ Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix().to_4x4()
    levels = [(0.0, r * 0.62), (length * 0.18, r * 0.92), (length * 0.36, r), (length * 0.55, r * 0.96), (length * 0.74, r * 0.90)]
    rings = [[Vector((math.cos(2 * math.pi * i / 6 + spin) * rr, math.sin(2 * math.pi * i / 6 + spin) * rr, z)) for i in range(6)] for z, rr in levels]
    tip = Vector((tip_off[0], tip_off[1], length))
    for k, (A, B) in enumerate(zip(rings, rings[1:])):
        ta, tb = rows[k]
        for i in range(6):
            j = (i + 1) % 6
            if (i + k) % 2 == 0:
                b._add([tuple(A[i]), tuple(A[j]), tuple(B[i])], [(0, 1, 2)], ta, M, smooth=False)
                b._add([tuple(A[j]), tuple(B[j]), tuple(B[i])], [(0, 1, 2)], tb, M, smooth=False)
            else:
                b._add([tuple(A[i]), tuple(A[j]), tuple(B[j])], [(0, 1, 2)], ta, M, smooth=False)
                b._add([tuple(A[i]), tuple(B[j]), tuple(B[i])], [(0, 1, 2)], tb, M, smooth=False)
    ta, tb = rows[len(rings) - 1]
    last = rings[-1]
    for i in range(6):
        b._add([tuple(last[i]), tuple(last[(i + 1) % 6]), tuple(tip)], [(0, 1, 2)], ta if i % 2 == 0 else tb, M, smooth=False)
    for idx, m, rad in ((glow_i, glow, glow_r), (line_i, line, 0.012)):
        if m is None:
            continue
        for i in idx:
            pts = [ring[i] * 1.0 + Vector((ring[i].x, ring[i].y, 0)).normalized() * 0.006 for ring in rings] + [tip]
            b.tube(pts, [rad] * len(rings) + [0.0], m, 4, M=M)

def icespire():
    """A cluster of cut ice: one tall spire and three shorter crystals leaning out at its foot, in a dark steel
    collar set with gems. Bright, not dark (the first take's navy panels read heavy): each crystal steps from deep
    blue at the root through azure and cyan to a white point; the ridges glow cyan, pale lines between. The dark
    is kept to the collar, where it sets the ice off."""
    b = Bat("Icespire")
    # set for the game: its daylight lifted the first values to pale ice all over, so each step is deeper than looks right in Blender
    B0 = mat("L_Ice0", (0.004, 0.022, 0.20), rough=0.4)
    B1 = mat("L_Ice1", (0.010, 0.085, 0.50), rough=0.4)
    B2 = mat("L_Ice2", (0.025, 0.24, 0.86), rough=0.35)
    B3 = mat("L_Ice3", (0.10, 0.50, 1.0), rough=0.35)
    B4 = mat("L_Ice4", (0.36, 0.80, 1.0), rough=0.3)
    WH = mat("L_IceWhite", (0.84, 0.96, 1.0), rough=0.3)
    LINE = mat("L_IceLine", (0.90, 0.98, 1.0), rough=0.5)
    GLOW = mat("L_IceGlow", (0.30, 0.90, 1.0), emit=0.9)
    ST1 = mat("L_FrostSteel1", (0.010, 0.014, 0.035), rough=0.45)
    ST2 = mat("L_FrostSteel2", (0.035, 0.05, 0.12), rough=0.45)
    W1 = mat("L_WrapIce1", (0.10, 0.34, 0.70), rough=0.6)
    W2 = mat("L_WrapIce2", (0.04, 0.16, 0.42), rough=0.6)
    T1 = mat("L_TasselIce", (0.40, 0.78, 1.0), rough=0.55)
    T2 = mat("L_TasselIce2", (0.14, 0.42, 0.85), rough=0.55)
    _cut_tassel(b, ST2, T1, T2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], ST2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    # the collar: a cut steel cup the crystals stand in, lined top and bottom, a glowing gem on a pale plate on each of three sides
    collar = [(0.14, 1.26), (0.36, 1.34), (0.47, 1.52), (0.40, 1.66), (0.0, 1.68)]
    b.lathe(collar, ST1, 6, flat=True, spin=math.pi / 6)
    b.lathe([(0.355, 1.325), (0.38, 1.34), (0.355, 1.355)], LINE, 6, flat=True, spin=math.pi / 6)
    b.lathe([(0.465, 1.505), (0.495, 1.52), (0.465, 1.535)], LINE, 6, flat=True, spin=math.pi / 6)
    for i in range(3):
        a0 = math.pi / 3 + 2 * math.pi * i / 3 + math.pi / 6 + math.pi / 6
        z = 1.43
        c = _around(collar[1:3], z, a0, -0.035); n = _normal(collar[1:3], z, a0)
        yy = (Vector((0, 0, 1)) - n * n.z).normalized(); xx = yy.cross(n).normalized()
        M = Matrix.Translation(c) @ Matrix((xx, yy, n)).transposed().to_4x4()
        b.lathe([(0.105, 0.0), (0.105, 0.03), (0.08, 0.04)], LINE, 4, M, flat=True)
        b.lathe([(0.075, 0.02), (0, 0.085)], GLOW, 4, M, flat=True)
    # the spire
    _crystal(b, (0, 0, 1.60), (0, 0, 1), 3.42, 0.36, [(B0, B1), (B1, B2), (B2, B3), (B3, B4), (B4, WH)], GLOW, LINE, tip_off=(0.05, 0.02))
    # three shorter crystals round its foot, no two the same, a step lighter than the spire
    for ang, lean, length, r, sp in ((0.5, 0.52, 1.75, 0.20, 0.3), (2.7, 0.62, 1.35, 0.17, 0.8), (4.5, 0.46, 1.05, 0.15, 0.1)):
        out = Vector((math.cos(ang), math.sin(ang), 0))
        axis = out * math.sin(lean) + Vector((0, 0, math.cos(lean)))
        _crystal(b, out * 0.17 + Vector((0, 0, 1.60)), axis, length, r, [(B1, B2), (B2, B3), (B3, B4), (B4, WH), (WH, B4)], GLOW, LINE, glow_i=(0, 3), line_i=(1, 2, 4, 5), spin=sp, glow_r=0.018)
    return b.build()

# ================================================================ 6. Tidepike, the trident (Nov 12)
def _prong(b, pts, t, rows, edge, line, edge_r=0.026):
    """A cut blade along a path in the launcher's flat plane: pts = [(x, z, half_width), ...], a diamond in section
    (`t` proud at the ridge), ending in a point where the half-width is 0. rows[k] = (tone_a, tone_b) for the
    stretch above station k, so the colour steps up the blade. The two edges glow; a pale line runs down each ridge."""
    st = []
    for x, z, w in pts:
        st.append((Vector((x - w, 0, z)), Vector((x, t if w else 0, z)), Vector((x + w, 0, z)), Vector((x, -t if w else 0, z))))
    for k, (A, B) in enumerate(zip(st, st[1:])):
        ta, tb = rows[k]
        for i in range(4):
            j = (i + 1) % 4
            tris = ((A[i], A[j], B[i]), (A[j], B[j], B[i])) if i % 2 == 0 else ((A[i], A[j], B[j]), (A[i], B[j], B[i]))
            for n, tri in enumerate(tris):
                if (tri[1] - tri[0]).cross(tri[2] - tri[0]).length < 1e-7:
                    continue
                b._add([tuple(v) for v in tri], [(0, 1, 2)], ta if n == 0 else tb, smooth=False)
    for side, sx in ((0, -1), (2, 1)):
        b.tube([s_[side] + Vector((sx * 0.01, 0, 0)) for s_ in st], [edge_r] * (len(st) - 1) + [0.0], edge, 4)
    for side, sy in ((1, 1), (3, -1)):
        b.tube([s_[side] + Vector((0, sy * 0.004, 0)) for s_ in st], [0.012] * (len(st) - 1) + [0.0], line, 3)

def tidepike_v2_trident():
    """The sea god's trident: three straight tines with barbed spearheads, the outer two on a curved crossbar,
    standing in a gold guard set with a pearl on a coral plate. Each tine steps from deep green at the root through sea green to foam white at the
    point; edges glow green, a pale line down each ridge. The guard, pommel and tassel are gold and coral, which sets it apart from Icespire."""
    b = Bat("Tidepike")
    # set for the game (its daylight lifts everything): deeper than looks right in Blender
    # green, not teal: in the game the teal take came out the same pale cyan as Icespire
    T0 = mat("L_Tide0", (0.002, 0.045, 0.018), rough=0.4)
    T1 = mat("L_Tide1", (0.005, 0.16, 0.06), rough=0.4)
    T2 = mat("L_Tide2", (0.015, 0.40, 0.16), rough=0.35)
    T3 = mat("L_Tide3", (0.08, 0.72, 0.32), rough=0.35)
    T4 = mat("L_Tide4", (0.40, 0.94, 0.56), rough=0.3)
    WH = mat("L_Foam", (0.84, 1.0, 0.88), rough=0.3)
    LINE = mat("L_TideLine", (0.90, 1.0, 0.90), rough=0.5)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    CORAL = mat("L_Coral", (1.0, 0.30, 0.22), rough=0.45)
    CORAL2 = mat("L_Coral2", (0.78, 0.13, 0.10), rough=0.45)
    GLOW = mat("L_TideGlow", (0.20, 1.0, 0.48), emit=0.9)
    ST1 = mat("L_TideGold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    ST2 = mat("L_TideGold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    BR = CORAL
    W1 = mat("L_WrapSea1", (0.02, 0.30, 0.16), rough=0.6)
    W2 = mat("L_WrapSea2", (0.008, 0.15, 0.08), rough=0.6)
    TS1 = CORAL
    TS2 = CORAL2
    _cut_tassel(b, ST2, TS1, TS2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], ST2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    # the guard: a cut gold block, wide across the trident and thin through it, lined at its rim
    b.lathe([(0.14, 1.28), (0.40, 1.40), (0.52, 1.62), (0.42, 1.84), (0.0, 1.90)], ST1, 6, sx=1.0, sy=0.52, flat=True)
    b.lathe([(0.515, 1.604), (0.55, 1.62), (0.515, 1.636)], GL, 6, sx=1.0, sy=0.52, flat=True)
    b.lathe([(0.395, 1.386), (0.425, 1.40), (0.395, 1.414)], GL, 6, sx=1.0, sy=0.52, flat=True)
    # a pearl on each face, on a pale plate, a brass stud either side of it
    for sy in (1, -1):
        M = Matrix.Translation((0, sy * 0.225, 1.62)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X")
        b.lathe([(0.135, 0.0), (0.135, 0.03), (0.105, 0.04)], CORAL, 6, M, flat=True)
        b.lathe([(0.10, 0.02), (0.07, 0.075), (0, 0.10)], GLOW, 6, M, flat=True)
        for sx in (1, -1):
            b.lathe([(0.04, 0.0), (0, 0.05)], BR, 4, Matrix.Translation((sx * 0.27, sy * 0.17, 1.62)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X"), flat=True)
    # the classic trident (the leaf blades and splayed prongs of the first take read as a claw): three straight
    # tines, the outer two rising from a curved crossbar, each ending in a barbed spearhead, the centre one tallest
    _prong(b, [(0.0, 1.80, 0.10), (0.0, 3.00, 0.08), (0.0, 4.10, 0.075), (0.0, 4.17, 0.33), (0.0, 4.58, 0.16), (0.0, 5.00, 0.0)], 0.10,
           [(T0, T1), (T1, T2), (T2, T3), (T3, T4), (T4, WH)], GLOW, LINE)
    for sx in (1, -1):
        _prong(b, [(sx * 0.16, 1.84, 0.15), (sx * 0.50, 2.04, 0.13), (sx * 0.68, 2.42, 0.08), (sx * 0.69, 3.22, 0.07), (sx * 0.69, 3.29, 0.26), (sx * 0.69, 3.62, 0.13), (sx * 0.69, 3.98, 0.0)], 0.085,
               [(T0, T1), (T1, T2), (T2, T3), (T2, T3), (T3, T4), (T4, WH)], GLOW, LINE, edge_r=0.02)
    return b.build()

# ================================================================ 7. Starcore, the star (Nov 12)
def starcore():
    """A cut five-pointed star on a short sceptre, its top point drawn out long, a glowing core gem at its centre
    on both faces. Every point is two facets meeting at a ridge, one a step lighter than the other, and the colour
    steps from amber and lemon at the centre to white at the tips: a bright starlight star (the first take's
    indigo and gold sat too close to Spikeheart and Curseblade). Its outline and core glow cyan; the neck is
    night blue, studded with small stars."""
    b = Bat("Starcore")
    # set for the game: deeper than looks right in Blender
    S0 = mat("L_Star0", (0.80, 0.36, 0.03), rough=0.4)
    S1 = mat("L_Star1", (1.0, 0.66, 0.10), rough=0.4)
    S2 = mat("L_Star2", (1.0, 0.86, 0.38), rough=0.35)
    S3 = mat("L_Star3", (1.0, 0.98, 0.84), rough=0.3)
    LINE = mat("L_StarLine", (1.0, 1.0, 0.94), rough=0.5)
    GLOW = mat("L_StarGlow", (0.30, 0.78, 1.0), emit=0.9)
    PLATE = mat("L_StarPlate", (0.010, 0.014, 0.075), rough=0.45)
    N1 = mat("L_Night1", (0.006, 0.012, 0.070), rough=0.45)
    N2 = mat("L_Night2", (0.02, 0.04, 0.20), rough=0.45)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_Gold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    W1 = mat("L_WrapNight1", (0.03, 0.08, 0.36), rough=0.6)
    W2 = mat("L_WrapNight2", (0.012, 0.03, 0.17), rough=0.6)
    _cut_tassel(b, G1, G1, G2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], N2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], G2, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 6, flat=True, spin=math.pi / 6)
    # the neck: a cut night-blue shaft up into the star, a gold band halfway
    b.lathe([(0.15, 1.43), (0.12, 1.70), (0.12, 2.50), (0.16, 3.00)], N1, 6, flat=True, facet=True)
    b.lathe([(0.125, 2.02), (0.165, 2.06), (0.165, 2.16), (0.125, 2.20)], G1, 6, flat=True)
    for z in (2.06, 2.16):
        b.lathe([(0.163, z - 0.012), (0.18, z), (0.163, z + 0.012)], GL, 6, flat=True)
    # small stars on the neck: cut cream diamonds, no two at the same height
    for z, a0, r in ((1.62, 0.3, 0.045), (1.84, 2.5, 0.035), (1.92, 4.6, 0.05), (2.36, 1.3, 0.05), (2.56, 3.6, 0.038), (2.76, 5.4, 0.048), (2.86, 2.2, 0.034)):
        n = Vector((math.cos(a0), math.sin(a0), 0))
        xx = Vector((0, 0, 1)).cross(n).normalized()
        M = Matrix.Translation(n * 0.105 + Vector((0, 0, z))) @ Matrix((xx, Vector((0, 0, 1)), n)).transposed().to_4x4()
        b.lathe([(r, 0.0), (0, 0.035)], S3, 4, M @ Matrix.Diagonal((1.0, 1.6, 1.0, 1.0)), flat=True)
    # the star, in the launcher's flat plane
    zc, t, r_in = 3.52, 0.20, 0.37
    radii = {90: 1.46, 18: 0.92, 162: 0.92, -54: 0.84, -126: 0.84}
    tips, inner = [], []
    for k, deg in enumerate((90, 18, -54, -126, 162)):
        a = math.radians(deg)
        tips.append(Vector((math.cos(a) * radii[deg], 0, zc + math.sin(a) * radii[deg])))
        ai = math.radians(deg - 36)
        inner.append(Vector((math.cos(ai) * r_in, 0, zc + math.sin(ai) * r_in)))
    fr = [0.0, 0.36, 0.70, 1.0]
    dark, light = [S0, S1, S2], [S1, S2, S3]
    for sy in (1, -1):
        C = Vector((0, sy * t, zc))
        for k in range(5):
            T = tips[k]
            for half, I in enumerate((inner[k - 1], inner[k])):        # the valley before this point, and the one after
                tones = light if half == 0 else dark
                for n in range(3):
                    P0, P1 = C + (T - C) * fr[n], C + (T - C) * fr[n + 1]
                    Q0, Q1 = I + (T - I) * fr[n], I + (T - I) * fr[n + 1]
                    b._add([tuple(P0), tuple(Q0), tuple(Q1)], [(0, 1, 2)], tones[n], smooth=False)
                    if n < 2:
                        b._add([tuple(P0), tuple(Q1), tuple(P1)], [(0, 1, 2)], tones[n], smooth=False)
            b.tube([C + Vector((0, sy * 0.004, 0)), T], [0.012, 0.0], LINE, 3)
        # the core: a cut gem on a pale plate at the centre
        M = Matrix.Translation((0, sy * (t - 0.05), zc)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X")
        b.lathe([(0.27, 0.0), (0.27, 0.05), (0.22, 0.065)], PLATE, 5, M, flat=True, spin=math.pi / 2)
        b.lathe([(0.21, 0.04), (0.13, 0.13), (0, 0.17)], GLOW, 5, M, flat=True, spin=math.pi / 2)
    # the outline: a glowing bar right round the star
    loop = []
    for k in range(5):
        loop += [inner[k - 1], tips[k]]
    loop.append(loop[0]); loop.append(loop[1])
    b.tube(loop, [0.028] * len(loop), GLOW, 4)
    return b.build()

# ================================================================ 8. Bloombat, the bud (Nov 12)
def _petal(b, ang, path, t, rows, edge, line, edge_r=0.02):
    """A cut petal standing at angle `ang` round the launcher: path = [(radius, z, half_width), ...] from its root to
    its point (half-width 0). In section a flat diamond: two edges, a ridge `t` proud on the outside and a shallower
    one inside. rows[k] = (tone_a, tone_b) for the stretch above station k. `edge` runs a bar down both edges
    (pass a glow or a pale colour, or None); `line` a thin pale line down the outer ridge."""
    out = Vector((math.cos(ang), math.sin(ang), 0)); tan = Vector((-math.sin(ang), math.cos(ang), 0))
    st = []
    for rad, z, w in path:
        P = out * rad + Vector((0, 0, z))
        st.append((P - tan * w, P + out * (t if w else 0), P + tan * w, P - out * (t * 0.45 if w else 0)))
    for k, (A, B) in enumerate(zip(st, st[1:])):
        ta, tb = rows[k]
        for i in range(4):
            j = (i + 1) % 4
            tris = ((A[i], A[j], B[i]), (A[j], B[j], B[i])) if i % 2 == 0 else ((A[i], A[j], B[j]), (A[i], B[j], B[i]))
            for n, tri in enumerate(tris):
                if (tri[1] - tri[0]).cross(tri[2] - tri[0]).length < 1e-7:
                    continue
                b._add([tuple(v) for v in tri], [(0, 1, 2)], ta if n == 0 else tb, smooth=False)
    if edge is not None:
        for side in (0, 2):
            b.tube([s_[side] for s_ in st], [edge_r] * (len(st) - 1) + [0.0], edge, 4)
    if line is not None:
        b.tube([s_[1] + out * 0.004 for s_ in st], [0.011] * (len(st) - 1) + [0.0], line, 3)

def bloombat_v1_bud():
    """A flower bud opening: five outer petals flaring out at their tips round a tighter inner bud, green sepals
    at the foot, a glowing gold point at the heart. Petals step from deep magenta at the root to pale pink at the
    tip; the inner bud's edges glow gold, the outer petals are edged pale."""
    b = Bat("Bloombat")
    # set for the game: deeper than looks right in Blender
    P0 = mat("L_Bloom0", (0.26, 0.008, 0.10), rough=0.4)
    P1 = mat("L_Bloom1", (0.66, 0.03, 0.27), rough=0.4)
    P2 = mat("L_Bloom2", (1.0, 0.16, 0.46), rough=0.35)
    P3 = mat("L_Bloom3", (1.0, 0.48, 0.70), rough=0.35)
    P4 = mat("L_Bloom4", (1.0, 0.82, 0.90), rough=0.3)
    WH = mat("L_BloomWhite", (1.0, 0.95, 0.97), rough=0.3)
    LINE = mat("L_BloomLine", (1.0, 0.93, 0.96), rough=0.5)
    GLOW = mat("L_BloomGlow", (1.0, 0.80, 0.22), emit=0.9)
    L0 = mat("L_Leaf0", (0.008, 0.085, 0.018), rough=0.5)
    L1 = mat("L_Leaf1", (0.03, 0.30, 0.05), rough=0.5)
    L2 = mat("L_Leaf2", (0.20, 0.68, 0.16), rough=0.45)
    LL = mat("L_LeafLine", (0.80, 1.0, 0.70), rough=0.5)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    _cut_tassel(b, G1, P2, P1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G1, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, L1, L0, 0.10, 1.30, n=9, r=0.116)
    # the stem's knuckle: a cut green collar, lined
    b.lathe([(0.14, 1.28), (0.225, 1.34), (0.225, 1.46), (0.16, 1.54)], L0, 5, flat=True)
    for z in (1.34, 1.46):
        b.lathe([(0.223, z - 0.013), (0.243, z), (0.223, z + 0.013)], LL, 5, flat=True)
    # the bud's body, so nothing shows through between the petals
    b.lathe([(0.13, 1.52), (0.30, 2.30), (0.31, 3.40), (0.17, 4.25), (0.0, 4.50)], P0, 5, flat=True, spin=math.pi / 5)
    # five sepals at the foot
    for k in range(5):
        _petal(b, 2 * math.pi * k / 5 + math.pi / 5, [(0.16, 1.50, 0.09), (0.36, 1.74, 0.14), (0.50, 2.06, 0.10), (0.60, 2.30, 0.0)], 0.05, [(L0, L1), (L1, L2), (L2, L2)], None, LL)
    # five outer petals: full in the middle, flaring out at the tip
    for k in range(5):
        _petal(b, 2 * math.pi * k / 5, [(0.15, 1.64, 0.10), (0.42, 2.12, 0.25), (0.54, 2.80, 0.29), (0.52, 3.40, 0.22), (0.66, 3.90, 0.0)], 0.07,
               [(P0, P1), (P1, P2), (P2, P3), (P3, P4)], LINE, LINE, edge_r=0.014)
    # five inner petals, between them, closing to a bud; their edges glow
    for k in range(5):
        _petal(b, 2 * math.pi * k / 5 + math.pi / 5, [(0.12, 1.95, 0.10), (0.33, 2.66, 0.20), (0.37, 3.44, 0.21), (0.27, 4.10, 0.15), (0.13, 4.66, 0.0)], 0.06,
               [(P1, P2), (P2, P3), (P3, P4), (P4, WH)], GLOW, LINE, edge_r=0.02)
    # the heart: a glowing cut point rising out of the bud
    b.lathe([(0.0, 4.20), (0.13, 4.40), (0.0, 5.00)], GLOW, 5, flat=True)
    return b.build()

def _sakura(b, c, n, r, m_a, m_b, m_under, m_core, turn=0.0):
    """A cut cherry blossom lying on a surface at c, facing along n: five petals in two pinks, each with a notch
    cut at its tip and sitting on a slightly larger deep-rose petal (the drawn outline),
    a cut gem at the centre."""
    n = Vector(n).normalized()
    yy = (Vector((0, 0, 1)) - n * n.z)
    yy = yy.normalized() if yy.length > 1e-4 else Vector((1, 0, 0))
    xx = yy.cross(n).normalized()
    F = Matrix.Translation(Vector(c)) @ Matrix((xx, yy, n)).transposed().to_4x4() @ Matrix.Rotation(turn, 4, "Z")
    for k in range(5):
        P = F @ Matrix.Rotation(2 * math.pi * k / 5, 4, "Z") @ Matrix.Translation((0, r * 0.55, 0))
        b.lathe([(r * 0.57, 0.0), (r * 0.50, 0.012)], m_under, 4, P @ Matrix.Diagonal((0.86, 1.0, 1.0, 1.0)), flat=True)
        b.lathe([(r * 0.50, 0.012), (0, 0.012 + r * 0.24)], m_a if k % 2 == 0 else m_b, 4, P @ Matrix.Diagonal((0.84, 1.0, 1.0, 1.0)), flat=True)
        # the notch at the petal's tip: a small deep-rose wedge laid on it
        b._add([(-r * 0.085, r * 0.53, 0.02), (r * 0.085, r * 0.53, 0.02), (0, r * 0.30, 0.022 + r * 0.10)], [(0, 1, 2)], m_under, P, smooth=False)
    b.lathe([(r * 0.24, 0.02), (0, 0.02 + r * 0.42)], m_core, 5, F, flat=True)

def bloombat():
    """A pale cherry-wood bat wound with two blossom branches and crowned with sakura: cut wood in stepped warm
    tones, two dark branches spiralling up opposite sides with a glowing pink seam beside each, notched sakura
    flowers along them, glowing buds between, and a cluster of blossoms breaking out round the top."""
    b = Bat("Bloombat")
    rnd = random.Random(31)
    # bright on purpose (the first wooden take was a large dark-brown area); still a step deeper than Blender wants, for the game
    W1 = mat("L_Wood1", (0.34, 0.15, 0.075), rough=0.6)
    W2 = mat("L_Wood2", (0.62, 0.35, 0.18), rough=0.6)
    W3 = mat("L_Wood3", (0.92, 0.66, 0.40), rough=0.55)
    BARK = mat("L_Bark", (0.050, 0.016, 0.020), rough=0.6)
    P1 = mat("L_Sakura1", (0.80, 0.05, 0.30), rough=0.4)
    P3 = mat("L_Sakura3", (1.0, 0.46, 0.68), rough=0.35)
    P4 = mat("L_Sakura4", (1.0, 0.84, 0.91), rough=0.3)
    HEART = mat("L_SakuraHeart", (1.0, 0.82, 0.18), rough=0.35)
    GLOW = mat("L_BloomGlow", (1.0, 0.42, 0.70), emit=0.9)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    R1 = mat("L_WrapRose1", (0.90, 0.20, 0.42), rough=0.6)
    R2 = mat("L_WrapRose2", (0.58, 0.07, 0.24), rough=0.6)
    _cut_tassel(b, G1, P3, P1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G1, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, R1, R2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], G1, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 8, flat=True, spin=math.pi / 8)
    # the bat: cut wood, widening to the top
    head = [(0.17, 1.46), (0.21, 1.95), (0.29, 2.60), (0.38, 3.30), (0.44, 3.95), (0.45, 4.44), (0.36, 4.76), (0, 4.88)]
    _cut_head(b, head, [W2, W1, W3], 8, rnd, jitter=0.03)
    # two branches winding up opposite sides, thinning as they climb, a glowing seam beside each
    z0, z1, turns = 1.66, 4.30, 1.25
    N = 20
    zs = [z0 + (z1 - z0) * i / N for i in range(N + 1)]
    flowers = (((2.10, 0.50, 0.24, 0.2), (2.80, -0.42, 0.29, 0.9), (3.50, 0.38, 0.32, 0.5), (4.10, -0.30, 0.30, 1.3)),
               ((2.40, -0.48, 0.25, 0.6), (3.12, 0.42, 0.30, 0.1), (3.82, -0.36, 0.31, 1.0)))
    buds = ((2.46, -0.16), (3.16, 0.16), (3.82, -0.14)), ((2.04, 0.16), (2.78, -0.14), (3.48, 0.14))
    for br, a0 in enumerate((0.6, 0.6 + math.pi)):
        def at(z, da=0.0, out=0.03):
            return _around(head, z, a0 + 2 * math.pi * turns * (z - z0) / (z1 - z0) + da, out)
        def nrm(z, da=0.0):
            return _normal(head, z, a0 + 2 * math.pi * turns * (z - z0) / (z1 - z0) + da)
        b.tube([at(z) for z in zs], [0.05 - 0.026 * i / N for i in range(N + 1)], BARK, 5)
        b.tube([at(z, 0.13, 0.012) for z in zs], [0.016] * N + [0.0], GLOW, 3)
        for z, da, r, turn in flowers[br]:
            c = at(z, da, 0.035)
            b.tube([at(z, 0.0, 0.03), at(z, da * 0.5, 0.045), c], [0.026, 0.02, 0.016], BARK, 4)
            _sakura(b, c, nrm(z, da), r, P4, P3, P1, HEART, turn)
        for z, da in buds[br]:
            c = at(z, da, 0.04); n = nrm(z, da)
            M = Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference((n + Vector((0, 0, 0.9))).normalized()).to_matrix().to_4x4()
            b.lathe([(0.0, -0.02), (0.055, 0.05), (0, 0.19)], GLOW, 4, M, flat=True)
    # the crown: blossoms breaking out round the top and one on the cap
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.9
        out = Vector((math.cos(a), math.sin(a), 0))
        _sakura(b, out * 0.40 + Vector((0, 0, 4.66)), out + Vector((0, 0, 0.75)), 0.31, P4, P3, P1, HEART, 0.3 * k)
    _sakura(b, (0.0, 0.0, 4.90), (0.05, 0, 1), 0.30, P3, P4, P1, HEART, 0.4)
    return b.build()

# ================================================================ 9. Orbitbat, the planet (Nov 12). Voidspike was cut the same day
# (a third dark purple launcher, nothing the roster lacked): the roster is eleven.
def orbitbat():
    """A cut ringed planet held in three gold claws: a banded gas giant in cream, peach and rust, a tilted ring
    in two teals with a glowing rim, one small glowing moon riding the ring."""
    b = Bat("Orbitbat")
    # set for the game: deeper than looks right in Blender
    A = mat("L_Planet1", (0.95, 0.76, 0.48), rough=0.4)
    B = mat("L_Planet2", (0.95, 0.48, 0.20), rough=0.4)
    C = mat("L_Planet3", (0.72, 0.26, 0.075), rough=0.4)
    D = mat("L_Planet4", (0.34, 0.085, 0.03), rough=0.45)
    T1 = mat("L_Ring1", (0.05, 0.50, 0.55), rough=0.4)
    T2 = mat("L_Ring2", (0.015, 0.22, 0.30), rough=0.4)
    LINE = mat("L_OrbitLine", (0.86, 1.0, 1.0), rough=0.5)
    GLOW = mat("L_OrbitGlow", (0.30, 0.92, 1.0), emit=0.9)
    N1 = mat("L_Space1", (0.006, 0.020, 0.050), rough=0.45)
    N2 = mat("L_Space2", (0.02, 0.07, 0.15), rough=0.45)
    G1 = mat("L_Gold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_Gold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    W1 = mat("L_WrapOrbit1", (0.04, 0.34, 0.40), rough=0.6)
    W2 = mat("L_WrapOrbit2", (0.015, 0.16, 0.22), rough=0.6)
    _cut_tassel(b, G1, B, C)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G1, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], G2, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 6, flat=True, spin=math.pi / 6)
    # the neck: a cut dark shaft with a gold band, opening into the claws
    b.lathe([(0.15, 1.43), (0.12, 1.75), (0.12, 2.85), (0.20, 3.30), (0.0, 3.36)], N1, 6, flat=True, facet=True)
    b.lathe([(0.125, 2.22), (0.165, 2.26), (0.165, 2.38), (0.125, 2.42)], G1, 6, flat=True)
    for z in (2.26, 2.38):
        b.lathe([(0.163, z - 0.012), (0.18, z), (0.163, z + 0.012)], GL, 6, flat=True)
    zc, R = 4.18, 0.68
    for k in range(3):
        _petal(b, 2 * math.pi * k / 3 + math.pi / 3, [(0.12, 3.12, 0.08), (0.36, 3.36, 0.11), (0.55, 3.62, 0.09), (0.63, 3.86, 0.0)], 0.05, [(G2, G1), (G1, G2), (G1, GL)], None, GL)
    # the planet: cut in bands
    lats = [-74, -50, -26, 0, 26, 50, 74]
    st = [(0, 0, zc + R * math.sin(math.radians(l)), R * math.cos(math.radians(l))) for l in lats]
    _flame(b, st, Vector((0, 0, zc + R)), [(C, C), (B, B), (D, D), (A, A), (B, B), (A, A), (C, C)], segs=8)      # one tone a band, so it reads as belts
    b.lathe([(0.0, zc - R), (st[0][3], st[0][2])], D, 8, flat=True)
    # the ring: tilted, two bands, a glowing bar round its rim and a pale line round its inside; a moon riding it
    tilt = Matrix.Rotation(0.62, 4, "Y") @ Matrix.Rotation(0.18, 4, "X")       # well off square to the shaft (or it reads as a hat brim), its low side between two claws
    M = Matrix.Translation((0, 0, zc)) @ tilt
    b.lathe([(0.80, -0.018), (0.88, -0.024), (0.88, 0.024), (0.80, 0.018)], T2, 12, M, flat=True)
    b.lathe([(0.88, -0.024), (1.0, -0.03), (1.0, 0.03), (0.88, 0.024)], T1, 12, M, flat=True)
    for rad, rr, m, sg in ((1.0, 0.03, GLOW, 4), (0.80, 0.012, LINE, 3)):
        loop = [(M @ Vector((math.cos(2 * math.pi * i / 12) * rad, math.sin(2 * math.pi * i / 12) * rad, 0.0, 1))).xyz for i in range(14)]
        b.tube(loop, [rr] * len(loop), m, sg)
    moon = (M @ Vector((math.cos(2.3) * 0.94, math.sin(2.3) * 0.94, 0.0, 1))).xyz
    b.ball(tuple(moon), 0.14, GLOW, seg=(6, 4), flat=True)
    return b.build()

# ================================================================ Sugarbat, the lollipop (Nov 12)
def sugarbat():
    """A swirl lollipop: a thick cut disc of twelve candy wedges swirling out from its centre in six colours, each
    wedge a light and a deep facet, a glowing rim right round it and a glowing gem at the centre of both faces.
    A white stick with a pink stripe winding up it, a wrapper bow at the neck, a candy-cane grip. The only
    many-coloured launcher."""
    b = Bat("Sugarbat")
    candy = [((1.0, 0.28, 0.54), (0.84, 0.08, 0.34)), ((1.0, 0.80, 0.18), (0.95, 0.56, 0.04)), ((0.32, 0.94, 0.68), (0.07, 0.66, 0.44)),
             ((0.32, 0.68, 1.0), (0.09, 0.40, 0.90)), ((0.70, 0.50, 1.0), (0.44, 0.24, 0.90)), ((1.0, 0.52, 0.18), (0.92, 0.32, 0.04))]
    C = [(mat("L_Candy%dA" % i, a, rough=0.3), mat("L_Candy%dB" % i, d, rough=0.3)) for i, (a, d) in enumerate(candy)]
    WH = mat("L_SugarWhite", (0.96, 0.95, 0.98), rough=0.35)
    PK = mat("L_SugarPink", (1.0, 0.28, 0.54), rough=0.4)
    MINT = mat("L_SugarMint", (0.32, 0.94, 0.68), rough=0.4)
    MINT2 = mat("L_SugarMint2", (0.07, 0.66, 0.44), rough=0.4)
    GLOW = mat("L_SugarGlow", (1.0, 0.74, 0.90), emit=0.9)
    _cut_tassel(b, WH, MINT, MINT2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], WH, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], PK, 6, flat=True)
    _cut_grip(b, PK, WH, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], WH, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], PK, 6, flat=True, spin=math.pi / 6)
    # the stick: white, a pink stripe winding up it
    b.lathe([(0.12, 1.43), (0.105, 1.60), (0.105, 3.16)], WH, 6, flat=True)
    N = 18
    b.tube([Vector((math.cos(0.4 + 2 * math.pi * 2.2 * i / N) * 0.108, math.sin(0.4 + 2 * math.pi * 2.2 * i / N) * 0.108, 1.90 + 1.20 * i / N)) for i in range(N + 1)], [0.03] * (N + 1), PK, 4)
    # the wrapper bow at the neck: two cut wings and a knot
    for sx in (1, -1):
        M = Matrix.Translation((sx * 0.06, 0, 1.72)) @ Matrix.Rotation(sx * math.pi / 2, 4, "Y") @ Matrix.Diagonal((1.0, 0.42, 1.0, 1.0))
        b.lathe([(0.05, 0.0), (0.26, 0.40), (0.0, 0.46)], MINT, 4, M, flat=True, spin=math.pi / 4)
        b.lathe([(0.27, 0.392), (0.30, 0.40), (0.27, 0.408)], WH, 4, M, flat=True, spin=math.pi / 4)
    b.lathe([(0.0, 1.60), (0.14, 1.66), (0.14, 1.78), (0.0, 1.84)], MINT2, 6, flat=True)
    # the lollipop, in the launcher's flat plane
    zc, R, t, K = 3.98, 0.96, 0.20, 12
    def pt(rad, deg, y):
        a = math.radians(deg)
        return Vector((math.cos(a) * rad, y, zc + math.sin(a) * rad))
    rim = [pt(R, k * 360 / K + 46, 0) for k in range(K)]
    for sy in (1, -1):
        Cn = Vector((0, sy * t, zc))
        mid = [pt(R * 0.52, k * 360 / K + 18, sy * t * 0.62) for k in range(K)]
        for k in range(K):
            j = (k + 1) % K
            la, dk = C[k % 6]
            b._add([tuple(Cn), tuple(mid[k]), tuple(mid[j])], [(0, 1, 2)], la, smooth=False)
            b._add([tuple(mid[k]), tuple(rim[k]), tuple(rim[j])], [(0, 1, 2)], dk, smooth=False)
            b._add([tuple(mid[k]), tuple(rim[j]), tuple(mid[j])], [(0, 1, 2)], la, smooth=False)
        # the centre: a glowing cut gem on a white plate
        M = Matrix.Translation((0, sy * (t - 0.04), zc)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X")
        b.lathe([(0.20, 0.0), (0.20, 0.05), (0.16, 0.06)], WH, 6, M, flat=True)
        b.lathe([(0.15, 0.04), (0.09, 0.11), (0, 0.14)], GLOW, 6, M, flat=True)
    # the rim: a glowing bar right round the disc
    b.tube(rim + [rim[0], rim[1]], [0.034] * (K + 2), GLOW, 4)
    return b.build()

# ================================================================ Bat remodels (Nov 12)
# The co-founders' read: a launcher has to make sense as a bat hitting an orb. A bare flame and three thin tines
# don't: there is nothing to hit with. So both get a solid striking head, and keep their idea on top of it.
def emberclub_v4_club():
    """A burning club: a solid cut head, widening to the top, that is itself a coal (charred black at the foot,
    stepping through deep red and orange to yellow-hot at the crown), four glowing seams and four pale lines
    running up it, lava gems round the charred foot, one short flame standing on the crown. (The second take was
    a bare flame in a cup: nothing to bat with. Kept as emberclub_v3_flame.)"""
    b = Bat("Emberclub")
    C1 = mat("L_Char1", (0.010, 0.007, 0.008), rough=0.6)
    C2 = mat("L_Char2", (0.030, 0.018, 0.018), rough=0.6)
    C3 = mat("L_Char3", (0.11, 0.040, 0.030), rough=0.55)
    LINE = mat("L_EmberLine", (1.0, 0.72, 0.36), rough=0.5)
    K1 = mat("L_Flame0b", (0.16, 0.012, 0.008), rough=0.5)
    FL = mat("L_FlameLine", (1.0, 0.90, 0.60), rough=0.5)
    BR = mat("L_EmberBrass", (1.0, 0.56, 0.10), rough=0.35)
    R1 = mat("L_Flame1", (0.62, 0.03, 0.015), rough=0.45)
    R2 = mat("L_Flame2", (0.92, 0.10, 0.02), rough=0.45)
    O1 = mat("L_Flame3", (1.0, 0.27, 0.02), rough=0.45)
    O2 = mat("L_Flame4", (1.0, 0.45, 0.04), rough=0.45)
    Y1 = mat("L_Flame5", (1.0, 0.64, 0.07), rough=0.45)
    GLOW = mat("L_FlameGlow", (1.0, 0.80, 0.18), emit=0.9)
    RED = mat("L_WrapRed", (0.50, 0.06, 0.04), rough=0.6)
    RED2 = mat("L_WrapRed2", (0.30, 0.03, 0.03), rough=0.6)
    _cut_tassel(b, C2, R2, R1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], C2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, RED, RED2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], C2, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], LINE, 6, flat=True, spin=math.pi / 6)
    # the club: eight-sided, every other ring turned half a step, hottest at the top
    club = [(0, 0, 1.44, 0.17), (0, 0, 1.92, 0.27), (0, 0, 2.42, 0.38), (0, 0, 2.96, 0.47), (0, 0, 3.50, 0.54), (0, 0, 4.02, 0.57), (0, 0, 4.42, 0.50)]
    top = Vector((0, 0, 4.58))
    rings = _flame(b, club, top, [(C1, C2), (C2, C3), (K1, R1), (R1, R2), (R2, O1), (O1, O2), (O2, Y1)], segs=8)
    _flame_lines(b, club, rings, top, (0, 2, 4, 6), GLOW, 0.028)
    _flame_lines(b, club, rings, top, (1, 3, 5, 7), FL, 0.012)
    # round the charred foot: four cut lava gems on pale plates, a brass stud between each pair
    foot = [(0.27, 1.92), (0.38, 2.42)]
    for i in range(8):
        a0 = 2 * math.pi * i / 8 + math.pi / 8
        gem = i % 2 == 0
        z = 2.16 if gem else 2.22
        c = _around(foot, z, a0, -0.02); n = _normal(foot, z, a0)
        yy = (Vector((0, 0, 1)) - n * n.z).normalized(); xx = yy.cross(n).normalized()
        M = Matrix.Translation(c) @ Matrix((xx, yy, n)).transposed().to_4x4()
        if gem:
            b.lathe([(0.13, 0.0), (0.13, 0.04), (0.10, 0.05)], LINE, 4, M @ Matrix.Diagonal((1.0, 1.5, 1.0, 1.0)), flat=True)
            b.lathe([(0.095, 0.03), (0, 0.11)], GLOW, 4, M @ Matrix.Diagonal((1.0, 1.5, 1.0, 1.0)), flat=True)
        else:
            b.lathe([(0.05, 0.02), (0, 0.07)], BR, 4, M @ Matrix.Diagonal((1.0, 1.5, 1.0, 1.0)), flat=True)
    # one short flame on the crown
    crest = [(0.0, 0, 4.50, 0.21), (0.04, 0, 4.70, 0.17), (0.02, 0, 4.86, 0.09)]
    ctip = Vector((-0.07, 0, 5.02))
    cr = _flame(b, crest, ctip, [(O2, Y1), (Y1, Y1), (Y1, Y1)], segs=6)
    _flame_lines(b, crest, cr, ctip, (0, 2, 4), GLOW, 0.022)
    return b.build()

def tidepike_v3_paddle():
    """A sea god's paddle: a broad cut blade (the face that bats the orb) crowned with the trident's three
    spearheads, the centre one tallest, standing in a gold guard set with a pearl on a coral plate. The blade
    steps from deep green at the root through sea green to foam white at the points; its edges glow green, a pale
    line runs down its ridge. (The second take was three thin tines: nothing to bat with. Kept as tidepike_v2_trident.)"""
    b = Bat("Tidepike")
    T0 = mat("L_Tide0", (0.002, 0.045, 0.018), rough=0.4)
    T1 = mat("L_Tide1", (0.005, 0.16, 0.06), rough=0.4)
    T2 = mat("L_Tide2", (0.015, 0.40, 0.16), rough=0.35)
    T3 = mat("L_Tide3", (0.08, 0.72, 0.32), rough=0.35)
    T4 = mat("L_Tide4", (0.40, 0.94, 0.56), rough=0.3)
    WH = mat("L_Foam", (0.84, 1.0, 0.88), rough=0.3)
    LINE = mat("L_TideLine", (0.90, 1.0, 0.90), rough=0.5)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    CORAL = mat("L_Coral", (1.0, 0.30, 0.22), rough=0.45)
    CORAL2 = mat("L_Coral2", (0.78, 0.13, 0.10), rough=0.45)
    GLOW = mat("L_TideGlow", (0.20, 1.0, 0.48), emit=0.9)
    ST1 = mat("L_TideGold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    ST2 = mat("L_TideGold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    W1 = mat("L_WrapSea1", (0.02, 0.30, 0.16), rough=0.6)
    W2 = mat("L_WrapSea2", (0.008, 0.15, 0.08), rough=0.6)
    _cut_tassel(b, ST2, CORAL, CORAL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], ST2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    # the guard: a cut gold block, wide across the blade and thin through it, lined at its rim
    b.lathe([(0.14, 1.28), (0.40, 1.40), (0.52, 1.62), (0.42, 1.84), (0.0, 1.90)], ST1, 6, sx=1.0, sy=0.52, flat=True)
    b.lathe([(0.515, 1.604), (0.55, 1.62), (0.515, 1.636)], GL, 6, sx=1.0, sy=0.52, flat=True)
    b.lathe([(0.395, 1.386), (0.425, 1.40), (0.395, 1.414)], GL, 6, sx=1.0, sy=0.52, flat=True)
    for sy in (1, -1):
        M = Matrix.Translation((0, sy * 0.225, 1.62)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X")
        b.lathe([(0.135, 0.0), (0.135, 0.03), (0.105, 0.04)], CORAL, 6, M, flat=True)
        b.lathe([(0.10, 0.02), (0.07, 0.075), (0, 0.10)], GLOW, 6, M, flat=True)
        for sx in (1, -1):
            b.lathe([(0.04, 0.0), (0, 0.05)], CORAL, 4, Matrix.Translation((sx * 0.27, sy * 0.17, 1.62)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X"), flat=True)
    # the blade: broad and thick, widening from the guard, square across the top where the spearheads stand
    t = 0.17
    blade = [(0.0, 1.80, 0.22), (0.0, 2.30, 0.50), (0.0, 3.00, 0.60), (0.0, 3.70, 0.62), (0.0, 4.02, 0.58)]
    _prong(b, blade, t, [(T0, T1), (T1, T2), (T2, T3), (T3, T4)], GLOW, LINE)
    x, z, w = blade[-1]
    b._add([(x - w, 0, z), (x, t, z), (x + w, 0, z), (x, -t, z)], [(0, 1, 2, 3)], T4, smooth=False)      # the blade's top
    # the trident on top: three spearheads, the centre one tallest
    _prong(b, [(0.0, 3.96, 0.10), (0.0, 4.20, 0.10), (0.0, 4.26, 0.31), (0.0, 4.62, 0.15), (0.0, 5.00, 0.0)], 0.10, [(T3, T4), (T3, T4), (T4, WH), (WH, WH)], GLOW, LINE, edge_r=0.022)
    for sx in (1, -1):
        _prong(b, [(sx * 0.40, 3.96, 0.08), (sx * 0.40, 4.08, 0.08), (sx * 0.40, 4.13, 0.21), (sx * 0.40, 4.38, 0.10), (sx * 0.40, 4.62, 0.0)], 0.075, [(T3, T4), (T3, T4), (T4, WH), (WH, WH)], GLOW, LINE, edge_r=0.018)
    return b.build()

# ---------------------------------------------------------------- third takes (Nov 12): the plain club read as a
# misshapen lump with nothing to it, and the green paddle didn't read as water. Both still need a solid head.
def _ribbon(b, pts, t, rows, edge, line, edge_r=0.026):
    """A thick cut band along any path in the launcher's flat plane (it can curl right over, unlike _prong):
    pts = [(x, z, half_width), ...], half-widths measured square to the path, a diamond in section (`t` proud at
    the ridge), a point where the half-width is 0. rows[k] = (tone_a, tone_b) for the stretch above station k.
    The two edges glow; a pale line runs down each ridge."""
    P = [Vector((x, 0, z)) for x, z, _ in pts]
    st = []
    for k, (x, z, w) in enumerate(pts):
        tan = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        nrm = Vector((tan.z, 0, -tan.x))
        st.append((P[k] - nrm * w, P[k] + Vector((0, t if w else 0, 0)), P[k] + nrm * w, P[k] - Vector((0, t if w else 0, 0))))
    for k, (A, B) in enumerate(zip(st, st[1:])):
        ta, tb = rows[k]
        for i in range(4):
            j = (i + 1) % 4
            tris = ((A[i], A[j], B[i]), (A[j], B[j], B[i])) if i % 2 == 0 else ((A[i], A[j], B[j]), (A[i], B[j], B[i]))
            for n, tri in enumerate(tris):
                if (tri[1] - tri[0]).cross(tri[2] - tri[0]).length < 1e-7:
                    continue
                b._add([tuple(v) for v in tri], [(0, 1, 2)], ta if n == 0 else tb, smooth=False)
    if edge is not None:
        for side in (0, 2):
            b.tube([s_[side] for s_ in st], [edge_r] * (len(st) - 1) + [0.0], edge, 4)
    if line is not None:
        for side, sy in ((1, 1), (3, -1)):
            b.tube([s_[side] + Vector((0, sy * 0.004, 0)) for s_ in st], [0.012] * (len(st) - 1) + [0.0], line, 3)

def emberclub_v5_cage():
    """An ember in an iron cage: a cut glowing coal (deep red at its ends, orange and yellow round its middle,
    glowing seams up it) held inside six black iron bars that bulge round it and flare out at the top as a crown
    of claws, two iron hoops binding them, and a flame breaking out through the crown. The cage is the head you
    bat with; the fire is inside it and on top of it."""
    b = Bat("Emberclub")
    C1 = mat("L_Char1", (0.010, 0.007, 0.008), rough=0.6)
    C2 = mat("L_Char2", (0.030, 0.018, 0.018), rough=0.6)
    C3 = mat("L_Char3", (0.11, 0.040, 0.030), rough=0.55)
    LINE = mat("L_EmberLine", (1.0, 0.72, 0.36), rough=0.5)
    FL = mat("L_FlameLine", (1.0, 0.90, 0.60), rough=0.5)
    BR = mat("L_EmberBrass", (1.0, 0.56, 0.10), rough=0.35)
    R1 = mat("L_Flame1", (0.62, 0.03, 0.015), rough=0.45)
    R2 = mat("L_Flame2", (0.92, 0.10, 0.02), rough=0.45)
    O1 = mat("L_Flame3", (1.0, 0.27, 0.02), rough=0.45)
    O2 = mat("L_Flame4", (1.0, 0.45, 0.04), rough=0.45)
    Y1 = mat("L_Flame5", (1.0, 0.64, 0.07), rough=0.45)
    GLOW = mat("L_FlameGlow", (1.0, 0.80, 0.18), emit=0.9)
    RED = mat("L_WrapRed", (0.50, 0.06, 0.04), rough=0.6)
    RED2 = mat("L_WrapRed2", (0.30, 0.03, 0.03), rough=0.6)
    _cut_tassel(b, C2, R2, R1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], C2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, RED, RED2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.40), (0.17, 1.45)], C2, 6, flat=True, spin=math.pi / 6)
    for z in (1.32, 1.40):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], LINE, 6, flat=True, spin=math.pi / 6)
    # the cage's foot: a cut iron cup the bars spring from
    b.lathe([(0.16, 1.43), (0.30, 1.58), (0.34, 1.84), (0.20, 2.02), (0.0, 2.04)], C1, 6, flat=True)
    b.lathe([(0.335, 1.826), (0.362, 1.84), (0.335, 1.854)], LINE, 6, flat=True)
    # the ember: an eight-sided cut coal, hottest round its middle
    coal = [(0, 0, 2.02, 0.13), (0, 0, 2.40, 0.36), (0, 0, 2.92, 0.45), (0, 0, 3.44, 0.37), (0, 0, 3.80, 0.20)]
    ctop = Vector((0, 0, 3.90))
    rings = _flame(b, coal, ctop, [(R1, R2), (O1, O2), (Y1, O2), (O1, R2), (R2, R1)], segs=8)
    _flame_lines(b, coal, rings, ctop, (0, 2, 4, 6), GLOW, 0.026)
    # six iron bars round it, each lined down its back, flaring out at the top as a crown of claws
    for k in range(6):
        _petal(b, 2 * math.pi * k / 6, [(0.22, 1.72, 0.075), (0.52, 2.30, 0.09), (0.62, 2.92, 0.095), (0.54, 3.56, 0.09), (0.36, 4.00, 0.075), (0.50, 4.36, 0.0)], 0.055,
               [(C1, C2), (C2, C3), (C1, C2), (C2, C3), (C3, C2)], None, LINE)
    # two iron hoops binding the bars, a brass rivet where each bar crosses
    for z, R in ((2.30, 0.535), (3.56, 0.555)):
        b.torus((0, 0, z), R, 0.05, C2, normal=(0, 0, 1), segs=(12, 4), flat=True)
        for k in range(6):
            a = 2 * math.pi * k / 6
            out = Vector((math.cos(a), math.sin(a), 0))
            M = Matrix.Translation(out * (R + 0.045) + Vector((0, 0, z))) @ Vector((0, 0, 1)).rotation_difference(out).to_matrix().to_4x4()
            b.lathe([(0.045, 0.0), (0, 0.055)], BR, 4, M, flat=True)
    # the flame breaking out through the crown
    flame = [(0.0, 0, 3.80, 0.19), (0.04, 0, 4.10, 0.27), (0.09, 0, 4.42, 0.21), (0.04, 0, 4.72, 0.11)]
    ftip = Vector((-0.10, 0, 5.02))
    fr = _flame(b, flame, ftip, [(R2, O1), (O1, O2), (O2, Y1), (Y1, Y1)], segs=6)
    _flame_lines(b, flame, fr, ftip, (0, 2, 4), GLOW, 0.024)
    _flame_lines(b, flame, fr, ftip, (1, 3, 5), FL, 0.011)
    return b.build()

def tidepike_v4_wave():
    """A breaking wave: one thick cut wave rising from the guard and curling right over at the top to a point
    (the pike), a smaller wavelet curling off its back near the foot. Deep ocean blue at the root, stepping
    through royal blue and aqua to white foam along the curl; the whole outline glows sea green, a pale line down
    each ridge. Gold guard with a pearl on a coral plate. The body of the wave is the head you bat with."""
    b = Bat("Tidepike")
    # deep and saturated, so it stays apart from Icespire's pale ice; set for the game
    D0 = mat("L_Tide0", (0.003, 0.016, 0.14), rough=0.4)
    D1 = mat("L_Tide1", (0.008, 0.07, 0.42), rough=0.4)
    D2 = mat("L_Tide2", (0.02, 0.22, 0.82), rough=0.35)
    D3 = mat("L_Tide3", (0.10, 0.52, 1.0), rough=0.35)
    D4 = mat("L_Tide4", (0.50, 0.86, 1.0), rough=0.3)
    WH = mat("L_Foam", (0.92, 0.99, 1.0), rough=0.3)
    LINE = mat("L_TideLine", (0.90, 1.0, 1.0), rough=0.5)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    CORAL = mat("L_Coral", (1.0, 0.30, 0.22), rough=0.45)
    CORAL2 = mat("L_Coral2", (0.78, 0.13, 0.10), rough=0.45)
    GLOW = mat("L_TideGlow", (0.20, 1.0, 0.72), emit=0.9)
    ST1 = mat("L_TideGold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    ST2 = mat("L_TideGold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    W1 = mat("L_WrapSea1", (0.02, 0.16, 0.50), rough=0.6)
    W2 = mat("L_WrapSea2", (0.008, 0.07, 0.26), rough=0.6)
    _cut_tassel(b, ST2, CORAL, CORAL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], ST2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.40, 1.40), (0.52, 1.62), (0.42, 1.84), (0.0, 1.90)], ST1, 6, sx=1.0, sy=0.52, flat=True)
    b.lathe([(0.515, 1.604), (0.55, 1.62), (0.515, 1.636)], GL, 6, sx=1.0, sy=0.52, flat=True)
    b.lathe([(0.395, 1.386), (0.425, 1.40), (0.395, 1.414)], GL, 6, sx=1.0, sy=0.52, flat=True)
    for sy in (1, -1):
        M = Matrix.Translation((0, sy * 0.225, 1.62)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X")
        b.lathe([(0.135, 0.0), (0.135, 0.03), (0.105, 0.04)], CORAL, 6, M, flat=True)
        b.lathe([(0.10, 0.02), (0.07, 0.075), (0, 0.10)], GLOW, 6, M, flat=True)
        for sx in (1, -1):
            b.lathe([(0.04, 0.0), (0, 0.05)], CORAL, 4, Matrix.Translation((sx * 0.27, sy * 0.17, 1.62)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X"), flat=True)
    # the wave: up, then right over and down to a point
    wave = [(0.02, 1.80, 0.24), (0.08, 2.42, 0.42), (0.20, 3.10, 0.50), (0.34, 3.72, 0.46), (0.36, 4.24, 0.38), (0.16, 4.60, 0.29), (-0.20, 4.72, 0.21), (-0.52, 4.56, 0.13), (-0.68, 4.22, 0.0)]
    _ribbon(b, wave, 0.20, [(D0, D1), (D1, D2), (D2, D3), (D2, D3), (D3, D4), (D4, WH), (WH, D4), (WH, WH)], GLOW, LINE)
    # a wavelet curling off its back near the foot
    _ribbon(b, [(-0.16, 2.20, 0.17), (-0.40, 2.62, 0.17), (-0.60, 3.04, 0.13), (-0.56, 3.38, 0.08), (-0.38, 3.50, 0.0)], 0.10,
            [(D1, D2), (D2, D3), (D3, D4), (D4, WH)], GLOW, LINE, edge_r=0.018)
    return b.build()

# ---------------------------------------------------------------- element clubs (Nov 12): the developer's rule for the
# launchers that have to read as bats. One shared club silhouette (Bloombat's), made of the element's own material,
# with the element wound round it and breaking out of the top, the way the sakura branch wraps Bloombat.
CLUB = [(0.17, 1.46), (0.21, 1.95), (0.29, 2.55), (0.38, 3.20), (0.44, 3.80), (0.45, 4.22), (0.36, 4.50), (0, 4.60)]

def _wind(z, a0, turns=1.5, z0=1.66, z1=4.20, da=0.0, out=0.03):
    """A point on the spiral that winds up the shared club, and the club's outward normal there."""
    a = a0 + 2 * math.pi * turns * (z - z0) / (z1 - z0) + da
    return _around(CLUB, z, a, out), _normal(CLUB, z, a)

def _lick(b, c, n, size, rows, glow, lean=0.6):
    """A small cut flame standing on a surface at c (normal n), leaning out and up; two glowing edges."""
    n = Vector(n); n.z = 0; n.normalize()
    up = Vector((0, 0, 1))
    P = [Vector(c), Vector(c) + (n * lean + up) * size * 0.34, Vector(c) + (n * lean * 1.5 + up * 2.0) * size * 0.34]
    tip = Vector(c) + (n * lean * 1.2 + up * 3.1) * size * 0.34
    st = [(P[0].x, P[0].y, P[0].z, size * 0.15), (P[1].x, P[1].y, P[1].z, size * 0.19), (P[2].x, P[2].y, P[2].z, size * 0.10)]
    rings = _flame(b, st, tip, rows, segs=5)
    _flame_lines(b, st, rings, tip, (0, 2), glow, 0.015)

def emberclub_v6_vein():
    """A club of charred basalt wound with fire: a lava vein spirals up it, cut flames stand along the vein the
    way blossoms stand on Bloombat's branch, and a crown of flames breaks out of the top. Reds set deep, so the
    game's daylight leaves it fire and not gold (the caged take came out yellow there)."""
    b = Bat("Emberclub")
    rnd = random.Random(43)
    C1 = mat("L_Char1", (0.010, 0.007, 0.008), rough=0.6)
    C2 = mat("L_Char2", (0.030, 0.018, 0.018), rough=0.6)
    C3 = mat("L_Char3", (0.15, 0.022, 0.012), rough=0.55)
    LINE = mat("L_EmberLine", (1.0, 0.62, 0.30), rough=0.5)
    R1 = mat("L_Fire1", (0.42, 0.012, 0.008), rough=0.45)
    R2 = mat("L_Fire2", (0.78, 0.045, 0.010), rough=0.45)
    O1 = mat("L_Fire3", (1.0, 0.15, 0.010), rough=0.45)
    O2 = mat("L_Fire4", (1.0, 0.30, 0.02), rough=0.45)
    Y1 = mat("L_Fire5", (1.0, 0.52, 0.05), rough=0.45)
    GLOW = mat("L_FireGlow", (1.0, 0.42, 0.05), emit=0.9)
    RED = mat("L_WrapRed", (0.50, 0.06, 0.04), rough=0.6)
    RED2 = mat("L_WrapRed2", (0.30, 0.03, 0.03), rough=0.6)
    _cut_tassel(b, C2, R2, R1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], C2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, RED, RED2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], C2, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], LINE, 8, flat=True, spin=math.pi / 8)
    _cut_head(b, CLUB, [C2, C1, C3], 8, rnd, jitter=0.03)
    # the lava vein: a red-hot band winding up the club, a glowing seam down its middle
    N = 24
    zs = [1.66 + (4.20 - 1.66) * i / N for i in range(N + 1)]
    b.tube([_wind(z, 0.5)[0] for z in zs], [0.075 - 0.02 * i / N for i in range(N + 1)], R2, 4)
    b.tube([_wind(z, 0.5, out=0.085)[0] for z in zs], [0.024] * N + [0.0], GLOW, 3)
    # flames standing along the vein, bigger as they climb
    rows = [(R2, O1), (O1, O2), (O2, Y1)]
    for z, da, size in ((1.98, 0.10, 0.42), (2.44, -0.10, 0.48), (2.90, 0.10, 0.54), (3.36, -0.10, 0.60), (3.80, 0.10, 0.64), (4.16, -0.08, 0.62)):
        c, n = _wind(z, 0.5, da=da, out=0.02)
        _lick(b, c, n, size, rows, GLOW)
    # the crown: three flames round the top and a taller one in the middle
    for k in range(3):
        a = 2 * math.pi * k / 3 + 1.2
        out = Vector((math.cos(a), math.sin(a), 0))
        _lick(b, out * 0.27 + Vector((0, 0, 4.40)), out, 0.52, rows, GLOW, lean=0.5)
    crown = [(0.0, 0, 4.46, 0.20), (0.03, 0, 4.66, 0.19), (0.02, 0, 4.84, 0.10)]
    ctip = Vector((-0.05, 0, 5.02))
    cr = _flame(b, crown, ctip, [(O1, O2), (O2, Y1), (Y1, Y1)], segs=6)
    _flame_lines(b, crown, cr, ctip, (0, 2, 4), GLOW, 0.02)
    return b.build()

def tidepike_v5_crests():
    """A club of deep sea blue wound with a wave: a band of white foam spirals up it, cut wave crests curl off
    the band the way blossoms stand on Bloombat's branch, and a crown of crests breaks round a foam peak at the top."""
    b = Bat("Tidepike")
    rnd = random.Random(47)
    D0 = mat("L_Tide0", (0.003, 0.016, 0.14), rough=0.4)
    D1 = mat("L_Tide1", (0.008, 0.07, 0.42), rough=0.4)
    D2 = mat("L_Tide2", (0.02, 0.22, 0.82), rough=0.35)
    D3 = mat("L_Tide3", (0.10, 0.52, 1.0), rough=0.35)
    D4 = mat("L_Tide4", (0.50, 0.86, 1.0), rough=0.3)
    WH = mat("L_Foam", (0.92, 0.99, 1.0), rough=0.3)
    LINE = mat("L_TideLine", (0.90, 1.0, 1.0), rough=0.5)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    CORAL = mat("L_Coral", (1.0, 0.30, 0.22), rough=0.45)
    CORAL2 = mat("L_Coral2", (0.78, 0.13, 0.10), rough=0.45)
    GLOW = mat("L_TideGlow", (0.20, 1.0, 0.72), emit=0.9)
    G1 = mat("L_TideGold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_TideGold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    W1 = mat("L_WrapSea1", (0.02, 0.16, 0.50), rough=0.6)
    W2 = mat("L_WrapSea2", (0.008, 0.07, 0.26), rough=0.6)
    _cut_tassel(b, G2, CORAL, CORAL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], G1, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 8, flat=True, spin=math.pi / 8)
    _cut_head(b, CLUB, [D1, D0, D2], 8, rnd, jitter=0.03)
    # the foam band winding up the club, a glowing seam beside it
    N = 24
    zs = [1.66 + (4.20 - 1.66) * i / N for i in range(N + 1)]
    b.tube([_wind(z, 2.4)[0] for z in zs], [0.075 - 0.02 * i / N for i in range(N + 1)], WH, 4)
    b.tube([_wind(z, 2.4, da=0.16, out=0.02)[0] for z in zs], [0.02] * N + [0.0], GLOW, 3)
    # wave crests curling off the band: out, then over and down to a point
    rows = [(D2, D3), (D3, D4), (D4, WH)]
    for z, size in ((1.98, 0.90), (2.44, 1.0), (2.90, 1.1), (3.36, 1.2), (3.80, 1.3)):
        a = 2.4 + 2 * math.pi * 1.5 * (z - 1.66) / (4.20 - 1.66)
        R = _R(CLUB, z) + 0.01
        _petal(b, a, [(R, z - 0.02, 0.12 * size), (R + 0.15 * size, z + 0.20 * size, 0.14 * size), (R + 0.31 * size, z + 0.27 * size, 0.11 * size), (R + 0.40 * size, z + 0.13 * size, 0.0)], 0.05,
               rows, GLOW, LINE, edge_r=0.015)
    # the crown: four crests breaking outward round a foam peak
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.7
        _petal(b, a, [(0.30, 4.22, 0.18), (0.46, 4.56, 0.20), (0.66, 4.68, 0.15), (0.78, 4.46, 0.0)], 0.06, rows, GLOW, LINE, edge_r=0.018)
    b.lathe([(0.34, 4.48), (0.22, 4.74), (0.0, 5.02)], D4, 6, flat=True, facet=True)
    b.lathe([(0.10, 4.86), (0.0, 5.04)], WH, 6, flat=True)
    return b.build()

# ---------------------------------------------------------------- element clubs, second pass (Nov 12): the first pass
# put flames and crests on a winding band like Bloombat's blossoms on its branch, so both read as flowers. Each
# element now behaves like itself on the shared club: fire cracks the club open and blazes off the top; water
# sweeps round it in one sheet and breaks over the top as one wave.
CLUB2 = [(0.17, 1.46), (0.22, 1.90), (0.30, 2.40), (0.39, 2.95), (0.45, 3.45), (0.46, 3.85), (0.38, 4.08)]

def emberclub_v7_burning():
    """A burning club. The club itself goes from charred black at the grip to red-hot at the top; jagged
    glowing cracks split it open from the hot end down into the black, forking as they go; and one blaze stands
    on the top, a tall flame with four tongues round it, all rising."""
    b = Bat("Emberclub")
    C1 = mat("L_Char1", (0.010, 0.007, 0.008), rough=0.6)
    C2 = mat("L_Char2", (0.030, 0.018, 0.018), rough=0.6)
    C3 = mat("L_Char3", (0.15, 0.022, 0.012), rough=0.55)
    LINE = mat("L_EmberLine", (1.0, 0.62, 0.30), rough=0.5)
    R1 = mat("L_Fire1", (0.42, 0.012, 0.008), rough=0.45)
    R2 = mat("L_Fire2", (0.78, 0.045, 0.010), rough=0.45)
    O1 = mat("L_Fire3", (1.0, 0.15, 0.010), rough=0.45)
    O2 = mat("L_Fire4", (1.0, 0.30, 0.02), rough=0.45)
    Y1 = mat("L_Fire5", (1.0, 0.52, 0.05), rough=0.45)
    GLOW = mat("L_FireGlow", (1.0, 0.42, 0.05), emit=0.9)
    RED = mat("L_WrapRed", (0.50, 0.06, 0.04), rough=0.6)
    RED2 = mat("L_WrapRed2", (0.30, 0.03, 0.03), rough=0.6)
    _cut_tassel(b, C2, R2, R1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], C2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, RED, RED2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], C2, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], LINE, 8, flat=True, spin=math.pi / 8)
    # the club: black at the grip, hotter band by band to the top
    st = [(0, 0, z, r) for r, z in CLUB2]
    _flame(b, st, Vector((0, 0, 4.16)), [(C1, C2), (C1, C2), (C2, C3), (C3, R1), (R1, R2), (R2, O1), (O1, O2)], segs=8)
    # the cracks: five jagged glowing splits from the hot end down into the black, each with a fork
    for i in range(5):
        a0 = 2 * math.pi * i / 5 + 0.3
        bottom = 2.05 + 0.22 * (i % 3)
        zs = [3.98, 3.62, 3.40, 3.02, 2.82, 2.46, bottom]
        sw = [0.0, 0.16, -0.08, 0.14, -0.10, 0.10, 0.0]
        wd = [0.13, 0.11, 0.10, 0.085, 0.07, 0.05, 0.0]
        b.strip([_around(CLUB2, z, a0 + s_, 0.012) for z, s_ in zip(zs, sw)], [_normal(CLUB2, z, a0 + s_) for z, s_ in zip(zs, sw)], wd, 0.035, GLOW)
        fz, fa = [3.40, 3.18, 3.00], [a0 - 0.08, a0 - 0.34, a0 - 0.30]
        b.strip([_around(CLUB2, z, a, 0.012) for z, a in zip(fz, fa)], [_normal(CLUB2, z, a) for z, a in zip(fz, fa)], [0.07, 0.05, 0.0], 0.035, GLOW)
    # the blaze on the top: one tall flame, four tongues round it, all rising
    rows = [(R2, O1), (O1, O2), (O2, Y1)]
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.6
        out = Vector((math.cos(a), math.sin(a), 0))
        _lick(b, out * 0.24 + Vector((0, 0, 4.00)), out, 0.66 + 0.06 * (k % 2), rows, GLOW, lean=0.30)
    blaze = [(0.0, 0, 4.00, 0.30), (0.05, 0, 4.32, 0.31), (0.10, 0, 4.62, 0.21), (0.05, 0, 4.86, 0.10)]
    btip = Vector((-0.08, 0, 5.02))
    br = _flame(b, blaze, btip, [(R2, O1), (O1, O2), (O2, Y1), (Y1, Y1)], segs=6)
    _flame_lines(b, blaze, br, btip, (0, 2, 4), GLOW, 0.024)
    return b.build()

def tidepike_v6_sea():
    """A club of the sea. The club itself deepens from ocean dark at the grip to bright blue at the top; one
    broad sheet of water sweeps once round it, widening as it climbs, pale foam on its upper edge; it breaks over
    the top as a single thick wave curling down to a point (the pike); a few cut bubbles ride the club below it."""
    b = Bat("Tidepike")
    D0 = mat("L_Tide0", (0.003, 0.016, 0.14), rough=0.4)
    D1 = mat("L_Tide1", (0.008, 0.07, 0.42), rough=0.4)
    D2 = mat("L_Tide2", (0.02, 0.22, 0.82), rough=0.35)
    D3 = mat("L_Tide3", (0.10, 0.52, 1.0), rough=0.35)
    D4 = mat("L_Tide4", (0.50, 0.86, 1.0), rough=0.3)
    WH = mat("L_Foam", (0.92, 0.99, 1.0), rough=0.3)
    LINE = mat("L_TideLine", (0.90, 1.0, 1.0), rough=0.5)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    CORAL = mat("L_Coral", (1.0, 0.30, 0.22), rough=0.45)
    CORAL2 = mat("L_Coral2", (0.78, 0.13, 0.10), rough=0.45)
    GLOW = mat("L_TideGlow", (0.20, 1.0, 0.72), emit=0.9)
    G1 = mat("L_TideGold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_TideGold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    W1 = mat("L_WrapSea1", (0.02, 0.16, 0.50), rough=0.6)
    W2 = mat("L_WrapSea2", (0.008, 0.07, 0.26), rough=0.6)
    _cut_tassel(b, G2, CORAL, CORAL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], G1, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 8, flat=True, spin=math.pi / 8)
    st = [(0, 0, z, r) for r, z in CLUB2]
    _flame(b, st, Vector((0, 0, 4.16)), [(D0, D1), (D0, D1), (D1, D0), (D1, D2), (D2, D1), (D2, D3), (D3, D2)], segs=8)
    # the sheet of water: one turn round the club, widening as it climbs; aqua, with a band of foam on its upper edge and a glowing line under it
    N = 18
    z0, z1, a0 = 1.86, 3.96, 3.6
    zs = [z0 + (z1 - z0) * i / N for i in range(N + 1)]
    ang = lambda z: a0 + 2 * math.pi * 1.0 * (z - z0) / (z1 - z0)
    wid = [0.06 + 0.40 * (i / N) for i in range(N + 1)]; wid[0] = 0.0
    b.strip([_around(CLUB2, z, ang(z), 0.01) for z in zs], [_normal(CLUB2, z, ang(z)) for z in zs], wid, 0.05, D3)
    b.strip([_around(CLUB2, z + w * 0.30, ang(z), 0.04) for z, w in zip(zs, wid)], [_normal(CLUB2, z, ang(z)) for z in zs], [w * 0.42 for w in wid], 0.05, WH)
    b.tube([_around(CLUB2, z - w * 0.52, ang(z), 0.05) for z, w in zip(zs[1:], wid[1:])], [0.02] * (N - 1) + [0.0], GLOW, 3)
    # the wave breaking over the top: thick, curling right over and down to a point
    crest = [(0.0, 3.92, 0.36), (0.12, 4.34, 0.36), (0.10, 4.66, 0.28), (-0.16, 4.82, 0.20), (-0.46, 4.68, 0.13), (-0.60, 4.38, 0.0)]
    _ribbon(b, crest, 0.22, [(D3, D4), (D4, WH), (WH, D4), (WH, WH), (WH, WH)], GLOW, LINE)
    # bubbles riding the club: cut, three pale and two glowing, no two the same size
    for z, a, r, m in ((2.20, 1.2, 0.075, D4), (2.62, 0.4, 0.10, GLOW), (2.98, 2.2, 0.065, D4), (3.30, 1.3, 0.11, D4), (3.62, 5.6, 0.08, GLOW)):
        b.ball(tuple(_around(CLUB2, z, a, r * 0.55)), r, m, seg=(6, 4), flat=True, spin=z)
    return b.build()

# ---------------------------------------------------------------- element clubs, third pass (Nov 12). The rule,
# confirmed by the developer: the club, something wound round it, something breaking out of the top, as on
# Bloombat. What went wrong before: pass one made the wrap a thin stem with units on it (flowers again); pass two
# dropped the wrap and brought back the old shaped heads (a blend). So: the club is ONE plain material, like
# Bloombat's wood; the wrap is continuous and in a form only that element has; the crown is a ring of that form.
def emberclub():
    """A club of charred basalt with fire coiling up it: a continuous wall of flame tongues winds round the
    club, each tongue a deep red outer flame with a yellow-hot inner one whose edges glow, bigger as they climb,
    a red-hot band at their feet; and a crown of flames stands in a ring round the top, tall and short in turn."""
    b = Bat("Emberclub")
    rnd = random.Random(43)
    C1 = mat("L_Char1", (0.010, 0.007, 0.008), rough=0.6)
    C2 = mat("L_Char2", (0.030, 0.018, 0.018), rough=0.6)
    C3 = mat("L_Char3", (0.075, 0.030, 0.022), rough=0.55)
    LINE = mat("L_EmberLine", (1.0, 0.62, 0.30), rough=0.5)
    R1 = mat("L_Fire1", (0.42, 0.012, 0.008), rough=0.45)
    R2 = mat("L_Fire2", (0.78, 0.045, 0.010), rough=0.45)
    O1 = mat("L_Fire3", (1.0, 0.15, 0.010), rough=0.45)
    O2 = mat("L_Fire4", (1.0, 0.30, 0.02), rough=0.45)
    Y1 = mat("L_Fire5", (1.0, 0.52, 0.05), rough=0.45)
    GLOW = mat("L_FireGlow", (1.0, 0.42, 0.05), emit=0.9)
    RED = mat("L_WrapRed", (0.50, 0.06, 0.04), rough=0.6)
    RED2 = mat("L_WrapRed2", (0.30, 0.03, 0.03), rough=0.6)
    _cut_tassel(b, C2, R2, R1)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], C2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], LINE, 6, flat=True)
    _cut_grip(b, RED, RED2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], C2, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], LINE, 8, flat=True, spin=math.pi / 8)
    _cut_head(b, CLUB, [C2, C1, C3], 8, rnd, jitter=0.03)
    R = lambda z: _R(CLUB, z)
    # the coil of fire: a red-hot band winding up the club, flame tongues standing shoulder to shoulder along it
    z0, z1, turns, a0, N = 1.82, 4.00, 1.5, 0.5, 19
    ang = lambda z: a0 + 2 * math.pi * turns * (z - z0) / (z1 - z0)
    zs = [z0 + (z1 - z0) * i / 28 for i in range(29)]
    b.tube([_around(CLUB, z, ang(z), 0.03) for z in zs], [0.06] * 29, R2, 4)
    b.tube([_around(CLUB, z, ang(z), 0.085) for z in zs], [0.02] * 28 + [0.0], GLOW, 3)
    for i in range(N):
        z = z0 + (z1 - z0) * i / (N - 1); a = ang(z)
        s_ = (0.66 + 0.50 * i / (N - 1)) * (1.0 if i % 2 == 0 else 0.78)
        _petal(b, a, [(R(z) + 0.02, z - 0.03, 0.13 * s_), (R(z + 0.20 * s_) + 0.07, z + 0.20 * s_, 0.14 * s_), (R(z + 0.42 * s_) + 0.09, z + 0.42 * s_, 0.085 * s_), (R(z + 0.64 * s_) + 0.07, z + 0.64 * s_, 0.0)], 0.045,
               [(R1, R2), (R2, O1), (O1, O2)], None, None)
        _petal(b, a, [(R(z) + 0.075, z - 0.01, 0.07 * s_), (R(z + 0.17 * s_) + 0.125, z + 0.17 * s_, 0.08 * s_), (R(z + 0.38 * s_) + 0.13, z + 0.38 * s_, 0.0)], 0.035,
               [(O2, Y1), (Y1, Y1)], GLOW, None, edge_r=0.012)
    # the crown: a ring of flames round the top, tall and short in turn, leaning in to their points
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        if k % 2 == 0:
            _petal(b, a, [(0.40, 4.18, 0.15), (0.45, 4.48, 0.16), (0.37, 4.78, 0.10), (0.21, 5.02, 0.0)], 0.05, [(R2, O1), (O1, O2), (O2, Y1)], GLOW, None, edge_r=0.017)
            _petal(b, a, [(0.455, 4.22, 0.08), (0.50, 4.46, 0.085), (0.43, 4.70, 0.0)], 0.035, [(O2, Y1), (Y1, Y1)], None, None)
        else:
            _petal(b, a, [(0.40, 4.18, 0.12), (0.46, 4.42, 0.12), (0.42, 4.64, 0.07), (0.33, 4.80, 0.0)], 0.045, [(R1, R2), (R2, O1), (O1, O2)], GLOW, None, edge_r=0.014)
    return b.build()

def tidepike():
    """A club of deep sea blue with a stream coiling up it: one thick band of water winds round the club with
    white foam riding its upper side and a glowing line under it, cut droplets flying off it as it climbs; and
    the stream flows on past the top and back round on itself in a tightening swirl that thins to a point. (A cut
    drop on top was tried and read as a gem, too close to Icespire.)"""
    b = Bat("Tidepike")
    rnd = random.Random(47)
    D0 = mat("L_Tide0", (0.003, 0.016, 0.14), rough=0.4)
    D1 = mat("L_Tide1", (0.008, 0.07, 0.42), rough=0.4)
    D2 = mat("L_Tide2", (0.016, 0.15, 0.62), rough=0.35)
    D3 = mat("L_Tide3", (0.10, 0.52, 1.0), rough=0.35)
    D4 = mat("L_Tide4", (0.50, 0.86, 1.0), rough=0.3)
    WH = mat("L_Foam", (0.92, 0.99, 1.0), rough=0.3)
    LINE = mat("L_TideLine", (0.90, 1.0, 1.0), rough=0.5)
    GL = mat("L_GoldLine2", (1.0, 0.86, 0.42), rough=0.4)
    CORAL = mat("L_Coral", (1.0, 0.30, 0.22), rough=0.45)
    CORAL2 = mat("L_Coral2", (0.78, 0.13, 0.10), rough=0.45)
    GLOW = mat("L_TideGlow", (0.20, 1.0, 0.72), emit=0.9)
    G1 = mat("L_TideGold1", (1.0, 0.60, 0.09), rough=0.3, metal=0.2)
    G2 = mat("L_TideGold2", (0.80, 0.42, 0.05), rough=0.3, metal=0.2)
    W1 = mat("L_WrapSea1", (0.02, 0.16, 0.50), rough=0.6)
    W2 = mat("L_WrapSea2", (0.008, 0.07, 0.26), rough=0.6)
    _cut_tassel(b, G2, CORAL, CORAL2)
    b.lathe([(0.10, -0.02), (0.165, 0.0), (0.165, 0.08), (0.125, 0.11)], G2, 6, flat=True)
    b.lathe([(0.163, 0.026), (0.182, 0.04), (0.163, 0.054)], GL, 6, flat=True)
    _cut_grip(b, W1, W2, 0.10, 1.30, n=9, r=0.116)
    b.lathe([(0.14, 1.28), (0.215, 1.32), (0.215, 1.42), (0.17, 1.48)], G1, 8, flat=True, spin=math.pi / 8)
    for z in (1.32, 1.42):
        b.lathe([(0.213, z - 0.013), (0.232, z), (0.213, z + 0.013)], GL, 8, flat=True, spin=math.pi / 8)
    _cut_head(b, CLUB, [D1, D0, D2], 8, rnd, jitter=0.03)
    # the stream: a thick band of water winding up the club, foam on its upper side, a glowing line under it. It does
    # not stop at the top: it flows on past the cap and back round on itself in a tightening swirl, thinning to a point.
    z0, z1, turns, a0 = 1.80, 4.16, 1.5, 2.4
    ang = lambda z: a0 + 2 * math.pi * turns * (z - z0) / (z1 - z0)
    M_, K_ = 30, 22
    cen, rad_dir, grow = [], [], []
    for i in range(M_ + 1):
        z = z0 + (z1 - z0) * i / M_; a = ang(z)
        out = Vector((math.cos(a), math.sin(a), 0))
        cen.append(out * (_R(CLUB, z) + 0.05) + Vector((0, 0, z))); rad_dir.append(out); grow.append(0.075 + 0.075 * i / M_)
    r_top = _R(CLUB, z1) + 0.05
    for j in range(1, K_ + 1):
        t = j / K_
        z = z1 + 0.74 * t; a = ang(z1) + 2 * math.pi * 1.7 * t
        rad = max(r_top * (1 - t) + 0.10 * t, (_R(CLUB, z) + 0.04) if z < 4.58 else 0.0)
        out = Vector((math.cos(a), math.sin(a), 0))
        cen.append(out * rad + Vector((0, 0, z))); rad_dir.append(out); grow.append(0.15 * (1 - t) + 0.085 * t)
    up = Vector((0, 0, 1))
    b.tube(cen, grow[:-1] + [0.0], D3, 5)
    b.tube([c + up * g * 0.55 + o * 0.05 for c, o, g in zip(cen, rad_dir, grow)], [g * 0.5 for g in grow[:-1]] + [0.0], WH, 4)
    b.tube([c - up * g * 0.95 - o * 0.02 for c, o, g in zip(cen, rad_dir, grow)], [0.02] * (len(cen) - 1) + [0.0], GLOW, 3)
    # droplets flying off the stream as it climbs: cut, no two the same size, some pale and some glowing
    for k, (z, r) in enumerate(((2.14, 0.065), (2.56, 0.085), (2.98, 0.075), (3.40, 0.10), (3.82, 0.085))):
        c = _around(CLUB, z + 0.30, ang(z) + 0.20, 0.20 + r)
        b.ball(tuple(c), r, GLOW if k % 2 else D4, seg=(6, 4), scale=(1, 1, 1.25), flat=True, spin=z)
    return b.build()

# The roster is these eight (Nov 12, the developer and his co-founders). Voidspike and Timebat were cut.
ROSTER = [spikeheart, curseblade, stormclub, emberclub, icespire, tidepike, starcore, bloombat]
# Built and kept for later: event items to bring in when new biomes ship that suit them. Not in the roster.
LATER = [orbitbat, sugarbat]

def build_all(which=None):
    out = {}
    for i, fn in enumerate(ROSTER):
        if which and fn.__name__ not in which:
            continue
        ob = fn()
        ob.location = (i * 2.4, 0, 0)
        out[fn.__name__] = {"triangles": ob["triangles"], "size": [round(x, 2) for x in ob.dimensions]}
    return out

def stage():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.image_settings.file_format = "JPEG"
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.035, 0.022, 0.07, 1); bg.inputs[1].default_value = 1.0
    for name, kind, loc, energy, rot in (("Stage_Key", "SUN", (0, 0, 10), 3.2, (0.9, 0.2, 0.5)), ("Stage_Fill", "SUN", (0, 0, 10), 1.3, (1.2, 0, -2.2)), ("Stage_Rim", "SUN", (0, 0, 10), 2.4, (2.2, 0, 2.6))):
        if name not in bpy.data.objects:
            l = bpy.data.lights.new(name, kind); o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
        o = bpy.data.objects[name]; o.data.energy = energy; o.rotation_euler = rot
    if "Stage_Cam" not in bpy.data.objects:
        c = bpy.data.cameras.new("Stage_Cam"); o = bpy.data.objects.new("Stage_Cam", c); sc.collection.objects.link(o)
    sc.camera = bpy.data.objects["Stage_Cam"]
    try:
        sc.view_settings.view_transform = "Standard"
    except Exception:
        pass

def shot(name, pos, target, lens=50, tilt=None):
    os.makedirs(OUT, exist_ok=True)
    stage()
    cam = bpy.data.objects["Stage_Cam"]
    cam.data.lens = lens
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = os.path.join(OUT, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    return bpy.context.scene.render.filepath


def export(name):
    """Writes MaP/launchers/export/<Name>.fbx for Studio: the launcher as two meshes, <Name>_Body with its
    colours baked onto the vertices (one MeshPart, no texture) and <Name>_Glow for the parts that glow (Neon in
    Studio). Blender +Z (grip to tip) becomes Roblox +Y. Returns what Studio needs to find the grip: the box of
    the whole launcher and where the launcher's axis (x = y = 0) and the bottom of the grip (z = 0) sit in it."""
    import bmesh
    src = bpy.data.objects["Launcher_" + name]
    scene = bpy.context.scene
    made = []
    mats = list(src.data.materials)
    glow_i = {i for i, m in enumerate(mats) if m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0}
    for suffix, keep in (("_Body", lambda i: i not in glow_i), ("_Glow", lambda i: i in glow_i)):
        bm = bmesh.new(); bm.from_mesh(src.data)
        col = bm.loops.layers.float_color.new("Col")
        for f in bm.faces:
            c = tuple(mats[f.material_index].diffuse_color[:3])
            for l in f.loops:
                l[col] = (*c, 1)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.material_index)], context="FACES")
        if not bm.faces:
            bm.free(); continue
        me = bpy.data.meshes.new(name + suffix)
        bm.to_mesh(me); bm.free()
        me.materials.clear()
        m = bpy.data.materials.get("LauncherExport") or bpy.data.materials.new("LauncherExport")
        me.materials.append(m)
        for p in me.polygons:
            p.material_index = 0
        me.color_attributes.active_color = me.color_attributes["Col"]
        o = bpy.data.objects.new(name + suffix, me)
        scene.collection.objects.link(o)
        made.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    path = os.path.join(os.path.dirname(__file__), "export", name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, axis_forward="Z", axis_up="Y",
                             mesh_smooth_type="FACE", colors_type="SRGB", bake_anim=False)   # SRGB is right. LINEAR was tried Nov 12 and came out near black; the game's daylight just lifts dark colours, so dark parts are set darker in the spec
    vs = [v.co for v in src.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    info = {"file": path, "kb": round(os.path.getsize(path) / 1024), "parts": [o.name for o in made],
            "size": [round(x, 4) for x in (hi - lo)], "centre": [round(x, 4) for x in (lo + hi) / 2],
            "grip_below_top": round(hi.z, 4), "grip_above_bottom": round(-lo.z, 4)}
    for o in made:
        d = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(d)
    return info
