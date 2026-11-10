# The Lob Rings in the official map (Nov 9): replaces training.py's pec-deck machines.
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/lobrings.py").read(), ns); ns["make_lobrings"]()
# Builds Hub_Training (under HubSanctuary, exported with Hub_B9) from scratch:
#  - a Leafy Ring (tier 1) at each of the five homes (moved Nov 9, so big creatures spilling over the
#    fences never cover it): the player stands where the old pec-deck stood, in front of the home's
#    fence, faces -x (Roblox +X) and hits along the home's front; the ring's centre is 18 units
#    (22.5 studs) away, at the mouth of the gap on the home's -x side, centred between the two homes,
#    in front of the fence line, 4.5 up.
#  - markers: LobStand_<n> (where the player stands) and LobRing_<n> (the ring's centre, the target).
#    The game swaps the ring model by the owner's tier; the six tier models live in LobRings_Tiers
#    (not exported yet), each built around its own stand point at the origin of an empty LobTier_<t>.
# The pec-deck machines and their TrainSeat/TrainHinge markers move to ARCHIVE_chestpress_nov9
# (excluded, not exported, never deleted). Ring shapes come from try_ringsmooth.py, at lower
# resolution, with the review markers off; curves are converted to meshes so the exporter sees them.
import bpy, math
from mathutils import Vector, Matrix

RINGS = "/Users/majorm/HMG/MaP/tools/try_ringsmooth.py"
STAND_1 = Vector((114.0, -30.0, 0.0))   # home 1: the old pec-deck seat (114.4, -30.16), on whole units
HOME_STEP = -64.0          # homes are 64 units apart toward -x
DIST = 18.0                # stand to ring centre: lands on the gap's centre (x 96 for home 1)
FACING = -90.0             # the ring designs face -y; turned to face -x
TIERS_AT = Vector((0.0, -400.0, 0.0))   # the tier library, off the hub, 16 apart
NAMES = ["LeafyRing", "FluffyRing", "SplashyRing", "WhirlyRing", "SparklyRing", "StarryRing"]

def _rings():
    ns = {}; exec(open(RINGS).read(), ns)
    ns["markers"] = lambda *a, **k: None
    ns["SPHERE_SEG"] = (12, 8); ns["CURVE_RES"] = 5; ns["BEVEL_RES"] = 2
    ns["C"] = Vector((-1.0, -DIST, 4.5))
    base = {}; exec(open(ns["BASE"]).read(), base)
    ns["_mat"] = base["_mat"]
    for nm, rgb in (("B_Ts_AuroraGreen", (0.25, 0.95, 0.55)), ("B_Ts_AuroraTeal", (0.2, 0.8, 0.95)), ("B_Ts_AuroraViolet", (0.62, 0.38, 0.98))):
        base["_mat"](nm, rgb, 2.0)
    return ns

def _col(name, parent):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        parent.children.link(col)
    return col

def _curves_to_meshes(col):
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in col.objects if o.type == 'CURVE']:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        for f in me.polygons:
            f.use_smooth = True
        name, mw, cu = o.name, o.matrix_world.copy(), o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if cu.users == 0:
            bpy.data.curves.remove(cu)
        mo = bpy.data.objects.new(name, me); me.name = name
        mo.matrix_world = mw
        col.objects.link(mo)

def _clear(col):
    for o in list(col.objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            if isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
            elif isinstance(d, bpy.types.Curve): bpy.data.curves.remove(d)

def _empty(col, name, loc, size=1.0):
    e = bpy.data.objects.get(name)
    if e is None:
        e = bpy.data.objects.new(name, None)
    for c in list(e.users_collection):
        c.objects.unlink(e)
    col.objects.link(e)
    e.location = loc; e.empty_display_size = size
    return e

def make_lobrings():
    ns = _rings()
    C = ns["C"]
    sanct = bpy.data.collections["HubSanctuary"]
    train = bpy.data.collections["Hub_Training"]
    # 1. archive the pec-deck machines (never deleted)
    arch = bpy.data.collections.get("ARCHIVE_chestpress_nov9")
    if arch is None:
        arch = bpy.data.collections.new("ARCHIVE_chestpress_nov9")
        bpy.context.scene.collection.children.link(arch)
    for o in list(train.objects):
        if o.name.startswith(("Hub_Training_F_", "TrainSeat_", "TrainHinge_")):
            train.objects.unlink(o)
            if o.name not in arch.objects:
                arch.objects.link(o)
    def _lc(l):
        if l.collection == arch: return l
        for c in l.children:
            r = _lc(c)
            if r: return r
    lc = _lc(bpy.context.view_layer.layer_collection)
    if lc: lc.exclude = True
    # 2. a Leafy Ring at each home, plus its markers
    _clear(train)
    R = Matrix.Rotation(math.radians(FACING), 4, 'Z')
    for n in range(5):
        stand = STAND_1 + Vector((HOME_STEP * n, 0, 0))   # x 114, 50, -14, -78, -142; rings at 96, 32, -32, -96, -160
        k = ns["SKit"](ns["_mat"]); ns["S"][0](k)
        k.build("Hub_Training_LobRing%d" % (n + 1), train, stand)
        s = _empty(train, "LobStand_%d" % (n + 1), stand); s.rotation_euler = (0, 0, math.radians(FACING))
        _empty(train, "LobRing_%d" % (n + 1), stand + R.to_3x3() @ C, 2.0)
    _curves_to_meshes(train)
    for o in train.objects:   # bake the turn into the meshes, so the exporter reads plain boxes
        if o.type == 'MESH':
            o.data.transform(R); o.data.update()
    # 3. the six tier models, off the hub, not exported
    lib = bpy.data.collections.get("LobRings_Tiers")
    if lib is None:
        lib = bpy.data.collections.new("LobRings_Tiers")
        bpy.context.scene.collection.children.link(lib)
    _clear(lib)
    for t in range(6):
        at = TIERS_AT + Vector((-16.0 * t, 0, 0))
        k = ns["SKit"](ns["_mat"]); ns["S"][t](k)
        k.build("LobTier%d_%s" % (t + 1, NAMES[t]), lib, at)
        _empty(lib, "LobTier_%d" % (t + 1), at)
    _curves_to_meshes(lib)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in train.objects if o.type == 'MESH')
    return {"training_objects": len(train.objects), "training_tris": tris, "archived": len(arch.objects), "tier_objects": len(lib.objects)}
