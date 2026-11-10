# Griffin animations (Nov 10). Poses are lists of (bone, world axis, degrees) applied from the rest
# pose, parents first (griffin_rig.pose); keys are set on every bone so each frame is exact.
import bpy, math
from mathutils import Matrix

def rig():
    return bpy.data.objects["Griffin_Rig"]

def apply(spec):
    r = rig()
    for pb in r.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name, axis, deg in spec:
        if abs(deg) < 1e-6:
            continue
        pb = r.pose.bones[name]
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()

def key(frame):
    for pb in rig().pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)

def make_action(name, frames, pose_at, cyclic=True):
    """pose_at(frame) -> spec. Keys every frame in `frames`; Bezier between them."""
    r = rig()
    r.animation_data_create()
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    r.animation_data.action = act
    for f in frames:
        apply(pose_at(f))
        key(f)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = frames[0], frames[-1]
    return act

# The standing stance shared by the home states: the raised forepaw (the Meshy pose) set down.
STAND = [("FrontUpper.L", 'X', 20), ("FrontLower.L", 'X', 60), ("FrontPaw.L", 'X', -155)]

def wave(f, period, phase=0.0):
    return math.sin(2 * math.pi * (f / period + phase))

def idle_pose(f):
    """4 s loop at 30 fps. Breathing every 2 s lifts the chest and the neck takes it back, so the
    head stays level; a slow look left, back, right, back, turned mostly at the neck base and
    followed through by the head; a crest flick; the tail swaying a step behind itself; the
    raised paw curling a little. Nothing nods: the head never bobs up and down."""
    breath = wave(f, 60)
    look = 22 * math.sin(2 * math.pi * f / 120)
    flick = -12 if 58 <= f <= 62 else 0
    paw = 6 * max(0, wave(f, 120, 0.3))
    return [("FrontPaw.L", 'X', -paw),
            ("Chest", 'X', -1.5 * breath), ("Neck1", 'X', 1.5 * breath),
            ("Neck1", 'Z', look * 0.45), ("Neck2", 'Z', look * 0.3), ("Head", 'Z', look * 0.25),
            ("Crest", 'X', flick),
            ("WingUpper.L", 'Y', -2 * (breath + 1) / 2), ("WingUpper.R", 'Y', 2 * (breath + 1) / 2),
            ("Tail1", 'Z', 7 * wave(f, 120)), ("Tail2", 'Z', 9 * wave(f, 120, -0.08)), ("Tail3", 'Z', 11 * wave(f, 120, -0.16)),
            ("Tail4", 'Z', 12 * wave(f, 120, -0.24))]

def build_idle():
    frames = list(range(0, 121, 4)) + [58, 60, 62]
    return make_action("Griffin_Idle", sorted(set(frames)), idle_pose)

def render_clip(prefix, view=(0.8, -0.8, 0.4), step=2, res=(720, 600), ortho=False, centre=(0, 0.3, 4.6), lens=88):
    """Frames to MaP/_review/<prefix>/fNNNN.png (workbench, temporary camera, nothing left behind)."""
    import os
    from mathutils import Vector
    sc = bpy.context.scene
    lo = bpy.data.objects["Griffin"]
    out = f"/Users/majorm/HMG/MaP/_review/{prefix}"
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(out):
        os.remove(os.path.join(out, fn))
    hidden = {o: o.hide_render for o in sc.objects}
    for o in sc.objects:
        o.hide_render = o is not lo
    cam = bpy.data.objects.new("TmpRevCam", bpy.data.cameras.new("TmpRevCam"))
    sc.collection.objects.link(cam)
    prev = (sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.frame_current)
    sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = res
    sh = sc.display.shading
    sh.light, sh.color_type, sh.background_type, sh.background_color = 'STUDIO', 'TEXTURE', 'VIEWPORT', (0.86, 0.9, 0.96)
    d = Vector(view).normalized()
    ctr = Vector(centre)
    cam.location = ctr + d * 40
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    cam.data.ortho_scale = 17
    cam.data.lens = lens
    n = 0
    for f in range(sc.frame_start, sc.frame_end, step):
        sc.frame_set(f)
        sc.render.filepath = f"{out}/f{n:04d}.png"
        bpy.ops.render.render(write_still=True)
        n += 1
    sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, fc = prev
    sc.frame_set(fc)
    for o, h in hidden.items():
        o.hide_render = h
    cd = cam.data
    bpy.data.objects.remove(cam, do_unlink=True); bpy.data.cameras.remove(cd)
    return out, n

# ---------------------------------------------------------------- walk
# A lateral-sequence walk (left hind, left fore, right hind, right fore, a quarter cycle apart),
# in place: the feet slide back on the ground while the creature's code moves it forward.
# The legs are solved by IK to foot targets, then everything is copied into plain bone keys with
# normal inheritance (what Roblox imports), and the IK is removed again.
WALK_T = 40            # frames per cycle at 30 fps (1.33 s)
STRIDE = 2.4           # units each foot travels per cycle (3 studs)
STANCE = 0.6           # share of the cycle a foot is on the ground
WALK_SPEED = STRIDE / (STANCE * WALK_T / 30)   # units a second the code should move it (x1.25 for studs)
FEET = {  # target bone, chain parent, ground point (the IK target: the paw's or the hock's head), phase, lift
    "FL": ("FrontLower.L", "FrontPaw.L", (0.9, -4.6, 0.6), 0.25, 1.0),
    "FR": ("FrontLower.R", "FrontPaw.R", (-0.9, -4.6, 0.6), 0.75, 1.0),
    "RL": ("Shin.L", "Foot.L", (1.35, 0.0, 0.6), 0.0, 0.9),
    "RR": ("Shin.R", "Foot.R", (-1.35, 0.0, 0.6), 0.5, 0.9),
}

def foot_at(f, g0, phase, lift):
    from mathutils import Vector
    u = (f / WALK_T - phase) % 1.0
    x, y, z = g0
    if u < STANCE:
        return Vector((x, y - STRIDE / 2 + STRIDE * (u / STANCE), z)), 0.0
    s = (u - STANCE) / (1 - STANCE)
    e = s * s * (3 - 2 * s)
    return Vector((x, y + STRIDE / 2 - STRIDE * e, z + lift * math.sin(math.pi * s))), math.sin(math.pi * s)

def walk_body(f):
    b2 = math.sin(4 * math.pi * f / WALK_T)          # twice a cycle: each front step
    b1 = math.sin(2 * math.pi * f / WALK_T)
    return [("Chest", 'X', -1.2 * b2), ("Neck1", 'X', 2.0 * b2), ("Head", 'X', -1.0 * b2),
            ("Pelvis", 'Z', 2.5 * b1), ("Chest", 'Z', -3.0 * b1), ("Neck1", 'Z', 2.0 * b1),
            ("WingUpper.L", 'Y', -1.5 * b2), ("WingUpper.R", 'Y', 1.5 * b2),
            ("Tail1", 'Z', 6 * wave(f, WALK_T, -0.1)), ("Tail2", 'Z', 8 * wave(f, WALK_T, -0.2)),
            ("Tail3", 'Z', 10 * wave(f, WALK_T, -0.3)), ("Tail4", 'Z', 12 * wave(f, WALK_T, -0.4)),
            ("Tail1", 'X', 3)]

def build_walk():
    from mathutils import Vector, Matrix
    r = rig()
    sc = bpy.context.scene
    if r.animation_data:
        r.animation_data.action = None
    # IK targets and constraints
    targets = {}
    for k, (bone, end, g0, ph, lift) in FEET.items():
        e = bpy.data.objects.get(f"IK_{k}") or bpy.data.objects.new(f"IK_{k}", None)
        if e.name not in sc.collection.objects:
            sc.collection.objects.link(e)
        targets[k] = e
        pb = r.pose.bones[bone]
        for c in list(pb.constraints):
            pb.constraints.remove(c)
        ik = pb.constraints.new('IK'); ik.target = e; ik.chain_count = 2; ik.use_stretch = False
        r.data.bones[end].use_inherit_rotation = False
    frames = list(range(0, WALK_T + 1))
    captured = {}
    for f in frames:
        apply(walk_body(f))
        r.pose.bones["Root"].location = (0, 0.07 * math.cos(4 * math.pi * f / WALK_T), 0)  # Root's Y is up
        ups = {}
        for k, (bone, end, g0, ph, lift) in FEET.items():
            p, up = foot_at(f, g0, ph, lift)
            targets[k].location = p
            ups[end] = up
            r.pose.bones[end].matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        # paws and hind feet, turned about the world X axis (their own axes differ): the raised-paw
        # side is turned flat when down (its rest shape points down) and curls in the air; the
        # other paw curls in the air; hind feet tip their toes a little while lifted.
        for end, up in ups.items():
            if end == "FrontPaw.L":
                deg = -90 + 70 * up
            elif end == "FrontPaw.R":
                deg = 25 * up
            else:
                deg = 10 * up
            pb = r.pose.bones[end]
            h = pb.head.copy()
            pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
            bpy.context.view_layer.update()
        captured[f] = {pb.name: pb.matrix.copy() for pb in r.pose.bones}
    # copy into plain keys with normal inheritance, IK gone
    for k, (bone, end, g0, ph, lift) in FEET.items():
        pb = r.pose.bones[bone]
        for c in list(pb.constraints):
            pb.constraints.remove(c)
        r.data.bones[end].use_inherit_rotation = True
    for e in targets.values():
        bpy.data.objects.remove(e, do_unlink=True)
    old = bpy.data.actions.get("Griffin_Walk")
    if old:
        bpy.data.actions.remove(old)
    r.animation_data_create()
    act = bpy.data.actions.new("Griffin_Walk"); act.use_fake_user = True
    r.animation_data.action = act
    order = [b.name for b in r.data.bones]  # parents come before children in this list
    for f in frames:
        for pb in r.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        for name in order:
            pb = r.pose.bones[name]
            pb.matrix = captured[f][name]
            bpy.context.view_layer.update()
        key(f)
    sc.frame_start, sc.frame_end = 0, WALK_T
    return act

# ---------------------------------------------------------------- take-off, glide, land
# In place, like the walk: the creature's code lifts it, flies the lap and banks it into turns;
# these only move the body. Take-off and land play once; the glide loops.
SPREAD = [  # wings opened from their swept-back rest into a flight span
    ("WingUpper.L", 'Z', -50), ("WingUpper.R", 'Z', 50),
    ("WingFore.L", 'Z', -15), ("WingFore.R", 'Z', 15),
    ("WingHand.L", 'Z', -10), ("WingHand.R", 'Z', 10),
]
TUCK = [  # the flight posture: body pitched level, legs folded up and back, tail streaming,
    # neck lifted back so the head looks ahead
    ("Pelvis", 'X', 28),
    ("FrontUpper.L", 'X', 70), ("FrontLower.L", 'X', -60), ("FrontPaw.L", 'X', 20),
    ("FrontUpper.R", 'X', 75), ("FrontLower.R", 'X', -95), ("FrontPaw.R", 'X', 30),
    ("Thigh.L", 'X', 75), ("Thigh.R", 'X', 75), ("Shin.L", 'X', 35), ("Shin.R", 'X', 35),
    ("Foot.L", 'X', 40), ("Foot.R", 'X', 40),
    ("Tail1", 'X', -14), ("Neck1", 'X', -16), ("Head", 'X', -12),
]

def blend(a, b, t):
    """Mix two specs: a at t=0, b at t=1 (bones missing from one count as 0)."""
    out = [(n, ax, d * (1 - t)) for n, ax, d in a] + [(n, ax, d * t) for n, ax, d in b]
    return [x for x in out if abs(x[2]) > 1e-4]

def flap(phase, amp, spread_t=1.0):
    """One wingbeat (phase 0..1): down then up. The forearm and hand trail the upper wing."""
    up = math.cos(2 * math.pi * phase)
    lag = math.cos(2 * math.pi * (phase - 0.12))
    return [("WingUpper.L", 'Y', -amp * up), ("WingUpper.R", 'Y', amp * up),
            ("WingFore.L", 'Y', -0.5 * amp * lag), ("WingFore.R", 'Y', 0.5 * amp * lag)]

TAKEOFF_T, GLIDE_T, LAND_T = 45, 60, 40

def takeoff_pose(f):
    t = f / TAKEOFF_T
    crouch = math.sin(math.pi * min(1, f / 12)) if f < 12 else 0          # dip before the jump
    open_t = min(1, f / 8)                                                # wings snap open first
    tuck_t = max(0, min(1, (f - 14) / 20))                                # legs fold after the jump
    spec = blend([], SPREAD, open_t) + blend([], TUCK, tuck_t)
    spec += [("Pelvis", 'X', 6 * crouch), ("Chest", 'X', 8 * crouch - 6 * tuck_t)]
    if f >= 6:   # three heavy wingbeats, slowing into the glide
        beats = (f - 6) / 13.0
        amp = 40 * (1 - 0.6 * max(0, (beats - 2) / 1.0)) if beats < 3 else 40 * 0.4 * (1 - (f - 45) / 1)
        if beats < 3:
            spec += flap(beats % 1, amp)
    return spec

def glide_pose(f):
    """2 s loop: wings held wide with a slow soar and tip flex, one soft beat, the tail steering."""
    s = wave(f, GLIDE_T)
    spec = list(SPREAD) + list(TUCK)
    spec += [("WingUpper.L", 'Y', -6 * s), ("WingUpper.R", 'Y', 6 * s),
             ("WingHand.L", 'Y', -5 * wave(f, GLIDE_T, -0.15)), ("WingHand.R", 'Y', 5 * wave(f, GLIDE_T, -0.15)),
             ("Tail2", 'Z', 6 * wave(f, GLIDE_T, 0.25)), ("Tail3", 'Z', 8 * wave(f, GLIDE_T, 0.15)),
             ("Neck2", 'Z', 4 * wave(f, GLIDE_T, 0.25)), ("Chest", 'X', -2 * s)]
    if 40 <= f <= 56:   # one soft beat late in the loop
        spec += flap((f - 40) / 16, 18)
    return spec

def land_pose(f):
    """1.33 s: wings flare up and forward to brake, two back-beats, legs reach for the ground,
    then wings fold back to rest and the body settles into the idle stance."""
    t = f / LAND_T
    fold = max(0, min(1, (f - 24) / 14))                  # wings back to rest at the end
    legs = 1 - max(0, min(1, (f - 4) / 14))               # tuck releases as it reaches down
    spec = blend([], SPREAD, 1 - fold) + blend([], TUCK, legs)
    flare = math.sin(math.pi * min(1, f / 24))
    spec += [("Chest", 'X', -10 * flare), ("Pelvis", 'X', -4 * flare), ("Head", 'X', 6 * flare),
             ("WingUpper.L", 'Y', -25 * flare * (1 - fold)), ("WingUpper.R", 'Y', 25 * flare * (1 - fold))]
    if 4 <= f <= 24:
        spec += flap((f - 4) / 10, 22 * (1 - fold))
    impact = math.sin(math.pi * max(0, min(1, (f - 22) / 10))) if f >= 22 else 0   # absorb the landing
    spec += [("Pelvis", 'X', 5 * impact), ("Chest", 'X', 6 * impact)]
    return spec

def build_flight():
    a = make_action("Griffin_TakeOff", list(range(0, TAKEOFF_T + 1)), takeoff_pose)
    b = make_action("Griffin_Glide", list(range(0, GLIDE_T + 1)), glide_pose)
    c = make_action("Griffin_Land", list(range(0, LAND_T + 1)), land_pose)
    return a, b, c

def render_flight_preview(prefix="clip_flight"):
    """A preview only: the rig on a temporary mover so the take-off rises, the glide carries on
    and banks, the landing comes down. Two views per frame: a wide side shot and a chase shot."""
    import os
    from mathutils import Vector, Euler
    sc = bpy.context.scene
    r = rig(); lo = bpy.data.objects["Griffin"]
    out = f"/Users/majorm/HMG/MaP/_review/{prefix}"
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(out):
        os.remove(os.path.join(out, fn))
    mover = bpy.data.objects.new("TmpMover", None); sc.collection.objects.link(mover)
    r.parent = mover
    hidden = {o: o.hide_render for o in sc.objects}
    for o in sc.objects:
        o.hide_render = o is not lo
    cam = bpy.data.objects.new("TmpRevCam", bpy.data.cameras.new("TmpRevCam")); sc.collection.objects.link(cam)
    prev = (sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sh = sc.display.shading
    sh.light, sh.color_type, sh.background_type, sh.background_color = 'STUDIO', 'TEXTURE', 'VIEWPORT', (0.70, 0.84, 0.97)
    segs = [("Griffin_TakeOff", TAKEOFF_T), ("Griffin_Glide", GLIDE_T), ("Griffin_Glide", GLIDE_T), ("Griffin_Land", LAND_T)]
    total = sum(n for _, n in segs)
    def path(g):
        t0, t1, t2 = TAKEOFF_T, TAKEOFF_T + 2 * GLIDE_T, total
        if g < t0:
            u = g / t0; e = u * u * (3 - 2 * u)
            return Vector((0, -6 * u, 7 * e)), 0.0
        if g < t1:
            u = (g - t0) / (t1 - t0)
            return Vector((0, -6 - 22 * u, 7 + 0.4 * math.sin(2 * math.pi * u))), 22 * math.sin(math.pi * u)
        u = (g - t1) / (t2 - t1); e = 1 - (1 - u) * (1 - u)
        return Vector((0, -28 - 5 * e, 7 * (1 - u * u * (3 - 2 * u)))), 0.0
    g = 0; n = 0
    for act, length in segs:
        r.animation_data.action = bpy.data.actions[act]
        for f in range(0, length, 2):
            sc.frame_set(f)
            p, bank = path(g)
            mover.location = p
            mover.rotation_euler = Euler((0, math.radians(-bank), 0))
            bpy.context.view_layer.update()
            # wide side shot
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = 38
            cam.location = (70, -16, 7); cam.rotation_euler = (math.radians(90), 0, math.radians(90))
            sc.render.filepath = f"{out}/w{n:04d}.png"; bpy.ops.render.render(write_still=True)
            # chase shot: behind, above and to the side, looking at the creature
            cam.data.type = 'PERSP'; cam.data.lens = 35
            tgt = p + Vector((0, 0, 4.5))
            cam.location = tgt + Vector((22, 20, 9))
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = f"{out}/c{n:04d}.png"; bpy.ops.render.render(write_still=True)
            g += 2; n += 1
    r.parent = None
    r.matrix_world = Matrix.Identity(4)
    sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = prev
    for o, h in hidden.items():
        o.hide_render = h
    bpy.data.objects.remove(mover, do_unlink=True)
    cd = cam.data; bpy.data.objects.remove(cam, do_unlink=True); bpy.data.cameras.remove(cd)
    return out, n

# ---------------------------------------------------------------- hover (Nov 10, replaces the glide lap)
# The hybrid's air time is a hover over its own home: it lifts off flapping, floats in place with
# steady wingbeats, and settles back down. No travelling, no flight posture: the body stays
# upright, the legs hang relaxed. The code lifts it to its hover height; these animate the body.
HOVER_BEAT = 18                 # frames per wingbeat (0.6 s)
HOVER_T = 2 * HOVER_BEAT        # loop: two beats
UP_TAKEOFF_T, UP_LAND_T = 30, 36
HOVER_WINGS = [  # wings opened up and out for hovering; the stroke is centred high, so the wings
    # beat between well above the back and about level, never hanging down the sides
    ("WingUpper.L", 'Z', -40), ("WingUpper.R", 'Z', 40),
    ("WingUpper.L", 'Y', -22), ("WingUpper.R", 'Y', 22),
    ("WingFore.L", 'Z', -12), ("WingFore.R", 'Z', 12),
]
HANG = [  # in the air the stance softens: both forelegs hang the same way (upper arm a touch
    # forward, forearm straight down, paw hanging loose), hind legs relaxed, tail hanging a little,
    # head eased forward. The raised forepaw's joints differ from the other's, so its turns differ
    # to reach the same shape (angles worked out from each bone's direction).
    ("FrontUpper.R", 'X', 20), ("FrontLower.R", 'X', 4), ("FrontPaw.R", 'X', 71),
    ("FrontUpper.L", 'X', -7), ("FrontLower.L", 'X', 107), ("FrontPaw.L", 'X', -85),
    ("Thigh.L", 'X', 22), ("Thigh.R", 'X', 22), ("Shin.L", 'X', -12), ("Shin.R", 'X', -12),
    ("Foot.L", 'X', 45), ("Foot.R", 'X', 45),
    ("Tail1", 'X', 10), ("Tail2", 'X', 8),
    ("Neck1", 'X', 5), ("Head", 'X', -3),
]

def hover_beat(phase, amp):
    """A hovering stroke: the wing sweeps down and a little forward, then up and back; the
    forearm trails the upper wing."""
    down = math.cos(2 * math.pi * phase)            # +1 top of the stroke, -1 bottom
    lag = math.cos(2 * math.pi * (phase - 0.12))
    sweep = math.sin(2 * math.pi * phase)
    return [("WingUpper.L", 'Y', -amp * down), ("WingUpper.R", 'Y', amp * down),
            ("WingUpper.L", 'Z', -8 * sweep), ("WingUpper.R", 'Z', 8 * sweep),
            ("WingFore.L", 'Y', -0.5 * amp * lag), ("WingFore.R", 'Y', 0.5 * amp * lag)]

def bob_at(phase):
    """The body rides each downstroke: up as the wings come down (Root's Y is up)."""
    return 0.18 * -math.cos(2 * math.pi * (phase - 0.25))

def hover_pose(f):
    ph = (f % HOVER_BEAT) / HOVER_BEAT
    spec = list(HOVER_WINGS) + list(HANG) + hover_beat(ph, 34)
    spec += [("Chest", 'X', 2 * math.cos(2 * math.pi * ph)), ("Neck1", 'X', -2 * math.cos(2 * math.pi * ph)),
             ("Tail3", 'Z', 6 * wave(f, HOVER_T)), ("Tail4", 'Z', 8 * wave(f, HOVER_T, -0.1)),
             ("Head", 'Z', 6 * wave(f, 2 * HOVER_T))]
    return spec

def up_takeoff_pose(f):
    open_t = min(1, f / 8)
    hang_t = max(0, min(1, (f - 6) / 14))
    crouch = math.sin(math.pi * f / 10) if f < 10 else 0
    spec = blend([], HOVER_WINGS, open_t) + blend([], HANG, hang_t)
    spec += [("Pelvis", 'X', 5 * crouch), ("Chest", 'X', 6 * crouch)]
    if f >= 6:   # strokes building into the hover's rhythm, in phase with it at the end
        ph = ((f - 6) % HOVER_BEAT) / HOVER_BEAT
        spec += hover_beat(ph, 34 * min(1, (f - 6) / 6 + 0.4))
    return spec

def up_land_pose(f):
    fold = max(0, min(1, (f - 20) / 14))           # wings back to rest at the end
    hang = 1 - max(0, min(1, (f - 8) / 14))        # legs reach down for the floor
    spec = blend([], HOVER_WINGS, 1 - fold) + blend([], HANG, hang)
    if f < 24:
        ph = (f % HOVER_BEAT) / HOVER_BEAT
        spec += hover_beat(ph, 34 * (1 - f / 24))
    impact = math.sin(math.pi * max(0, min(1, (f - 18) / 10))) if f >= 18 else 0
    spec += [("Pelvis", 'X', 5 * impact), ("Chest", 'X', 6 * impact)]
    return spec

def build_hover():
    r = rig()
    for old in ("Griffin_TakeOff", "Griffin_Glide", "Griffin_Land", "Griffin_Hover"):
        if old in bpy.data.actions:
            bpy.data.actions.remove(bpy.data.actions[old])
    acts = []
    for name, n, fn, bob in (("Griffin_TakeOff", UP_TAKEOFF_T, up_takeoff_pose, False),
                             ("Griffin_Hover", HOVER_T, hover_pose, True),
                             ("Griffin_Land", UP_LAND_T, up_land_pose, False)):
        r.animation_data_create()
        act = bpy.data.actions.new(name); act.use_fake_user = True
        r.animation_data.action = act
        for f in range(0, n + 1):
            apply(fn(f))
            if bob:
                r.pose.bones["Root"].location = (0, bob_at((f % HOVER_BEAT) / HOVER_BEAT), 0)
            key(f)
        acts.append(act)
    return acts

def render_hover_preview(prefix="clip_hover", height=5.0):
    """Preview only: a temporary mover lifts the rig to its hover height during the take-off,
    holds it through three hover loops, and lowers it on the landing."""
    import os
    from mathutils import Vector
    sc = bpy.context.scene
    r = rig(); lo = bpy.data.objects["Griffin"]
    out = f"/Users/majorm/HMG/MaP/_review/{prefix}"
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(out):
        os.remove(os.path.join(out, fn))
    mover = bpy.data.objects.new("TmpMover", None); sc.collection.objects.link(mover)
    r.parent = mover
    hidden = {o: o.hide_render for o in sc.objects}
    for o in sc.objects:
        o.hide_render = o is not lo
    cam = bpy.data.objects.new("TmpRevCam", bpy.data.cameras.new("TmpRevCam")); sc.collection.objects.link(cam)
    prev = (sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = 900, 760
    sh = sc.display.shading
    sh.light, sh.color_type, sh.background_type, sh.background_color = 'STUDIO', 'TEXTURE', 'VIEWPORT', (0.70, 0.84, 0.97)
    tgt = Vector((0, 0, 6.5))
    cam.data.type = 'PERSP'; cam.data.lens = 55
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    ground = bpy.context.active_object; ground.name = "TmpGround"
    gm = bpy.data.materials.new("TmpGround"); gm.diffuse_color = (0.35, 0.62, 0.3, 1); ground.data.materials.append(gm)
    ground.hide_render = False
    cam.location = tgt + Vector((24, -26, 6))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    segs = [("Griffin_Idle", 20, None), ("Griffin_TakeOff", UP_TAKEOFF_T, "up")] + \
           [("Griffin_Hover", HOVER_T, "hold")] * 3 + [("Griffin_Land", UP_LAND_T, "down"), ("Griffin_Idle", 20, None)]
    n = 0
    for act, length, mode in segs:
        r.animation_data.action = bpy.data.actions[act]
        for f in range(0, length, 1 if mode else 2):
            sc.frame_set(f)
            u = f / length
            z = {"up": height * (u * u * (3 - 2 * u)), "hold": height, "down": height * (1 - u * u * (3 - 2 * u)) if u < 0.75 else 0.0}.get(mode, 0.0)
            if mode == "down" and u < 0.75:
                k = u / 0.75; z = height * (1 - k * k * (3 - 2 * k))
            mover.location = (0, 0, z)
            bpy.context.view_layer.update()
            sc.render.filepath = f"{out}/f{n:04d}.png"; bpy.ops.render.render(write_still=True)
            n += 1
    r.parent = None
    r.matrix_world = Matrix.Identity(4)
    sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = prev
    for o, h in hidden.items():
        o.hide_render = h
    bpy.data.objects.remove(mover, do_unlink=True)
    gme = ground.data; bpy.data.objects.remove(ground, do_unlink=True); bpy.data.meshes.remove(gme); bpy.data.materials.remove(gm)
    cd = cam.data; bpy.data.objects.remove(cam, do_unlink=True); bpy.data.cameras.remove(cd)
    r.animation_data.action = bpy.data.actions["Griffin_Idle"]
    return out, n

# ---------------------------------------------------------------- signature (the reveal, Epic and up)
# 2.5 s, plays once after the creature bursts out of the orb: a small gather, then it rears up
# heraldic, wings thrown high, forepaws lifted, tail curled, head held level and proud (never
# tipped back); one big wingbeat at the top; then it settles back into the idle stance.
SIG_T = 75

def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def signature_pose(f):
    gather = math.sin(math.pi * min(1, f / 12)) if f < 12 else 0
    rise = ease((f - 10) / 16)                          # up by frame 26
    settle = ease((f - 56) / 18)                        # back down by the end
    up = rise * (1 - settle)
    spec = [("Pelvis", 'X', 6 * gather - 22 * up), ("Thigh.L", 'X', -6 * gather + 22 * up), ("Thigh.R", 'X', -6 * gather + 22 * up),
            ("Chest", 'X', 5 * gather - 8 * up),
            ("Neck1", 'X', 6 * up), ("Head", 'X', 14 * up),                 # head kept level as the body rears
            ("WingUpper.L", 'Z', -25 * up), ("WingUpper.R", 'Z', 25 * up),
            ("WingUpper.L", 'Y', -55 * up), ("WingUpper.R", 'Y', 55 * up),
            ("WingFore.L", 'Y', -20 * up), ("WingFore.R", 'Y', 20 * up),
            ("WingHand.L", 'Y', -10 * up), ("WingHand.R", 'Y', 10 * up),
            ("FrontUpper.L", 'X', -30 * up), ("FrontLower.L", 'X', 10 * up),  # the raised paw lifts higher
            ("FrontUpper.R", 'X', -35 * up), ("FrontLower.R", 'X', 40 * up), ("FrontPaw.R", 'X', 50 * up),
            ("Tail1", 'X', 14 * up), ("Tail2", 'X', 16 * up), ("Tail3", 'X', 16 * up), ("Tail4", 'X', 10 * up)]
    if 34 <= f <= 50:   # one big beat at the top, the wings flung wider
        ph = (f - 34) / 16
        b = math.sin(math.pi * ph)
        spec += [("WingUpper.L", 'Y', 22 * b), ("WingUpper.R", 'Y', -22 * b),
                 ("WingFore.L", 'Y', 12 * math.sin(math.pi * max(0, ph - 0.1))), ("WingFore.R", 'Y', -12 * math.sin(math.pi * max(0, ph - 0.1)))]
    if 26 <= f <= 31:   # the crest snaps up as it reaches the top
        spec += [("Crest", 'X', -16 * math.sin(math.pi * (f - 26) / 5))]
    return spec

def build_signature():
    return make_action("Griffin_Signature", list(range(0, SIG_T + 1)), signature_pose)

# ---------------------------------------------------------------- signature v2 (fluid)
# v1 moved every bone together on one ease and then froze. v2: the body leads and everything
# else follows a few frames behind (pelvis, chest, neck, head; wing upper, forearm, hand; tail
# segment by segment), each part springs past its mark and settles, and nothing ever stops:
# during the hold it breathes, the wings soar and the head and tail keep drifting.
SIG2_T = 100

def spring(t, k=5.5, w=9.0):
    """0 -> 1 with a springy overshoot and settle (t in seconds-ish units)."""
    if t <= 0:
        return 0.0
    return 1 - math.exp(-k * t) * (math.cos(w * t) + (k / w) * math.sin(w * t))

def sig_amount(f, delay, rise_at=8, fall_at=56):
    """How far into the rear-up this part is: springs up after its delay, springs back down later
    (the delay holds on the way down too, so the lead parts drop first)."""
    up = spring((f - rise_at - delay) / 30)
    down = spring((f - fall_at - delay) / 30, k=4.5, w=7.0)
    return up * (1 - down)

SIG2_PARTS = [  # bone, axis, degrees at full, delay in frames
    ("Pelvis", 'X', -22, 0), ("Thigh.L", 'X', 22, 0), ("Thigh.R", 'X', 22, 0),
    ("Chest", 'X', -9, 2), ("Neck1", 'X', 7, 4), ("Head", 'X', 13, 6),
    ("FrontUpper.L", 'X', -30, 3), ("FrontLower.L", 'X', 12, 6),
    ("FrontUpper.R", 'X', -36, 5), ("FrontLower.R", 'X', 42, 8), ("FrontPaw.R", 'X', 50, 11),
    ("WingUpper.L", 'Z', -25, 3), ("WingUpper.R", 'Z', 25, 3),
    ("WingUpper.L", 'Y', -55, 4), ("WingUpper.R", 'Y', 55, 4),
    ("WingFore.L", 'Y', -20, 7), ("WingFore.R", 'Y', 20, 7),
    ("WingHand.L", 'Y', -12, 10), ("WingHand.R", 'Y', 12, 10),
    ("Tail1", 'X', 14, 4), ("Tail2", 'X', 16, 7), ("Tail3", 'X', 16, 10), ("Tail4", 'X', 12, 13),
]

def signature2_pose(f):
    gather = math.sin(math.pi * f / 10) if f < 10 else 0
    spec = [("Pelvis", 'X', 6 * gather), ("Chest", 'X', 5 * gather), ("Neck1", 'X', -4 * gather),
            ("WingUpper.L", 'Y', 6 * gather), ("WingUpper.R", 'Y', -6 * gather)]
    for bone, axis, deg, d in SIG2_PARTS:
        spec.append((bone, axis, deg * sig_amount(f, d)))
    hold = sig_amount(f, 0)
    # alive while up: a slow sway through the body, breathing, wings soaring, head and tail drifting
    t = f / 30
    spec += [("Pelvis", 'Z', 3 * hold * math.sin(2 * math.pi * t * 0.6)),
             ("Chest", 'Z', -2.5 * hold * math.sin(2 * math.pi * (t * 0.6 - 0.1))),
             ("Chest", 'X', -1.5 * hold * math.sin(2 * math.pi * t * 0.9)),
             ("Neck1", 'Z', 6 * hold * math.sin(2 * math.pi * (t * 0.45 - 0.2))),
             ("Head", 'Z', 5 * hold * math.sin(2 * math.pi * (t * 0.45 - 0.3))),
             ("WingUpper.L", 'Y', -5 * hold * math.sin(2 * math.pi * t * 0.8)),
             ("WingUpper.R", 'Y', 5 * hold * math.sin(2 * math.pi * t * 0.8)),
             ("WingHand.L", 'Y', -6 * hold * math.sin(2 * math.pi * (t * 0.8 - 0.15))),
             ("WingHand.R", 'Y', 6 * hold * math.sin(2 * math.pi * (t * 0.8 - 0.15))),
             ("Tail3", 'Z', 7 * hold * math.sin(2 * math.pi * (t * 0.7 - 0.2))),
             ("Tail4", 'Z', 10 * hold * math.sin(2 * math.pi * (t * 0.7 - 0.3)))]
    # one big beat at the top, rolling from the shoulder out to the tips, with a flutter after
    for bone, sgn, d, amp in (("WingUpper", 1, 0, 24), ("WingFore", 1, 3, 16), ("WingHand", 1, 6, 12)):
        u = (f - 34 - d) / 14
        if 0 <= u <= 1.6:
            b = math.sin(math.pi * min(u, 1)) if u <= 1 else -0.25 * math.sin(math.pi * (u - 1) / 0.6)
            spec += [(f"{bone}.L", 'Y', amp * b), (f"{bone}.R", 'Y', -amp * b)]
    # the crest snaps up at the top and springs back
    c = spring((f - 26) / 30, k=7, w=16) * (1 - spring((f - 32) / 30, k=6, w=12))
    spec += [("Crest", 'X', -16 * c)]
    # paws curl as they lift and open at the top
    spec += [("FrontPaw.L", 'X', -15 * math.sin(math.pi * max(0, min(1, (f - 10) / 24))))]
    return spec

def build_signature2():
    if "Griffin_Signature" in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions["Griffin_Signature"])
    return make_action("Griffin_Signature", list(range(0, SIG2_T + 1)), signature2_pose)
