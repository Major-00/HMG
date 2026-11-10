# Review renders for a creature: workbench, temporary camera, nothing left behind.
import bpy
from mathutils import Vector
def review(objs, out, views=(("side", (1, 0, 0), True), ("front", (0, -1, 0), True), ("three", (0.8, -0.8, 0.45), False)), color='TEXTURE', light='STUDIO', bg=(0.86, 0.9, 0.96), single=(0, 0, 0), res=(1000, 840)):
    sc = bpy.context.scene
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr, size = (mn + mx) / 2, max(mx - mn)
    hidden = {o: o.hide_render for o in sc.objects}
    for o in sc.objects:
        o.hide_render = o not in objs
    prev = (sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sh = sc.display.shading
    prevsh = (sh.light, sh.color_type, sh.background_type, tuple(sh.background_color), tuple(sh.single_color))
    cam = bpy.data.objects.new("TmpRevCam", bpy.data.cameras.new("TmpRevCam"))
    sc.collection.objects.link(cam)
    sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = res
    sh.light, sh.color_type, sh.background_type, sh.background_color, sh.single_color = light, color, 'VIEWPORT', bg, single
    files = []
    for name, d, ortho in views:
        d = Vector(d).normalized()
        cam.location = ctr + d * size * 4
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO' if ortho else 'PERSP'
        cam.data.ortho_scale = size * 1.2
        cam.data.lens = 85
        sc.render.filepath = f"{out}_{name}.png"
        bpy.ops.render.render(write_still=True)
        files.append(sc.render.filepath)
    sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = prev
    sh.light, sh.color_type, sh.background_type, sh.background_color, sh.single_color = prevsh
    for o, h in hidden.items():
        o.hide_render = h
    cam_data = cam.data
    bpy.data.objects.remove(cam, do_unlink=True); bpy.data.cameras.remove(cam_data)
    return files
