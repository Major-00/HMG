"""style (Nov 11): the Lob an Orb! creature style and the shared bird parts, on top of toykit.
Orb core, browed diamond eye, sky-tipped feathers, two-slab wings, folded wings, neck chains."""
import bpy, math
from toykit import mat

SKYTIP = mat("SkyTip", (0.62, 0.86, 1.0))
SOCKET = mat("CoreSocket", (0.05, 0.07, 0.16), studs=False)
SKYEYE = mat("SkyEye", (0.10, 0.85, 1.0), studs=False, emit=1.0)
NAVY = mat("EyeNavy", (0.03, 0.05, 0.14), studs=False)
GLINT = mat("Glint", (1, 1, 1), studs=False, emit=0.6)
RARITY = {"common": (0.30, 0.34, 0.42), "uncommon": (0.03, 0.72, 0.64), "rare": (0.10, 0.42, 1.0),
          "epic": (0.36, 0.06, 1.0), "legendary": (1.0, 0.60, 0.04)}
S = lambda a, t, ph=0.0, k=1: a * math.sin(2 * math.pi * k * t - ph)
bend = lambda a, t, ph=0.0, k=1: max(0.0, S(a, t, ph, k))

def core_mat(rarity):
    if rarity != "mythic":
        return mat("Core_" + rarity, RARITY[rarity], studs=False, emit=0.9)
    m = bpy.data.materials.get("Core_mythic") or bpy.data.materials.new("Core_mythic")   # Mythic: a rainbow
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    cols = ((1, 0.25, 0.4), (1, 0.75, 0.15), (0.3, 0.95, 0.4), (0.25, 0.65, 1), (0.75, 0.4, 1))
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*cols[0], 1)
    el[1].position, el[1].color = 1.0, (*cols[4], 1)
    for i in (1, 2, 3):
        e = el.new(i / 4)
        e.color = (*cols[i], 1)
    nt.links.new(tc.outputs["Generated"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.3
    nt.links.new(em.outputs[0], out.inputs[0])
    return m

def core(t, bone, c, r, rarity, face="front"):
    """The orb core: a dome half sunk in a dark socket. face 'front' (on the breast) or 'down' (under it)."""
    x, y, z = c
    if face == "front":
        t.seg(bone, SOCKET, (x, y + 0.3 * r, z), (x, y - 0.08 * r, z), (2.7 * r, 2.7 * r), (2.3 * r, 2.3 * r))
    else:
        t.seg(bone, SOCKET, (x, y, z + 0.3 * r), (x, y, z - 0.08 * r), (2.7 * r, 2.7 * r), (2.3 * r, 2.3 * r))
    t.orb(bone, core_mat(rarity), c, r)

def eye(t, bone, x, y, z, k, brow, rarity, iris=(1.0, 0.78, 0.10), slant=0.3):
    """Both eyes, under an angled brow. x: the head's half width at the eye; k: size.
    Common and Uncommon: a plain eye (coloured iris, black pupil). Rare and up: the special eye, a
    glowing diamond in a navy socket with a white glint, in the rarity's colour like the orb core."""
    plain = rarity in ("common", "uncommon")
    if plain:
        im = mat("Iris_%02x%02x%02x" % tuple(int(c * 255) for c in iris), iris, studs=False)
        pm = mat("Pupil", (0.02, 0.02, 0.03), studs=False)
    else:
        gm = core_mat("mythic") if rarity == "mythic" else mat("Eye_" + rarity, tuple(min(1.0, c * 1.25 + 0.08) for c in RARITY[rarity]), studs=False, emit=1.0)
    for s in (-1, 1):
        if plain:
            t.box(bone, im, (x * s, y, z), (0.12, 0.62 * k, 0.52 * k))
            t.box(bone, pm, ((x + 0.04) * s, y - 0.12 * k, z), (0.12, 0.3 * k, 0.4 * k))
        else:
            t.box(bone, NAVY, (x * s, y, z), (0.12, 0.5 * k, 0.46 * k))
            t.seg(bone, gm, ((x + 0.03) * s, y, z), ((x + 0.11) * s, y, z), (0.3 * k, 0.3 * k), hint=(0, 1, 1))
            t.box(bone, GLINT, ((x + 0.12) * s, y - 0.09 * k, z + 0.09 * k), (0.06, 0.1 * k, 0.1 * k))
        t.seg(bone, brow, ((x + 0.12) * s, y + 0.55 * k, z + 0.47 * k), ((x + 0.05) * s, y - 0.55 * k, z + (0.47 - slant) * k),
              (0.3 * k, 0.24 * k), hint=(1, 0, 0))

def feather(t, bone, m, p0, d, L, w, long=False, accent=None, hint=None, th=0.2):
    """A pointed feather from p0 along d. long: base, accent band, sky tip. short: base, sky tip."""
    at = lambda k: tuple(p0[i] + d[i] * L * k for i in range(3))
    if long:
        t.seg(bone, m, at(0), at(0.52), (w, th), (w * 0.9, th * 0.8), hint=hint)
        t.seg(bone, accent or m, at(0.52), at(0.7), (w * 0.9, th * 0.8), (w * 0.84, th * 0.7), hint=hint)
        t.seg(bone, SKYTIP, at(0.7), at(1), (w * 0.84, th * 0.7), (0.18, 0.07), hint=hint)
    else:
        t.seg(bone, m, at(0), at(0.74), (w, th), (w * 0.72, th * 0.7), hint=hint)
        t.seg(bone, SKYTIP, at(0.74), at(1), (w * 0.72, th * 0.7), (w * 0.5, th * 0.5), hint=hint)

def chain(t, prefix, pts, ws, mats, parent):
    """A chain of blocks, a bone at each joint (prefix1, prefix2, ...). mats: one, or one per segment."""
    for i in range(len(pts) - 1):
        t.bone(f"{prefix}{i+1}", pts[i], parent if i == 0 else f"{prefix}{i}")
    for i in range(len(pts) - 1):
        m = mats[i] if isinstance(mats, (list, tuple)) else mats
        t.seg(f"{prefix}{i+1}", m, pts[i], pts[i + 1], (ws[i], ws[i]), (ws[i + 1], ws[i + 1]))
    return f"{prefix}{len(pts) - 1}"

def wing_bones(t, sh, xs, parent="Body"):
    """Bones for slab wings. sh: the right shoulder (x, y, z); xs: the joints' x after it (wrist[, wrist 2])."""
    for n, s in (("L", -1), ("R", 1)):
        t.bone(f"Wing{n}1", (sh[0] * s, sh[1], sh[2]), parent)
        for i, x in enumerate(xs):
            t.bone(f"Wing{n}{i+2}", (x * s, sh[1], sh[2]), f"Wing{n}{i+1}")

def wings(t, sh, xs, tip, chord, mats, edge, sec, prim, accent, secL, primL, nsec=4, nprim=5, coverts=None):
    """Feathered slab wings, both sides. xs: joint x positions; tip: the tip's x. mats: one per slab.
    sec / prim: (material a, material b) for the short feathers behind and the long ones off the hand."""
    X = [sh[0]] + list(xs) + [tip]
    for n, s in (("L", -1), ("R", 1)):
        y, z = sh[1], sh[2] + 0.1
        ns = len(X) - 1
        for i in range(ns):
            c0 = chord * (1 - 0.12 * i)
            c1 = chord * (1 - 0.12 * (i + 1)) if i < ns - 1 else chord * 0.45
            b = f"Wing{n}{i+1}"
            t.seg(b, mats[i], (X[i] * s, y, z), (X[i + 1] * s, y + 0.15 * (i + 1), z), (c0, 0.5), (c1, 0.36))
            t.seg(b, edge, (X[i] * s, y - c0 / 2 + 0.1, z + 0.05), (X[i + 1] * s, y + 0.15 * (i + 1) - c1 / 2 + 0.1, z + 0.05), (0.5, 0.62), (0.4, 0.5))
            if i < ns - 1:     # short feathers behind every slab but the hand
                k = nsec if i == 0 else max(2, nsec - 1)
                for j in range(k):
                    x = X[i] + (X[i + 1] - X[i]) * (j + 0.5) / k
                    feather(t, b, sec[j % 2], (x * s, y + c0 / 2 - 0.3, z - 0.05), (0.05 * s, 1, -0.06), secL, (X[i + 1] - X[i]) / k * 1.05)
                    if coverts:    # a row of short feathers lying on top of the slab
                        wd = (X[i + 1] - X[i]) / k
                        t.seg(b, coverts[j % 2], (x * s, y - c0 / 2 + 0.75, z + 0.3), ((x + 0.1) * s, y + c0 / 2 + 0.35, z + 0.2), (wd * 0.9, 0.2), (wd * 0.45, 0.1))
        b = f"Wing{n}{ns}"     # long primaries fan off the hand
        for j in range(nprim):
            a = math.radians(8 + (72 - 8) * j / max(1, nprim - 1))
            x = X[-2] + (X[-1] - X[-2]) * (0.15 + 0.85 * j / max(1, nprim - 1))
            feather(t, b, prim[j % 2], (x * s, y + 0.5 - 0.12 * j, z - 0.05), (s * math.sin(a), math.cos(a), -0.06),
                    primL * (1 - 0.06 * j), (X[-1] - X[-2]) / nprim * 1.25, True, accent)

def folded_wing(t, bone, s, p0, p1, h, m, edge, tip, accent, n=3, L=1.9):
    """A walker's wing, folded flat against its side: one slab on one bone, feather tips past its end."""
    t.seg(bone, m, p0, p1, (h, 0.4), (h * 0.7, 0.3), hint=(1, 0, 0))
    t.seg(bone, edge, (p0[0], p0[1], p0[2] + h / 2 - 0.1), (p1[0], p1[1], p1[2] + h * 0.35 - 0.1), (0.5, 0.5), (0.35, 0.4), hint=(1, 0, 0))
    for j in range(n):
        z = p1[2] + h * 0.3 - j * h * 0.3
        feather(t, bone, tip, (p1[0], p1[1] - 0.3, z), (0.04 * s, 1, -0.12 - 0.1 * j), L - 0.25 * j, h * 0.34, True, accent, hint=(1, 0, 0))

def flap(d, n, up, lag=0.7):
    """Sets the wing bones, left and right mirrored. up: one entry per slab, either the lift in degrees
    or (tilt, sweep, lift): tilt raises the trailing feathers, sweep swings the wing back along the body.
    (45, 72, 0) stands the wing up over the back like a sail; (-32, 74, 0) folds it down along the flank.
    For an upright bird (owl, roc), (0, 60, -50) drapes the wing back and down along its side."""
    for i, u in enumerate(up):
        rx, ry, rz = u if isinstance(u, (tuple, list)) else (0, 0, u)
        d[f"WingL{i+1}"] = (rx, -ry, -rz)
        d[f"WingR{i+1}"] = (rx, ry, rz)
    return d

def sway(d, prefix, n, t, a, k=1, rx=0.5, lag=0.6, ph=0.4):
    for i in range(n):
        d[f"{prefix}{i+1}"] = (S(a * rx, t, lag * i, k), 0, S(a, t, ph + lag * i))
    return d

def stage_avatar(x, y):
    for n, (dx, z) in {"Stage_AvTorso": (0, 3), "Stage_AvHead": (0, 4.6), "Stage_AvLegs": (0, 1), "Stage_AvArmL": (-1.5, 3), "Stage_AvArmR": (1.5, 3)}.items():
        o = bpy.data.objects.get(n)
        if o:
            o.location, o.hide_render = (x + dx, y, z), False

def start():
    for o in list(bpy.data.objects):
        if not o.name.startswith("Stage_"):
            bpy.data.objects.remove(o, do_unlink=True)

def report(ob):
    bb = [v.co for v in ob.data.vertices]
    return {"triangles": ob["triangles"], "blocks": ob["parts"], "bones": ob["bones"],
            "length": round(max(v.y for v in bb) - min(v.y for v in bb), 1), "span": round(max(v.x for v in bb) - min(v.x for v in bb), 1),
            "height": round(max(v.z for v in bb), 1)}

def fill(d, t):
    """Every clip keys every bone, so clips blend cleanly."""
    for b in t.order:
        d.setdefault(b, (0, 0, 0, 0) if b in ("Root", "Body") else (0, 0, 0))
    return d

def petal(t, bone, m, tipm, p0, d, L, w, th=0.2, hint=None, sky=True):
    """A petal or leaf: narrow at the stem, widest past the middle, then a point (sky-tipped if sky)."""
    at = lambda k: tuple(p0[i] + d[i] * L * k for i in range(3))
    t.seg(bone, m, at(0), at(0.55), (w * 0.4, th), (w, th), hint=hint)
    if sky:
        t.seg(bone, tipm, at(0.55), at(0.84), (w, th), (w * 0.6, th * 0.8), hint=hint)
        t.seg(bone, SKYTIP, at(0.84), at(1), (w * 0.6, th * 0.8), (0.12, 0.06), hint=hint)
    else:
        t.seg(bone, tipm, at(0.55), at(1), (w, th), (0.12, 0.06), hint=hint)

def leg2(t, name, parent, hip, knee, ankle, w, m, m2=None):
    """A two-jointed leg: bones name and name2, a thigh block and a shin block. Returns the shin bone."""
    t.bone(name, hip, parent)
    t.bone(name + "2", knee, name)
    t.seg(name, m, hip, knee, (w[0], w[0] * 1.15), (w[1], w[1]))
    t.seg(name + "2", m2 or m, knee, ankle, (w[1] * 0.92, w[1] * 0.92), (w[2], w[2]))
    return name + "2"

def envelope(u, k=1.7):
    """0 at the ends of a clip, held at 1 through the middle: for poses that rise, hold and settle."""
    e = min(1.0, max(0.0, math.sin(math.pi * u) * k))
    return e * e * (3 - 2 * e)

CRY = mat("IceCrystal", (0.55, 0.90, 1.0), studs=False, emit=0.35)
CRYL = mat("IceCrystalLight", (0.90, 0.98, 1.0), studs=False, emit=0.5)

def shard(t, bone, m, tipm, p0, d, L, w, hint=None):
    """A crystal: a short thick base swelling to its widest, then a long point. Flat, no studs."""
    at = lambda k: tuple(p0[i] + d[i] * L * k for i in range(3))
    t.seg(bone, m, at(0), at(0.38), (w * 0.7, w * 0.7), (w, w), hint=hint)
    t.seg(bone, tipm, at(0.38), at(1), (w, w), (0.08, 0.08), hint=hint)

def membrane_wings(t, sh, wx, tipx, strut, mem, mem2, tipm, claw=None, Lin=5.0, Lout=6.0, win=2.2, wout=2.0, nin=3, nout=4):
    """Bat wings, both sides, on Wing?1 (the arm) and Wing?2 (the hand): two struts, a thumb claw at the
    wrist, and long kite-shaped panels for the membrane (sky-tipped, like feathers)."""
    x0, y, z = sh
    for n, s in (("L", -1), ("R", 1)):
        w1, w2 = f"Wing{n}1", f"Wing{n}2"
        t.seg(w1, strut, (x0 * s, y, z + 0.05), (wx * s, y - 0.3, z + 0.2), (0.75, 0.75), (0.6, 0.6))
        t.seg(w2, strut, (wx * s, y - 0.3, z + 0.2), (tipx * s, y + 0.6, z + 0.1), (0.6, 0.6), (0.2, 0.2))
        if claw:
            t.seg(w2, claw, (wx * s, y - 0.5, z + 0.3), ((wx + 0.3) * s, y - 1.6, z + 0.1), (0.5, 0.5), (0.06, 0.06))
        for i in range(nin):
            x = x0 + (wx - x0) * (i + 0.6) / nin
            petal(t, w1, mem if i % 2 == 0 else mem2, tipm, (x * s, y + 0.1, z + 0.08), (0.07 * s, 1, -0.05), Lin * (1 + 0.08 * i), win, 0.18)
        for i in range(nout):
            a = math.radians(8 + 68 * i / max(1, nout - 1))
            x = wx + (tipx - wx) * (0.1 + 0.9 * i / max(1, nout - 1))
            petal(t, w2, mem2 if i % 2 == 0 else mem, tipm, (x * s, y + 0.1 + 0.06 * i, z + 0.12), (s * math.sin(a), math.cos(a), -0.05), Lout * (1 - 0.09 * i), wout, 0.18)

def takeoff_land(arm, idle, hover, frames=24):
    """TakeOff and Land for a hybrid, made from its own Idle and Hover so the clips join cleanly.
    TakeOff starts on Idle's first pose, crouches, and rises through two wing beats to Hover's first pose.
    Land is the reverse, with a dip as the feet touch. Neither loops."""
    from toykit import clip
    a = idle(0.0)
    sm = lambda v: (lambda c: c * c * (3 - 2 * c))(min(1.0, max(0.0, v)))
    def mix(p, q, k):
        out = {}
        for b in set(p) | set(q):
            x, y = tuple(p.get(b, (0, 0, 0))), tuple(q.get(b, (0, 0, 0)))
            n = max(len(x), len(y))
            x, y = x + (0,) * (n - len(x)), y + (0,) * (n - len(y))
            out[b] = tuple(x[i] + (y[i] - x[i]) * k for i in range(n))
        return out
    def dip(d, amount, pitch):
        if "Body" in d:
            x = tuple(d["Body"]) + (0,) * (4 - len(d["Body"]))
            d["Body"] = (x[0] + pitch * amount, x[1], x[2], x[3] - 0.5 * amount)
        return d
    def takeoff(u):
        crouch = math.sin(math.pi * min(1.0, u / 0.4)) if u < 0.4 else 0.0
        return dip(mix(a, hover((u * 2) % 1.0), sm((u - 0.3) / 0.7)), crouch, 7)
    def land(u):
        touch = math.sin(math.pi * min(1.0, max(0.0, (u - 0.65) / 0.35)))
        return dip(mix(hover((u * 2) % 1.0), a, sm(u / 0.75)), touch, 6)
    clip(arm, "TakeOff", frames, takeoff, 1)
    clip(arm, "Land", frames, land, 1)
