"""toykit (Nov 11): toy-style creatures. Rigid studded blocks, one bone per moving part, every
vertex fully on one bone (no bending), simple sine-wave loops. Units are studs; creatures face -Y.
    t = Toy("Name"); t.bone(name, pivot, parent); t.seg(...) / t.box(...); obj, arm = t.build()
    clip(arm, "Idle", frames, fn)   # fn(t 0..1) -> {bone: (rx, ry, rz, lift)} in degrees / studs
Bones point straight up: rx pitches (about world X), ry yaws (about world Z), rz rolls (about -Y).
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector

TILE = 1.0  # one stud of texture per stud of size, the same on every part


def stud_image():
    name = "ToyStud"
    if name in bpy.data.images:
        return bpy.data.images[name]
    n = 64
    a = np.full((n, n), 0.80, dtype=np.float32)
    lo, hi, e = int(n * 0.27), int(n * 0.73), 3
    a[lo:hi, lo:hi] = 1.0
    a[lo:lo + e, lo:hi] = 0.60   # the stud's lower edge, in shade
    a[lo:hi, hi - e:hi] = 0.70   # its right edge
    a = np.clip(a, 0, 1)
    img = bpy.data.images.new(name, n, n)
    img.colorspace_settings.name = "Non-Color"   # before the pixels: changing it wipes them
    img.pixels = np.stack([a, a, a, np.ones_like(a)], -1).ravel().tolist()
    img.update()
    img.filepath_raw = "/Users/majorm/HMG/MaP/creatures/ToyStud.png"
    img.file_format = "PNG"
    img.save()
    return img


def mat(name, color, studs=True, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.7
    if studs:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = stud_image()
        tex.interpolation = "Closest"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        ins = {s.identifier: s for s in mix.inputs}
        res = {s.identifier: s for s in mix.outputs}["Result_Color"]
        ins["Factor_Float"].default_value = 1.0
        ins["A_Color"].default_value = (*color, 1)
        nt.links.new(tex.outputs["Color"], ins["B_Color"])
        nt.links.new(res, b.inputs["Base Color"])
        if emit:
            nt.links.new(res, b.inputs["Emission Color"])
    else:
        b.inputs["Base Color"].default_value = (*color, 1)
        if emit:
            b.inputs["Emission Color"].default_value = (*color, 1)
    if emit:
        b.inputs["Emission Strength"].default_value = emit
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m


class Toy:
    def __init__(self, name, scale=1.0):
        self.name, self.scale = name, scale   # scale: build at handy numbers, then size to the ladder
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.uv = self.bm.loops.layers.uv.verify()
        self.bones, self.order, self.mats, self.parts = {}, [], [], 0

    def bone(self, name, pivot, parent=None):
        self.bones[name] = (Vector(pivot) * self.scale, parent)
        self.order.append(name)

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def seg(self, bone, m, p0, p1, s0, s1=None, hint=None):
        """A rigid block from p0 to p1 with cross-section s0=(w, d) at p0 and s1 at p1."""
        k = self.scale
        p0, p1 = Vector(p0) * k, Vector(p1) * k
        s1 = s1 or s0
        s0, s1 = (s0[0] * k, s0[1] * k), (s1[0] * k, s1[1] * k)
        d = (p1 - p0).normalized()
        if hint is None:
            hint = (0, 1, 0) if abs(d.z) > 0.8 else (0, 0, 1)
        ax = d.cross(Vector(hint)).normalized()
        ay = d.cross(ax).normalized()
        gi, vs = self.order.index(bone), []
        for p, s in ((p0, s0), (p1, s1)):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = self.bm.verts.new(p + ax * sx * s[0] / 2 + ay * sy * s[1] / 2)
                v[self.dl][gi] = 1.0
                vs.append(v)
        mi = self._mi(m)
        centre = (p0 + p1) / 2
        for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            f = self.bm.faces.new([vs[i] for i in q])
            f.material_index = mi
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - centre) < 0:
                f.normal_flip()
            n = f.normal
            kk = max(range(3), key=lambda i: abs(n[i]))
            a, b = [i for i in range(3) if i != kk]
            for l in f.loops:
                l[self.uv].uv = (l.vert.co[a] / TILE, l.vert.co[b] / TILE)
        self.parts += 1

    def box(self, bone, m, centre, size):
        c = Vector(centre)
        h = Vector((0, 0, size[2] / 2))
        self.seg(bone, m, c - h, c + h, (size[0], size[1]))

    def orb(self, bone, m, centre, radius):
        """The one smooth part: a small sphere (the orb core). Smooth-shaded, about 100 triangles."""
        k = self.scale
        c = Vector(centre) * k
        gi, mi = self.order.index(bone), self._mi(m)
        vs = bmesh.ops.create_uvsphere(self.bm, u_segments=10, v_segments=6, radius=radius * k)["verts"]
        faces = set()
        for v in vs:
            v.co += c
            v[self.dl][gi] = 1.0
            faces.update(v.link_faces)
        for f in faces:
            f.material_index, f.smooth = mi, True
        self.parts += 1

    def fit(self, length=None, height=None):
        """Sizes the finished creature to the ladder: nose to tail (length), or height for tall upright
        birds. Call it last, before build(). Returns the factor, for clips that move in studs."""
        ys = [v.co.y for v in self.bm.verts]
        zs = [v.co.z for v in self.bm.verts]
        f = length / (max(ys) - min(ys)) if length else height / max(zs)
        for v in self.bm.verts:
            v.co *= f
        for face in self.bm.faces:
            for l in face.loops:
                l[self.uv].uv *= f
        self.bones = {n: (p * f, par) for n, (p, par) in self.bones.items()}
        return f

    def build(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        tris = sum(len(f.verts) - 2 for f in self.bm.faces)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for n in self.order:
            ob.vertex_groups.new(name=n)
        ad = bpy.data.armatures.new(self.name + "_Rig")
        arm = bpy.data.objects.new(self.name + "_Rig", ad)
        bpy.context.scene.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n in self.order:
            piv, par = self.bones[n]
            eb = ad.edit_bones.new(n)
            eb.head, eb.tail, eb.roll = piv, piv + Vector((0, 0, 0.8)), 0
        for n in self.order:
            par = self.bones[n][1]
            if par:
                ad.edit_bones[n].parent = ad.edit_bones[par]
        bpy.ops.object.mode_set(mode="OBJECT")
        ob.parent = arm
        ob.modifiers.new("Rig", "ARMATURE").object = arm
        for pb in arm.pose.bones:
            pb.rotation_mode = "XYZ"
        ob["triangles"], ob["parts"], ob["bones"] = tris, self.parts, len(self.order)
        return ob, arm


def clip(arm, name, frames, fn, step=2):
    """Bakes fn into an action. fn(t) -> {bone: (rx, ry, rz[, lift])}; it must loop over t 0..1."""
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    for f in range(0, frames + 1, step):
        for b, v in fn(f / frames).items():
            pb = arm.pose.bones[b]
            pb.rotation_euler = (math.radians(v[0]), math.radians(v[1]), math.radians(v[2]))
            pb.keyframe_insert("rotation_euler", frame=f)
            if len(v) > 3:
                pb.location = (0, v[3], 0)
                pb.keyframe_insert("location", frame=f)
    act.frame_range = (0, frames)
    return act
