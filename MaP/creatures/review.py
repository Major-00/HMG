"""Review renders for a toy creature: review(rig_name, prefix). Needs the Stage_ objects in the file."""
import bpy
from mathutils import Vector
OUT = "/Users/majorm/HMG/MaP/_review/"
def shot(arm, name, pos, target, frame, action):
    sc = bpy.context.scene
    cam = bpy.data.objects["Stage_Cam"]
    arm.animation_data.action = bpy.data.actions[action]
    try:
        ad = arm.animation_data
        if ad.action.slots and ad.action_slot is None:
            ad.action_slot = ad.action.slots[0]
    except Exception:
        pass
    sc.frame_set(frame)
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = OUT + name
    bpy.ops.render.render(write_still=True)
