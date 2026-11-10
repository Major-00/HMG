# The griffin into the game: one import, by you

Everything on the loop's side is done. The game already uses the griffin's real model wherever it finds one, and plays its six animations from data (nothing to upload as an animation). What's left needs Studio's 3D Importer, which only you can drive.

## Steps

1. In Studio: **Home > Import 3D** and pick `MaP/creatures/export/Griffin.fbx`.
2. In the import window:
   - leave **Import Only As Model** on, and make sure **Rig Type** is not R15 (Custom, or "No Rig" if it offers it): the bones must come in as Bones under one MeshPart;
   - the texture is `MaP/creatures/Griffin_Color.png` (also copied beside the FBX in `Griffin.fbm/`). If the importer doesn't pick it up, set it on the MeshPart afterwards;
   - upload to the **team's group**, not your own account.
3. Rename the imported Model to exactly `Griffin`.
4. In ReplicatedStorage, make a Folder named `CreatureModels` and put `Griffin` in it.
5. Play. Every Griffin (in a home, in a hand slot, at the Reveal Cloud) is now the real model, 16 studs long, walking, taking off, hovering and landing in your home and striking its Signature at the reveal.

Scale, pivot and facing don't matter at import: the game sizes it to 16 studs, sets it on its feet and expects it to face the way the FBX does.

## What to check, and tell the loop

- Does it face the way it walks? (If it walks backwards, say so: one number flips it.)
- Do the feet plant while walking (3.75 studs a second), and is the hover about 5 studs up?
- Does anything stretch or tear when it moves (wings, tail, neck)?
- Faceted shading: Studio may smooth the normals. If it looks smooth, say so.

## What was verified without the import

The animation playback was checked against Blender: bone positions at the middle of the Signature clip match to under 0.001 studs, with the bones' rest orientations deliberately scrambled, so the importer's bone axes can't break it.
