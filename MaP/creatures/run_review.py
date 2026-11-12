"""Builds a creature spec and renders its review stills and clip frames.
    build(spec) -> result; stills(name, R, zc); frames(name, action, n, step, R, zc)"""
import bpy, importlib, sys
sys.path.insert(0, "/Users/majorm/HMG/MaP/creatures")
import review, style
D = "/Users/majorm/HMG/MaP/creatures/"
def build(spec, save=None):
    for act in list(bpy.data.actions):          # clips left over from the last creature must not ride along in this one's file
        bpy.data.actions.remove(act)
    g = {}
    exec(open(D + spec + ".py").read(), g)
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=D + save + ".blend")
    return g["result"]
def stills(name, R, zc, action):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 800, 560
    bpy.data.objects["Stage_Cam"].data.lens = 50
    style.stage_avatar(R * 0.8, -R * 0.5)
    arm = bpy.data.objects[name + "_Rig"]
    T = (0, 0, zc)
    for k, pos in (("three", (-1.35 * R, -1.75 * R, zc + 0.5 * R)), ("side", (-2.4 * R, 0, zc + 0.1 * R)), ("front", (0, -2.4 * R, zc + 0.15 * R)), ("back", (1.2 * R, 1.8 * R, zc + 0.55 * R))):
        review.shot(arm, f"{name.lower()}_{k}.jpg", pos, T, 0, action)
def frames(name, action, n, step, R, zc, dz=0.0):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 640, 448
    arm = bpy.data.objects[name + "_Rig"]
    for i, fr in enumerate(range(0, n, step)):
        review.shot(arm, f"clip_{name.lower()}_{action.lower()}_{i:02d}.jpg", (-1.45 * R, -1.85 * R, zc + dz + 0.45 * R), (0, 0, zc + dz), fr, action)
def face(name, action="Idle"):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 560, 448
    arm = bpy.data.objects[name + "_Rig"]
    ob = bpy.data.objects[name]
    gi = ob.vertex_groups["Head"].index
    vs = [v.co for v in ob.data.vertices if any(g.group == gi for g in v.groups)]
    cx = sum(v.x for v in vs) / len(vs); cy = sum(v.y for v in vs) / len(vs); cz = sum(v.z for v in vs) / len(vs)
    d = max(max(v.y for v in vs) - min(v.y for v in vs), max(v.z for v in vs) - min(v.z for v in vs)) * 1.9
    review.shot(arm, f"face_{name.lower()}.jpg", (cx - 0.8 * d, cy - 0.75 * d, cz + 0.25 * d), (cx, cy, cz), 0, action)

import traceback, time

def ground(col):
    for m in bpy.data.objects["Stage_Ground"].data.materials:
        n = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
        if n:
            n.inputs["Base Color"].default_value = (*col, 1)

def enqueue(jobs):
    """A render queue that survives between calls: ("ground", rgb), ("build", spec, Name),
    ("clip", Name, action, frames, step[, side]) and ("still", Name, action, frame, tag[, side]). Run it with go()."""
    bpy.app.driver_namespace["rq"] = list(jobs)

def _cam(r, action, side):
    flier = r.get("kind") == "flier"
    R = max(1.15 * r["length"], 1.25 * r["height"], 0.55 * r["span"]) + 0.6
    zc = r["height"] * (0.68 if flier else 0.5)
    if action == "Hover" and not flier:
        zc += 4.5 * r.get("f", 1.0)
    if action in ("Hover", "Flight") or flier:
        R = max(R, 0.72 * r["span"] + 1.5)
    pos = (-1.6 * R, -1.2 * R, zc + 0.45 * R) if side else (-1.45 * R, -1.85 * R, zc + 0.45 * R)
    return pos, (0, 0, zc)

def go(budget=55):
    """Works through the queue for about budget seconds; call again until nothing is left."""
    ns = bpy.app.driver_namespace
    q, dims = ns.get("rq", []), ns.setdefault("dims", {})
    sc = bpy.context.scene
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    t0, log, shots = time.time(), [], 0
    while q and time.time() - t0 < budget:
        j = q.pop(0)
        try:
            if j[0] == "ground":
                ground(j[1])
            elif j[0] == "build":
                r = build(j[1], j[2])
                dims[j[2]] = r
                log.append((j[2], r["triangles"], r["blocks"], r["bones"], r["length"], r["span"], r["height"]))
            elif j[0] == "clip":
                name, action, n, step = j[1:5]
                side = j[5] if len(j) > 5 else False
                q[0:0] = [("shot", name, action, fr, f"clip_{name.lower()}_{action.lower()}_{i:02d}.jpg", side) for i, fr in enumerate(range(0, n, step))]
            elif j[0] == "still":
                q.insert(0, ("shot", j[1], j[2], j[3], f"st_{j[1].lower()}_{j[4]}.jpg", j[5] if len(j) > 5 else False))
            elif j[0] == "shot":
                _, name, action, fr, fn, side = j
                sc.render.resolution_x, sc.render.resolution_y = 640, 448
                pos, tgt = _cam(dims[name], action, side)
                review.shot(bpy.data.objects[name + "_Rig"], fn, pos, tgt, fr, action)
                shots += 1
        except Exception:
            log.append(("ERR", str(j[:3]), traceback.format_exc()[-400:]))
    return {"left": len(q), "shots": shots, "secs": round(time.time() - t0), "log": log}


def sim(name, action, frame=0, out="/Users/majorm/HMG/MaP/_review/sim/"):
    """The likeness check's two renders of a built creature: a side outline and a three-quarter view, both
    orthographic on a clear background, scaled to the creature as it stands in that frame."""
    import mathutils
    sc = bpy.context.scene
    cam = bpy.data.objects["Stage_Cam"]
    arm, ob = bpy.data.objects[name + "_Rig"], bpy.data.objects[name]
    arm.animation_data.action = bpy.data.actions[action]
    try:
        ad = arm.animation_data
        if ad.action.slots and ad.action_slot is None:
            ad.action_slot = ad.action.slots[0]
    except Exception:
        pass
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    vs = [ob.matrix_world @ v.co for v in me.vertices]
    lo = mathutils.Vector([min(v[i] for v in vs) for i in range(3)]); hi = mathutils.Vector([max(v[i] for v in vs) for i in range(3)])
    c, d = (lo + hi) / 2, hi - lo
    keep = (cam.data.type, cam.data.ortho_scale, sc.render.film_transparent, sc.render.image_settings.file_format, sc.render.image_settings.color_mode, sc.render.resolution_x, sc.render.resolution_y)
    hidden = [o for o in bpy.data.objects if o.name.startswith("Stage_") and o.type == "MESH" and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    cam.data.type = "ORTHO"; sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    try:
        for tag, v, scale, res in (("side", mathutils.Vector((-1, 0, 0)), max(d.y, d.z) * 1.08, 256), ("34", mathutils.Vector((-0.62, -0.72, 0.32)).normalized(), d.length * 1.02, 360)):
            cam.location = c + v * 200
            cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
            cam.data.ortho_scale = scale
            cam.data.clip_end = 1000
            sc.render.resolution_x = sc.render.resolution_y = res
            sc.render.filepath = out + name.lower() + "_" + tag + ".png"
            bpy.ops.render.render(write_still=True)
    finally:
        for o in hidden:
            o.hide_render = False
        cam.data.type, cam.data.ortho_scale, sc.render.film_transparent, sc.render.image_settings.file_format, sc.render.image_settings.color_mode, sc.render.resolution_x, sc.render.resolution_y = keep
    return [round(x, 1) for x in d]
