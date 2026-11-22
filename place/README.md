# place/: what lives only in Studio, as model files

Rojo syncs the code from `src/`. These are the parts of the place that no script builds, saved from Studio
so a new place, universe or map can be built from the repository. They are mapped in `place.project.json`
(the code tree of `default.project.json` plus these files):

    rojo build place.project.json -o build/ThrowAnElement.rbxl

`default.project.json` stays code only, for `rojo serve` into the live place. Rojo's live sync can't set a
MeshPart's mesh or a SurfaceAppearance's maps from its plugin, so serving these models would break them;
build a place file instead. Keep the two project files' code trees the same.

| File | From Studio |
| --- | --- |
| `Map.rbxm` | `Workspace.Map` (hub, lane, homes, the `Label_*` markers the code looks for) |
| `CreatureModels.rbxm` | `ReplicatedStorage.CreatureModels` (templates with SurfaceAppearance and Fine maps) |
| `CreatureSurfaces.rbxm` | `ReplicatedStorage.CreatureSurfaces` |
| `BenchModels.rbxm` | `ReplicatedStorage.BenchModels` |
| `ElementModels.rbxm` | `ReplicatedStorage.ElementModels` (includes `Trap_crystal`, `Trap_featured`) |
| `Sky.rbxm` | `Lighting.Stylized` |
| `LobStudsRaised.rbxm`, `LobStudsSunk.rbxm` | `MaterialService.LobStudsRaised`, `MaterialService.LobStudsSunk` (one file each: a Rojo model has one root) |

How (first done Nov 21): File > Download a Copy in Studio, then split the place file with Lune into the files
above (`Roblox.deserializePlace`, then `serializeModel` per instance). Or, for one instance, right-click it
in the Explorer, **Save to File...**, choose `.rbxm`, and save it here under the name above.

The game's place was first built this way on Nov 21: `rojo build`, then File > Save to Roblox As into
Throw a Element (universe 10775454270, place 137411477609102, Up Studio! group). Saving into a new
experience asks to grant it the group's assets; without that grant the pictures and meshes don't load.

Left out on purpose: the `ServerStorage` backups (MapBackup_*, *_Old_*, `_Retired_*`,
`CreatureModels_before_nov19`), `SoundService._SoundBoard` (the audition board; the ids are in
`Assets.luau`), the Studio test clutter (`Workspace.CreatureTest`, the loose `Workspace.Part`), and the
`Workspace.Lighting` folder (Bloom, SunRays, DepthOfField, ColorCorrection: effects only work under Lighting
or the camera, so in Workspace they do nothing).
They stay in the old place.

Whenever one of these is changed in Studio, save it here again so the repository stays the source.
