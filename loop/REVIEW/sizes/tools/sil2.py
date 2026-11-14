import bpy, json, sys, os, glob, re
import numpy as np
CELL = 0.04
def area(tris):
    lo = tris.reshape(-1, 2).min(0); hi = tris.reshape(-1, 2).max(0)
    W = int((hi[0] - lo[0]) / CELL) + 2; H = int((hi[1] - lo[1]) / CELL) + 2
    mask = np.zeros((W, H), bool)
    for t in tris:
        g = (t - lo) / CELL
        x0, y0 = np.floor(g.min(0)).astype(int); x1, y1 = np.ceil(g.max(0)).astype(int)
        if x1 <= x0 or y1 <= y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5, indexing="ij")
        a, b, c = g
        d1 = (xs - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (ys - b[1])
        d2 = (xs - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (ys - c[1])
        d3 = (xs - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (ys - a[1])
        neg = (d1 < 0) | (d2 < 0) | (d3 < 0); pos = (d1 > 0) | (d2 > 0) | (d3 > 0)
        mask[x0:x1, y0:y1] |= ~(neg & pos)
    return float(mask.sum()) * CELL * CELL
out = {}
for path in sorted(glob.glob("/Users/majorm/HMG/MaP/creatures/*.blend")):
    key = os.path.basename(path)[:-6]
    if key in ("Eagle_styles", "Mammoth_sample"): continue
    bpy.ops.wm.open_mainfile(filepath=path)
    ob = bpy.data.objects.get(key); arm = bpy.data.objects.get(key + "_Rig")
    rec = {}
    for clip in ("Idle", "Flight", "Hover"):
        act = bpy.data.actions.get(clip)
        if act is None: continue
        if arm.animation_data is None: arm.animation_data_create()
        arm.animation_data.action = act
        try:
            if getattr(act, "slots", None) and len(act.slots): arm.animation_data.action_slot = act.slots[0]
        except Exception as e: print("slot", e)
        bpy.context.scene.frame_set(1)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
        co = np.array([list(mw @ v.co) for v in me.vertices])
        me.calc_loop_triangles()
        tris = np.array([co[list(t.vertices)] for t in me.loop_triangles])
        rec[clip] = {"side": area(tris[:, :, [1, 2]]), "front": area(tris[:, :, [0, 2]]), "top": area(tris[:, :, [0, 1]]),
                     "bb": [co.min(0).tolist(), co.max(0).tolist()]}
        ev.to_mesh_clear()
    out[key] = rec
    print("SIL", key, {c: [round(v["side"]), round(v["front"]), round(v["top"]), [round(v["bb"][1][i] - v["bb"][0][i], 1) for i in range(3)]] for c, v in rec.items()}, flush=True)
json.dump(out, open(sys.argv[-1], "w"))
