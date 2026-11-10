# RETIRED Nov 9: the Lob Rings replace the pec-deck; build Hub_Training with lobrings.py, not this.
# Training machines (Nov 6): one per home, outside the fence at the front, on the side opposite the
# name sign. Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/training.py").read(), ns); ns["make_training"]()
# Builds the collection Hub_Training under HubSanctuary (rebuilt from scratch on every run), in
# Roblox studs. Our own design in the stud style: a pec-deck frame, seat, back pad, top bar with
# rollers and a plate in the home's colour. The two swinging arms move, so they're an effect made
# by the game (TrainingService) at the TrainHinge_<n> marker; the Seat goes at TrainSeat_<n>.
import bpy

ns = {}
exec(open("/Users/majorm/HMG/MaP/tools/hub_try.py").read(), ns)
Kit, owner_materials, srgb_to_lin, _empty = ns["Kit"], ns["owner_materials"], ns["srgb_to_lin"], ns["_empty"]
HOME_W, B8_X, ZF = ns["HOME_W"], ns["B8_X"], ns["B8_FRONT_OF_HOMES"]

COLOURS = {"Hb_Steel": (206, 210, 218), "Hb_Pad": (46, 48, 56)}
SEAT_Y = 2.3      # top of the seat pad
HINGE_Y = 7.6     # where the arms hang from
MACHINE_IN = 9    # studs in from the home's +x corner
MACHINE_OUT = 6.5 # studs in front of the fence

def materials():
    owner_materials()
    for name, rgb in COLOURS.items():
        m = bpy.data.materials.get("B_" + name) or bpy.data.materials.new("B_" + name)
        lin = [srgb_to_lin(v) for v in rgb] + [1.0]
        m.diffuse_color = lin
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = lin

def machine(k, root, i, ox, oz):
    S, P, own = "Hb_Steel", "Hb_Pad", "Hb_Home%d" % (i + 1)
    b = lambda m, x, y, z, sx, sy, sz: k.boxc(m, ox + x, y, oz + z, sx, sy, sz)
    # Base: an H of square tube with rubber caps.
    b(S, 0, 0.3, 1.7, 4.6, 0.6, 0.8)
    b(S, 0, 0.3, -1.9, 4.6, 0.6, 0.8)
    b(S, 0, 0.3, -0.1, 0.8, 0.6, 2.8)
    for x in (-2.6, 2.6):
        for z in (1.7, -1.9):
            b(P, x, 0.35, z, 0.7, 0.7, 1.0)
    # Post up the back, the seat on its column, the back pad.
    b(S, 0, 4.15, -1.9, 0.9, 7.1, 0.9)
    b(S, 0, 1.2, 0.5, 0.7, 1.8, 0.7)
    b(P, 0, SEAT_Y - 0.35, 0.55, 2.6, 0.7, 2.3)
    b(S, 0, 4.2, -1.45, 0.6, 3.2, 0.3)
    b(P, 0, 4.6, -1.05, 2.3, 3.8, 0.6)
    # Top bar with the hinge block, rollers at its ends and the home's colour plate.
    b(S, 0, HINGE_Y + 0.5, -1.2, 5.4, 0.9, 1.0)
    b(S, 0, HINGE_Y + 1.1, -1.2, 1.6, 0.4, 1.2)
    for x in (-2.35, 2.35):
        b(P, x, HINGE_Y + 1.25, -1.2, 1.0, 0.8, 0.8)
    b(own, 0, HINGE_Y + 0.5, -0.65, 2.6, 0.6, 0.12)
    # A weight stack beside the post.
    b(S, 0.9, 1.6, -2.4, 0.3, 2.6, 0.3)
    for j in range(5):
        b(P, 0.9, 0.75 + j * 0.45, -2.4, 1.1, 0.38, 0.8)
    _empty(root, "TrainSeat_%d" % (i + 1), (ox, SEAT_Y, oz + 0.55), "seat")
    _empty(root, "TrainHinge_%d" % (i + 1), (ox, HINGE_Y, oz - 0.9), "arms")

def make_training():
    materials()
    hub = bpy.data.collections.get("HubSanctuary")
    col = bpy.data.collections.get("Hub_Training")
    if not col:
        col = bpy.data.collections.new("Hub_Training")
        hub.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    k = Kit("Hub_Training")
    spots = []
    for i in range(5):
        ox = B8_X[i] + HOME_W - MACHINE_IN
        oz = ZF + MACHINE_OUT
        machine(k, col, i, ox, oz)
        spots.append((ox, oz))
    parts = k.build(col)
    return {"parts": parts, "spots": spots}
