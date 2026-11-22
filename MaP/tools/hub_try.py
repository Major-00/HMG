# Hub tries (Nov 6), built beside the current hub so each try can be compared and thrown away.
# Run inside Blender:
#   ns = {}; exec(open("/Users/majorm/HMG/MaP/tools/hub_try.py").read(), ns); ns["try_b"]()   # build / rebuild
#   ns["show"]("A") or ns["show"]("B")                                                          # switch views
# Try B: "spawn at your home" with Cloud Isle homes. The hub is 60 studs wider (inner x = +-160),
# five homes in a row across the back (52 x 40 studs each at full size, 10 slots to start, 15 max),
# each with a cloud-stone platform, a puffy rim, cloud-puff slots, a gold Collect plate, a name banner
# in the owner's colour and a spawn pad. Home 3 is shown full (15); the others at the start (10),
# with ghost pads where slots 11 to 15 will grow. The cave arch, the overlook and the display ledge
# are hidden (not deleted) while try B is shown. TRY_ collections are never exported.
import bpy, math

ns = {}
exec(open("/Users/majorm/HMG/MaP/tools/formula.py").read(), ns)
Kit = ns["Kit"]

TRY_HALF = 160.0
BACK, FRONT = -232.5, 18.75
HOME_W, HOME_D = 52.0, 40.0
HOME_X = (-150.0, -88.0, -26.0, 36.0, 98.0)     # left edge of each home (Roblox x)
HOME_FRONT = -192.0                             # front edge (faces the lane, +z)
OWNER = {"Hb_Home1": (76, 139, 224), "Hb_Home2": (224, 120, 76), "Hb_Home3": (138, 92, 214),
         "Hb_Home4": (63, 166, 107), "Hb_Home5": (224, 92, 154)}
CREATURE = ("Hb_GemNature", "Hb_GemAir", "Hb_GemIce", "Hb_GemWater", "Hb_GemFire", "Hb_GemEarth")
HIDE_FOR_B = ("CaveArch", "Hub_Overlook", "DisplayLedge", "Hub_Walls")

def srgb_to_lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def owner_materials():
    for name, rgb in OWNER.items():
        m = bpy.data.materials.get("B_" + name) or bpy.data.materials.new("B_" + name)
        lin = [srgb_to_lin(v) for v in rgb] + [1.0]
        m.diffuse_color = lin
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = lin

def puff(k, mat, cx, y0, cz, w, h):
    """A blocky cloud puff: an eight-sided lump with a smaller one on top."""
    for deg in (0, 45):
        k.boxr(mat, cx, y0 + h / 2, cz, w, h, w, "y", deg)
    k.boxr(mat, cx, y0 + h + h * 0.3, cz, w * 0.6, h * 0.6, w * 0.6, "y", 22.5)

def home(k, i, full):
    x0 = HOME_X[i]; x1 = x0 + HOME_W
    zf = HOME_FRONT; zb = zf - HOME_D; zs = zf - 8          # zs: where the platform starts
    own = "Hb_Home%d" % (i + 1)
    k.box("Hb_Cream", x0, x1, 0, 0.3, zs, zf)                # front strip (entrance)
    k.box("Hb_Cloud", x0, x1, 0, 1.25, zb, zs)               # cloud-stone platform
    k.box(own, x0, x1, 0, 1.25, zs, zs + 0.5)                # the owner's colour along its front lip
    for j in range(5):                                       # a row of big puffs along the back
        puff(k, "Hb_Puff", x0 + 5.2 + j * 10.4, 1.25, zb + 2.2, 6, 4 + (j % 2) * 1.5)
    n = 15 if full else 10
    for r, dz in enumerate((4.5, 13, 21.5)):                 # cloud-puff slots, front row first
        for c in range(5):
            idx = r * 5 + c
            cx = x0 + 9.4 + c * 8.3; cz = zs - dz
            if idx < n:
                for deg in (0, 45):
                    k.boxr("Hb_PuffBlue", cx, 1.55, cz, 5.5, 0.6, 5.5, "y", deg)
                    k.boxr("Hb_Puff", cx, 2.05, cz, 4, 0.4, 4, "y", deg)
                if idx < n - 2:                              # a placeholder creature on most slots
                    m = CREATURE[(idx * 5 + i) % len(CREATURE)]
                    tall = 3 if r == 0 else 4
                    k.boxc(m, cx, 2.3 + tall / 2, cz, 3, tall, 3)
            else:
                k.boxc("Hb_Pale", cx, 1.3, cz, 5, 0.1, 5)    # ghost pad: where the next slot grows
    k.box("Hb_GoldGlow", x0 + HOME_W / 2 - 3.5, x0 + HOME_W / 2 + 3.5, 0.3, 0.55, zf - 6.5, zf - 1.5)   # Collect plate
    k.boxc("Hb_Stone3", x0 + 3, 4.5, zf - 3, 1, 9, 1)        # name banner post and board
    k.boxc(own, x0 + 9, 7.75, zf - 3, 11, 3.5, 0.5)
    k.box("Hb_Pale", x1 - 10, x1 - 4, 0.3, 0.45, zf - 7, zf - 1)   # spawn pad

def try_b():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB_CloudIsle")
    if not root:
        root = bpy.data.collections.new("TRY_HubB_CloudIsle")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B")
    # the wider enclosure: the same walls as today's hub, at +-160
    ns["HUB_HALF"] = TRY_HALF
    ns["hub_walls"](k)
    ns["HUB_HALF"] = 130.0
    for s in (-1, 1):                                        # ground where the hub widened
        k.box("Hb_Grass", s * 130, s * TRY_HALF, -0.05, 0, BACK, FRONT)
    k.box("Hb_Grass", -130, 130, -0.05, 0, BACK, -216)       # behind today's ground
    k.box("Hb_Cream", -5, 5, 0, 0.06, -186, -159)            # the Orb Walk runs on to the homes
    k.box("Hb_Cream", -150, 150, 0, 0.06, -191, -185)        # and a path along their fronts
    for i in range(5):
        home(k, i, full=(i == 2))
    parts = k.build(root)
    for i in range(5):                                       # spawn markers (one per home)
        name = "TRY_HomeSpawn_%d" % (i + 1)
        e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
        if e.name not in root.objects:
            root.objects.link(e)
        e.location = ns["bl"]((HOME_X[i] + HOME_W - 7, 1, HOME_FRONT - 4))
    show("B")
    return {"parts": parts}

def _objects(names):
    for n in names:
        c = bpy.data.collections.get(n)
        if c:
            yield from c.all_objects

def show(which):
    """Hide one try and show the other, object by object (collections stay visible, see EXPORT_SPEC)."""
    b = which == "B"
    for o in _objects(HIDE_FOR_B):
        o.hide_set(b)
    root = bpy.data.collections.get("TRY_HubB_CloudIsle")
    if root:
        for o in root.all_objects:
            o.hide_set(not b)
    return which


# ---------------------------------------------------------------------------------------------------
# Try B2 (Nov 6): Hub B redone after Steal An Egg's base. The hub is a long rectangle running straight
# into the lane (inner x = +-76, so it reads as the lane widened, and 224 studs long). Homes sit in two
# columns at the back, facing a central walkway; the Reveal Ring fills the sixth spot; the front is
# kept for the launch zone, one shop stall, a launcher display and the leaderboard. Minimal: none of
# today's hub decoration is shown. Homes are Cloud Isle, 44 wide x 40 deep, entrance on the walkway.
B2_HALF = 76.0
B2_BACK = -205.0
B2_WALK = 20.0                     # homes start this far from the centre line
B2_W, B2_D = 44.0, 40.0
B2_ROWS = (B2_BACK + 6, B2_BACK + 58, B2_BACK + 110)          # back edge (low z) of each row
HIDE_FOR_B2 = HIDE_FOR_B + ("Hub_Ground", "Hub_Walks", "Hub_Basin", "Hub_Details", "Hub_Details2", "Stalls")

class Local:
    """Draws a home in its own frame: u runs along its front (0..W), v is depth from the front (0..D).
    side = +1: the home is on the +x side, its front faces -x (the walkway); -1 the other way."""
    def __init__(self, k, side, z0):
        self.k, self.s, self.z0 = k, side, z0
    def x(self, v):
        return self.s * (B2_WALK + v)
    def box(self, mat, u0, u1, y0, y1, v0, v1):
        self.k.box(mat, self.x(v0), self.x(v1), y0, y1, self.z0 + u0, self.z0 + u1)
    def boxc(self, mat, cu, cy, cv, su, sy, sv):
        self.k.boxc(mat, self.x(cv), cy, self.z0 + cu, sv, sy, su)
    def boxr(self, mat, cu, cy, cv, su, sy, sv, deg):
        self.k.boxr(mat, self.x(cv), cy, self.z0 + cu, sv, sy, su, "y", deg)

def puff_l(L, mat, cu, y0, cv, w, h):
    for deg in (0, 45):
        L.boxr(mat, cu, y0 + h / 2, cv, w, h, w, deg)
    L.boxr(mat, cu, y0 + h * 1.3, cv, w * 0.6, h * 0.6, w * 0.6, 22.5)

def home_b2(k, i, side, z0, full):
    L = Local(k, side, z0)
    own = "Hb_Home%d" % (i + 1)
    W, D, F = B2_W, B2_D, 8.0                                 # F: depth of the entrance strip
    L.box("Hb_Cream", 0, W, 0, 0.3, 0, F)                     # entrance strip on the walkway side
    L.box("Hb_Cloud", 0, W, 0, 1.25, F, D)                    # cloud-stone platform
    L.box(own, 0, W, 0, 1.25, F, F + 0.5)                     # owner's colour along its front lip
    for j in range(4):                                        # big puffs along the back
        puff_l(L, "Hb_Puff", 5.5 + j * 11, 1.25, D - 2.2, 6, 4 + (j % 2) * 1.5)
    n = 15 if full else 10
    for r, dv in enumerate((4.5, 13, 21.5)):                  # slots: 3 rows of 5, front row first
        for c in range(5):
            idx = r * 5 + c
            cu = 5.4 + c * 8.3; cv = F + dv
            if idx < n:
                for deg in (0, 45):
                    L.boxr("Hb_PuffBlue", cu, 1.55, cv, 5.5, 0.6, 5.5, deg)
                    L.boxr("Hb_Puff", cu, 2.05, cv, 4, 0.4, 4, deg)
                if idx < n - 2:
                    m = CREATURE[(idx * 5 + i) % len(CREATURE)]
                    tall = 3 if r == 0 else 4
                    L.boxc(m, cu, 2.3 + tall / 2, cv, 3, tall, 3)
            else:
                L.boxc("Hb_Pale", cu, 1.3, cv, 5, 0.1, 5)     # ghost pad: the next slot grows here
    L.box("Hb_GoldGlow", W / 2 - 3.5, W / 2 + 3.5, 0.3, 0.55, 1.5, 6.5)   # Collect plate
    L.boxc("Hb_Stone3", 3, 4.5, 3, 1, 9, 1)                   # name banner post and board
    L.boxc(own, 9, 7.75, 3, 11, 3.5, 0.5)
    L.box("Hb_Pale", W - 10, W - 4, 0.3, 0.45, 1, 7)          # spawn pad
    return L

def reveal_ring(k, cx, cz):
    """Minimal Reveal Ring: a round stage one step up, a gold ring, the orb mark in the middle."""
    for deg in (0, 22.5, 45, 67.5):
        k.boxr("Hb_Stone3", cx, 0.5, cz, 34, 1, 34, "y", deg)
        k.boxr("Hb_Gold", cx, 1.1, cz, 28, 0.2, 28, "y", deg)
        k.boxr("Hb_Cream", cx, 1.25, cz, 25, 0.3, 25, "y", deg)
    for deg in (0, 45):
        k.boxr("Hb_Orb", cx, 1.5, cz, 4, 0.3, 4, "y", deg)

def try_b2():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB2_CloudIsle")
    if not root:
        root = bpy.data.collections.new("TRY_HubB2_CloudIsle")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B2")
    ns["HUB_HALF"], ns["HUB_BACK"] = B2_HALF, B2_BACK          # the same walls, at the new size
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    # floor: the lane's two-tone checker, carried on into the hub
    cell = 2 * B2_HALF / 8
    nz = round((FRONT - B2_BACK) / cell); cz = (FRONT - B2_BACK) / nz
    k.box("Hb_Grass", -B2_HALF, B2_HALF, -0.05, 0, B2_BACK, FRONT)
    for i in range(8):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B2_HALF + i * cell, -B2_HALF + (i + 1) * cell, 0, 0.0625, B2_BACK + j * cz, B2_BACK + (j + 1) * cz)
    k.box("Hb_Cream", -8, 8, 0.0625, 0.125, B2_BACK + 6, -12)  # the walkway, from the homes to the launch zone
    homes = [(+1, 0), (+1, 1), (+1, 2), (-1, 0), (-1, 1)]       # (side, row): three on the left, two on the right
    spawns = []
    for i, (side, row) in enumerate(homes):
        home_b2(k, i, side, B2_ROWS[row], full=(i == 1))
        spawns.append((side * (B2_WALK + 4), B2_ROWS[row] + B2_W - 7))
    reveal_ring(k, -(B2_WALK + B2_D / 2), B2_ROWS[2] + B2_W / 2)   # the sixth spot, by the homes
    # the front: one shop stall, a launcher display, the leaderboard on the wall
    sx, sz = 45, -32
    k.boxc("Hb_Bark", sx, 2, sz, 16, 4, 6)                     # stall counter
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            k.boxc("Hb_Trunk", sx + dx, 5, sz + dz, 1, 10, 1)
    for j in range(5):                                         # striped awning
        k.boxc("Hb_Home2" if j % 2 == 0 else "Hb_Cream", sx - 8 + 1.6 + j * 3.2, 10.5, sz, 3.2, 1, 8)
    for j, dz in enumerate((-44, -32, -20)):                   # launcher display: three plinths
        k.boxc("Hb_Stone3", -45, 1, dz, 7, 2, 7)
        k.boxc("Hb_Gold", -45, 3.5, dz, 2, 3, 2)
    k.boxc("Hb_Stone3", -(B2_HALF - 0.5), 9, -60, 1, 16, 34)   # leaderboard frame and face
    k.boxc("Hb_Cream", -(B2_HALF - 1.2), 9, -60, 0.4, 13, 31)
    parts = k.build(root)
    for i, (x, z) in enumerate(spawns):
        name = "TRY_B2_HomeSpawn_%d" % (i + 1)
        e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
        if e.name not in root.objects:
            root.objects.link(e)
        e.location = ns["bl"]((x, 1, z))
    show("B2")
    return {"parts": parts}

def show(which):
    """Show one try: "A" (today's hub), "B" (first try) or "B2". Object by object, never collections."""
    tries = {"B": ("TRY_HubB_CloudIsle", HIDE_FOR_B), "B2": ("TRY_HubB2_CloudIsle", HIDE_FOR_B2)}
    hidden = tries.get(which, (None, ()))[1]
    hidden_names = {o.name for o in _objects(hidden)}
    for o in _objects(HIDE_FOR_B2):
        o.hide_set(o.name in hidden_names)
    for key, (name, _) in tries.items():
        root = bpy.data.collections.get(name)
        if root:
            for o in root.all_objects:
                o.hide_set(key != which)
    return which


# ---------------------------------------------------------------------------------------------------
# Try B3 (Nov 6): B2 turned sideways, after Steal An Egg's base. The hub is a wide, shallow rectangle
# (inner x = +-160, 129 studs deep) whose long front side faces the lane, which leaves from its middle.
# The five Cloud Isle homes stand in one row along the back wall, entrances toward the lane, with a
# path along their fronts. The Reveal Ring sits in the middle between the homes and the launch zone;
# the shop stall and the launcher display sit at the front corners either side of the lane.
B3_HALF = 160.0
B3_BACK = -130.0
B3_FRONT_OF_HOMES = B3_BACK + 6 + HOME_D        # homes' front edge (their back is 6 studs off the wall)

def try_b3():
    global HOME_FRONT
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB3_CloudIsle")
    if not root:
        root = bpy.data.collections.new("TRY_HubB3_CloudIsle")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B3")
    ns["HUB_HALF"], ns["HUB_BACK"] = B3_HALF, B3_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    nx = 16; cell = 2 * B3_HALF / nx                          # the lane's checker, carried into the hub
    nz = round((FRONT - B3_BACK) / cell); cz = (FRONT - B3_BACK) / nz
    k.box("Hb_Grass", -B3_HALF, B3_HALF, -0.05, 0, B3_BACK, FRONT)
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B3_HALF + i * cell, -B3_HALF + (i + 1) * cell, 0, 0.0625, B3_BACK + j * cz, B3_BACK + (j + 1) * cz)
    zf = B3_FRONT_OF_HOMES
    k.box("Hb_Cream", -150, 150, 0.0625, 0.125, zf + 1, zf + 9)          # path along the homes
    k.box("Hb_Cream", -8, 8, 0.0625, 0.125, zf + 9, -12)                 # and on to the launch zone
    HOME_FRONT = zf
    for i in range(5):
        home(k, i, full=(i == 2))
    HOME_FRONT = -192.0
    reveal_ring(k, 0, (zf + 9 - 12) / 2)                                 # on the walkway, halfway out
    sx, sz = 100, -22                                                    # shop stall, front right of the lane
    k.boxc("Hb_Bark", sx, 2, sz, 16, 4, 6)
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            k.boxc("Hb_Trunk", sx + dx, 5, sz + dz, 1, 10, 1)
    for j in range(5):
        k.boxc("Hb_Home2" if j % 2 == 0 else "Hb_Cream", sx - 8 + 1.6 + j * 3.2, 10.5, sz, 3.2, 1, 8)
    for dx in (-80, -100, -120):                                         # launcher display, front left
        k.boxc("Hb_Stone3", dx, 1, -22, 7, 2, 7)
        k.boxc("Hb_Gold", dx, 3.5, -22, 2, 3, 2)
    k.boxc("Hb_Stone3", -(B3_HALF - 0.5), 9, -40, 1, 16, 34)             # leaderboard on the side wall
    k.boxc("Hb_Cream", -(B3_HALF - 1.2), 9, -40, 0.4, 13, 31)
    parts = k.build(root)
    for i in range(5):
        name = "TRY_B3_HomeSpawn_%d" % (i + 1)
        e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
        if e.name not in root.objects:
            root.objects.link(e)
        e.location = ns["bl"]((HOME_X[i] + HOME_W - 7, 1, zf - 4))
    show("B3")
    return {"parts": parts, "homes_front": zf, "ring_z": (zf + 9 - 12) / 2}

def show(which):
    """Show one try: "A" (today's hub), "B", "B2" or "B3". Object by object, never collections."""
    tries = {"B": ("TRY_HubB_CloudIsle", HIDE_FOR_B), "B2": ("TRY_HubB2_CloudIsle", HIDE_FOR_B2),
             "B3": ("TRY_HubB3_CloudIsle", HIDE_FOR_B2)}
    hidden = tries.get(which, (None, ()))[1]
    hidden_names = {o.name for o in _objects(hidden)}
    for o in _objects(HIDE_FOR_B2):
        o.hide_set(o.name in hidden_names)
    for key, (name, _) in tries.items():
        root = bpy.data.collections.get(name)
        if root:
            for o in root.all_objects:
                o.hide_set(key != which)
    return which


# ---------------------------------------------------------------------------------------------------
# Try B4 (Nov 6): B3's shape and order, with Steal An Egg's kind of home: just a bound that keeps the
# creatures in, on the hub's own grass. Where Steal An Egg has a wooden barn fence, ours is a low cloud
# fence (a cloud-stone rail with puffs on it), open at the front. The Reveal Ring becomes a cloud-shaped
# stage in cloud colours, the orb mark still in the middle.
def cloud_rail(k, x0, z0, x1, z1, seed=0):
    """A cloud fence from (x0, z0) to (x1, z1), along x or z: a low rail with puffs on it."""
    along_x = abs(x1 - x0) > abs(z1 - z0)
    length = abs(x1 - x0) if along_x else abs(z1 - z0)
    if along_x:
        k.box("Hb_Cloud", min(x0, x1), max(x0, x1), 0, 1.25, z0 - 1, z0 + 1)
    else:
        k.box("Hb_Cloud", x0 - 1, x0 + 1, 0, 1.25, min(z0, z1), max(z0, z1))
    n = max(1, round(length / 5))
    for j in range(n):
        t = (j + 0.5) / n
        x = x0 + (x1 - x0) * t; z = z0 + (z1 - z0) * t
        big = (j + seed) % 2 == 0
        w, h = (4.2, 3.0) if big else (3.4, 2.4)
        for deg in (0, 45):
            k.boxr("Hb_Puff", x, 1.25 + h / 2, z, w, h, w, "y", deg)

def home_b4(k, i, zf, full):
    x0 = HOME_X[i]; x1 = x0 + HOME_W; zb = zf - HOME_D
    own = "Hb_Home%d" % (i + 1)
    cloud_rail(k, x0, zb, x1, zb, i)                          # back
    cloud_rail(k, x0, zb, x0, zf, i + 1)                      # sides
    cloud_rail(k, x1, zb, x1, zf, i)
    gap = 10                                                  # front, open in the middle
    cloud_rail(k, x0, zf, x0 + HOME_W / 2 - gap / 2, zf, i)
    cloud_rail(k, x0 + HOME_W / 2 + gap / 2, zf, x1, zf, i + 1)
    for cx, cz in ((x0, zb), (x1, zb), (x0, zf), (x1, zf)):   # a bigger puff on each corner
        for deg in (0, 45):
            k.boxr("Hb_Puff", cx, 2.6, cz, 5.2, 5.2, 5.2, "y", deg)
    for cx in (x0 + HOME_W / 2 - gap / 2, x0 + HOME_W / 2 + gap / 2):   # the gate puffs, in the owner's colour
        for deg in (0, 45):
            k.boxr(own, cx, 2.2, zf, 4.4, 4.4, 4.4, "y", deg)
    k.box("Hb_GoldGlow", x0 + HOME_W / 2 - 3.5, x0 + HOME_W / 2 + 3.5, 0.0625, 0.35, zf - 7, zf - 2)   # Collect plate
    k.boxc("Hb_Cloud", x0 + 4, 4.5, zf + 3, 1.2, 9, 1.2)                # name sign on a cloud post
    k.boxc(own, x0 + 10, 7.75, zf + 3, 11, 3.5, 0.5)
    k.box("Hb_Pale", x1 - 11, x1 - 5, 0.0625, 0.2, zf - 8, zf - 2)      # spawn pad
    n = 13 if full else 8                                     # placeholder creatures, for scale
    for j in range(n):
        r, c = divmod(j, 5)
        m = CREATURE[(j * 5 + i) % len(CREATURE)]
        tall = 3 + (j % 3)
        k.boxc(m, x0 + 8 + c * 9, tall / 2, zb + 8 + r * 9, 3, tall, 3)

def cloud_ring(k, cx, cz):
    """Cloud-shaped Reveal Ring: overlapping round lobes, each a step a little higher than the last,
    cloud white with a pale blue base, the orb mark in the middle."""
    lobes = ((0, 0, 30, 1.0), (-15, 2, 18, 0.9), (15, 2, 18, 0.95), (-8, 11, 16, 0.85), (9, 11, 16, 0.8),
             (-10, -9, 15, 0.75), (10, -9, 15, 0.7))
    for dx, dz, d, h in lobes:
        for deg in (0, 22.5, 45, 67.5):
            k.boxr("Hb_PuffBlue", cx + dx, h / 2, cz + dz, d + 2, h, d + 2, "y", deg)
    for dx, dz, d, h in lobes:
        for deg in (0, 22.5, 45, 67.5):
            k.boxr("Hb_Puff", cx + dx, h + 0.2, cz + dz, d, 0.4 + (d % 3) * 0.05, d, "y", deg)
    for deg in (0, 45):
        k.boxr("Hb_Orb", cx, 1.55, cz, 5, 0.3, 5, "y", deg)

def try_b4():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB4_CloudFence")
    if not root:
        root = bpy.data.collections.new("TRY_HubB4_CloudFence")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B4")
    ns["HUB_HALF"], ns["HUB_BACK"] = B3_HALF, B3_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    nx = 16; cell = 2 * B3_HALF / nx
    nz = round((FRONT - B3_BACK) / cell); cz = (FRONT - B3_BACK) / nz
    k.box("Hb_Grass", -B3_HALF, B3_HALF, -0.05, 0, B3_BACK, FRONT)
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B3_HALF + i * cell, -B3_HALF + (i + 1) * cell, 0, 0.0625, B3_BACK + j * cz, B3_BACK + (j + 1) * cz)
    zf = B3_FRONT_OF_HOMES
    k.box("Hb_Cream", -150, 150, 0.0625, 0.125, zf + 6, zf + 14)
    k.box("Hb_Cream", -8, 8, 0.0625, 0.125, zf + 14, -12)
    for i in range(5):
        home_b4(k, i, zf, full=(i == 2))
    ring_z = (zf + 14 - 12) / 2
    cloud_ring(k, 0, ring_z)
    sx, sz = 100, -22
    k.boxc("Hb_Bark", sx, 2, sz, 16, 4, 6)
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            k.boxc("Hb_Trunk", sx + dx, 5, sz + dz, 1, 10, 1)
    for j in range(5):
        k.boxc("Hb_Home2" if j % 2 == 0 else "Hb_Cream", sx - 8 + 1.6 + j * 3.2, 10.5, sz, 3.2, 1, 8)
    for dx in (-80, -100, -120):
        k.boxc("Hb_Stone3", dx, 1, -22, 7, 2, 7)
        k.boxc("Hb_Gold", dx, 3.5, -22, 2, 3, 2)
    k.boxc("Hb_Stone3", -(B3_HALF - 0.5), 9, -40, 1, 16, 34)
    k.boxc("Hb_Cream", -(B3_HALF - 1.2), 9, -40, 0.4, 13, 31)
    parts = k.build(root)
    for i in range(5):
        name = "TRY_B4_HomeSpawn_%d" % (i + 1)
        e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
        if e.name not in root.objects:
            root.objects.link(e)
        e.location = ns["bl"]((HOME_X[i] + HOME_W - 8, 1, zf - 5))
    show("B4")
    return {"parts": parts}

def show(which):
    """Show one try: "A" (today's hub), "B", "B2", "B3" or "B4". Object by object, never collections."""
    tries = {"B": ("TRY_HubB_CloudIsle", HIDE_FOR_B), "B2": ("TRY_HubB2_CloudIsle", HIDE_FOR_B2),
             "B3": ("TRY_HubB3_CloudIsle", HIDE_FOR_B2), "B4": ("TRY_HubB4_CloudFence", HIDE_FOR_B2)}
    hidden = tries.get(which, (None, ()))[1]
    hidden_names = {o.name for o in _objects(hidden)}
    for o in _objects(HIDE_FOR_B2):
        o.hide_set(o.name in hidden_names)
    for key, (name, _) in tries.items():
        root = bpy.data.collections.get(name)
        if root:
            for o in root.all_objects:
                o.hide_set(key != which)
    return which


# B4 cloud shapes, second pass: a "blob" is a blocky rounded square (two crossed bars and a square,
# each a hair lower than the last so no two tops share a plane), not stacked rotated squares, which
# read as stars and saw blades.
def blob(k, mat, cx, y0, cz, w, h):
    k.boxc(mat, cx, y0 + h / 2, cz, w, h, w * 0.6)
    k.boxc(mat, cx, y0 + h * 0.97 / 2, cz, w * 0.6, h * 0.97, w)
    k.boxc(mat, cx, y0 + h * 0.94 / 2, cz, w * 0.84, h * 0.94, w * 0.84)

def cloud_rail(k, x0, z0, x1, z1, seed=0):
    along_x = abs(x1 - x0) > abs(z1 - z0)
    length = abs(x1 - x0) if along_x else abs(z1 - z0)
    if along_x:
        k.box("Hb_Cloud", min(x0, x1), max(x0, x1), 0, 1.25, z0 - 1, z0 + 1)
    else:
        k.box("Hb_Cloud", x0 - 1, x0 + 1, 0, 1.25, min(z0, z1), max(z0, z1))
    n = max(1, round(length / 6))
    for j in range(n):
        t = (j + 0.5) / n
        big = (j + seed) % 2 == 0
        w, h = (4.4, 3.2) if big else (3.6, 2.4)
        blob(k, "Hb_Puff", x0 + (x1 - x0) * t, 1.25, z0 + (z1 - z0) * t, w, h)

def home_b4(k, i, zf, full):
    x0 = HOME_X[i]; x1 = x0 + HOME_W; zb = zf - HOME_D
    own = "Hb_Home%d" % (i + 1)
    cloud_rail(k, x0, zb, x1, zb, i)
    cloud_rail(k, x0, zb, x0, zf, i + 1)
    cloud_rail(k, x1, zb, x1, zf, i)
    gap = 10
    cloud_rail(k, x0, zf, x0 + HOME_W / 2 - gap / 2, zf, i)
    cloud_rail(k, x0 + HOME_W / 2 + gap / 2, zf, x1, zf, i + 1)
    for cx, cz in ((x0, zb), (x1, zb), (x0, zf), (x1, zf)):   # corners
        blob(k, "Hb_Puff", cx, 0, cz, 5.6, 5)
    for cx in (x0 + HOME_W / 2 - gap / 2, x0 + HOME_W / 2 + gap / 2):   # gate puffs, owner's colour
        blob(k, own, cx, 0, zf, 4.8, 4.6)
    k.box("Hb_GoldGlow", x0 + HOME_W / 2 - 3.5, x0 + HOME_W / 2 + 3.5, 0.0625, 0.35, zf - 7, zf - 2)
    k.boxc("Hb_Cloud", x0 + 4, 4.5, zf + 3, 1.2, 9, 1.2)
    k.boxc(own, x0 + 10, 7.75, zf + 3, 11, 3.5, 0.5)
    k.box("Hb_Pale", x1 - 11, x1 - 5, 0.0625, 0.2, zf - 8, zf - 2)
    n = 13 if full else 8
    for j in range(n):
        r, c = divmod(j, 5)
        m = CREATURE[(j * 5 + i) % len(CREATURE)]
        tall = 3 + (j % 3)
        k.boxc(m, x0 + 8 + c * 9, tall / 2, zb + 8 + r * 9, 3, tall, 3)

def cloud_ring(k, cx, cz, s=1.0):
    """Cloud-shaped Reveal Ring, seen from above: a round middle with seven bumps round its edge, each
    lobe a little higher than the next, white on a pale blue underside, the orb mark in the middle.
    `s` scales its footprint with the hub (heights stay: it's one step up at any size)."""
    lobes = [(0, 0, 24 * s, 1.3)]
    for j in range(7):
        a = math.radians(j * 360 / 7 + 10)
        lobes.append((math.cos(a) * 14 * s, math.sin(a) * 12 * s, (12 + (j % 2) * 2.5) * s, 0.9 + j * 0.04))
    for j, (dx, dz, d, h) in enumerate(lobes):
        blob(k, "Hb_PuffBlue", cx + dx, 0, cz + dz, d + 2 * s, 0.5 + j * 0.01)
        blob(k, "Hb_Puff", cx + dx, 0, cz + dz, d, h)
    blob(k, "Hb_Orb", cx, 1.3, cz, 6 * s, 0.4)


# ---------------------------------------------------------------------------------------------------
# Try B5 (Nov 6): B4 with a soft cloud fence. Boxes always read a little sharp, so the fence is made
# of round puffs: in Roblox one Ball part each (round and cheaper than stacked boxes). In Blender each
# puff is a smooth sphere tagged roblox_shape = "Ball"; the exporter needs a Ball row before this
# try can go to Studio. The puffs overlap and sink a little into the grass, so the fence reads as one
# rolling cloud bank, with smaller puffs on top and bigger ones on the corners.
_ball_mesh = {}

def ball(root, mat, x, y, z, d):
    me = _ball_mesh.get(mat)
    if me is None or me.name not in bpy.data.meshes:
        import bmesh
        me = bpy.data.meshes.new("TRY_Ball_" + mat)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(bpy.data.materials["B_" + mat])
        _ball_mesh[mat] = me
    ob = bpy.data.objects.new("TRY_Puff_" + mat, me)
    ob.location = ns["bl"]((x, y, z))
    s = d / 2 / 1.25
    ob.scale = (s, s, s)
    ob["roblox_shape"] = "Ball"
    root.objects.link(ob)
    return ob

def cloud_bank(root, x0, z0, x1, z1, seed=0, mat="Hb_Puff"):
    """A run of overlapping puffs from (x0, z0) to (x1, z1)."""
    length = math.hypot(x1 - x0, z1 - z0)
    n = max(2, round(length / 4.4) + 1)
    made = 0
    for j in range(n):
        t = j / (n - 1)
        x = x0 + (x1 - x0) * t; z = z0 + (z1 - z0) * t
        big = (j + seed) % 2 == 0
        d = 5.6 if big else 4.8
        ball(root, mat, x, d * 0.32, z, d); made += 1
        if (j + seed) % 3 == 1:                               # a smaller puff riding on top
            ball(root, mat, x, d * 0.32 + d * 0.42, z, 3.6); made += 1
    return made

def home_b5(k, root, i, zf, full):
    x0 = HOME_X[i]; x1 = x0 + HOME_W; zb = zf - HOME_D
    own = "Hb_Home%d" % (i + 1)
    gap = 10
    m = cloud_bank(root, x0, zb, x1, zb, i)                   # back
    m += cloud_bank(root, x0, zb, x0, zf, i + 1)              # sides
    m += cloud_bank(root, x1, zb, x1, zf, i)
    m += cloud_bank(root, x0, zf, x0 + HOME_W / 2 - gap / 2 - 3, zf, i)          # front, open in the middle
    m += cloud_bank(root, x0 + HOME_W / 2 + gap / 2 + 3, zf, x1, zf, i + 1)
    for cx, cz in ((x0, zb), (x1, zb), (x0, zf), (x1, zf)):   # bigger corner puffs
        ball(root, "Hb_Puff", cx, 2.2, cz, 7.5); m += 1
    for cx in (x0 + HOME_W / 2 - gap / 2, x0 + HOME_W / 2 + gap / 2):   # gate puffs, the owner's colour
        ball(root, own, cx, 2.0, zf, 6.4); m += 1
    k.box("Hb_GoldGlow", x0 + HOME_W / 2 - 3.5, x0 + HOME_W / 2 + 3.5, 0.0625, 0.35, zf - 7, zf - 2)
    k.boxc("Hb_Cloud", x0 + 4, 4.5, zf + 3.5, 1.2, 9, 1.2)    # name sign on a cloud post
    k.boxc(own, x0 + 10, 7.75, zf + 3.5, 11, 3.5, 0.5)
    ball(root, "Hb_Puff", x0 + 4, 9.6, zf + 3.5, 2.6); m += 1  # a puff topping the post
    k.box("Hb_Pale", x1 - 11, x1 - 5, 0.0625, 0.2, zf - 8, zf - 2)
    n = 13 if full else 8
    for j in range(n):
        r, c = divmod(j, 5)
        mm = CREATURE[(j * 5 + i) % len(CREATURE)]
        tall = 3 + (j % 3)
        k.boxc(mm, x0 + 8 + c * 9, tall / 2, zb + 8 + r * 9, 3, tall, 3)
    return m

def try_b5():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB5_SoftFence")
    if not root:
        root = bpy.data.collections.new("TRY_HubB5_SoftFence")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B5")
    ns["HUB_HALF"], ns["HUB_BACK"] = B3_HALF, B3_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    nx = 16; cell = 2 * B3_HALF / nx
    nz = round((FRONT - B3_BACK) / cell); cz = (FRONT - B3_BACK) / nz
    k.box("Hb_Grass", -B3_HALF, B3_HALF, -0.05, 0, B3_BACK, FRONT)
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B3_HALF + i * cell, -B3_HALF + (i + 1) * cell, 0, 0.0625, B3_BACK + j * cz, B3_BACK + (j + 1) * cz)
    zf = B3_FRONT_OF_HOMES
    k.box("Hb_Cream", -150, 150, 0.0625, 0.125, zf + 6, zf + 14)
    k.box("Hb_Cream", -8, 8, 0.0625, 0.125, zf + 14, -12)
    balls = 0
    for i in range(5):
        balls += home_b5(k, root, i, zf, full=(i == 2))
    cloud_ring(k, 0, (zf + 14 - 12) / 2)                       # the Reveal Ring as in B4
    sx, sz = 100, -22
    k.boxc("Hb_Bark", sx, 2, sz, 16, 4, 6)
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            k.boxc("Hb_Trunk", sx + dx, 5, sz + dz, 1, 10, 1)
    for j in range(5):
        k.boxc("Hb_Home2" if j % 2 == 0 else "Hb_Cream", sx - 8 + 1.6 + j * 3.2, 10.5, sz, 3.2, 1, 8)
    for dx in (-80, -100, -120):
        k.boxc("Hb_Stone3", dx, 1, -22, 7, 2, 7)
        k.boxc("Hb_Gold", dx, 3.5, -22, 2, 3, 2)
    k.boxc("Hb_Stone3", -(B3_HALF - 0.5), 9, -40, 1, 16, 34)
    k.boxc("Hb_Cream", -(B3_HALF - 1.2), 9, -40, 0.4, 13, 31)
    parts = k.build(root)
    show("B5")
    return {"box_parts": parts, "ball_parts": balls}

def show(which):
    """Show one try: "A" (today's hub), "B", "B2", "B3", "B4" or "B5". Object by object."""
    tries = {"B": ("TRY_HubB_CloudIsle", HIDE_FOR_B), "B2": ("TRY_HubB2_CloudIsle", HIDE_FOR_B2),
             "B3": ("TRY_HubB3_CloudIsle", HIDE_FOR_B2), "B4": ("TRY_HubB4_CloudFence", HIDE_FOR_B2),
             "B5": ("TRY_HubB5_SoftFence", HIDE_FOR_B2)}
    hidden = tries.get(which, (None, ()))[1]
    hidden_names = {o.name for o in _objects(hidden)}
    for o in _objects(HIDE_FOR_B2):
        o.hide_set(o.name in hidden_names)
    for key, (name, _) in tries.items():
        root = bpy.data.collections.get(name)
        if root:
            for o in root.all_objects:
                o.hide_set(key != which)
    return which


# ---------------------------------------------------------------------------------------------------
# Try B6 (Nov 6): B4/B5 with Steal An Egg's fence, coloured as a cloud: pale blue posts every 6 studs,
# white top and bottom rails, and white crossed boards in each bay. The floor is plain grass (no
# checker). Gate posts in the owner's colour. The cloud Reveal Ring stays.
POST, RAIL_LO, RAIL_HI, FENCE_H = 0.9, 1.2, 3.4, 4.2

def rail_fence(k, x0, z0, x1, z1):
    along_x = abs(x1 - x0) > abs(z1 - z0)
    a0, a1 = (min(x0, x1), max(x0, x1)) if along_x else (min(z0, z1), max(z0, z1))
    c = z0 if along_x else x0
    n = max(1, round((a1 - a0) / 6)); step = (a1 - a0) / n
    def box(mat, lo, hi, y0, y1, w):            # a piece along the fence line, w thick across it
        if along_x:
            k.box(mat, lo, hi, y0, y1, c - w / 2, c + w / 2)
        else:
            k.box(mat, c - w / 2, c + w / 2, y0, y1, lo, hi)
    for j in range(n + 1):                      # posts
        p = a0 + j * step
        box("Hb_PuffBlue", p - POST / 2, p + POST / 2, 0, FENCE_H, POST)
    for y in (RAIL_LO, RAIL_HI):                # rails, a little behind the posts' faces
        box("Hb_Puff", a0, a1, y - 0.25, y + 0.25, 0.5)
    span = step - POST                          # crossed boards in each bay
    h = RAIL_HI - RAIL_LO
    ln = math.hypot(span, h); deg = math.degrees(math.atan2(h, span))
    for j in range(n):
        mid = a0 + (j + 0.5) * step; y = (RAIL_LO + RAIL_HI) / 2
        for sgn in (1, -1):
            if along_x:
                k.boxr("Hb_Puff", mid, y, c + sgn * 0.12, ln, 0.35, 0.3, "z", sgn * deg)
            else:
                k.boxr("Hb_Puff", c + sgn * 0.12, y, mid, 0.3, 0.35, ln, "x", sgn * deg)

def home_b6(k, i, zf, full):
    x0 = HOME_X[i]; x1 = x0 + HOME_W; zb = zf - HOME_D
    own = "Hb_Home%d" % (i + 1)
    gap = 10
    gl, gr = x0 + HOME_W / 2 - gap / 2, x0 + HOME_W / 2 + gap / 2
    rail_fence(k, x0, zb, x1, zb)
    rail_fence(k, x0, zb, x0, zf)
    rail_fence(k, x1, zb, x1, zf)
    rail_fence(k, x0, zf, gl, zf)
    rail_fence(k, gr, zf, x1, zf)
    for gx in (gl, gr):                                       # gate posts, the owner's colour
        k.boxc(own, gx, 2.6, zf, 1.4, 5.2, 1.4)
    k.box("Hb_GoldGlow", x0 + HOME_W / 2 - 3.5, x0 + HOME_W / 2 + 3.5, 0, 0.3, zf - 7, zf - 2)
    k.boxc("Hb_PuffBlue", x0 + 4, 4.5, zf + 3.5, 1, 9, 1)     # name sign
    k.boxc(own, x0 + 10, 7.75, zf + 3.5, 11, 3.5, 0.5)
    k.box("Hb_Pale", x1 - 11, x1 - 5, 0, 0.15, zf - 8, zf - 2)
    n = 13 if full else 8
    for j in range(n):
        r, c = divmod(j, 5)
        m = CREATURE[(j * 5 + i) % len(CREATURE)]
        tall = 3 + (j % 3)
        k.boxc(m, x0 + 8 + c * 9, tall / 2, zb + 8 + r * 9, 3, tall, 3)

def try_b6():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB6_RailFence")
    if not root:
        root = bpy.data.collections.new("TRY_HubB6_RailFence")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B6")
    ns["HUB_HALF"], ns["HUB_BACK"] = B3_HALF, B3_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    k.box("Hb_Grass", -B3_HALF, B3_HALF, -0.05, 0, B3_BACK, FRONT)     # plain grass, no checker
    zf = B3_FRONT_OF_HOMES
    k.box("Hb_Cream", -150, 150, 0, 0.0625, zf + 6, zf + 14)
    k.box("Hb_Cream", -8, 8, 0, 0.0625, zf + 14, -12)
    for i in range(5):
        home_b6(k, i, zf, full=(i == 2))
    cloud_ring(k, 0, (zf + 14 - 12) / 2)
    sx, sz = 100, -22
    k.boxc("Hb_Bark", sx, 2, sz, 16, 4, 6)
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            k.boxc("Hb_Trunk", sx + dx, 5, sz + dz, 1, 10, 1)
    for j in range(5):
        k.boxc("Hb_Home2" if j % 2 == 0 else "Hb_Cream", sx - 8 + 1.6 + j * 3.2, 10.5, sz, 3.2, 1, 8)
    for dx in (-80, -100, -120):
        k.boxc("Hb_Stone3", dx, 1, -22, 7, 2, 7)
        k.boxc("Hb_Gold", dx, 3.5, -22, 2, 3, 2)
    k.boxc("Hb_Stone3", -(B3_HALF - 0.5), 9, -40, 1, 16, 34)
    k.boxc("Hb_Cream", -(B3_HALF - 1.2), 9, -40, 0.4, 13, 31)
    parts = k.build(root)
    show("B6")
    return {"parts": parts}

def show(which):
    """Show one try: "A" (today's hub), "B", "B2", "B3", "B4", "B5" or "B6". Object by object."""
    tries = {"B": ("TRY_HubB_CloudIsle", HIDE_FOR_B), "B2": ("TRY_HubB2_CloudIsle", HIDE_FOR_B2),
             "B3": ("TRY_HubB3_CloudIsle", HIDE_FOR_B2), "B4": ("TRY_HubB4_CloudFence", HIDE_FOR_B2),
             "B5": ("TRY_HubB5_SoftFence", HIDE_FOR_B2), "B6": ("TRY_HubB6_RailFence", HIDE_FOR_B2)}
    hidden = tries.get(which, (None, ()))[1]
    hidden_names = {o.name for o in _objects(hidden)}
    for o in _objects(HIDE_FOR_B2):
        o.hide_set(o.name in hidden_names)
    for key, (name, _) in tries.items():
        root = bpy.data.collections.get(name)
        if root:
            for o in root.all_objects:
                o.hide_set(key != which)
    return which


# ---------------------------------------------------------------------------------------------------
# Try B7 (Nov 6): B6 with the front reorganised.
# - The two-tone checker is back; the sandy paths are gone.
# - The launch zone is wider and sits right at the lane: it fills the lane's opening (x = +-38) just
#   before the Meadow's line, still a plain rectangle; today's launch zone is hidden.
# - A second stall stands on the other side, mirroring the shop; the leaderboard (now freestanding)
#   and the launcher showcase move beside it, so that side is the "show" side.
HIDE_FOR_B7 = HIDE_FOR_B2 + ("LaunchZone",)

def stall(k, sx, sz, stripe):
    k.boxc("Hb_Bark", sx, 2, sz, 16, 4, 6)
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            k.boxc("Hb_Trunk", sx + dx, 5, sz + dz, 1, 10, 1)
    for j in range(5):
        k.boxc(stripe if j % 2 == 0 else "Hb_Cream", sx - 8 + 1.6 + j * 3.2, 10.5, sz, 3.2, 1, 8)

def try_b7():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB7_Front")
    if not root:
        root = bpy.data.collections.new("TRY_HubB7_Front")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B7")
    ns["HUB_HALF"], ns["HUB_BACK"] = B3_HALF, B3_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    nx = 16; cell = 2 * B3_HALF / nx                          # the checker, back again
    nz = round((FRONT - B3_BACK) / cell); cz = (FRONT - B3_BACK) / nz
    k.box("Hb_Grass", -B3_HALF, B3_HALF, -0.05, 0, B3_BACK, FRONT)
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B3_HALF + i * cell, -B3_HALF + (i + 1) * cell, 0, 0.0625, B3_BACK + j * cz, B3_BACK + (j + 1) * cz)
    zf = B3_FRONT_OF_HOMES
    for i in range(5):
        home_b6(k, i, zf, full=(i == 2))
    cloud_ring(k, 0, (zf + 14 - 12) / 2)
    # launch zone: fills the lane's opening, just before the Meadow's line (z = 18.75)
    lx, lz0, lz1 = 38, 3, 16.5
    k.box("Hb_Cream", -lx, lx, 0.0625, 0.25, lz0, lz1)
    for x0, x1, z0, z1 in ((-lx, lx, lz0, lz0 + 1), (-lx, lx, lz1 - 1, lz1), (-lx, -lx + 1, lz0, lz1), (lx - 1, lx, lz0, lz1)):
        k.box("Hb_Gold", x0, x1, 0.25, 0.35, z0, z1)
    stall(k, 100, -22, "Hb_Home2")                            # the shop, as before
    stall(k, -100, -22, "Hb_Home1")                           # the new stall, the other side
    for dx in (-80, -100, -120):                              # launcher showcase, beside it
        k.boxc("Hb_Stone3", dx, 1, -50, 7, 2, 7)
        k.boxc("Hb_Gold", dx, 3.5, -50, 2, 3, 2)
    k.boxc("Hb_Stone3", -138, 1, -36, 4, 2, 34)               # freestanding leaderboard, facing the middle
    for dz in (-51, -21):
        k.boxc("Hb_Stone3", -138, 9, -36 + (dz + 36), 1.5, 16, 1.5)
    k.boxc("Hb_Stone3", -138, 10, -36, 1, 15, 30)
    k.boxc("Hb_Cream", -137.3, 10, -36, 0.4, 12.5, 27.5)
    parts = k.build(root)
    show("B7")
    return {"parts": parts}

def show(which):
    """Show one try: "A" (today's hub), "B", "B2" to "B7". Object by object."""
    tries = {"B": ("TRY_HubB_CloudIsle", HIDE_FOR_B), "B2": ("TRY_HubB2_CloudIsle", HIDE_FOR_B2),
             "B3": ("TRY_HubB3_CloudIsle", HIDE_FOR_B2), "B4": ("TRY_HubB4_CloudFence", HIDE_FOR_B2),
             "B5": ("TRY_HubB5_SoftFence", HIDE_FOR_B2), "B6": ("TRY_HubB6_RailFence", HIDE_FOR_B2),
             "B7": ("TRY_HubB7_Front", HIDE_FOR_B7)}
    hidden = tries.get(which, (None, ()))[1]
    hidden_names = {o.name for o in _objects(hidden)}
    for o in _objects(HIDE_FOR_B7):
        o.hide_set(o.name in hidden_names)
    for key, (name, _) in tries.items():
        root = bpy.data.collections.get(name)
        if root:
            for o in root.all_objects:
                o.hide_set(key != which)
    return which


# ---------------------------------------------------------------------------------------------------
# Try B8 (Nov 6): laid out the way Steal An Egg's base is. The hub is much bigger next to a player
# (inner x = +-226, 190 deep). The five homes stand in one row with wide gaps (28 studs) and well off
# the back and side walls (30 and 40 studs), so each has room to grow. An open field runs from the
# homes to the front, with the cloud Reveal Ring in it. Everything else lines up along the front edge
# either side of the lane mouth: the leaderboard on the front wall right beside the opening, then the
# new stall and the launcher showcase on that side, the shop on the other. The launch zone fills the
# lane mouth as in B7.
B8_HALF, B8_BACK = 226.25, -171.25   # Nov 7: on the stud grid (were 226 and -171)
B8_GAP = 28.0
B8_X = tuple(-186.0 + i * (HOME_W + B8_GAP) for i in range(5))
B8_FRONT_OF_HOMES = -101.0   # homes' front edge (was B8_BACK + 30 + HOME_D; kept when the walls moved onto the stud grid)

def try_b8():
    global HOME_X
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB8_SAELayout")
    if not root:
        root = bpy.data.collections.new("TRY_HubB8_SAELayout")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B8")
    ns["HUB_HALF"], ns["HUB_BACK"] = B8_HALF, B8_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    nx = 22; cell = 2 * B8_HALF / nx
    nz = round((FRONT - B8_BACK) / cell); cz = (FRONT - B8_BACK) / nz
    k.box("Hb_Grass", -B8_HALF, B8_HALF, -0.05, 0, B8_BACK, FRONT)
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B8_HALF + i * cell, -B8_HALF + (i + 1) * cell, 0, 0.0625, B8_BACK + j * cz, B8_BACK + (j + 1) * cz)
    zf = B8_FRONT_OF_HOMES
    saved = HOME_X
    HOME_X = B8_X
    for i in range(5):
        home_b6(k, i, zf, full=(i == 2))
    HOME_X = saved
    cloud_ring(k, 0, (zf + 0) / 2, B8_HALF / B3_HALF)                  # in the open field, scaled with the hub
    lx, lz0, lz1 = 38, 3, 16.5                                         # launch zone in the lane mouth
    k.box("Hb_Cream", -lx, lx, 0.0625, 0.25, lz0, lz1)
    for x0, x1, z0, z1 in ((-lx, lx, lz0, lz0 + 1), (-lx, lx, lz1 - 1, lz1), (-lx, -lx + 1, lz0, lz1), (lx - 1, lx, lz0, lz1)):
        k.box("Hb_Gold", x0, x1, 0.25, 0.35, z0, z1)
    # the front edge, either side of the lane mouth
    wz = FRONT                                                         # inner face of the front wall
    k.boxc("Hb_Stone3", -92, 11, wz - 0.5, 34, 16, 1)                  # leaderboard on the front wall
    k.boxc("Hb_Cream", -92, 11, wz - 1.2, 31, 13, 0.4)
    stall(k, -135, 6, "Hb_Home1")                                      # the new stall
    for dx in (-165, -182, -199):                                      # launcher showcase
        k.boxc("Hb_Stone3", dx, 1, 8, 7, 2, 7)
        k.boxc("Hb_Gold", dx, 3.5, 8, 2, 3, 2)
    stall(k, 100, 6, "Hb_Home2")                                       # the shop, the other side
    parts = k.build(root)
    for i in range(5):
        name = "TRY_B8_HomeSpawn_%d" % (i + 1)
        e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
        if e.name not in root.objects:
            root.objects.link(e)
        e.location = ns["bl"]((B8_X[i] + HOME_W - 8, 1, zf - 5))
    show("B8")
    return {"parts": parts, "hub": [2 * B8_HALF, FRONT - B8_BACK], "homes_x": B8_X}

_show_prev = show
def show(which):
    """Show one try: "A" (today's hub), "B", "B2" to "B8". Object by object."""
    root8 = bpy.data.collections.get("TRY_HubB8_SAELayout")
    if which == "B8":
        _show_prev("B7")                                              # same things hidden as B7
        r7 = bpy.data.collections.get("TRY_HubB7_Front")
        if r7:
            for o in r7.all_objects:
                o.hide_set(True)
        if root8:
            for o in root8.all_objects:
                o.hide_set(False)
        return which
    if root8:
        for o in root8.all_objects:
            o.hide_set(True)
    return _show_prev(which)


# B8, third pass: both stalls turn to face the Reveal Ring, and the launcher showcase is four plinths,
# two beside each stall on its outer side (away from the lane mouth, so they never block the shop
# or the leaderboard), turned with it.
def facing(sx, sz, tx, tz):
    """Degrees about y that turn a stall's front (-z) toward (tx, tz)."""
    return math.degrees(math.atan2(-(tx - sx), -(tz - sz)))

def _place(k, mat, sx, sz, deg, ox, cy, oz, w, h, d):
    t = math.radians(deg); ct, st = math.cos(t), math.sin(t)
    k.boxr(mat, sx + ox * ct + oz * st, cy, sz - ox * st + oz * ct, w, h, d, "y", deg)

def stall_r(k, sx, sz, stripe, deg):
    _place(k, "Hb_Bark", sx, sz, deg, 0, 2, 0, 16, 4, 6)
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            _place(k, "Hb_Trunk", sx, sz, deg, dx, 5, dz, 1, 10, 1)
    for j in range(5):
        _place(k, stripe if j % 2 == 0 else "Hb_Cream", sx, sz, deg, -8 + 1.6 + j * 3.2, 10.5, 0, 3.2, 1, 8)

def showcase_r(k, sx, sz, deg, side):
    for ox in (13, 21):
        _place(k, "Hb_Stone3", sx, sz, deg, side * ox, 1, 0, 7, 2, 7)
        _place(k, "Hb_Gold", sx, sz, deg, side * ox, 3.5, 0, 2, 3, 2)

def try_b8():
    global HOME_X
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB8_SAELayout")
    if not root:
        root = bpy.data.collections.new("TRY_HubB8_SAELayout")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    k = Kit("TRY_B8")
    ns["HUB_HALF"], ns["HUB_BACK"] = B8_HALF, B8_BACK
    ns["hub_walls"](k)
    ns["HUB_HALF"], ns["HUB_BACK"] = 130.0, -232.5
    nx = 22; cell = 2 * B8_HALF / nx
    nz = round((FRONT - B8_BACK) / cell); cz = (FRONT - B8_BACK) / nz
    k.box("Hb_Grass", -B8_HALF, B8_HALF, -0.05, 0, B8_BACK, FRONT)
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                k.box("Hb_Grass2", -B8_HALF + i * cell, -B8_HALF + (i + 1) * cell, 0, 0.0625, B8_BACK + j * cz, B8_BACK + (j + 1) * cz)
    zf = B8_FRONT_OF_HOMES
    saved = HOME_X
    HOME_X = B8_X
    for i in range(5):
        home_b6(k, i, zf, full=(i == 2))
    HOME_X = saved
    rx, rz = 0, zf / 2
    cloud_ring(k, rx, rz, B8_HALF / B3_HALF)
    lx, lz0, lz1 = 38, 3, 16.5
    k.box("Hb_Cream", -lx, lx, 0.0625, 0.25, lz0, lz1)
    for x0, x1, z0, z1 in ((-lx, lx, lz0, lz0 + 1), (-lx, lx, lz1 - 1, lz1), (-lx, -lx + 1, lz0, lz1), (lx - 1, lx, lz0, lz1)):
        k.box("Hb_Gold", x0, x1, 0.25, 0.35, z0, z1)
    wz = FRONT
    k.boxc("Hb_Stone3", -92, 11, wz - 0.5, 34, 16, 1)                  # leaderboard on the front wall
    k.boxc("Hb_Cream", -92, 11, wz - 1.2, 31, 13, 0.4)
    for sx, sz, stripe, side in ((-135, 4, "Hb_Home1", -1), (100, 4, "Hb_Home2", 1)):
        deg = facing(sx, sz, rx, rz)
        stall_r(k, sx, sz, stripe, deg)
        showcase_r(k, sx, sz, deg, side)
    parts = k.build(root)
    for i in range(5):
        name = "TRY_B8_HomeSpawn_%d" % (i + 1)
        e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
        if e.name not in root.objects:
            root.objects.link(e)
        e.location = ns["bl"]((B8_X[i] + HOME_W - 8, 1, zf - 5))
    show("B8")
    return {"parts": parts, "stall_angles": [round(facing(-135, 4, rx, rz)), round(facing(100, 4, rx, rz))]}


# ---------------------------------------------------------------------------------------------------
# Try B9 (Nov 6): B8 polished after a Steal An Egg-style critique. Same layout, same look; changes:
#  1. One place: the hub takes the Meadow's own floor and wall swatches (same palette), and its checker
#     lines up with the lane's, so the floor runs straight out of the hub into the lane.
#  2. "Stand here": a glowing pad in front of each stall; each home's Collect plate is a big round glow
#     pad; the spawn pad is now only a spawn point (no second look-alike pad).
#  3. A landmark: the Reveal Ring gets a soft domed top (two tiers per lobe, no flat slab) and the orb
#     itself, a glowing sphere resting on a cloud pedestal in the middle (resting, not floating).
#  4. Stalls that read as shops: white counter with a coloured front, taller posts in the fence's pale
#     blue, a pitched striped awning with a valance. Showcase plinths are raised white pedestals with a
#     gold top and the item on show.
#  5. The leaderboard gets a cloud-white frame, a gold header bar and two puffs on top.
#  6. A few Meadow bushes break up the long walls: flanking the lane mouth, between the homes against
#     the back wall, in the corners, never in the field.
#  7. The launch zone gets gold chevrons pointing down the lane.
#  8. Label anchors (empties named TRY_B9_Label_*) for the floating labels Studio adds: each stall, the
#     Reveal Ring, the launch zone, and each home's owner.
def hub_walls_m(k, half, back, w0="Md_Stone", w1="Md_Stone2", cap="Md_GrassCap", base="Md_Grass"):
    """The hub's walls in the Meadow's swatches (Nov 7): the lane's 10-stud checker as one-stud
    panels set into each inner face (formula.wall_cells), the solid wall behind and below them,
    and a grass cap overhanging one stud. Everything on the stud grid, nothing overlapping on a
    face the player sees."""
    WALL_, TOP_, BASE_, HALF_, P = ns["WALL"], ns["TOP"], ns["BASE"], ns["HALF"], ns["PANEL"]
    cells = ns["wall_cells"]
    for s in (-1, 1):
        # side walls: panels on the inner face (x = s*half) from the back wall to the front
        k.box(w0, s * (half + P), s * (half + WALL_), BASE_, TOP_, back - WALL_, FRONT + 10)
        k.box(w0, s * half, s * (half + P), BASE_, TOP_, back - WALL_, back)          # behind the back wall's panels
        k.box(w0, s * half, s * (half + P), BASE_, TOP_, FRONT, FRONT + 10)           # behind the front wall's panels
        k.box(w0, s * half, s * (half + P), BASE_, 0, back, FRONT)                    # under the panels
        cells(k, "x", s, back, FRONT, s * half, w0, w1)
        k.box(cap, s * (half - P), s * (half + WALL_), TOP_, TOP_ + P, back - WALL_, FRONT + 10)
        # front walls either side of the lane opening (the lane's own walls fill HALF..HALF+WALL):
        # panels on the face towards the hub (z = FRONT), from the lane's wall out to the side wall
        lo, hi = sorted((s * (HALF_ + WALL_), s * half))
        k.box(w0, lo, hi, BASE_, TOP_, FRONT + P, FRONT + 10)
        k.box(w0, lo, hi, BASE_, 0, FRONT, FRONT + P)
        cells(k, "z", 1, lo, hi, FRONT, w0, w1)
        clo, chi = sorted((s * (HALF_ + WALL_), s * (half - P)))
        k.box(cap, clo, chi, TOP_, TOP_ + P, FRONT - P, FRONT + 10)
    # back wall: panels on its inner face (z = back), facing the front
    k.box(w0, -half, half, BASE_, TOP_, back - WALL_, back - P)
    k.box(w0, -half, half, BASE_, 0, back - P, back)
    cells(k, "z", -1, -half, half, back, w0, w1)
    k.box(cap, -(half - P), half - P, TOP_, TOP_ + P, back - WALL_, back + P)

def lane_checker(k, half, back, f0="Md_Grass", f1="Md_Grass2"):
    """The hub floor on the map's one checker grid (formula.floor_cells): 10-stud squares from
    x = 0 and z = 18.75, so the pattern carries straight on into the lane (Nov 7; was 21.25-stud
    tiles over a slab)."""
    ns["floor_cells"](k, -half, half, back, FRONT, f0, f1)

_qboxes = {}
def boxq(mat, c, size, pitch, yaw):
    """A box turned `pitch` degrees about its own x, then `yaw` about y (Kit only does one axis)."""
    p, y = math.radians(pitch), math.radians(yaw)
    cp, sp, cy, sy = math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    corners = []
    for dx in (-0.5, 0.5):
        for dy in (-0.5, 0.5):
            for dz in (-0.5, 0.5):
                x, yy, z = dx * size[0], dy * size[1], dz * size[2]
                yy, z = yy * cp - z * sp, yy * sp + z * cp          # pitch about x
                x, z = x * cy + z * sy, -x * sy + z * cy            # then yaw about y
                corners.append((c[0] + x, c[1] + yy, c[2] + z))
    _qboxes.setdefault(mat, []).append(corners)

def build_q(root, tag):
    import bmesh
    made = 0
    for mat, boxes in _qboxes.items():
        bm = bmesh.new()
        for corners in boxes:
            vs = [bm.verts.new(ns["bl"](p)) for p in corners]
            for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        name = f"{tag}_Q_{mat}"
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.data.materials.append(bpy.data.materials["B_" + mat])
        root.objects.link(ob)
        made += len(boxes)
    _qboxes.clear()
    return made

def local(sx, sz, deg, ox, oz):
    t = math.radians(deg)
    return sx + ox * math.cos(t) + oz * math.sin(t), sz - ox * math.sin(t) + oz * math.cos(t)

def glow_pad(k, cx, cz, d):
    """A "stand here" pad like Steal An Egg's: a soft glowing fill with a bright gold ring round it."""
    blob(k, "Hb_GoldGlow", cx, 0.0625, cz, d * 0.9, 0.1)
    r = d / 2 - 0.4
    n = 16
    seg = 2 * r * math.sin(math.pi / n) + 0.2
    for j in range(n):
        a = 2 * math.pi * j / n
        t = math.degrees(math.atan2(-math.cos(a), -math.sin(a)))
        k.boxr("Hb_Gold", cx + r * math.cos(a), 0.0625 + 0.1, cz + r * math.sin(a), seg, 0.2, 0.7, "y", t)

def stall_b9(k, sx, sz, stripe, deg):
    def put(mat, ox, cy, oz, w, h, d, pitch=0):
        x, z = local(sx, sz, deg, ox, oz)
        boxq(mat, (x, cy, z), (w, h, d), pitch, deg)
    put("Hb_Cloud", 0, 2, 0, 16, 4, 6)                         # counter
    put(stripe, 0, 2, -3.2, 15, 3, 0.4)                       # its coloured front
    for dx in (-7.5, 7.5):
        for dz in (-2.5, 2.5):
            put("Hb_PuffBlue", dx, 6, dz, 1, 12, 1)           # posts, the fence's pale blue
    for j in range(6):                                        # pitched striped awning, low at the front
        put(stripe if j % 2 == 0 else "Hb_Cloud", -7.5 + j * 3, 12.6, -0.5, 3, 0.6, 11, pitch=-14)
    for j in range(6):                                        # valance along its front edge
        put("Hb_Cloud" if j % 2 == 0 else stripe, -7.5 + j * 3, 10.7, -6.0, 3, 1.4, 0.4)
    gx, gz = local(sx, sz, deg, 0, -10.5)                     # "stand here" glow pad
    glow_pad(k, gx, gz, 10)
    return local(sx, sz, deg, 0, 0)

def showcase_b9(k, sx, sz, deg, side):
    for ox in (13, 21):
        def put(mat, cy, w, h, d):
            x, z = local(sx, sz, deg, side * ox, 0)
            boxq(mat, (x, cy, z), (w, h, d), 0, deg)
        put("Hb_Cloud", 1.5, 5.5, 3, 5.5)                     # raised white pedestal
        put("Hb_Gold", 3.2, 6, 0.4, 6)                        # gold top
        put("Hb_Gold", 5.4, 1.6, 4, 1.6)                      # the item on show (placeholder)
        put("Hb_GoldGlow", 8.3, 2.2, 2.2, 2.2)

def field(k, items, y0=0.0):
    """Overlapping cloud shapes as one heightfield on the stud grid (Nov 7). items: (mat, top,
    x0, x1, z0, z1) rectangles. Each 1.25-stud cell takes the highest item over it; cells of one
    material and top are merged into boxes from y0 up. Nothing overlaps, so no two faces share a
    plane and every stud lines up (stacked overlapping blobs put tops 0.01 to 0.03 apart, which
    flickered and showed two stud grids)."""
    P = ns["PITCH"]
    xs0 = math.floor(min(it[2] for it in items) / P); xs1 = math.ceil(max(it[3] for it in items) / P)
    zs0 = math.floor(min(it[4] for it in items) / P); zs1 = math.ceil(max(it[5] for it in items) / P)
    grid = {}
    for i in range(xs0, xs1):
        for j in range(zs0, zs1):
            cx, cz = (i + 0.5) * P, (j + 0.5) * P
            best = None
            for mat, top, x0, x1, z0, z1 in items:
                if x0 <= cx <= x1 and z0 <= cz <= z1 and (best is None or top > best[1]):
                    best = (mat, top)
            if best:
                grid[(i, j)] = best
    used = set()
    for j in range(zs0, zs1):
        for i in range(xs0, xs1):
            key = grid.get((i, j))
            if key is None or (i, j) in used:
                continue
            w = 1
            while grid.get((i + w, j)) == key and (i + w, j) not in used:
                w += 1
            h = 1
            while all(grid.get((i + q, j + h)) == key and (i + q, j + h) not in used for q in range(w)):
                h += 1
            for jj in range(j, j + h):
                for ii in range(i, i + w):
                    used.add((ii, jj))
            k.box(key[0], i * P, (i + w) * P, y0, y0 + key[1], j * P, (j + h) * P)

def blob_rects(mat, top, cx, cz, w):
    """A blob's footprint (two crossed bars and a square) as field items."""
    return [(mat, top, cx - w / 2, cx + w / 2, cz - w * 0.3, cz + w * 0.3),
            (mat, top, cx - w * 0.3, cx + w * 0.3, cz - w / 2, cz + w / 2),
            (mat, top, cx - w * 0.42, cx + w * 0.42, cz - w * 0.42, cz + w * 0.42)]

def cloud_lobes(cx, cz, s):
    """The cloud's shape seen from above: a round middle and seven bumps round its edge."""
    lobes = [(cx, cz, 24 * s)]
    for j in range(7):
        a = math.radians(j * 360 / 7 + 10)
        lobes.append((cx + math.cos(a) * 14 * s, cz + math.sin(a) * 12 * s, (12 + (j % 2) * 2.5) * s))
    return lobes

def cloud_ring_b9(k, root, cx, cz, s):
    """The Reveal Cloud (Nov 7; was the Reveal Ring): one heightfield on the stud grid, a pale-blue
    rim, the puff body and a domed second tier on each lobe. In the middle of the dome, an imprint
    of the cloud's own shape at half size in the rim's pale blue, where a caught orb will be set
    down and opened (the decorative orb on its pedestal is gone)."""
    items = []
    for x, z, d in cloud_lobes(cx, cz, s):
        items += blob_rects("Hb_PuffBlue", 0.625, x, z, d + 1.2 * s)
        items += blob_rects("Hb_Puff", 1.25, x, z, d)
        items += blob_rects("Hb_Puff", 2.5, x, z, d * 0.72)
    field(k, items)
    mark = []
    for x, z, d in cloud_lobes(cx, cz, s * 0.5):
        mark += blob_rects("Hb_PuffBlue", 0.125, x, z, d)
    field(k, mark, y0=2.5)                                   # the imprint, just proud of the dome

def bush(k, x, z, s=1.0):
    k.boxc("Md_Leaf", x, 1.75 * s, z, 6 * s, 3.5 * s, 5 * s)
    k.boxc("Md_Leaf2", x + 1.2 * s, 3.6 * s, z - 0.6 * s, 4.2 * s, 2.2 * s, 3.6 * s)
    k.boxc("Md_Leaf", x - 1.6 * s, 2.6 * s, z + 1.2 * s, 3.2 * s, 2.4 * s, 3.0 * s)

def home_b9(k, i, zf, full):
    x0 = B8_X[i]; x1 = x0 + HOME_W; zb = zf - HOME_D
    own = "Hb_Home%d" % (i + 1)
    gap = 10
    gl, gr = x0 + HOME_W / 2 - gap / 2, x0 + HOME_W / 2 + gap / 2
    rail_fence(k, x0, zb, x1, zb)
    rail_fence(k, x0, zb, x0, zf)
    rail_fence(k, x1, zb, x1, zf)
    rail_fence(k, x0, zf, gl, zf)
    rail_fence(k, gr, zf, x1, zf)
    for gx in (gl, gr):
        k.boxc(own, gx, 2.6, zf, 1.4, 5.2, 1.4)
    glow_pad(k, x0 + HOME_W / 2, zf - 9, 12)                             # the Collect pad, big and round
    k.boxc("Hb_PuffBlue", x0 + 4, 4.5, zf + 3.5, 1, 9, 1)
    k.boxc(own, x0 + 10, 7.75, zf + 3.5, 11, 3.5, 0.5)
    n = 13 if full else 8
    for j in range(n):
        r, c = divmod(j, 5)
        m = CREATURE[(j * 5 + i) % len(CREATURE)]
        tall = 3 + (j % 3)
        k.boxc(m, x0 + 8 + c * 9, tall / 2, zb + 6 + r * 8.5, 3, tall, 3)

def _empty(root, name, pos, text):
    e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    if e.name not in root.objects:
        root.objects.link(e)
    e.location = ns["bl"](pos)
    e["label"] = text
    e.empty_display_size = 2
    return e

def try_b9():
    owner_materials()
    root = bpy.data.collections.get("TRY_HubB9_Polish")
    if not root:
        root = bpy.data.collections.new("TRY_HubB9_Polish")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    _qboxes.clear()
    k = Kit("TRY_B9")
    hub_walls_m(k, B8_HALF, B8_BACK)                                      # 1. the Meadow's walls
    lane_checker(k, B8_HALF, B8_BACK)                                     # 1. the lane's floor grid
    zf = B8_FRONT_OF_HOMES
    for i in range(5):
        home_b9(k, i, zf, full=(i == 2))
        _empty(root, "TRY_B9_Label_Home%d" % (i + 1), (B8_X[i] + HOME_W / 2, 12, zf + 2), "owner %d" % (i + 1))
        _empty(root, "TRY_B9_HomeSpawn_%d" % (i + 1), (B8_X[i] + HOME_W - 8, 1, zf - 5), "spawn")
    rx, rz = 0, zf / 2
    cloud_ring_b9(k, root, rx, rz, B8_HALF / B3_HALF)                     # 3.
    _empty(root, "TRY_B9_Label_RevealRing", (rx, 16, rz), "REVEAL RING")
    lx, lz0, lz1 = 38, 3, 16.5                                            # launch zone, as in B8
    k.box("Hb_Cream", -lx, lx, 0.0625, 0.25, lz0, lz1)
    for x0, x1, z0, z1 in ((-lx, lx, lz0, lz0 + 1), (-lx, lx, lz1 - 1, lz1), (-lx, -lx + 1, lz0, lz1), (lx - 1, lx, lz0, lz1)):
        k.box("Hb_Gold", x0, x1, 0.25, 0.35, z0, z1)
    for j, cx in enumerate((-22, 0, 22)):                                 # 7. chevrons toward the lane
        for sgn, h in ((1, 0.25), (-1, 0.27)):
            k.boxr("Hb_Gold", cx - sgn * 2, h + 0.05, 9.75, 5.66, 0.1, 1.4, "y", sgn * -45)
    _empty(root, "TRY_B9_Label_Launch", (0, 7, 10), "LAUNCH")
    wz = FRONT                                                            # 5. the leaderboard
    k.boxc("Hb_Cloud", -92, 11, wz - 0.6, 36, 18, 1.2)
    k.boxc("Hb_Pale", -92, 9.75, wz - 1.4, 32.5, 12.5, 0.4)
    k.boxc("Hb_Gold", -92, 17.7, wz - 1.45, 33, 2.4, 0.5)
    for dx in (-16, 16):
        blob(k, "Hb_Puff", -92 + dx, 19.5, wz - 1.5, 6, 3.2)
    for sx, sz, stripe, side, label in ((-135, 4, "Hb_Home1", -1, "[NEW STALL]"), (100, 4, "Hb_Home2", 1, "SHOP")):
        deg = facing(sx, sz, rx, rz)
        cx, cz = stall_b9(k, sx, sz, stripe, deg)                          # 2. + 4.
        showcase_b9(k, sx, sz, deg, side)
        _empty(root, "TRY_B9_Label_" + label.strip("[]").replace(" ", ""), (cx, 17, cz), label)
    for x, z in ((-57, 11), (57, 11),                                     # 6. bushes: the lane mouth,
                 (-120, -163), (-40, -163), (40, -163), (120, -163),      # between the homes,
                 (-215, -161), (215, -161), (-215, 9), (215, 9),          # the corners,
                 (-217, -76), (217, -76)):                                # the side walls
        bush(k, x, z, 1.15 if abs(x) > 200 else 1.0)
    parts = k.build(root) + build_q(root, "TRY_B9")
    show("B9")
    return {"parts": parts}

_show_prev8 = show
def show(which):
    """Show one try: "A" (today's hub), "B", "B2" to "B9". Object by object."""
    root9 = bpy.data.collections.get("TRY_HubB9_Polish")
    if which == "B9":
        _show_prev8("B8")
        r8 = bpy.data.collections.get("TRY_HubB8_SAELayout")
        if r8:
            for o in r8.all_objects:
                o.hide_set(True)
        if root9:
            for o in root9.all_objects:
                o.hide_set(False)
        return which
    if root9:
        for o in root9.all_objects:
            o.hide_set(True)
    return _show_prev8(which)


# ---------------------------------------------------------------------------------------------------
# B9 becomes the hub (Nov 6). make_hub_b9() builds it into Hub_B9 (exported, under HubSanctuary)
# without the placeholder creatures, and moves today's hub collections into ARCHIVE_hub_pre_B9 and
# every try into ARCHIVE_hub_tries (both excluded from the view layer and never exported; nothing is
# deleted). try_b9() still builds the try with placeholders for comparisons.
OLD_HUB = ("Hub_Ground", "Hub_Walks", "Hub_Basin", "Hub_Details", "Hub_Details2", "Hub_Overlook", "Hub_Walls",
           "CaveArch", "DisplayLedge", "Stalls", "LaunchZone")

def home_b9(k, i, zf, full, placeholders=True):
    x0 = B8_X[i]; x1 = x0 + HOME_W; zb = zf - HOME_D
    own = "Hb_Home%d" % (i + 1)
    gap = 10
    gl, gr = x0 + HOME_W / 2 - gap / 2, x0 + HOME_W / 2 + gap / 2
    rail_fence(k, x0, zb, x1, zb)
    rail_fence(k, x0, zb, x0, zf)
    rail_fence(k, x1, zb, x1, zf)
    rail_fence(k, x0, zf, gl, zf)
    rail_fence(k, gr, zf, x1, zf)
    for gx in (gl, gr):
        k.boxc(own, gx, 2.6, zf, 1.4, 5.2, 1.4)
    glow_pad(k, x0 + HOME_W / 2, zf - 9, 12)
    k.boxc("Hb_PuffBlue", x0 + 4, 4.5, zf + 3.5, 1, 9, 1)
    k.boxc(own, x0 + 10, 7.75, zf + 3.5, 11, 3.5, 0.5)
    if not placeholders:
        return
    n = 13 if full else 8
    for j in range(n):
        r, c = divmod(j, 5)
        m = CREATURE[(j * 5 + i) % len(CREATURE)]
        tall = 3 + (j % 3)
        k.boxc(m, x0 + 8 + c * 9, tall / 2, zb + 6 + r * 8.5, 3, tall, 3)

def _build_b9(root, tag, placeholders, prefix):
    owner_materials()
    for o in list(root.objects):
        bpy.data.objects.remove(o)
    _qboxes.clear()
    k = Kit(tag)
    hub_walls_m(k, B8_HALF, B8_BACK)
    lane_checker(k, B8_HALF, B8_BACK)
    zf = B8_FRONT_OF_HOMES
    for i in range(5):
        home_b9(k, i, zf, full=(i == 2), placeholders=placeholders)
        _empty(root, prefix + "Label_Home%d" % (i + 1), (B8_X[i] + HOME_W / 2, 12, zf + 2), "{owner}")
        _empty(root, prefix + "HomeSpawn_%d" % (i + 1), (B8_X[i] + HOME_W - 8, 0.5, zf - 5), "spawn")
    rx, rz = 0, zf / 2
    cloud_ring_b9(k, root, rx, rz, 1.4125)                   # the B9 scale (226 / 160), kept when the walls moved
    _empty(root, prefix + "Label_RevealCloud", (rx, 12, rz), "REVEAL CLOUD")
    # The launch zone's look, on the stud grid (Nov 7; the zone you can lob from stays x +-38,
    # z 3 to 16.5 in Tuning): 60 x 10 studs.
    lx, lz0, lz1 = 37.5, 3.75, 16.25
    k.box("Hb_Cream", -lx, lx, 0.0625, 0.25, lz0, lz1)
    for x0, x1, z0, z1 in ((-lx, lx, lz0, lz0 + 1), (-lx, lx, lz1 - 1, lz1), (-lx, -lx + 1, lz0, lz1), (lx - 1, lx, lz0, lz1)):
        k.box("Hb_Gold", x0, x1, 0.25, 0.35, z0, z1)
    for cx in (-22, 0, 22):
        for sgn, h in ((1, 0.25), (-1, 0.27)):
            k.boxr("Hb_Gold", cx - sgn * 2, h + 0.05, 9.75, 5.66, 0.1, 1.4, "y", sgn * -45)
    _empty(root, prefix + "Label_Launch", (0, 7, 10), "LAUNCH")
    wz = FRONT
    k.boxc("Hb_Cloud", -92, 11, wz - 0.6, 36, 18, 1.2)
    k.boxc("Hb_Pale", -92, 9.75, wz - 1.4, 32.5, 12.5, 0.4)
    k.boxc("Hb_Gold", -92, 17.7, wz - 1.45, 33, 2.4, 0.5)
    for dx in (-16, 16):
        field(k, blob_rects("Hb_Puff", 2.5, -92 + dx, wz - 1.5, 6.25), y0=20)   # on the stud grid (Nov 7)
    for sx, sz, stripe, side, label in ((-135, 4, "Hb_Home1", -1, "[NEW STALL]"), (100, 4, "Hb_Home2", 1, "SHOP")):
        deg = facing(sx, sz, rx, rz)
        cx, cz = stall_b9(k, sx, sz, stripe, deg)
        showcase_b9(k, sx, sz, deg, side)
        _empty(root, prefix + "Label_" + label.strip("[]").replace(" ", ""), (cx, 17, cz), label)
    for x, z in ((-57, 11), (57, 11), (-120, -163), (-40, -163), (40, -163), (120, -163),
                 (-215, -161), (215, -161), (-215, 9), (215, 9), (-217, -76), (217, -76)):
        bush(k, x, z, 1.15 if abs(x) > 200 else 1.0)
    return k.build(root) + build_q(root, tag)

def try_b9():
    root = bpy.data.collections.get("TRY_HubB9_Polish")
    if not root:
        root = bpy.data.collections.new("TRY_HubB9_Polish")
        bpy.context.scene.collection.children.link(root)
    root["export"] = False
    parts = _build_b9(root, "TRY_B9", True, "TRY_B9_")
    show("B9")
    return {"parts": parts}

def _move_into(col, parent):
    for p in [bpy.context.scene.collection] + list(bpy.data.collections):
        if p != parent and col.name in [x.name for x in p.children]:
            p.children.unlink(col)
    if col.name not in [x.name for x in parent.children]:
        parent.children.link(col)

def _archive(name):
    a = bpy.data.collections.get(name)
    if not a:
        a = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(a)
    a["export"] = False
    return a

def make_hub_b9():
    arch = _archive("ARCHIVE_hub_pre_B9")
    tries = _archive("ARCHIVE_hub_tries")
    moved = []
    for n in OLD_HUB:
        c = bpy.data.collections.get(n)
        if c and c.name not in [x.name for x in arch.children]:
            for o in c.all_objects:
                try:
                    o.hide_set(False)
                except RuntimeError:
                    pass
            _move_into(c, arch); moved.append(n)
    for c in list(bpy.data.collections):
        if c.name.startswith("TRY_Hub") and c.name not in [x.name for x in tries.children]:
            _move_into(c, tries)
    hub = bpy.data.collections.get("HubSanctuary")
    col = bpy.data.collections.get("Hub_B9")
    if not col:
        col = bpy.data.collections.new("Hub_B9")
        hub.children.link(col)
    if "export" in col.keys():
        del col["export"]
    parts = _build_b9(col, "Hub_B9", False, "")
    for o in col.all_objects:
        o.hide_set(False)
    lc = bpy.context.view_layer.layer_collection
    def find(l, name):
        if l.name == name:
            return l
        for ch in l.children:
            r = find(ch, name)
            if r:
                return r
    for name in ("ARCHIVE_hub_pre_B9", "ARCHIVE_hub_tries"):
        l = find(lc, name)
        if l:
            l.exclude = True
    return {"parts": parts, "archived": moved, "objects": len(col.objects)}
