# Griffin rig (Nov 10). Joint positions read off orthographic renders of Griffin_game.blend:
# the model faces -Y, ground z = 0, 1 unit = 1.25 studs; +X is the raised-paw side.
import bpy
from mathutils import Vector

J = {  # name: (head, tail, parent, deform)
    "Root":      ((0, 0, 0), (0, 0, 1.0), None, False),
    "Pelvis":    ((0, 0.4, 2.9), (0, -1.0, 3.6), "Root", True),
    "Spine1":    ((0, -1.0, 3.6), (0, -2.2, 4.4), "Pelvis", True),
    "Chest":     ((0, -2.2, 4.4), (0, -3.5, 5.4), "Spine1", True),
    "Neck1":     ((0, -3.5, 5.4), (0, -4.3, 6.9), "Chest", True),
    "Neck2":     ((0, -4.3, 6.9), (0, -4.5, 8.2), "Neck1", True),
    "Head":      ((0, -4.5, 8.2), (0, -5.9, 8.7), "Neck2", True),
    "Crest":     ((0, -4.0, 9.3), (0, -1.8, 9.0), "Head", True),
    "Tail1":     ((0, 1.0, 2.6), (0, 2.8, 1.9), "Pelvis", True),
    "Tail2":     ((0, 2.8, 1.9), (0, 4.4, 1.35), "Tail1", True),
    "Tail3":     ((0, 4.4, 1.35), (0, 5.5, 0.9), "Tail2", True),
    "Tail4":     ((0, 5.5, 0.9), (0, 6.5, 0.45), "Tail3", True),
}
def sided(s, x):
    if s == "L":  # the raised forepaw, measured off the mesh: the upper arm drops almost straight to
        # the elbow, the forearm runs forward level to the wrist, the paw hangs down
        front = {
            "FrontUpper.L": ((0.85, -3.5, 3.7), (0.85, -3.45, 2.1), "Chest", True),
            "FrontLower.L": ((0.85, -3.45, 2.1), (0.9, -5.25, 2.1), "FrontUpper.L", True),
            "FrontPaw.L":   ((0.9, -5.25, 2.1), (0.92, -5.15, 0.95), "FrontLower.L", True),
        }
    else:         # the standing foreleg
        front = {
            "FrontUpper.R": ((-0.85, -3.5, 3.7), (-0.85, -4.2, 2.2), "Chest", True),
            "FrontLower.R": ((-0.85, -4.2, 2.2), (-0.9, -4.6, 0.6), "FrontUpper.R", True),
            "FrontPaw.R":   ((-0.9, -4.6, 0.6), (-0.95, -5.9, 0.25), "FrontLower.R", True),
        }
    front.update({
        f"Thigh.{s}":      ((x * 1.3, -0.4, 3.0), (x * 1.35, -1.3, 1.5), "Pelvis", True),
        f"Shin.{s}":       ((x * 1.35, -1.3, 1.5), (x * 1.35, 0.0, 0.6), f"Thigh.{s}", True),
        f"Foot.{s}":       ((x * 1.35, 0.0, 0.6), (x * 1.35, -2.5, 0.25), f"Shin.{s}", True),
        f"WingUpper.{s}":  ((x * 1.0, -2.6, 6.3), (x * 2.8, -1.8, 7.6), "Chest", True),
        f"WingFore.{s}":   ((x * 2.8, -1.8, 7.6), (x * 3.4, 0.0, 6.6), f"WingUpper.{s}", True),
        f"WingHand.{s}":   ((x * 3.4, 0.0, 6.6), (x * 4.2, 3.8, 4.8), f"WingFore.{s}", True),
    })
    return front
# +X is the raised paw (left of the creature when it faces -Y is +X, so call it L)
J.update(sided("L", 1)); J.update(sided("R", -1))

def build_rig():
    lo = bpy.data.objects["Griffin"]
    old = bpy.data.objects.get("Griffin_Rig")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    for m in list(lo.modifiers):
        if m.type == 'ARMATURE':
            lo.modifiers.remove(m)
    lo.parent = None
    lo.vertex_groups.clear()
    arm = bpy.data.armatures.new("Griffin_Rig")
    rig = bpy.data.objects.new("Griffin_Rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
    for o in bpy.context.scene.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    for name, (h, t, p, d) in J.items():
        b = eb.new(name)
        b.head, b.tail = Vector(h), Vector(t)
        b.use_deform = d
    for name, (h, t, p, d) in J.items():
        if p:
            b = eb[name]
            b.parent = eb[p]
            b.use_connect = (Vector(J[p][1]) - Vector(h)).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.display_type = 'STICK'
    rig.show_in_front = True
    # skin: automatic (heat) weights
    for o in bpy.context.scene.objects:
        o.select_set(False)
    lo.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    empty = [v.index for v in lo.data.vertices if not v.groups]
    return rig, empty

def limit_weights(n=4):
    """Roblox skins with at most 4 bones per vertex: keep the strongest 4 and normalize."""
    lo = bpy.data.objects["Griffin"]
    for v in lo.data.vertices:
        gs = sorted(((g.weight, g.group) for g in v.groups), reverse=True)
        for w, gi in gs[n:]:
            lo.vertex_groups[gi].remove([v.index])
        keep = gs[:n]
        tot = sum(w for w, _ in keep) or 1
        for w, gi in keep:
            lo.vertex_groups[gi].add([v.index], w / tot, 'REPLACE')

def pose(spec):
    """spec: list of (bone, world axis 'X'|'Y'|'Z', degrees), applied in order (parents first)."""
    import math
    from mathutils import Matrix
    rig = bpy.data.objects["Griffin_Rig"]
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name, axis, deg in spec:
        pb = rig.pose.bones[name]
        h = pb.head.copy()
        R = Matrix.Rotation(math.radians(deg), 4, axis)
        pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()

def rest():
    from mathutils import Matrix
    rig = bpy.data.objects["Griffin_Rig"]
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)

SIGNATURE = [  # the heraldic rear-up: wings high, head up, chest up, forepaw lifted, tail curled
    ("Pelvis", 'X', -8), ("Chest", 'X', -10), ("Neck2", 'X', -8), ("Head", 'X', -14),
    ("WingUpper.L", 'Y', -45), ("WingUpper.R", 'Y', 45), ("WingFore.L", 'Y', -15), ("WingFore.R", 'Y', 15),
    ("FrontUpper.L", 'X', -35), ("FrontLower.L", 'X', 25),
    ("Tail1", 'X', 12), ("Tail2", 'X', 15), ("Tail3", 'X', 15),
]

def reweight_neck_head():
    """Heat weights split the head across Head, Neck2 and Crest, and hooked the chest ruff to the
    wings, so the face sheared and the ruff moved with the wings. Rebuild the neck-and-head column
    by height: Chest, Neck1, Neck2, Head blend smoothly up the neck; the whole head mass is Head;
    the crest plumes behind it blend from Head to Crest. Wings keep only what is clearly wing."""
    lo = bpy.data.objects["Griffin"]
    G = {g.name: g for g in lo.vertex_groups}
    wings = {n for n in G if n.startswith("Wing")}
    names = ["Chest", "Neck1", "Neck2", "Head"]
    keys = [4.9, 6.0, 7.3, 8.15]          # height where each bone is at full weight
    def column(z):
        if z <= keys[0]:
            return {"Chest": 1.0}
        if z >= keys[-1]:
            return {"Head": 1.0}
        for i in range(len(keys) - 1):
            if keys[i] <= z <= keys[i + 1]:
                t = (z - keys[i]) / (keys[i + 1] - keys[i])
                t = t * t * (3 - 2 * t)
                return {names[i]: 1 - t, names[i + 1]: t}
    n = 0
    for v in lo.data.vertices:
        c = v.co
        if not (c.y < -2.75 and abs(c.x) < 1.55 and c.z > 4.4):
            continue
        dom = max(v.groups, key=lambda g: g.weight, default=None)
        if dom and lo.vertex_groups[dom.group].name in wings and abs(c.x) > 1.1:
            continue
        w = column(c.z)
        if c.z > 8.2 and c.y > -3.95:     # crest plumes behind the head
            k = min(1.0, (c.y + 3.95) / 0.8)
            w = {"Head": 1 - k, "Crest": k}
        for g in list(v.groups):
            lo.vertex_groups[g.group].remove([v.index])
        for name, wt in w.items():
            if wt > 1e-3:
                G[name].add([v.index], wt, 'REPLACE')
        n += 1
    # the crest plumes that reach back past the neck column
    for v in lo.data.vertices:
        c = v.co
        if c.z > 8.2 and -3.95 < c.y and abs(c.x) < 1.6 and not (c.y < -2.75 and abs(c.x) < 1.55):
            for g in list(v.groups):
                lo.vertex_groups[g.group].remove([v.index])
            G["Crest"].add([v.index], 1.0, 'REPLACE')
            n += 1
    return n
