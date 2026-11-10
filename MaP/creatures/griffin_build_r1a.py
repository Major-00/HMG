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

def build():
    c = reset(); mats()
    cr, tn, og = M['cream'], M['tan'], M['orange']
    for side in (1, -1):
        y = 1.0 * side
        s = "L" if side > 0 else "R"
        # legs: rear (sitting: thigh mass, shin flat on the ground), front (one standing, one raised)
        blob(f"Thigh_{s}", (7.0, y * 1.05, 2.9), (3.4, 1.2, 3.0), tn, c, rot=(0, -20, 0))
        limb(f"RearShin_{s}", (7.6, y * 1.25, 1.4), (8.6, y * 1.25, 0.35), 0.45, 0.35, tn, c)
        blob(f"RearFoot_{s}", (9.0, y * 1.25, 0.25), (1.5, 0.75, 0.5), M['beak'], c)
    # front legs: near side (-Y, toward the side camera) raised, far side (+Y) standing
    limb("FrontArm_R", (11.0, 0.9, 5.2), (11.4, 0.9, 0.6), 0.55, 0.4, cr, c)
    blob("FrontFoot_R", (11.75, 0.9, 0.25), (1.2, 0.7, 0.5), M['beak'], c)
    limb("FrontArm_L", (11.1, -0.9, 5.2), (11.7, -0.9, 2.9), 0.55, 0.45, cr, c)
    limb("FrontForearm_L", (11.7, -0.9, 2.9), (12.1, -0.9, 1.7), 0.42, 0.35, M['beak'], c)
    blob("FrontPaw_L", (12.15, -0.9, 1.45), (0.8, 0.7, 0.55), M['beak'], c, rot=(0, 30, 0))
    for i, (x, z, y) in enumerate(((12.6, 0.15, 0.6), (12.6, 0.15, 1.15), (12.5, 1.2, -0.65), (12.5, 1.2, -1.15))):
        limb(f"Claw_{i}", (x - 0.3, y, z + 0.15), (x + 0.15, y, z - 0.1), 0.12, 0.02, M['claw'], c, sides=4)
    # body: angled up from the haunch to the chest
    blob("Body", (8.8, 0, 4.3), (5.6, 2.6, 3.0), tn, c, rot=(0, -32, 0))
    blob("Chest", (10.8, 0, 6.2), (3.2, 2.7, 3.6), cr, c, rot=(0, -15, 0))
    blob("ChestRuff", (11.7, 0, 5.4), (1.8, 2.2, 2.6), cr, c, rot=(0, 15, 0))
    # neck: S-curve up to a small head
    limb("NeckLow", (11.0, 0, 6.8), (11.1, 0, 8.9), 1.25, 0.95, cr, c, sides=7)
    limb("NeckHigh", (11.1, 0, 8.9), (10.85, 0, 10.2), 0.95, 0.8, cr, c, sides=7)
    blob("Head", (11.0, 0, 10.6), (2.0, 1.45, 1.6), cr, c, rot=(0, -8, 0))
    limb("Beak", (11.8, 0, 10.55), (12.85, 0, 10.2), 0.42, 0.06, M['beak'], c, sides=5)
    limb("BeakHook", (12.6, 0, 10.35), (12.9, 0, 9.95), 0.16, 0.03, M['claw'], c, sides=4)
    for s, y in (("L", 0.62), ("R", -0.62)):
        blob(f"Eye_{s}", (11.55, y, 10.9), (0.32, 0.12, 0.3), M['eye'], c)
    # crest: swept-back points
    for i, (tip, w) in enumerate((((7.9, 0, 11.6), 0.9), ((8.4, 0.35, 11.9), 0.7), ((8.4, -0.35, 11.9), 0.7), ((9.1, 0, 12.0), 0.6))):
        shard(f"Crest_{i}", (10.7, tip[1] * 0.5, 11.0), tip, w, cr, c, thick=0.18, normal=(0, 0, 1))
    # tail: a long tapering line to a feathered tip
    limb("TailBase", (5.6, 0, 2.3), (3.2, 0, 1.6), 0.7, 0.45, tn, c)
    limb("TailMid", (3.2, 0, 1.6), (1.6, 0, 1.25), 0.45, 0.3, tn, c)
    for i, (tip, w) in enumerate((((-0.2, 0, 1.25), 0.8), ((0.2, 0.35, 0.9), 0.7), ((0.2, -0.35, 1.6), 0.7), ((0.6, 0.2, 1.9), 0.55))):
        shard(f"TailPlume_{i}", (2.0, 0, 1.3), tip, w, og, c, thick=0.15, normal=(0, 0, 1))
    # wings: raised and swept back, a covert mass along the arm, primaries fanning to points
    for side in (1, -1):
        s = "L" if side > 0 else "R"
        y = 1.55 * side
        sh, wr = Vector((9.6, y, 7.4)), Vector((6.8, y * 1.15, 9.6))
        limb(f"WingArm_{s}", sh, wr, 0.45, 0.3, cr, c)
        blob(f"Coverts_{s}", (7.6, y * 1.12, 7.6), (4.6, 0.45, 2.6), cr, c, rot=(0, -28, 0))
        tips = ((0.0, 6.4), (0.7, 5.2), (1.7, 4.3), (2.9, 3.8), (4.2, 3.9), (5.5, 4.4), (6.8, 5.2))
        for i, (tx, tz) in enumerate(tips):
            t = i / (len(tips) - 1)
            root = wr.lerp(sh, t * 0.75)
            shard(f"Primary_{s}_{i}", root, (tx, y * (1.2 - 0.05 * t), tz), 1.05 - 0.25 * t, og, c, normal=(0, 1, 0))
    # the player, for scale: 4 units = 5 studs tall
    blob("Player_Scale", (14.6, 0, 2.0), (1.2, 0.8, 4.0), M['player'], c, sub=1)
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
    centre = Vector((7.2, 0, 6.0))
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
    shoot("side", (7.2, -40, 6.0), True)
    shoot("front", (40, 0, 6.0), True)
    shoot("threequarter", (24, -26, 13), False)
    shoot("silhouette", (7.2, -40, 6.0), True, color_type='SINGLE', single=(0, 0, 0), bg=(1, 1, 1))
    sh.show_object_outline = False
    sc.display.shading.color_type = 'MATERIAL'
