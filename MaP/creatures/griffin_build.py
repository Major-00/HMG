# Griffin, round 1 (Nov 10): silhouette and proportions blockout. Faceted primitives only.
# Facing +X (beak), ground z = 0, 1 Blender unit = 1.25 studs. Target length 16 studs = 12.8 units
# (Epic, Windy Highlands, 3.2x the player). Proportions read off the reference image.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

COL = "Griffin"

def reset():
    c = bpy.data.collections.get(COL)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        c = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(c)
    return c

def mat(name, hexc):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = hexc.lstrip('#')
    rgb = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c ** 2.2 for c in rgb]
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = 0.8
    return m

M = {}
def mats():
    M.update(cream=mat("G_Cream", "#F3E4C6"), tan=mat("G_Tan", "#E2A95C"), orange=mat("G_Orange", "#E8622E"),
             beak=mat("G_Beak", "#F2C230"), claw=mat("G_Claw", "#3B3B42"), eye=mat("G_Eye", "#2FA84F"),
             player=mat("G_Player", "#8A8F9C"))

def obj(name, bm, m, c):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(m)
    c.objects.link(o)
    return o

def blob(name, center, size, m, c, rot=(0, 0, 0), sub=1):
    """A faceted lump: an icosphere scaled to size (full lengths) and rotated (degrees XYZ)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=0.5)
    R = Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z')
    S = Matrix.Diagonal((*size, 1))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R @ S, verts=bm.verts)
    return obj(name, bm, m, c)

def limb(name, a, b, r0, r1, m, c, sides=6):
    """A tapered faceted segment from a to b."""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r0, radius2=r1, depth=(b - a).length)
    d = (b - a).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=bm.verts)
    return obj(name, bm, m, c)

def shard(name, root, tip, width, m, c, thick=0.12, normal=(0, 1, 0)):
    """A pointed feather: flat diamond from root to tip, its broad side facing `normal`."""
    root, tip, n = Vector(root), Vector(tip), Vector(normal).normalized()
    d = tip - root
    side = d.cross(n).normalized() * width / 2
    mid = root + d * 0.35
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in (root, mid + side, tip, mid - side, mid + n * thick, mid - n * thick)]
    r, s1, t, s2, up, dn = vs
    for f in ((r, s1, up), (s1, t, up), (t, s2, up), (s2, r, up), (s1, r, dn), (t, s1, dn), (s2, t, dn), (r, s2, dn)):
        bm.faces.new(f)
    return obj(name, bm, m, c)

def chain(name, pts, radii, m, c, sides=7):
    for i in range(len(pts) - 1):
        limb(f"{name}_{i}", pts[i], pts[i + 1], radii[i], radii[i + 1], m, c, sides)

def ruff(prefix, centre, radii, z_levels, spread, m, c, length=1.6, width=1.3):
    """Shards over the front of a mass, pointing down and a little out: the fluffy cream ruff."""
    cx, cy, cz = centre
    n = 0
    for zi, z in enumerate(z_levels):
        angs = spread[zi % len(spread)]
        for a in angs:
            ar = math.radians(a)
            root = Vector((cx + radii[0] * math.cos(ar), cy + radii[1] * math.sin(ar), z))
            out = Vector((math.cos(ar), math.sin(ar), 0))
            tip = root + out * 0.15 + Vector((0.05, 0, -length))
            shard(f"{prefix}_{n}", root, tip, width, m, c, thick=0.14, normal=out)
            n += 1

def build():
    c = reset(); mats()
    cr, tn, og, bk = M['cream'], M['tan'], M['orange'], M['beak']
    pe = mat("G_Peach", "#F2A35E")
    # body: one continuous mass angled up from the haunch to the chest
    blob("Body", (8.6, 0, 4.3), (6.4, 3.2, 3.3), tn, c, rot=(0, -30, 0))
    blob("Belly", (9.5, 0, 3.2), (3.6, 2.8, 2.0), tn, c, rot=(0, -20, 0))
    for side, s in ((1, "L"), (-1, "R")):
        y = side
        blob(f"Haunch_{s}", (7.0, y * 1.35, 2.9), (3.9, 1.5, 3.6), tn, c, rot=(0, -25, 0))
        chain(f"RearLeg_{s}", [(7.7, y * 1.45, 1.9), (7.2, y * 1.5, 0.55)], [0.6, 0.42], tn, c, 6)
        blob(f"RearFoot_{s}", (8.3, y * 1.5, 0.3), (2.3, 0.9, 0.6), bk, c)
        for k, dy in enumerate((-0.28, 0.0, 0.28)):
            limb(f"RearClaw_{s}{k}", (9.25, y * 1.5 + dy, 0.4), (9.75, y * 1.5 + dy, 0.05), 0.13, 0.02, M['claw'], c, sides=4)
    # chest and neck: one big cream mass leaning forward, rising into the neck under the head
    blob("Chest", (11.2, 0, 6.6), (3.8, 3.5, 4.6), cr, c, rot=(0, 18, 0))
    blob("NeckMass", (11.55, 0, 9.0), (2.7, 2.4, 3.4), cr, c, rot=(0, 12, 0))
    # the ruff: rows of cream shards down the chest and neck front, wider lower down
    ruff("Ruff", (11.4, 0, 0), (1.9, 1.75), [9.8, 9.0, 8.2, 7.4, 6.6, 5.8, 5.0],
         [(-60, -20, 20, 60), (-80, -40, 0, 40, 80), (-60, -20, 20, 60), (-85, -45, 0, 45, 85)], cr, c, length=2.0, width=1.2)
    # front legs: feathered cream upper, yellow scaled lower. Far side (+Y) standing, near side (-Y)
    # raised forward and bent, paw curled: a big part of the proud pose.
    chain("FrontStandUpper", [(11.0, 1.05, 5.4), (11.25, 1.05, 2.9)], [0.85, 0.65], cr, c, 6)
    chain("FrontStandLower", [(11.25, 1.05, 2.9), (11.45, 1.05, 0.6)], [0.5, 0.42], bk, c, 6)
    blob("FrontStandFoot", (11.9, 1.05, 0.32), (1.6, 0.95, 0.65), bk, c)
    chain("FrontRaiseUpper", [(11.3, -1.05, 5.4), (12.55, -1.05, 3.7)], [0.85, 0.65], cr, c, 6)
    chain("FrontRaiseLower", [(12.55, -1.05, 3.7), (12.45, -1.05, 2.3)], [0.5, 0.42], bk, c, 6)
    blob("FrontRaisePaw", (12.75, -1.05, 1.95), (1.3, 0.95, 0.85), bk, c, rot=(0, 35, 0))
    for k, dy in enumerate((-0.3, 0.0, 0.3)):
        limb(f"FrontClawA{k}", (12.45, 1.05 + dy, 0.42), (12.95, 1.05 + dy, 0.05), 0.14, 0.02, M['claw'], c, sides=4)
        limb(f"FrontClawB{k}", (13.15, -1.05 + dy, 1.75), (13.2, -1.05 + dy, 1.15), 0.14, 0.02, M['claw'], c, sides=4)
    # head: bigger, tilted up, beak hooked
    blob("Head", (11.65, 0, 11.0), (2.7, 1.85, 2.0), cr, c, rot=(0, -12, 0))
    blob("Cheek", (11.3, 0, 10.4), (2.0, 1.75, 1.4), cr, c)
    limb("Beak", (12.7, 0, 11.05), (13.95, 0, 10.9), 0.55, 0.08, bk, c, sides=5)
    limb("BeakHook", (13.6, 0, 11.05), (14.0, 0, 10.45), 0.2, 0.03, M['claw'], c, sides=4)
    for s, y in (("L", 0.82), ("R", -0.82)):
        blob(f"Eye_{s}", (12.25, y, 11.35), (0.45, 0.14, 0.4), M['eye'], c)
    # crest: big swept-back shards off the back of the head, plus cheek tufts
    crest = [((10.9, 0, 11.6), (8.2, 0, 12.4), 1.3), ((11.0, 0.35, 11.5), (8.5, 0.4, 12.8), 1.1), ((11.0, -0.35, 11.5), (8.5, -0.4, 12.8), 1.1),
             ((10.7, 0, 11.2), (8.3, 0, 11.4), 1.1), ((10.9, 0.8, 10.8), (9.0, 1.2, 10.3), 1.0), ((10.9, -0.8, 10.8), (9.0, -1.2, 10.3), 1.0),
             ((11.3, 0, 12.0), (9.4, 0, 12.9), 0.9)]
    for i, (r, t, w) in enumerate(crest):
        shard(f"Crest_{i}", r, t, w, cr, c, thick=0.22, normal=(0, 0, 1))
    # tail: from inside the haunch, low along the ground, a feathered tip
    chain("Tail", [(6.0, 0, 2.4), (4.3, 0, 1.7), (2.6, 0, 1.35), (1.4, 0, 1.25)], [0.8, 0.6, 0.42, 0.32], tn, c, 6)
    plume = [((1.8, 0, 1.3), (-0.6, 0, 1.2), 1.1), ((1.9, 0.25, 1.3), (-0.1, 0.4, 0.7), 0.9), ((1.9, -0.25, 1.4), (0.0, -0.3, 1.8), 0.9),
             ((2.3, 0, 1.5), (0.6, 0, 2.15), 0.8), ((2.3, 0, 1.15), (0.7, 0, 0.55), 0.8)]
    for i, (r, t, w) in enumerate(plume):
        shard(f"TailPlume_{i}", r, t, w, og, c, thick=0.16, normal=(0, 0, 1))
    # wings: raised, swept back and canted out; broad and full. A base plate fills the wing,
    # then broad cream coverts along the arm, peach secondaries, and wide orange primaries.
    for side, s in ((1, "L"), (-1, "R")):
        y = 1.95 * side
        sh, wr = Vector((9.8, y, 7.6)), Vector((7.0, y + 1.25 * side, 9.9))
        def lean(v):  # canted out: the higher, the further out
            v = Vector(v)
            return Vector((v.x, v.y + 0.12 * (v.z - 7.6) * side, v.z))
        # the leading edge: one smooth cream band along the arm, so the top of the wing is a clean line
        mid = lean((sh + wr) / 2 + Vector((0.1, 0, -0.35)))
        blob(f"WingEdge_{s}", mid, ((wr - sh).length + 1.2, 0.5, 1.7), cr, c, rot=(0, 39.4, 0))
        for i in range(5):
            t = i / 4
            root = sh.lerp(wr, t) + Vector((0, 0, 0.25))
            shard(f"Covert_{s}_{i}", root, lean(root + Vector((-2.8, 0, -2.4 + 0.3 * t))), 2.7, cr, c, thick=0.3, normal=(0, side, 0))
        for i in range(7):
            t = i / 6
            root = sh.lerp(wr, t) + Vector((-0.6, 0, -0.9))
            shard(f"Secondary_{s}_{i}", root, lean(root + Vector((-3.6, 0, -3.1 + 0.4 * t))), 1.9, pe, c, thick=0.24, normal=(0, side, 0))
        tips = ((-0.4, 6.8), (0.3, 5.6), (1.2, 4.6), (2.4, 4.0), (3.7, 3.8), (5.0, 4.1))
        for i, (tx, tz) in enumerate(tips):
            t = i / (len(tips) - 1)
            root = wr + Vector((0.8 * t, 0, -0.3 - 1.0 * t))
            shard(f"Primary_{s}_{i}", root, lean((tx, wr.y, tz)), 1.8 - 0.2 * t, og, c, thick=0.22, normal=(0, side, 0))
    # the player, for scale: 4 units = 5 studs tall
    blob("Player_Scale", (14.6, -4.0, 2.0), (1.2, 0.8, 4.0), M['player'], c, sub=1)
    return len(c.objects)

if __name__ == "__main__" or True:
    n = build()


def render_views(prefix="/Users/majorm/HMG/MaP/_review/griffin_r1b"):
    import os
    os.makedirs(os.path.dirname(prefix), exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = False; sh.show_cavity = False
    sh.show_object_outline = True; sh.object_outline_color = (0.1, 0.1, 0.12)
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new("World")
    sc.render.resolution_x, sc.render.resolution_y = 1200, 1000
    sc.render.resolution_percentage = 100
    cam = bpy.data.objects.get("RevCam")
    if cam is None:
        cam = bpy.data.objects.new("RevCam", bpy.data.cameras.new("RevCam"))
        sc.collection.objects.link(cam)
    sc.camera = cam
    centre = Vector((7.4, 0, 6.6))
    def shoot(name, loc, ortho, scale=17.5, color_type='MATERIAL', single=(0, 0, 0), bg=(0.86, 0.9, 0.96)):
        cam.location = loc
        cam.rotation_euler = (centre - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO' if ortho else 'PERSP'
        cam.data.ortho_scale = scale
        cam.data.lens = 50
        sh.color_type = color_type; sh.single_color = single
        sh.background_type = 'VIEWPORT'; sh.background_color = bg
        sc.render.filepath = f"{prefix}_{name}.png"
        bpy.ops.render.render(write_still=True)
    shoot("side", (7.4, -40, 6.6), True)
    shoot("front", (40, 0, 6.0), True)
    shoot("threequarter", (24, -26, 13), False)
    sh.light = 'FLAT'; sh.show_object_outline = False
    shoot("silhouette", (7.4, -40, 6.6), True, color_type='SINGLE', single=(0, 0, 0), bg=(1, 1, 1))
    sh.light = 'STUDIO'
    sh.show_object_outline = False
    sc.display.shading.color_type = 'MATERIAL'
