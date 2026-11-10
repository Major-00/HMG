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

def build():
    c = reset(); mats()
    cr, tn, og, bk = M['cream'], M['tan'], M['orange'], M['beak']
    # body: one continuous mass angled up from the haunch to the chest
    blob("Body", (8.7, 0, 4.4), (6.2, 3.1, 3.2), tn, c, rot=(0, -33, 0))
    blob("Belly", (9.4, 0, 3.3), (3.6, 2.7, 2.0), tn, c, rot=(0, -20, 0))
    blob("Chest", (10.9, 0, 6.3), (3.3, 3.2, 3.7), cr, c, rot=(0, -15, 0))
    for side, s in ((1, "L"), (-1, "R")):
        y = side
        # haunch: a big folded thigh, the shin under it and a long foot flat on the ground
        blob(f"Haunch_{s}", (7.1, y * 1.3, 2.9), (3.8, 1.4, 3.5), tn, c, rot=(0, -25, 0))
        chain(f"RearLeg_{s}", [(7.7, y * 1.2, 1.9), (7.2, y * 1.25, 0.55)], [0.55, 0.4], tn, c, 6)
        blob(f"RearFoot_{s}", (8.3, y * 1.25, 0.28), (2.2, 0.8, 0.55), bk, c)
        for k, dy in enumerate((-0.25, 0.25)):
            limb(f"RearClaw_{s}{k}", (9.2, y * 1.25 + dy, 0.35), (9.65, y * 1.25 + dy, 0.05), 0.12, 0.02, M['claw'], c, sides=4)
    # front legs: far side (+Y) standing, near side (-Y) raised and bent, paw curled
    chain("FrontStand", [(11.0, 0.9, 5.2), (11.3, 0.9, 2.6), (11.45, 0.9, 0.6)], [0.6, 0.45, 0.4], cr, c, 6)
    blob("FrontStandFoot", (11.85, 0.9, 0.28), (1.4, 0.75, 0.55), bk, c)
    chain("FrontRaise", [(11.0, -0.9, 5.2), (11.95, -0.9, 3.3), (11.85, -0.9, 2.1)], [0.6, 0.45, 0.38], cr, c, 6)
    blob("FrontRaisePaw", (12.2, -0.9, 1.75), (0.95, 0.75, 0.6), bk, c, rot=(0, 35, 0))
    for k, dy in enumerate((-0.25, 0.0, 0.25)):
        limb(f"FrontClawA{k}", (12.25, 0.9 + dy, 0.35), (12.7, 0.9 + dy, 0.05), 0.12, 0.02, M['claw'], c, sides=4)
        limb(f"FrontClawB{k}", (12.45, -0.9 + dy, 1.7), (12.55, -0.9 + dy, 1.25), 0.11, 0.02, M['claw'], c, sides=4)
    # neck: an S-curve, forward from the chest then back under the head, a ruff of shards down its front
    chain("Neck", [(10.9, 0, 6.9), (11.55, 0, 8.1), (11.45, 0, 9.3), (11.0, 0, 10.1)], [1.3, 1.05, 0.85, 0.75], cr, c, 7)
    ruff = [((11.9, 0, 8.6), (12.3, 0, 7.2), 1.2), ((12.0, 0.55, 7.7), (12.2, 0.8, 6.1), 1.1), ((12.0, -0.55, 7.7), (12.2, -0.8, 6.1), 1.1),
            ((12.1, 0, 6.8), (12.4, 0, 5.0), 1.3), ((11.9, 0.8, 6.4), (11.9, 1.1, 4.6), 1.1), ((11.9, -0.8, 6.4), (11.9, -1.1, 4.6), 1.1),
            ((12.0, 0, 5.6), (12.0, 0, 3.9), 1.1), ((11.4, 0.0, 9.6), (11.95, 0, 8.4), 0.9)]
    for i, (r, t, w) in enumerate(ruff):
        shard(f"Ruff_{i}", r, t, w, cr, c, thick=0.22, normal=(1, 0, 0.3))
    # head: small, tilted up, beak hooked
    blob("Head", (11.25, 0, 10.75), (2.1, 1.4, 1.55), cr, c, rot=(0, -14, 0))
    blob("Cheek", (11.0, 0, 10.3), (1.5, 1.3, 1.1), cr, c)
    limb("Beak", (12.05, 0, 10.85), (13.0, 0, 10.75), 0.4, 0.07, bk, c, sides=5)
    limb("BeakHook", (12.75, 0, 10.85), (13.05, 0, 10.4), 0.15, 0.03, M['claw'], c, sides=4)
    for s, y in (("L", 0.62), ("R", -0.62)):
        blob(f"Eye_{s}", (11.75, y, 11.05), (0.34, 0.12, 0.3), M['eye'], c)
    # crest: swept back off the back of the head, plus cheek tufts
    crest = [((10.6, 0, 11.3), (8.7, 0, 11.9), 1.0), ((10.7, 0.4, 11.2), (9.0, 0.6, 12.4), 0.8), ((10.7, -0.4, 11.2), (9.0, -0.6, 12.4), 0.8),
             ((10.4, 0, 11.0), (8.9, 0, 11.0), 0.8), ((10.6, 0.6, 10.5), (9.6, 0.9, 10.0), 0.7), ((10.6, -0.6, 10.5), (9.6, -0.9, 10.0), 0.7)]
    for i, (r, t, w) in enumerate(crest):
        shard(f"Crest_{i}", r, t, w, cr, c, thick=0.18, normal=(0, 0, 1))
    # tail: from inside the haunch, low along the ground, a feathered tip
    chain("Tail", [(6.0, 0, 2.4), (4.3, 0, 1.7), (2.6, 0, 1.35), (1.4, 0, 1.25)], [0.75, 0.55, 0.4, 0.3], tn, c, 6)
    plume = [((1.8, 0, 1.3), (-0.4, 0, 1.2), 0.9), ((1.9, 0.2, 1.3), (0.0, 0.3, 0.75), 0.75), ((1.9, -0.2, 1.4), (0.1, -0.2, 1.75), 0.75),
             ((2.3, 0, 1.45), (0.7, 0, 2.05), 0.65), ((2.3, 0, 1.2), (0.8, 0, 0.6), 0.65)]
    for i, (r, t, w) in enumerate(plume):
        shard(f"TailPlume_{i}", r, t, w, og, c, thick=0.15, normal=(0, 0, 1))
    # wings: raised and swept back. Three rows of pointed shards, overlapping: cream coverts along
    # the arm, then the secondaries, then the long primaries fanning off the wrist.
    for side, s in ((1, "L"), (-1, "R")):
        y = 1.75 * side
        sh, wr = Vector((9.7, y, 7.5)), Vector((7.0, y + 1.0 * side, 9.7))
        limb(f"WingArm_{s}", sh, wr, 0.3, 0.22, cr, c, sides=5)
        for i in range(6):
            t = i / 5
            root = sh.lerp(wr, t)
            shard(f"Covert_{s}_{i}", root, root + Vector((-2.4, 0.08 * side, -2.0 + 0.3 * t)), 1.5, cr, c, thick=0.25, normal=(0, side, 0))
        for i in range(6):
            t = i / 5
            root = sh.lerp(wr, t) + Vector((-0.4, -0.05 * side, -0.7))
            shard(f"Secondary_{s}_{i}", root, root + Vector((-3.4, -0.02 * side, -3.0 + 0.4 * t)), 1.3, og, c, thick=0.2, normal=(0, side, 0))
        tips = ((-0.1, 6.5), (0.6, 5.4), (1.5, 4.5), (2.7, 4.0), (4.0, 4.0))
        for i, (tx, tz) in enumerate(tips):
            t = i / (len(tips) - 1)
            root = wr + Vector((0.6 * t, -0.1 * side, -0.3 - 0.6 * t))
            shard(f"Primary_{s}_{i}", root, (tx, y + (0.2 + 0.25 * (tz - 4)) * side, tz), 1.3 - 0.2 * t, og, c, thick=0.2, normal=(0, side, 0))
    # the player, for scale: 4 units = 5 studs tall
    blob("Player_Scale", (14.6, -4.0, 2.0), (1.2, 0.8, 4.0), M['player'], c, sub=1)
    return len(c.objects)

if __name__ == "__main__" or True:
    n = build()


def render_views(prefix="/Users/majorm/HMG/MaP/_review/griffin_r1"):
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
    centre = Vector((7.4, 0, 6.2))
    def shoot(name, loc, ortho, scale=16.5, color_type='MATERIAL', single=(0, 0, 0), bg=(0.86, 0.9, 0.96)):
        cam.location = loc
        cam.rotation_euler = (centre - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO' if ortho else 'PERSP'
        cam.data.ortho_scale = scale
        cam.data.lens = 50
        sh.color_type = color_type; sh.single_color = single
        sh.background_type = 'VIEWPORT'; sh.background_color = bg
        sc.render.filepath = f"{prefix}_{name}.png"
        bpy.ops.render.render(write_still=True)
    shoot("side", (7.4, -40, 6.2), True)
    shoot("front", (40, 0, 6.0), True)
    shoot("threequarter", (24, -26, 13), False)
    sh.light = 'FLAT'; sh.show_object_outline = False
    shoot("silhouette", (7.4, -40, 6.2), True, color_type='SINGLE', single=(0, 0, 0), bg=(1, 1, 1))
    sh.light = 'STUDIO'
    sh.show_object_outline = False
    sc.display.shading.color_type = 'MATERIAL'
