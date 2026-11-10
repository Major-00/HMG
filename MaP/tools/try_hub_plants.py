# TRY (Nov 8): the hub's plants get the trees' design language. The hub has one kind of plant, its 12
# bushes (hub_try.py: bush(), placed in _build_b9), so only those change: same spots, same size, no new
# plants anywhere. Load after try_trim.py, then: ns["hub_plants"](); ns["show_hub_plants"](True)
import random, math

# the B9 bush spots and sizes, exactly as _build_b9 places them
HUB_BUSHES = [(x, z, 1.15 if abs(x) > 200 else 1.0) for x, z in
              ((-57, 11), (57, 11), (-120, -163), (-40, -163), (40, -163), (120, -163),
               (-215, -161), (215, -161), (-215, 9), (215, 9), (-217, -76), (217, -76))]
HUB_PLANT_COL = "TRY_HubPlants_Nov8"

def dome(k, m, m_top, x, y, z, w, h, a):
    """A small rounded dome: an eight-sided lump with a narrower one on it (no flat slab on top)."""
    lump(k, m, x, y, z, w, h * 0.6, a)
    lump(k, m_top, x, y + h * 0.6, z, w * 0.62, h * 0.4, a + 22.5)

def bush2(k, x, z, s, rng):
    """A rounded bush in the oak crown's style, inside the old bush's footprint (6 x 5, up to ~4.7 tall):
    a dark shaded foot, five small domes of different heights packed together (the tallest off centre),
    lighter tops on a few, leaf tips round the rim and two new sprigs poking up. Each one is turned and
    shaped a little differently."""
    a = rng.uniform(0, 90)
    lump(k, "Md_Hedge", x, 0, z, 5.8 * s, 0.8 * s, a, 4.8 * s)
    spots = [(0, 0, 3.6, 4.0)] + [(math.cos(math.radians(a + i * 90 + rng.uniform(-15, 15))) * 1.7,
                                    math.sin(math.radians(a + i * 90 + rng.uniform(-15, 15))) * 1.4,
                                    rng.uniform(2.6, 3.2), rng.uniform(2.3, 3.4)) for i in range(4)]
    tall = rng.randrange(1, 5)
    for i, (dx, dz, w, h) in enumerate(spots):
        if i == tall:
            h += 0.9
        m = "Md_Leaf" if i % 2 == 0 else "Md_Leaf2"
        top = "Md_Clover" if i in (0, tall) else ("Md_Leaf2" if m == "Md_Leaf" else "Md_Leaf")
        dome(k, m, top, x + dx * s, 0.4 * s, z + dz * s, w * s, h * s, a + i * 17)
    for i in range(4):
        t = math.radians(a + 45 + i * 90 + rng.uniform(-12, 12))
        k.boxc("Md_Leaf2", x + math.cos(t) * 2.7 * s, 0.75 * s, z + math.sin(t) * 2.2 * s, 1.25, 1.25, 1.25)
    for dx, dz in rng.sample(((0.6, 0.4), (-0.7, 0.2), (0.1, -0.7), (-0.3, 0.8)), 2):
        k.boxc("Md_Clover", x + dx * s, 4.3 * s + 0.6, z + dz * s, 0.5, 1.4, 0.5)

def hub_plants():
    col = bpy.data.collections.get(HUB_PLANT_COL)
    if not col:
        col = bpy.data.collections.new(HUB_PLANT_COL)
        bpy.context.scene.collection.children.link(col)
    col["export"] = False
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    k = Kit("HUBPLANT")
    for x, z, s in HUB_BUSHES:
        bush2(k, x, z, s, random.Random("bush%d_%d" % (x, z)))
    return {"parts": k.build(col)}

def show_hub_plants(on=True):
    """on: the new bushes replace the old ones (Hub_B9's Md_Leaf and Md_Leaf2 meshes hold only the bushes)."""
    for name in ("Hub_B9_F_Md_Leaf", "Hub_B9_F_Md_Leaf2"):
        o = bpy.data.objects.get(name)
        if o:
            o.hide_set(on); o.hide_render = on
    for o in bpy.data.collections[HUB_PLANT_COL].objects:
        o.hide_set(not on); o.hide_render = not on

def hub_plant_shots(render_dir, tag):
    """Two close shots: the lane mouth (two bushes) and the bushes between the homes."""
    from mathutils import Vector
    sc = bpy.context.scene; prev = sc.camera
    cam = bpy.data.objects.get("CAM_TRY_HubPlants")
    if not cam:
        cam = bpy.data.objects.new("CAM_TRY_HubPlants", bpy.data.cameras.new("CAM_TRY_HubPlants"))
        bpy.data.collections[HUB_PLANT_COL].objects.link(cam)
    cam.data.lens = 30
    for name, eye, at in (("mouth", (0, 9, -30), (0, 3, 11)), ("homes", (-80, 9, -128), (-80, 3, -163))):
        e, t = bl(eye), bl(at)
        cam.location = e; cam.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam; sc.render.filepath = "%s/HUBPLANT_%s_%s.png" % (render_dir, tag, name)
        bpy.ops.render.render(write_still=True)
    sc.camera = prev
