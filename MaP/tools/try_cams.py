# Fixed camera angles for comparing hub tries (before/after shots). Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/try_cams.py").read(), ns); ns["cam"]("C1")
import bpy
_ns = {}
exec(open("/Users/majorm/HMG/MaP/tools/formula.py").read(), _ns)
bl = _ns["bl"]
CAMS = {   # Roblox studs: (eye, target)
    "C1": ((0, 70, -175), (0, 0, -10)),      # behind the homes, looking at the lane (the reference angle)
    "C2": ((26, 15, 14), (0, 3, -110)),       # standing in the lane mouth, looking back at the hub
    "C3": ((-60, 22, -55), (-115, 5, 8)),    # the front left: stall, showcase, leaderboard
}
def cam(name):
    eye, target = CAMS[name]
    e, t = bl(eye), bl(target)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            r3 = area.spaces[0].region_3d
            r3.view_perspective = 'PERSP'
            r3.view_location = t
            r3.view_distance = (t - e).length
            r3.view_rotation = (t - e).normalized().to_track_quat('-Z', 'Y')
            area.spaces[0].lens = 35
    return name
