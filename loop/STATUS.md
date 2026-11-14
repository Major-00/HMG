# Loop status

> **Nov 14, read first:** the game was reset to **Throw an Element**. Start with `loop/HANDOFF_nov14.md` and `docs/RESET_nov14.md`; where this file disagrees with them, they win (this file's rules get rewritten in that handoff's Step 0).

Updated: Nov 10, 2026 (preflight)

## Now

- **Milestone:** M1, the playtest build.
- **In progress:** M1-8 (the HUD: icons and button art wait on G4). M1-4 (the reveal ladder), M1-5 (homes), M1-6 (upgrades), M1-9 (menus), M1-10 (first session) and M1-14 (analytics) are built.
- **Next:** the developer's word on the quiet UI (`loop/REVIEW/ui_quiet/`); then icons into the HUD as they are uploaded, and pictures in the Shop rows and Index cards.
- **Waiting at a gate:** G4, the UI look, second pass: the quiet UI (`loop/REVIEW/ui_quiet/`). It replaces the first pass.
- **Waiting for uploads:** 23 sounds and one button image (`loop/IMPORT_QUEUE.md`). The game runs without them.
- **Waiting for an import:** the griffin's FBX (`loop/REVIEW/creatures/Griffin/IMPORT.md`). Until then the griffin is a stand-in like the rest.

## Questions for the developer

2. **Skies (G3).** ForgeGUI can't make them: it has no 2:1 panorama image type (its widest is 16:9), and a skybox needs a true panorama. Options: (a) you paint or supply one panorama per biome and the loop turns each into a cubemap; (b) the loop renders them in Blender from the hub sky's source (`MaP/tools/try_sky.py`), recoloured per biome, and brings you 2 options each; (c) keep the hub's sky everywhere for the playtest. The loop recommends (c) for the playtest and (b) after.

1. **The Index completion reward (G5).** The plan says finishing an Index page "pays a permanent boost" but not which. The Index shows counts today and pays nothing. Proposal: each finished biome page gives +5% Cash from every creature, for good (six pages, +30% in all; nothing that touches Power, distance or Luck). Say yes, or name the boost.

Answered Nov 10: the baseline commit was made (`fa99c80`); Meshy runs through the Blender add-on, at most 3 candidates a creature (read from "yes proceed"; say so if you meant to run Meshy yourself).

## Notes for the developer

- **The Open Orb prompt is now the game's own button** at the bottom of the screen (Roblox's prompt hid whenever the cloud's middle was off screen, which could strand a new player). Say so if you'd rather have the world prompt back.
- **`CLAUDE.md` still describes the Lift machine** in its Training paragraph ("not built yet: the Lob Rings replace this machine"). The Lob Rings are built now; the loop hasn't edited your rules file.
- **One asset fails to load on every play test:** `rbxassetid://203785492` ("Asset type does not match requested type"). It was there before the loop started; not traced yet.

- **Studio must be in the foreground for screenshots and clicks.** When its window is behind others it stops drawing, and the loop's screenshot, mouse and frame-rate tools hang (scripts still run). Twice today a check had to be skipped for that reason; each is marked "not seen" in the backlog.

- **One play test ran on your own Studio save by mistake** (Nov 10, the HUD check after the icon change): the loop forgot the throwaway-save flag. It loaded the save, read three labels and stopped after about 10 seconds; the save got the usual things any play gives (home Cash for the seconds played, the "joined" analytics mark). Nothing was set or removed.

## Tools (checked Nov 10)

| Tool | State | Notes |
| --- | --- | --- |
| Roblox Studio MCP | Available | Lists the Studio ("Lob an Orb!", place 70731980302656), reads the place, runs Luau, starts and stops a play test, reads the console, takes screenshots. The console warns that Studio's Assistant plugin changed version and asks for a Studio restart |
| Blender MCP (`blender`, port 9877) | Available | Runs Python in the live Blender. Headless Blender also works from the shell, which is what the loop uses for creature files and renders |
| Blender MCP (`Blender`, Blender Lab, port 9876) | Listening | Not needed by the loop |
| ForgeGUI MCP | Available | `asset_capabilities` and `generation_list` answer. No generations yet. Its only publish route goes to a personal connection and is never used |
| Meshy API | Missing | `MESHY_API_KEY` is not set. Meshy is on inside the Blender add-on (question 2) |
| Rojo | Connected | `rojo serve` is running and Studio is connected to it (since about 12:55, Nov 10) |
| Files | Reachable | `MaP/creatures/` (`review_render.py`, `griffin_rig.py`, `griffin_anim.py`), `MaP/tools/` (`ladder.py`, `formula.py`, `try_ringsmooth.py`), `MaP/HubBlock.blend` |

## Credits used

| Service | Used so far |
| --- | --- |
| ForgeGUI | 23 sound effects (one candidate each, 0.5 to 5 seconds) 12 icon images (4 jobs of 3), 18 interface pieces (6 jobs of 3), 8 line icons (4 jobs of 2) and 2 one-minute music loops (made before music was parked; not downloaded). A style identity, "Lob an Orb", was made (free). ForgeGUI doesn't report a credit cost per job, so check the balance at forgegui.com |
| Meshy | 0 by the loop |

## The audit: what is already built

Read from the code on Nov 10 (about 10,600 lines, not counting ProfileStore). One play test ran clean: no script errors, one failed asset (`rbxassetid://203785492`, wrong asset type).

| System | State | What is there, and what is missing |
| --- | --- | --- |
| Saves (ProfileStore, migrations) | works | Version 4, session-locked, three migrations. No fields yet for the Index, Stardust, upgrades, species or Goldens |
| The swing (toss, five swing tiers, bat draw and stow) | works | Tier thresholds are 25 / 200 / 2,000 / 20,000, not the plan's 50 / 500 / 5,000 / 45,000. The server doesn't check that a lob comes from the pad |
| Distance | stale | Linear in Power and uncapped: Power 181 already passes the end of the lane. The plan wants reach per biome |
| Flight and ball-cam | works | |
| Catch roll | partly | 25%, pity 8, first catch on lob 2 are in. Rarity only: no species, no orb-tier Luck. Weights and the Luck formula are the old ones |
| Catch POV | works | Not yet checked line by line against the latest spec (quicker Commons) |
| Orb return and hand slots | partly | Built (3 slots, card with Place and Sell). Old fonts; no Fuse on the card |
| Reveal Cloud | partly | The cutscene, crack, card and the sign for others work. Stale: the creature flies home on its own (`flyHome`). Missing: the reveal ladder by rarity, the signature pose, Stardust |
| Placing | stale | A tap from anywhere into the home places it, with the "Tap your home" banner. The plan wants placing only while standing inside your home |
| Homes | partly | Five homes, the Collect pad, Cash a second, 2 hours offline, sell. Creatures are static blocky stand-ins, one per rarity, at the old sizes. No movement, no hide-others setting, fixed 10 slots. Spawning at home may not work on the first spawn |
| Training | stale | The Lift and Altitude seat machine with the x2 bubble, complete for the Nov 7 design. No Lob Ring code. Its client loop runs every frame even when nobody trains |
| Upgrades and shop | missing | Nothing spends Cash: no launchers, orbs, ring tiers, home upgrades or shop |
| HUD | partly | Power and Cash labels, Index and Creatures buttons (both do nothing), biome banner. Every label uses Fredoka One or Bangers; Cash is gold, not green; "Power" not "Lob Power". No Stardust, Shop button, toasts, number format |
| Creatures panel, Index | missing | Buttons only. A sold creature leaves no record |
| Roster | missing | No creature table: a catch has a rarity and nothing else |
| Sound | partly | Seven stock sounds wired through `Sfx`; four built-in sounds elsewhere. No music |
| Leaderboards, analytics, first-session tips, settings menu | missing | |
| Stardust, fusing, trail shelf, lob abilities, monetization | missing | M3 and M4, except that Stardust is paid on every open from M1 |
| `Assets` module | missing | Asset IDs sit inline in `Tuning` and in the client |
| Pitching machine | stale | Server and client code for a retired "throw" mode, never reached by default |
| `StudUI` | stale | Nothing uses it |
| The griffin | ahead of LOOP.md | `Griffin_game.blend`: 5,199 triangles, a 30-bone rig, six animations. Next: export into the game |
| The map in Studio | works | About 12,170 parts in `Workspace.Map`; a `LobRings` folder in ServerStorage |
