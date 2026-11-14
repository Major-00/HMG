import bpy, json, math, sys, os
from mathutils import Vector
S = '/private/tmp/claude-501/-Users-majorm-HMG/eb432076-ee7e-4913-a989-7e70e9faa3c4/scratchpad/sizes/'
OUT = sys.argv[-1]
ONLY = None
P = json.load(open(S + 'proposal.json'))
sil = json.load(open(S + 'sil2.json'))
RANK = ['common', 'uncommon', 'rare', 'epic', 'legendary', 'mythic']
YAW = math.radians(-38); PITCH = math.radians(13); PPU = 30; GAP = 1.6; MAXW = 86
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.80, 0.88, 0.97, 1); bg.inputs[1].default_value = 0.45
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 2.6; sun.data.angle = 0.15
sun.rotation_euler = (math.radians(48), 0, math.radians(-32)); sc.collection.objects.link(sun)
def flat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.8
    return m
bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, 0)); ground = bpy.context.object; ground.data.materials.append(flat("G", (0.30, 0.58, 0.27)))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = "ORTHO"; cam.data.clip_end = 2000; sc.collection.objects.link(cam); sc.camera = cam
SKIN, SHIRT, PANTS = flat("Skin", (0.96, 0.80, 0.19)), flat("Shirt", (0.05, 0.41, 0.67)), flat("Pants", (0.16, 0.5, 0.22))
def avatar(x):
    parts = []
    for size, loc, m in (((1, 1, 2), (-0.5, 0, 1), PANTS), ((1, 1, 2), (0.5, 0, 1), PANTS), ((2, 1, 2), (0, 0, 3), SHIRT), ((1, 1, 2), (-1.5, 0, 3), SKIN), ((1, 1, 2), (1.5, 0, 3), SKIN), ((1.15, 1.15, 1.0), (0, 0, 4.5), SKIN)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + loc[0], loc[1], loc[2])); o = bpy.context.object; o.scale = size; o.data.materials.append(m); parts.append(o)
    return parts
loaded = {}
def load(r):
    key = r['key']
    if key in loaded: return loaded[key]
    path = f"/Users/majorm/HMG/MaP/creatures/{key}.blend"
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in (key, key + "_Rig") if n in src.objects]
        dst.actions = [r['pose']] if r['pose'] in src.actions else []
    ob, rig = dst.objects[0], dst.objects[1]
    for o in (ob, rig): sc.collection.objects.link(o)
    if dst.actions:
        rig.animation_data_create(); rig.animation_data.action = dst.actions[0]
        try:
            if len(dst.actions[0].slots): rig.animation_data.action_slot = dst.actions[0].slots[0]
        except Exception as e: print("slot", e)
    rig.hide_render = True; rig.show_in_front = False
    loaded[key] = (ob, rig)
    return ob, rig
def proj(r, s):
    return (r['pw'] * abs(math.cos(YAW)) + r['pl'] * abs(math.sin(YAW))) * s
meta = []
for rar in RANK:
    items = sorted([x for x in P if x['rarity'] == rar], key=lambda x: (x['biome'] or 9, x['name']))
    chunks, cur, wsum = [], [], 0
    for r in items:
        wi = max(proj(r, r['k']), proj(r, r['k'] * r['s'])) + GAP
        if cur and wsum + wi > MAXW: chunks.append(cur); cur, wsum = [], 0
        cur.append(r); wsum += wi
    chunks.append(cur)
    if len(chunks) == 2 and len(chunks[1]) < len(chunks[0]) - 1:   # even the two rows out
        allr = chunks[0] + chunks[1]; h = (len(allr) + 1) // 2; chunks = [allr[:h], allr[h:]]
    for ci, chunk in enumerate(chunks):
        if ONLY and (rar, ci) not in ONLY: continue
        # x positions shared by both variants
        xs, x = [], 6.0
        for r in chunk:
            wi = max(proj(r, r['k']), proj(r, r['k'] * r['s']))
            xs.append(x + wi / 2); x += wi + GAP
        width = x + 1
        top = max(max(r['ph'] * r['k'] * max(1, r['s']) + (2.5 if r['moves'] == 'flier' else 0) for r in chunk), 6) + 2.5
        bottom = 5.5
        for variant in ("today", "proposed"):
            objs = avatar(2.5)
            for r, cx in zip(chunk, xs):
                ob, rig = load(r)
                f = r['k'] * (r['s'] if variant == "proposed" else 1.0)
                rec = sil[r['key']][r['pose']]; bb = rec['bb']
                cxl = (bb[0][0] + bb[1][0]) / 2; cyl = (bb[0][1] + bb[1][1]) / 2
                off = Vector((cxl, cyl, 0)) * f; off.rotate(__import__('mathutils').Euler((0, 0, YAW)))
                lift = (2.5 - bb[0][2] * f) if r['moves'] == 'flier' else -min(0, bb[0][2]) * f
                rig.location = (cx - off.x, -off.y, lift); rig.rotation_euler = (0, 0, YAW); rig.scale = (f, f, f)
                ob.hide_render = False; objs.append(None)
            for key, (ob, rig) in loaded.items():
                ob.hide_render = key not in [r['key'] for r in chunk]
            sc.frame_set(1)
            sc.render.resolution_x = int(width * PPU); sc.render.resolution_y = int((top + bottom) * PPU); sc.render.resolution_percentage = 100
            cam.data.ortho_scale = width
            zc = (top - bottom) / 2
            d = 300
            cam.location = (width / 2, -d * math.cos(PITCH), zc / math.cos(PITCH) * 1.0 + d * math.sin(PITCH))
            cam.rotation_euler = (math.pi / 2 - PITCH, 0, 0)
            name = f"{rar}_{ci + 1}_{variant}.jpg"
            sc.render.filepath = os.path.join(OUT, name)
            bpy.ops.render.render(write_still=True)
            for o in objs:
                if o is not None: bpy.data.objects.remove(o, do_unlink=True)
            print("RENDERED", name, sc.render.resolution_x, sc.render.resolution_y, flush=True)
        meta.append({"rarity": rar, "chunk": ci + 1, "width": width, "px": [int(width * PPU), int((top + bottom) * PPU)],
                     "items": [{"id": r['id'], "name": r['name'], "x": cx / width, "old": r['size'], "new": r['new'], "tall": r['tall'], "biome": r['biome'], "moves": r['moves'], "note": r['note'],
                                "oldP": r['P'], "newP": r['newP'], "dims_old": [r['pw'], r['pl'], r['ph']], "s": r['s'], "span": r['span']} for r, cx in zip(chunk, xs)]})
json.dump(meta, open(os.path.join(OUT, "lineup.json"), "w"), indent=1)
