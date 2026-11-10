# Loop status

Updated: Nov 10, 2026 (preflight)

## Now

- **Milestone:** M1, the playtest build.
- **In progress:** M1-4 (the reveal), M1-5 (homes) and M1-6 (upgrades), each part done. The creature comes to its hand slot, placing works only inside your own home, and the server sells all four upgrade ladders. Play-tested as a new player: lob, catch, open, walk home, place, earn, buy a launcher, lob farther. Nothing but `loop/` is committed (question 1).
- **Next:** the Lob Rings in place of the Lift machine, then the HUD (new fonts, Lob Power, green Cash, Stardust) and the shop menu, which will reach Gate G4 (the UI look).
- **Waiting at a gate:** nothing.

## Questions for the developer

1. **A baseline commit.** The repo has about 98 changed or new files that were never committed (everything since Nov 6). A commit per task would sweep that older work into the first task's commit. Proposal: one commit, `baseline: work up to Nov 10`, of the code, docs, animations and map tools, leaving the heavy files (`.blend`, `MaP/_review/`) out as they are now. Until this is answered, only `loop/` is committed.
2. **Meshy.** No `MESHY_API_KEY` is set, but Meshy is switched on in the Blender add-on, which can generate a model into Blender and spends Meshy credits. Should the loop use that as the API route (at most 3 candidates a creature), or do you run Meshy yourself from the briefs?

## Notes for the developer

- **The Open Orb prompt only shows when the cloud's middle is on screen.** Standing on the cloud with the camera facing away, there is no prompt and E does nothing. That is how Roblox's ProximityPrompt works. On a phone this could leave a new player stuck, so M1-10 (first session) will replace it with the loop's own button unless you prefer to keep it.
- **One asset fails to load on every play test:** `rbxassetid://203785492` ("Asset type does not match requested type"). It was there before the loop started; not traced yet.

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
| ForgeGUI | 0 |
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
