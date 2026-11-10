# Map export spec

How `MaP/HubBlock.blend` becomes the map in Roblox Studio, and how to keep it identical.
Blender is the source of truth. Never hand-edit `Workspace.Map` in Studio: change the .blend
and rebuild. The export data lives in `MaP/export/` (not in git; rebuild it from the .blend).

## Scale and alignment

- **Scale: 1.25.** Every position and size is the Blender value x 1.25. Chosen Nov 5 so a typical
  avatar with hair (about 6.3 studs) reads the way the 5-stud scale figures do in Blender.
  The avatar itself is never scaled.
- **Axes:** Roblox X = -1.25 x Blender X; Roblox Y = 1.25 x Blender Z; Roblox Z = 1.25 x (Blender Y - 45).
  Blender's +Y (down the lane) is Roblox +Z, the way the ball flies. Blender east (+X) is Roblox -X,
  so it stays on the right when you face the lane.
- **Anchor:** Blender (0, 45, 0) is Roblox (0, 0, 0). It was the hit line until Nov 6; since hub B9
  the hit line is the launch zone's front edge, Roblox z 16.5 (Blender y 58.2), and every distance
  in the game is measured from there. The floor is Y = 0 in both.
- **Units:** 1 Blender unit = 1 stud before scaling (scene unit scale 1, view transform Standard).

## Look

- **Colours:** each material's base colour converted from linear to sRGB, so Roblox shows what
  Blender's Standard view shows. 184 materials.
- **Material: two kinds of square studs, plus smooth** (approved Nov 5, from the Steal An Egg
  reference). Two MaterialVariants in MaterialService, both Plastic, StudsPerTile 5 (4 studs at
  1.25 scale): `LobStudsRaised` (studs pop up) and `LobStudsSunk` (studs sit in a recess with a
  raised lip). `MaterialService:SetBaseMaterialOverride(Plastic, "LobStudsRaised")`, so plain
  Plastic means raised.
  - **Raised (Plastic):** floors, walls and terrain. Grass, GrassCap, Stone, Ridge, Strata, Snow,
    Moss, Pave, ruin walls (Dark), reef rock walls, ice sheets (IceDeep, IceLight, IceMid), cave
    walls. Geyser Flats: the runoff floor (FCrust, FGreen, FYellow, FOrange, FRust, FUmber and their
    `_d` shades), the wall tiers (WSinter, WOchre, WSlate, Basalt and their tops, ColumnTop), the
    rust band and pale line, Algae ledges, travertine terraces (Travertine, TravShade).
  - **Sunk (Plastic + `LobStudsSunk`):** designed objects. Trunks, leaves, hedges, ivy, heather,
    gorse, pines. Rocks are sunk as boulders, raised when 15+ studs long (cliffs). In the hub (B9):
    the clouds (`Hb_Cloud`) and each home's posts and sign in its own colour (`Hb_Home1` to
    `Hb_Home5`); the fence rails and the ring's puffs (`Hb_Puff`, `Hb_PuffBlue`) are sunk too but
    thin, so they come out smooth.
    Geyser Flats: the dead trees (Snag, SnagSock), the sinter chimneys, geyser cones and the
    Crown Geyser (Sinter, Sinter2).
  - **Smooth (SmoothPlastic):** water and ice falls, flowers, gems, gold, crystals, corals, kelp,
    tentacles, starfish, cracks, icicles, the reef sand (it has to match the smooth sand mesh),
    billboard faces (`Board_*`), the hub's launch zone (`Hb_Cream`) and its gold trims (`Hb_Gold`),
    and any part thinner than 1.25 studs in its middle dimension.
    Geyser Flats: the spring rings and pools (Deep, Turq, MatGreen, MatYellow, MatOrange, Rust,
    FTurq), TravPool, Water, mud pots (Mud, MudDark), sulfur crusts.
  - **All meshes stay smooth.** Neon only for real light sources (the Geyser Flats' vents, the
    eternal flame and the Crown Geyser's heart, cave glow and the hub's Collect pad glows `Hb_GoldGlow`; the
    Reveal Cloud's orb until Nov 7). No transparency anywhere except the invisible markers.
- **No matching faces.** Where two parts share a face plane and overlap (the hub rim and the
  Meadow walls at the entrance, bark on trunks, walks on the basin), Studio flickers between
  them, and with studs two stud grids shimmer. After building, the bigger part of each pair steps
  that face back 0.06 studs so the smaller detail draws on top (attribute `FaceInset` records it).
  Repeat until nothing is left except same-colour Neon (thin glows, which can't flicker).
  Blender keeps the true shapes; this is a build step, not a design change.
- **One stud grid (Nov 7).** Roblox lays a part's studs out from the part's own corner, so a
  face that isn't a whole number of studs, or doesn't start on a stud line, cuts studs at its
  edges, and two neighbours' studs don't line up. Every studded box is snapped to the world's
  1.25-stud grid when it's made (`formula.Kit`, by class in `lane_classes.json`; sides under a
  stud and turned boxes keep their shape). Never lay a thin tile over a slab for a pattern (two
  stud grids on one floor) and never stack overlapping shapes with tops a hair apart (they
  flicker): the hub's clouds are one heightfield on the grid (`hub_try.field`).
- **Stud textures preload** from `src/first/PreloadStuds.client.luau` (ReplicatedFirst). If the
  stud image IDs change, change them there too.
- **Lighting:** set in `default.project.json`, so Rojo keeps it. Since Nov 6 it follows Steal An
  Egg: neutral and bright, so the colour comes from the materials, not from a colour filter.
  Realistic style, Brightness 3, exposure 0, OutdoorAmbient 128/128/136, Ambient 70/70/78,
  ColorShift_Top white, EnvironmentDiffuseScale 0.4, specular 0.15, ClockTime 14.5,
  ColorCorrection saturation +0.1, contrast +0.1. The sky is the `Stylized` Sky the team picked
  (Nov 6); it lives in the place file, not in Rojo.
- **Colours (Nov 6):** the hub, the Meadow and biomes 2 to 5 were repainted after Steal An Egg,
  whose colours were measured from 30 frames of their lane. Every grass biome has its own green
  (hub spring green, Meadow lime, Highlands emerald, Jungle Ruins yellow-olive), floors keep a
  visible two-tone checker, the Meadow and hub walls are dirt brown, the Highlands and Jungle
  walls blue-grey stone, and the Reef is golden sand with saturated coral. The 97 values are in
  `MaP/tools/palette_nov6.json` and in the Blender materials. They were calibrated with swatches
  in Studio so each renders at its target under this lighting: change the lighting and they
  need recalibrating. The Geyser Flats kept their colours.

## Groups

Built under `Workspace.Map`: `Hub` (one model) and `Lane` (one model per biome), all Persistent
with LevelOfDetail = Disabled, and `Markers`. 8,430 parts in all since the Nov 7 checker (5,466 before), plus the
Reef's 66 mesh pieces and 30 markers. Bounds are Roblox studs.
Streaming: since Nov 6 every biome is Persistent, so each client has the whole lane in full detail
from the moment it joins, and no landing waits for its biome to load or shows a low-detail
stand-in. The map is about 8,400 parts (5,500 before the Nov 7 checker; not yet checked on a low-end phone).
Streaming stays on for everything else (target radius 1,024, StreamOutBehavior LowMemory), and
`StreamController` still asks for the landing area when a flight starts, for anything there that
isn't Persistent.

**Rebuilt Nov 9 from the merged map** (the Sky version: taller walls, wall props, the reshaped Reef and
Geyser Flats, the hub's upper wall tiers and plants). Parts: Hub 2,527 (+ the `Training` model's five Lob
Rings), Meadow 833, Windy Highlands 987 + 5 meshes, Tundra 1,172 + 8, Jungle Ruins 1,903 + 9, Coral Reef
501 + 66, Geyser Flats 3,475: 11,486 in all. One export run with `combine="Map_Nov9"` (one
`meshes/Import_Map_Nov9.fbx`, 88 pieces, 55,600 triangles). For that run only, the hub's Subsurf was
switched off (the fences and the Reveal Cloud stay studded boxes: you touch them) and the wall clouds
of biomes 2 to 4 (`*_Touch`) went out at Subsurf level 1 (under the per-mesh triangle limit); cloud
meshes don't collide, and of the Reef's meshes only `Reef_Sand` does, as before. Three effect anchors
moved (Reef ShellGlow, Geyser FallsMist and ChimneySteam). What it replaced is in
`ServerStorage.MapBackup_Nov9_premerge`; the build data is kept in `MaP/export/_MapBuild_map_nov9/`.
The table below is the Nov 7 count, kept for reference.

**Polish pass, Nov 9** (`MaP/tools/polish_nov9.py`; backup `HubBlock_backup_before_polish_nov9.blend`; Studio
backup `MapBackup_Nov9_prepolish`). Hub, Reef and Geyser Flats rebuilt: Hub 2,941 parts, Reef 623 + 63
meshes, Geyser Flats 3,475.
- Hub: the upper wall terraces carry the lower wall's checker (10-stud squares on its grid and parity,
  each a 1-unit-deep part cut out of the terrace).
- Reef: its light wall tiers and its floor used to export as smooth meshes because their boxes had faces
  removed; `export_lane.box_record` now takes any axis-aligned 8-corner box. The floor is real 20-stud
  cells (`Reef_Sand`, `Rf_Sand2`, both now `raised`), not planes over a slab. Only the round pool rims and
  the big shell rock stay `Reef_RockLight` meshes (5 pieces, `meshes/Import_Polish_Nov9.fbx`).
- Geyser Flats: four skyline chimneys and four dead trees left hanging by the reshape were dropped onto
  the wall under them (`settle`).
- `export_lane.run(..., fbx_filter=...)` limits which mesh pieces go into the combined FBX.

Counted in Studio on Nov 7, after the 10-stud checker (hub and biomes 1 to 4 rebuilt):

| Group | Parts | Bounds (min to max) |
|---|---|---|
| `Hub` (from `Hub_B9`) | 2,158 (one a Ball) | (-256.2, -20.0, -201.2) to (256.2, 31.2, 28.8) |
| `Lane/Biome01_Meadow` | 401 | (-72.5, -20.0, 18.8) to (72.5, 33.9, 206.2) |
| `Lane/Biome02_WindyHighlands` | 467 | (-72.5, -20.0, 206.2) to (72.5, 31.2, 456.2) |
| `Lane/Biome03_Tundra` | 573 | (-72.5, -20.0, 456.2) to (72.5, 32.0, 768.8) |
| `Lane/Biome04_JungleRuins` | 702 | (-72.5, -20.0, 768.8) to (72.5, 31.2, 1143.8) |
| `Lane/Biome05_CoralReef` | 525 + 66 meshes | (-100.8, -9.0, 1143.8) to (101.9, 87.5, 1620.5), meshes included |
| `Lane/Biome06_GeyserFlats` | 3,383 | (-140.0, -4.0, 1612.5) to (137.5, 94.6, 2306.2) |
| `Hub/Training` (from `Hub_Training`) | 115 (pec-deck, before Nov 9; the Lob Rings are meshes, to recount) | the five Lob Rings since Nov 9, one in the gap on each home's -x side (see The Lob Rings) |
| `Markers` | 40 | `FXAnchor` 16, `HomeSpawn` 5, `Label` 9, `Training` 10 |

Plus mesh pieces under `MaP/export/meshes/`: the Reef's 66 (`Import_Biome05_CoralReef.fbx`,
27,800 triangles, re-exported after the ladder) and the island underside's 9, each under 1,600
triangles. The Reef's sand floor is a plain part since the ladder.

## Collision

- **Hub (B9):** the floor, walls, fences and gate posts, the Reveal Cloud, the stalls,
  the plinths and the leaderboard collide. The bushes' leaves and the Collect pads' glow don't.
- **Lane:** the floors, walls and solid props collide (`lane_classes.json`), so a player can walk
  out of the hub and down the lane; leaves and other decoration don't. The ball's flight is
  computed.
- **Collision walls:** none since Nov 6. The old lane-gap and sky-window walls are archived.
- No part is touchable (CanTouch off). Parts smaller than 3 studs cast no shadow.

## Markers

Invisible 1-stud parts under `Workspace.Map.Markers`, one folder per kind:

- `FXAnchor` (16, tagged, attribute `effect`): the effect anchors.
- `HomeSpawn` (5): `HomeSpawn_1` to `HomeSpawn_5`, inside each home 5 studs behind the front fence
  and 18 studs to +x of the gate, at y 0.5 (x -142, -62, 18, 98 and 178; z -106). `WorldService`
  spawns each lane's player there, facing the lane, once their home holds a creature (on the
  launch pad until then).
- `Label` (9): text anchors, each with a BillboardGui `Label` holding the TextLabel `Text`
  (FredokaOne, scaled, white, a 3-px stroke in 38/44/66). `Label_Home1` to `Label_Home5` (y 12,
  two studs in front of each home) start disabled (attribute `OwnerLabel`) until `WorldService`
  writes the owner's name in. `Label_RevealCloud` and `Label_SHOP` show their text. `Label_NEWSTALL`
  stays off until the stall has a name (attribute `PlaceholderText`). `Label_Launch` is ground
  text instead: a 3.8 x 0.05 x 40 part at (0, 0.38, 14.3) turned 90 degrees about Y, with a
  SurfaceGui on its top face (PixelsPerStud 25) reading "LAUNCH" in white with a 4-px stroke in
  176/110/24. (The Top face's canvas width follows the part's Z, hence the turn.)

- `Training` (10): since Nov 9 `LobStand_<n>` (where the player stands, facing +X along the home's front)
  and `LobRing_<n>` (the ring's centre: the orb's hang-back target and where it pops). Before Nov 9 they were
  `TrainSeat_<n>` and `TrainHinge_<n>` for the pec-deck; the current TrainingService still reads those, so
  the next hub export needs the Lob Rings code rework first (or keep building the old `Training` model).

The leaderboard's face, `Board_Leaderboard` (in `Hub`), is tagged `BoardFace`. The old hub's
markers (`HubSpawn`'s `Spawn`, `OrbLaunch`, `DisplaySpot`, `LauncherSpot`, `PreviewSpot`) and its
three boards went to the backup with it.

## Code that must match the map (`src/shared/Config/Tuning.luau`)

- `World.HIT_ZONE = { back = 3, front = 16.5 }`: the hub's launch zone, 13.5 deep. Its front edge
  is the hit line, 2.25 studs before the Meadow's floor at z 18.75.
- `World.LANE_SPACING = 15.2` with `LANE_COUNT = 5`: five lanes fill the zone's 76 studs (x = ±38).
  Lane n is also home n.
- `World.PAD_MARGIN = 2`: throws are only from the launch zone, or within 2 studs of its edge.
- `BiomeStarts = { 0, 190, 440, 752, 1127, 1596 }`: each biome's floor edge (Roblox z) less the
  hit line's 16.5. The lane ends at the Geyser Flats' closing cliff, about 2,277 studs past the hit
  line (reached on hit 181).
- `Distance = { BASE = 25, PER_POWER = 12.5 }`: scaled with the map. Windy Highlands comes on hit 14
  since the hit line moved forward (hit 15 before).
- `World.STRIKE_HEIGHT = 3` stays: it's relative to the avatar, which isn't scaled.
- Spawns come from the `HomeSpawn_<lane>` markers (`WorldService`), so they follow the map on
  their own.

If the scale ever changes, all of these change with it.

## The formula (Nov 6)

The detail ladder is retired: map rules now come from `CLAUDE.md` ("The map"). Biomes 1 to 4 are
generated by `MaP/tools/formula.py` (`build_all()`), in Roblox studs. Its `build_hub()` made the
first formula hub, archived since hub B9.

- Lane: inner width 85 (walls' inner faces at x = ±42.5), walls 30 thick and 30 tall, floor slab
  and walls down to y = -20 so the lane reads as a solid block. The checker (Nov 7, was 21.25-stud
  tiles over a slab): 10-stud squares, 8 x 8 studs, on one grid for the whole map (x from 0, z from
  18.75), each square its own part down to y = -20 (`floor_cells`); on the walls the same squares
  10 tall in three rows, as one-stud panels set into the inner face (`wall_cells`). A 1.25-stud
  grass cap overhanging one stud inward, a 2.5-deep threshold strip where each biome starts, and a few props by the walls.
- Props per biome (the quick sweep): four trees, one kind per biome, at (-31, 25% and 75% of the
  biome) and (31, 14% and 88%), and one hero item at (31, 50%) so a biome is named at a glance:
  Meadow an oak and a giant sunflower with a small one beside it, Windy Highlands a wind-bent tree
  and a ring of pale standing stones around a great gate, Tundra a snowy pine and an ice-crystal
  spire out of a frozen pool, Jungle Ruins a palm and a sandstone step temple with braziers and a
  fire on top (`TREES` and `HEROES`). Heroes use a colour that stands off the biome's walls (the
  henge and temple borrow the Geyser Flats' pale travertine and sinter). Heroes are natural landmarks, never buildings (the Design tab's "nothing human-made";
  the Jungle Ruins are the one historic exception).
- Parts per biome: Meadow 401, Windy Highlands 467, Tundra 573, Jungle Ruins 702 since the 10-stud
  checker (132, 98, 120 and 165 with the 21.25-stud one).
- Reef (biome 5) keeps its crafted layout but its floor and walls are blues (`Reef_Rock`,
  `Reef_RockLight`, `Reef_RockBand`, `Reef_Sand`, `Rf_Sand2`, `Reef_Lagoon` in
  `palette_nov6.json`); pink and coral stay only on the coral and other objects.
- Geyser Flats (biome 6) is rebuilt by `MaP/tools/geyser.py` (`rework()`, re-runnable; old groups
  go to `OLD_Biome06_GeyserFlats`). Each of the 8 springs is a real stepped basin cut into the
  floor, colours going deeper from rust to orange, yellow, green, turquoise and deep blue (top
  0.5 - 0.75 per ring, bottom at -4). The finale is a giant geyser at (0, 2240): a low, wide,
  lumpy mound of seven alternating rotated tiers up to y = 12, a turquoise crater and a neon
  `Gf_GeyserCore`, with the landmark being the plume (`FX_Geyser_CrownPlume` at y = 13.5; its two
  ParticleEmitters are set in Studio, not Blender). 3,383 parts.
- Hub: replaced the same day by hub B9 (next section). The crater rim, the island underside, the
  sky windows, the rim's falls and trees, the perches and the old collision walls were archived
  with the formula.
- Creature spots (`AnimalSpot`) are gone (map rule 1). Effect anchors: light in biomes 1 to 3,
  `FX_Jungle_Mist` makes biome 4 the first with noticeable atmosphere.

## The hub (B9, Nov 6)

Laid out after Steal An Egg and built by `MaP/tools/hub_try.py`, in Roblox studs. `make_hub_b9()`
moves the old hub (`Hub_Ground`, `Hub_Walks`, `Hub_Basin`, `Hub_Details`, `Hub_Details2`,
`Hub_Overlook`, `Hub_Walls`, `CaveArch`, `DisplayLedge`, `Stalls`, `LaunchZone`) into
`ARCHIVE_hub_pre_B9` and the tries (`TRY_*`) into `ARCHIVE_hub_tries`, both excluded from the
view layer and never exported, then builds the collection `Hub_B9` under `HubSanctuary`.

- **Walls and floor:** inside x ±226.25 by z -171.25 to 18.75 (on the stud grid since Nov 7),
  walls 30 thick and 30 tall in the Meadow's swatches, open for the lane in the middle of the front
  wall. Floor and walls carry the map's one 10-stud checker, so the hub runs straight into the lane.
  The homes, ring and stalls kept their places. The launch zone's cream is 60 x 10 studs (x ±37.5,
  z 3.75 to 16.25); the zone you can lob from stays x ±38, z 3 to 16.5.
- **Homes:** five 52 x 40 homes in a row, left edges at x -186, -106, -26, 54 and 134 (centres -160
  to 160, 80 apart), front edges at z -101. Each has a rail fence in cloud colours with a 10-stud
  gate in the middle of the front, gate posts and a name sign in the home's own colour (`Hb_Home1`
  to `Hb_Home5`), and a glowing gold Collect pad behind the gate. Home n is lane n's.
- **Reveal Cloud** (named the Reveal Ring until Nov 7): the cloud at 1.4125x at (0, -50.5), one
  heightfield on the stud grid since Nov 7 (a pale-blue rim 0.625 tall, the body 1.25, the domes
  2.5), not overlapping blobs. In the middle of the dome, an imprint of the cloud's own shape at half
  size, a 0.125-thick smooth inlay in the rim's pale blue (`Hb_PuffBlue`): where a caught orb will be
  set down and opened. The decorative orb on its pedestal was removed Nov 7 (the `Hb_Orb` material
  stays in the palette). Label `Label_RevealCloud` at y 12 reads "REVEAL CLOUD".
- **Launch zone:** x ±38, z 3 to 16.5, with a gold border, three chevrons and the "LAUNCH" ground
  text (a marker, made in Studio).
- **Front:** the leaderboard on the front wall at x -92; two stalls at z 4 angled towards the ring,
  the new stall (blue) at x -135 and the shop at x 100, each with two showcase plinths beside it;
  12 bushes.
- **Watch out:** the stalls' awnings reuse the home colours (`Hb_Home1` on the new stall,
  `Hb_Home2` on the shop), so code must never find a home's parts by material name. Give the
  stalls their own materials the next time they're rebuilt.

## The Lob Rings (Nov 9)

Built by `MaP/tools/lobrings.py` (`make_lobrings()`) into `Hub_Training` under `HubSanctuary`, rebuilt
from scratch on every run. One Leafy Ring (tier 1) per home, in front of the fence line (so creatures
spilling over the fences don't cover it) and close to the home (resized and moved Nov 9): the ring's ground
point is 4 studs past the home's fence corner and 5 in front of the fence (Roblox x -130, -50, 30, 110,
190; z -92.5), its centre 4.5 studs up; the stand is 16 studs away on the plain stretch of fence (Roblox
x -146, -66, 14, 94, 174; z -93.75), facing Roblox +X. The smooth ring is 80% of its design size (about
9.4 studs tall; `RING_SCALE`), shrunk about its ground point; the studded foot keeps its size and grid.
The ring is smooth meshes (no studs) on a
studded block foot snapped to the grid; curves are converted to meshes, about 7,700 triangles a ring.
The game swaps the ring for the owner's tier: the six tier models are in the collection
`LobRings_Tiers` (not exported yet), each around its own stand at the empty `LobTier_<t>`. Ring shapes
come from `try_ringsmooth.py`. The pec-deck below and its markers are archived in
`ARCHIVE_chestpress_nov9` (excluded, never deleted); backup `HubBlock_backup_before_lobrings_nov9.blend`.

**In Studio (built Nov 9).** The six tiers were exported once (`export_lane.run(["LobRings_Tiers"])`:
31 parts and 69 mesh pieces, 60,800 triangles), imported with Import 3D, and dressed by an MCP script
into templates at `ServerStorage.LobRings.<LeafyRing|FluffyRing|SplashyRing|WhirlyRing|SparklyRing|StarryRing>`
(attributes `Tier`, `RingScale` 0.8, `CentreHeight` 4.5; the pivot is the ring's ground point, the ring faces -Z; meshes were shrunk to 80% in Studio, no re-import). Import 3D shortens long names with "...", so
pieces were matched to `lane_meshes.json` by the name's start and end plus size. `Map.Hub.Training`
(attribute `LobRings`) holds `Ring_<n>`, a clone of LeafyRing pivoted to the ground under `LobRing_<n>` turned -90 degrees
about Y (attributes `Lane`, `Tier`); the game swaps the clone for the owner's tier. The pec-deck model and
its markers are in `ServerStorage.MapBackup_Nov9_prelobrings`. The data module used is kept in
`MaP/export/_MapBuild_lobrings_nov9/`. Re-export the tiers only if their shapes change (each import
uploads new mesh assets).

## The training machines (Nov 6, retired Nov 9)

Built by `MaP/tools/training.py` (`make_training()`) into the collection `Hub_Training` under
`HubSanctuary`, rebuilt from scratch on every run. One per home, 6.5 studs in front of the fence
and 9 in from the home's +x corner (the side away from the name sign), facing +z: a pec-deck frame
(`Hb_Steel`), seat, back pad, rollers and weight stack (`Hb_Pad`), and a plate in the home's colour.
Our own design, no brand. The arms swing, so they're an effect the game builds (TrainingService).
Exported with `Hub_B9` in one run (`run(["Hub_B9", "Hub_Training"])`), prepared with
`Hub_Training --fixed Hub_B9 Biome01_Meadow`, and built in Studio as the model `Map.Hub.Training`,
with its markers in `Map.Markers.Training`.

## Rebuilding

**Never hide a collection that gets exported.** Blender stops updating world positions inside a
viewport-hidden collection, so the export reads stale ones. On Nov 5 that put the lane-gap barrier
across the Orb Walk. Hide the objects instead (the Collision objects are hidden one by one).

The lane and the hub (group `Hub_B9`) use the same tools in `MaP/tools/`:

1. **Export (Blender).** `export_lane.py`: `ns = {}; exec(open(".../MaP/tools/export_lane.py").read(), ns); ns["run"]([...biomes])`.
   Every mesh island that is a box (or a flat plane, given 0.0625 studs; or an eight-corner tapered
   segment, given the box of its average edges) becomes a part, boxes of
   one material that share a whole face are joined, and the rest (the Reef's coral) goes to
   `meshes/Import_<biome>.fbx` in 75-stud chunks. Writes `parts/Lane__<biome>.json`,
   `lane_materials.json`, `lane_meshes.json` and `lane_markers.json`. Part names drop Blender's
   `B_` prefix; the Geyser study's `Fb_` becomes `Gf_`. Objects tagged `roblox_shape = "Ball"`
   become `S` rows, and a group's empties are listed under `markers` in its parts file (the hub's
   spawns and labels). Each run rewrites the three shared files for the groups it was given, so
   prepare from the same run.
2. **Prepare.** `python3 MaP/tools/prepare_build.py src/server/_MapBuild <biomes> --fixed <biomes already in Studio>`
   applies the matching-faces step (each face steps back 0.06 studs at most twice) and splits the
   parts into JSON files. `S` rows get the rotation `"ball"`; a group's markers go to
   `<group>_markers.json`. `src/server/_MapBuild/` is in `.git/info/exclude`, so it never reaches
   git, but a running `rojo serve` syncs it into Studio, which is how the data gets there.
3. **Build (Studio).** `MaP/tools/build_studio.luau` (set `GROUPS` and `BACKUP` at the top, run
   in edit mode). Each biome model is rebuilt from those files (Persistent, LevelOfDetail
   Disabled); the hub's parts are replaced and its `Training` model kept. The
   stud class and collision per material come from `MaP/tools/lane_classes.json`: thin parts
   (middle size under 1.25) are smooth, rocks are sunk below 15 studs long, collision tags
   `PlaytestWalk`, parts under 3 studs cast no shadow. Ball rows become `Shape = Ball` parts. Then
   the markers (`FXAnchor`). The hub also gets: the `Hb_Pale` part renamed `Board_Leaderboard` and
   tagged `BoardFace`; an `Hb_Orb` ball (none since Nov 7) renamed `RevealOrb`, with a PointLight
   (Range 18, Brightness 1.2); and its markers as the `HomeSpawn` and `Label` anchors (Markers, above).
   Whatever a build replaces goes to a `ServerStorage` backup (the hub's is
   `MapBackup_hub_pre_B9`); a build never deletes one.
4. **Meshes.** Import the FBX with Import 3D (only the lane file: the island underside's old FBX
   comes in seven times too big, and the hub already has it), then place each piece by name from
   `lane_meshes.json`: Size from the record, CFrame at the record's position **turned 180° about Y**
   (`CFrame.new(pos) * CFrame.Angles(0, math.pi, 0)`). Import 3D turns every piece that way, and
   the size check can't see it because a half turn keeps the size. Records are measured from
   vertices that belong to a face, since Studio drops loose ones. Meshes are SmoothPlastic,
   CollisionFidelity Box, shadow from 3 studs, and collide only when their material does in
   `lane_classes.json`: the Reef's sand floor is a mesh and must collide, or players fall through
   the gaps between the bright tiles (found by testers Nov 6).
5. **Clean up and check.** Delete `src/server/_MapBuild/`. Part counts match the table above, a
   player spawns in their own home with their name over it, and a play test hits from the launch
   zone and from a home.
