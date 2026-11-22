"""batkit.py: smooth launcher models (Nov 12), in the Lob Rings' style: lathe-turned and tube shapes, smooth
shaded, a few glowing parts. Not the creatures' studded blocks.
A launcher stands along +Z. z = 0 is the bottom of the grip (the pommel ring hangs below it); the hand holds it
around z = 0.3 to 1.2. Overall about 4.2 to 4.8 studs long (the game's first bat is 4.0), the head up to about
1.3 across. 1 unit = 1 stud. One object per launcher, named Launcher_<Name>, one material per colour.
    b = Bat("Spikeheart"); b.lathe([(r, z), ...], MAT); ...; ob = b.build()"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

def mat(name, rgb, emit=0.0, rough=0.45, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m

class Bat:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _add(self, verts, faces, m, M=None, smooth=True):
        vs = [self.bm.verts.new((M @ Vector(v)) if M else Vector(v)) for v in verts]
        mi = self._mi(m)
        for f in faces:
            try:
                face = self.bm.faces.new([vs[i] for i in f])
            except ValueError:
                continue
            face.material_index = mi
            face.smooth = smooth
        return vs

    def lathe(self, prof, m, segs=20, M=None, sx=1.0, sy=1.0, flat=False, facet=False, spin=0.0):
        """Turns a profile [(radius, z), ...] around Z. A radius of 0 at either end closes it to a point.
        flat: flat-shaded faces. facet: every other ring is turned half a step and the sides are triangles,
        so the surface breaks into cut facets (use with few segs and flat)."""
        verts, rings = [], []
        for k, (r, z) in enumerate(prof):
            if r <= 1e-6:
                rings.append([len(verts)]); verts.append((0, 0, z))
            else:
                off = spin + (math.pi / segs if facet and k % 2 else 0.0)
                rings.append(list(range(len(verts), len(verts) + segs)))
                verts += [(math.cos(2 * math.pi * i / segs + off) * r * sx, math.sin(2 * math.pi * i / segs + off) * r * sy, z) for i in range(segs)]
        faces = []
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    faces.append((a[0], b[j], b[i]))
                elif len(b) == 1:
                    faces.append((a[i], a[j], b[0]))
                elif facet:
                    if k % 2 == 0:
                        faces.append((a[i], a[j], b[i])); faces.append((a[j], b[j], b[i]))
                    else:
                        faces.append((a[i], a[j], b[j])); faces.append((a[i], b[j], b[i]))
                else:
                    faces.append((a[i], a[j], b[j], b[i]))
        for ring, flip in ((rings[0], True), (rings[-1], False)):   # flat caps on open ends
            if len(ring) > 1:
                faces.append(tuple(reversed(ring)) if flip else tuple(ring))
        return self._add(verts, faces, m, M, smooth=not flat)

    def strip(self, pts, normals, widths, thick, m):
        """A flat raised band lying on a surface: along pts, facing out along each point's normal, `widths` wide
        and `thick` proud of the surface. A width of 0 ends in a point. Flat shaded (bolts, straps, inlays)."""
        pts = [Vector(p) for p in pts]
        verts, rings = [], []
        for k, p in enumerate(pts):
            t = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            n = Vector(normals[k]).normalized()
            side = t.cross(n).normalized()
            w = widths[k] / 2
            if w <= 1e-6:
                rings.append([len(verts)]); verts.append(tuple(p + n * thick * 0.5))
            else:
                rings.append(list(range(len(verts), len(verts) + 4)))
                verts += [tuple(p - side * w - n * 0.02), tuple(p + side * w - n * 0.02), tuple(p + side * w * 0.8 + n * thick), tuple(p - side * w * 0.8 + n * thick)]
        faces = []
        for a, b in zip(rings, rings[1:]):
            for i in range(4):
                j = (i + 1) % 4
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    faces.append((a[0], b[j], b[i]))
                elif len(b) == 1:
                    faces.append((a[i], a[j], b[0]))
                else:
                    faces.append((a[i], a[j], b[j], b[i]))
        for ring, flip in ((rings[0], True), (rings[-1], False)):
            if len(ring) > 1:
                faces.append(tuple(reversed(ring)) if flip else tuple(ring))
        return self._add(verts, faces, m, smooth=False)

    def tube(self, pts, radii, m, segs=10, flat=1.0, M=None):
        """A round (or flattened) tube along points, with a radius at each. A radius of 0 ends in a point."""
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        t0 = (pts[1] - pts[0]).normalized()
        n = t0.orthogonal().normalized()
        verts, rings = [], []
        for k, p in enumerate(pts):
            t = ((pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)])).normalized()
            n = (n - t * n.dot(t)).normalized()
            bn = t.cross(n)
            r = radii[k]
            if r <= 1e-6:
                rings.append([len(verts)]); verts.append(tuple(p))
            else:
                rings.append(list(range(len(verts), len(verts) + segs)))
                verts += [tuple(p + n * math.cos(2 * math.pi * i / segs) * r + bn * math.sin(2 * math.pi * i / segs) * r * flat) for i in range(segs)]
        faces = []
        for a, b in zip(rings, rings[1:]):
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    faces.append((a[0], b[j], b[i]))
                elif len(b) == 1:
                    faces.append((a[i], a[j], b[0]))
                else:
                    faces.append((a[i], a[j], b[j], b[i]))
        for ring, flip in ((rings[0], True), (rings[-1], False)):
            if len(ring) > 1:
                faces.append(tuple(reversed(ring)) if flip else tuple(ring))
        return self._add(verts, faces, m, M)

    def cone(self, base, tip, r, m, segs=10):
        return self.tube([base, tip], [r, 0], m, segs)

    def ball(self, c, r, m, seg=(14, 9), scale=(1, 1, 1), up=None, flat=False, spin=0.0):
        """A ball, optionally squashed (scale, in its own axes) with its Z axis turned to point along `up`."""
        u, v = seg
        prof = [(math.sin(math.pi * k / v) * r, -math.cos(math.pi * k / v) * r) for k in range(v + 1)]
        prof[0], prof[-1] = (0, -r), (0, r)
        R = Vector((0, 0, 1)).rotation_difference(Vector(up).normalized()).to_matrix().to_4x4() if up else Matrix.Identity(4)
        return self.lathe(prof, m, u, Matrix.Translation(Vector(c)) @ R @ Matrix.Rotation(spin, 4, "Z") @ Matrix.Diagonal((*scale, 1)), flat=flat)

    def torus(self, c, R, r, m, normal=(0, 0, 1), segs=(22, 8), flat=False):
        """A ring of radius R, thickness r, lying in the plane with this normal."""
        nz = Vector(normal).normalized()
        nx = nz.orthogonal().normalized(); ny = nz.cross(nx)
        pts = [Vector(c) + (nx * math.cos(a) + ny * math.sin(a)) * R for a in [2 * math.pi * i / segs[0] for i in range(segs[0])]]
        verts, faces = [], []
        for k, p in enumerate(pts):
            out = (p - Vector(c)).normalized()
            for i in range(segs[1]):
                a = 2 * math.pi * i / segs[1]
                verts.append(tuple(p + (out * math.cos(a) + nz * math.sin(a)) * r))
        for k in range(segs[0]):
            for i in range(segs[1]):
                a, b = k * segs[1], ((k + 1) % segs[0]) * segs[1]
                j = (i + 1) % segs[1]
                faces.append((a + i, b + i, b + j, a + j))
        return self._add(verts, faces, m, smooth=not flat)

    def tassel(self, m_ring, m_tassel, z=0.0, m_bead=None):
        """The mark every launcher shares: a ring under the grip with a small tassel hanging from it."""
        self.torus((0, 0, z - 0.13), 0.13, 0.04, m_ring, normal=(0, 1, 0))
        self.ball((0, 0, z - 0.34), 0.07, m_bead or m_ring)
        self.lathe([(0.06, z - 0.38), (0.1, z - 0.46), (0.085, z - 0.5), (0.15, z - 0.78), (0, z - 0.8)], m_tassel, 12)

    def grip(self, m, z0=0.0, z1=1.4, r=0.115, bands=7, bulge=0.018):
        """A wrapped grip: a cylinder with soft raised bands."""
        prof = [(r * 0.9, z0)]
        n = bands * 2
        for k in range(n + 1):
            z = z0 + (z1 - z0) * k / n
            prof.append((r + (bulge if k % 2 else 0), z))
        prof.append((r * 0.9, z1))
        self.lathe(prof, m, 14)

    def build(self):
        me = bpy.data.meshes.new("Launcher_" + self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        tris = sum(len(f.verts) - 2 for f in self.bm.faces)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        flat = [not p.use_smooth for p in me.polygons]
        try:
            me.set_sharp_from_angle(angle=math.radians(48))
        except Exception:
            pass
        for p, f in zip(me.polygons, flat):      # the cut facets stay flat whatever their angle
            if f:
                p.use_smooth = False
        old = bpy.data.objects.get("Launcher_" + self.name)
        if old:
            d = old.data; bpy.data.objects.remove(old, do_unlink=True)
            if d.users == 0: bpy.data.meshes.remove(d)
        ob = bpy.data.objects.new("Launcher_" + self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob["triangles"] = tris
        return ob
