"""birdkit (Nov 11): the standard bird, for the roster's many real birds. A spec gives sizes and colours
and gets back a Toy with the body, orb core, neck, head, eyes, legs and wings in place; it then adds what
makes the bird itself (beak, crest, tail, markings) and its own move. clips() supplies the standard
Idle, Walk, Hover and Flight, which a spec can adjust, and wraps the bird's own Greet or Signature.
    walker: folded wings on one bone each.   hybrid: slab wings, folded down the flanks on the ground.
    flier: built in the air, legs tucked (or legs="none")."""
import bpy, math
from toykit import Toy, mat, clip
from style import *

FOLDS = [(-32, 74, 0), (0, 6, 0), (0, 4, 0)]

def stand_fold(pitch, keep=0.7, fold=None):
    """The wing fold for a bird whose stance pitches its body by pitch degrees (negative: upright). The folded
    wing takes only part of that pitch (1 - keep), so an upright bird's wings lie back over its tail, not down to the ground."""
    from mathutils import Euler, Matrix
    fold = list(fold or FOLDS)
    r = Matrix.Rotation(math.radians(-pitch * keep), 3, "X") @ Euler([math.radians(a) for a in fold[0]], "XYZ").to_matrix()
    return [tuple(math.degrees(a) for a in r.to_euler("XYZ"))] + fold[1:]

class Bird:
    pass

def bird(name, rarity, kind, BODY, HEAD=None, NECK=None, LEG=None, BROW=None, BELLY=None, THIGH=None,
         zb=2.8, y0=-1.6, y1=1.9, bw=2.1, bh=2.0, NP=None, NW=None, hw=1.15, iris=(1.0, 0.78, 0.10), eye_k=1.0,
         legs="short", feet="toes", leg_y=0.3, shank=0.32, core_k=1.0,
         wing=None, WING=None, WING2=None, WEDGE=None, WTIP=None, WACC=None, coverts=None):
    b = Bird(); t = Toy(name)
    flier, walker = kind == "flier", kind == "walker"
    HEAD, THIGH, NECK = HEAD or BODY, THIGH or BODY, NECK or BODY
    LEG = LEG or mat("BkLeg", (0.30, 0.30, 0.34)); BROW = BROW or mat("BkBrow", (0.05, 0.05, 0.07))
    t.bone("Root", (0, 0, 0)); t.bone("Body", (0, 0 if flier else 0.3, zb - (0 if flier else 0.2)), "Root")
    NP = NP or [(0, y0 + 0.2, zb + 0.6), (0, y0 - 0.3, zb + 1.5), (0, y0 - 0.5, zb + 2.1)]
    if NW is None:
        NW = [bw * (0.62 - 0.14 * i / (len(NP) - 1)) for i in range(len(NP))]
    last = chain(t, "Neck", NP, NW, NECK, "Body")
    ny, nz = NP[-1][1], NP[-1][2]
    B = (0, ny - 0.7 * hw, nz + 0.09 * hw)
    t.bone("Head", NP[-1], last); t.bone("Jaw", (0, B[1], B[2] - 0.2 * hw), "Head"); t.bone("Tail", (0, y1, zb - 0.1), "Body")
    lx, zt = 0.26 * bw, zb - bh * 0.3
    ns = 0
    if walker:
        for n, s in (("L", -1), ("R", 1)):
            t.bone("Wing" + n, (bw * 0.52 * s, y0 + 0.7, zb + 0.6), "Body")
    else:
        wing = wing or dict(xs=[4.0], tip=6.8, chord=2.7, secL=2.9, primL=3.8)
        SH = (bw * 0.52, y0 + 1.0, zb + bh * 0.3)
        wing_bones(t, SH, wing["xs"])
        ns = len(wing["xs"]) + 1
        b.SH = SH
    lp = "Body" if flier else "Root"
    if legs == "short":
        for n, s in (("L", -1), ("R", 1)):
            t.bone("Leg" + n, (lx * s, 0.5 if flier else leg_y, zt), lp)
    # body, breast, belly, orb core
    t.seg("Body", BODY, (0, y0, zb), (0, y1, zb - 0.25), (bw, bh), (bw * 0.68, bh * 0.66))
    t.seg("Body", BODY, (0, y0 - 0.45, zb + 0.2), (0, y0 + 0.45, zb), (bw * 0.72, bh * 0.85), (bw, bh * 1.08))
    if flier:
        t.seg("Body", BELLY or BODY, (0, y0, zb - bh / 2 - 0.1), (0, y1 - 0.2, zb - 0.3 - bh * 0.33), (bw * 0.85, 0.5), (bw * 0.5, 0.4))
        core(t, "Body", (0, y0 + 1.1, zb - bh / 2 - 0.38), 0.16 * bw, rarity, "down")
    else:
        if BELLY:
            t.seg("Body", BELLY, (0, y0 + 0.2, zb - bh / 2 - 0.05), (0, y1 - 0.3, zb - 0.25 - bh * 0.33), (bw * 0.75, 0.4), (bw * 0.5, 0.4))
        core(t, "Body", (0, y0 - 0.47, zb + 0.2), 0.14 * bw * core_k, rarity)
    # head and eyes
    t.seg("Head", HEAD, (0, ny + 0.26 * hw, nz + 0.17 * hw), B, (hw, hw * 0.96), (hw * 0.83, hw * 0.78))
    eye(t, "Head", hw * 0.45, ny - 0.26 * hw, nz + 0.26 * hw, 0.4 * hw * eye_k, BROW, rarity, iris)
    # legs
    for n, s in (("L", -1), ("R", 1)):
        x, bn = lx * s, "Leg" + n
        if legs == "none":
            break
        if legs == "long":
            fb = leg2(t, bn, lp, (x, leg_y, zt), (x, leg_y + 0.4, zt * 0.52), (x, leg_y, 0.3), (0.42 * bw, shank * 1.05, shank * 0.9), THIGH, LEG)
        elif flier:
            t.seg(bn, LEG, (x, 0.5, zt), (x, 1.3, zt - 0.55), (0.24 * bw, 0.24 * bw), (0.19 * bw, 0.19 * bw))
            for dx in (-0.25, 0.25):
                t.seg(bn, LEG, (x, 1.3, zt - 0.55), (x + dx, 0.75, zt - 0.95), (0.22, 0.22), (0.06, 0.06))
            continue
        else:
            zk = max(0.7, zt - 1.0)
            t.seg(bn, THIGH, (x, leg_y, zt + 0.3), (x, leg_y, zk), (0.4 * bw, 0.4 * bw), (shank * 1.5, shank * 1.5))
            t.seg(bn, LEG, (x, leg_y, zk), (x, leg_y - 0.1, 0.25), (shank, shank), (shank, shank))
            fb = bn
        if feet == "web":
            t.seg(fb, LEG, (x, leg_y + 0.2, 0.13), (x, leg_y - 1.2, 0.1), (1.4 * shank, 0.24), (3.4 * shank, 0.14))
        else:
            for dx in (-0.35, 0, 0.35):
                t.seg(fb, LEG, (x, leg_y - 0.1, 0.2), (x + dx, leg_y - 1.0, 0.08), (0.22, 0.18), (0.08, 0.08))
    # wings
    if walker:
        for n, s in (("L", -1), ("R", 1)):
            folded_wing(t, "Wing" + n, s, (bw * 0.53 * s, y0 + 0.6, zb + 0.4), (bw * 0.48 * s, y1, zb + 0.15), bh * 0.7,
                        WING or BODY, WEDGE or WING or BODY, WTIP or WEDGE or BODY, WACC or BODY, 3, 0.5 * (y1 - y0))
    else:
        W = WING or BODY
        W2 = WING2 or WEDGE or W
        wings(t, SH, wing["xs"], wing["tip"], wing["chord"], wing.get("slabs", (W,) * ns), WEDGE or W, wing.get("sec", (W, W2)), wing.get("prim", (WTIP or W, W2)),
              WACC or W2, wing["secL"], wing["primL"], wing.get("nsec", 4), wing.get("nprim", 5), coverts=coverts)
    b.t, b.kind, b.rarity, b.ns, b.nneck, b.legs = t, kind, rarity, ns, len(NP) - 1, legs
    b.y0, b.y1, b.zb, b.bw, b.bh, b.hw, b.ny, b.nz, b.B, b.NP = y0, y1, zb, bw, bh, hw, ny, nz, B, NP
    b.top = (0, ny - 0.2 * hw, nz + 0.62 * hw)
    b.nape = (0, ny + 0.26 * hw, nz + 0.45 * hw)
    return b

def beak(b, L, w, h, m, drop=0.15, tip=0.3, hook=0.0, hookm=None, jawm=None, jaw=0.84):
    """A straight beak off the front of the head, with an optional hooked tip, and the lower jaw. Returns its tip."""
    t, B = b.t, b.B
    e = (0, B[1] - L, B[2] - drop * L)
    tw = 0.65 if hook else tip
    t.seg("Head", m, (0, B[1] + 0.02, B[2] + 0.02), e, (w, h), (w * tw, h * tw))
    if hook:
        t.seg("Head", hookm or m, (0, e[1] + 0.02, e[2] + 0.02), (0, e[1] - 0.15 * hook, e[2] - hook), (w * tw * 0.95, h * tw * 0.9), (0.1, 0.1))
    if jaw:
        t.seg("Jaw", jawm or m, (0, B[1], B[2] - 0.54 * h), (0, B[1] - jaw * L, B[2] - 0.54 * h - drop * L * 0.6), (w * 0.83, h * 0.4), (w * 0.43, h * 0.24))
    b.e = e
    return e

def tail_fan(b, mats, n, L, w, accent, spread=20, droop=0.0, wedge=0.0, bone="Tail", th=0.2):
    """n long feathers fanned off the tail. wedge > 0: the middle is longest; wedge < 0: forked, the outer ones longest."""
    t = b.t
    for i in range(n):
        k = (i / (n - 1) - 0.5) * 2 if n > 1 else 0.0
        a = math.radians(spread * k)
        feather(t, bone, mats[i % len(mats)], (b.bw * 0.2 * k, b.y1 - 0.1, b.zb - 0.1), (math.sin(a), math.cos(a), -droop), L * (1 - wedge * abs(k)), w, True, accent, th=th)

def clips(b, arm, f, greet=None, signature=None, walk="step", idle=None, walkx=None, hoverx=None, flightx=None, look=22, sstep=2, stance=None, fold=None):
    """Registers the bird's clips. idle, walkx, hoverx and flightx are fn(u) -> dict of changes laid over the
    standard clip; greet or signature is fn(u) -> dict laid over the ground pose (or, for a flier, over Hover).
    stance: {bone: (rx, ry, rz[, lift])} added to every ground clip, the bird's own way of standing (upright,
    tail cocked, head low), so birds on the same body do not share an outline. fold: its own wing fold."""
    t, nn, ns, kind = b.t, b.nneck, b.ns, b.kind
    walker, flier, long = kind == "walker", kind == "flier", b.legs == "long"
    fold = list(fold) if fold else FOLDS[:ns]
    def stand(d):
        for k, v in (stance or {}).items():
            o = d.get(k, (0, 0, 0))
            n = tuple(o[i] + v[i] for i in range(3))
            if len(o) > 3 or len(v) > 3:
                n += ((o[3] if len(o) > 3 else 0) + (v[3] if len(v) > 3 else 0),)
            d[k] = n
        return d
    def clean(d):
        return fill({k: v for k, v in d.items() if k in t.bones}, t)
    def ground(u):
        d = {}
        if not walker:
            flap(d, "", [(fold[0][0] + S(3, u, 0.8), fold[0][1], fold[0][2])] + list(fold[1:]))
        return d
    def f_idle(u):
        d = ground(u)
        d.update({"Body": (S(0.6, u), 0, 0, S(0.04 * f, u)), "Head": (S(3, u, 1.5), S(look, u, 0.8), S(5, u, 0.3, 2)), "Tail": (S(3, u, 1), 0, S(5, u, 0, 2))})
        if walker:
            d["WingL"] = (0, 0, S(3, u, 1)); d["WingR"] = (0, 0, S(-3, u, 1.4))
        sway(d, "Neck", nn, u, 3)
        if idle:
            d.update(idle(u))
        return clean(stand(d))
    def f_walk(u):
        d = ground(u)
        if walk == "hop":
            hop = bend(1, u, 0, 2)
            d.update({"Root": (0, 0, 0, 0.4 * f * hop), "Body": (-6 * hop, 0, 0, 0), "Head": (8 * hop, 0, 0), "Tail": (-12 * hop, 0, 0), "LegL": (22 * hop, 0, 0), "LegR": (22 * hop, 0, 0)})
        elif walk == "waddle":
            d.update({"Body": (3, 0, S(9, u), S(0.05 * f, u, 0.5, 2)), "Head": (-3, 0, S(-7, u)), "LegL": (S(20, u), 0, 0), "LegR": (S(-20, u), 0, 0), "Tail": (0, 0, S(10, u, 1))})
        else:
            d.update({"Body": (S(2, u, 0, 2), 0, S(4, u), S(0.07 * f, u, 0.5, 2)), "Neck1": (S(7, u, 0, 2), 0, 0), "Neck2": (S(5, u, 0.5, 2), 0, 0), "Head": (S(-8, u, 0.3, 2), 0, 0),
                      "Tail": (S(4, u, 1, 2), 0, S(5, u)), "LegL": (S(24, u), 0, 0), "LegR": (S(-24, u), 0, 0)})
            if long:
                d.update({"LegL": (S(22, u) - bend(10, u, 1.2), 0, 0), "LegR": (S(-22, u) - bend(-10, u, 1.2), 0, 0), "LegL2": (bend(44, u, 1.2), 0, 0), "LegR2": (bend(-44, u, 1.2), 0, 0)})
        if walkx:
            d.update(walkx(u))
        return clean(stand(d))
    beats = lambda u: [S(36, u), S(28, u, 0.7), S(20, u, 1.4)][:ns]
    def f_hover(u):
        if flier:
            d = {"Body": (-10 + S(2, u, 1.2), 0, 0, S(0.35 * f, u, 1.9)), "Head": (8 + S(3, u, 2.4), S(8, u), 0), "Tail": (S(7, u, 1.5), 0, 0), "LegL": (S(6, u, 2.0), 0, 0), "LegR": (S(6, u, 2.3), 0, 0)}
        else:
            trail = 80 if long else 48
            d = {"Root": (0, 0, 0, 5 * f + S(0.3 * f, u, 1.9)), "Body": (-8 + S(2, u, 1.2), 0, 0, 0), "Head": (8 + S(2, u, 2.4), 0, 0), "Tail": (S(7, u, 1.5), 0, 0),
                 "LegL": (trail + S(5, u, 2), 0, 0), "LegR": (trail + S(5, u, 2.4), 0, 0)}
        flap(d, "", beats(u))
        if hoverx:
            d.update(hoverx(u))
        return clean(d)
    def f_flight(u):     # a glide that tips from side to side, with a burst of flaps
        e = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 2
        d = {"Body": (S(1.5, u), 0, S(9, u, 0.6), e * S(0.3 * f, u, 1.9, 4)), "Head": (S(2, u, 1.0), S(5, u, 2.0), S(-7, u, 0.6)), "Jaw": (bend(12, u, 0.3), 0, 0), "Tail": (S(4, u, 1.0), 0, S(5, u, 0.9))}
        flap(d, "", [-4 + S(4, u) + e * S(30, u, 0, 4), -3 + S(3, u, 0.5) + e * S(22, u, 0.7, 4), -3 + e * S(16, u, 1.4, 4)][:ns])
        if flightx:
            d.update(flightx(u))
        return clean(d)
    def wrap(fn):
        def g(u):
            d = dict(f_hover(u)) if flier else ground(u)
            d.update(fn(u))
            return clean(d if flier else stand(d))
        return g
    b.idle, b.walk, b.hover, b.flight = f_idle, f_walk, f_hover, f_flight
    if flier:
        clip(arm, "Hover", 30, f_hover); clip(arm, "Flight", 60, f_flight)
    else:
        clip(arm, "Idle", 60, f_idle); clip(arm, "Walk", 32, f_walk)
        if not walker:
            clip(arm, "Hover", 30, f_hover)
            takeoff_land(arm, f_idle, f_hover)
    if greet:
        clip(arm, "Greet", 60, wrap(greet), sstep)
    if signature:
        clip(arm, "Signature", 60, wrap(signature), sstep)

def done(b, ob, f):
    r = report(ob)
    r["kind"], r["f"] = b.kind, round(f, 3)
    return r
