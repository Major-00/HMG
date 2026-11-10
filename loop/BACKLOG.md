# Backlog

Tasks by milestone, adjusted to the Nov 10 audit (`STATUS.md`). States: **To do**, **In progress**, **Waiting (gate)**, **Done**. A finished task moves to Done with a one-line result.

## M1: the playtest build

M1 is done when a new player can go spawn → lob → catch → reveal → place → earn → upgrade → lob farther with no errors, with the first lob under 10 seconds, the first catch and reveal under 60 seconds and the first creature placed under 3 minutes.

### To do, in order

| ID | Task | What the audit changed |
| --- | --- | --- |
| M1-0b | **Remove the retired pitching machine** (server pitcher slot, client `PitcherController`, the machine builder in `WorldService`). Low priority: it never runs | Split from M1-0: it threads through five files and adds nothing a player sees |
| M1-2 | **Hand slots: finish.** New fonts and colours; the species name on the card; the row never stuck hidden after a late result. Fuse joins the card in M3 | Mostly built already |
| M1-3 | **Catch POV: check against the spec.** Look-around by rarity, steps, flash, rarity colour; quicker Commons after the player has seen a few; the catch rolls a species from the landing biome | Works; the species roll is new |
| M1-4 | **Reveal Cloud and the reveal ladder.** The creature comes to its hand slot (remove `flyHome`, for others too); the ladder by rarity, Mythic's sky change for the whole server; the burst in the creature's colours; the signature pose from Epic up; Stardust on every open | The scene works; the ending is stale |
| M1-5 | **Homes.** Placing only while standing inside your own home (server check, "Walk into your home to place it", no nag banner); creatures at the Nov 10 sizes; client-side movement loops (walkers, hybrids, fliers, the drifter by code), throttled by distance; spawn at home fixed; the hide-others setting; the server refuses a lob that isn't from the pad | Creatures are static stand-ins; placing is tap-from-anywhere |
| M1-6 | **Upgrades.** Launchers and orbs at the blue stall (scrollable sections), home upgrades at the home (10 → 15 slots), skip-ahead buying. **The Lob Rings** replace the Lift and Altitude machine: serve, hang, swing, pop, "+N Lob Power", the glow, the tier upgrade (button, then E), a quarter speed past the farthest biome | Nothing spends Cash today; training is the retired machine |
| M1-8 | **HUD, toasts and banners.** Index and Shop on the left, Creatures on the right, Lob Power, Stardust and Cash at the bottom left, count-ups, a toast queue at the top right | Labels exist with the old fonts and gold Cash |
| M1-9 | **Creatures panel** (Sell, Lock) and the **Index** (biome pages, "???" silhouettes, hidden page, Goldens as silhouettes, counts, completion reward) | Both buttons do nothing |
| M1-10 | **First session.** The six tips, each with its moment, once, skippable, never blocking a swing | First catch on lob 2 is already in |
| M1-13 | **Skies** for the six biomes (G3) and the lighting review | Blocked on a question: ForgeGUI has no panorama image type (STATUS, question 2) |

### In progress

| ID | Task | State |
| --- | --- | --- |
| M1-4 | Reveal Cloud and the reveal ladder | **Done and play-tested** (Epic, Legendary and Mythic orbs opened on a test save): the creature comes to its hand slot; the ladder by rarity (purple tint and wind for an Epic, dusk and a light shaft for a Legendary, near night, a beat of silence and a flight lap for a Mythic, whose sky everyone in the server sees); the burst in the creature's own colours; the low camera and a placeholder signature pose from Epic up; the card says NEW CREATURE! or ANOTHER ONE! and shows the Stardust. Stills in `loop/REVIEW/reveal_ladder/`. **Left:** the real signature animations (with the models); the server-wide banner for top-tier reveals |
| M1-5 | Homes | **Done and play-tested** (it moves to Done once real models replace the stand-ins): placing only inside your own home; every creature a stand-in in its own two colours at its Nov 10 size, a Golden in gold; movement by type on the client (walkers strut and rest, hybrids take off and hover every 30 seconds, fliers circle above the home, drifters drift low), out of step with each other, throttled by distance; you spawn at home once it holds a creature, on the first spawn too; the hide-others setting is in the save (no menu for it yet); the server refuses a lob that isn't from the launch pad. A picture is in `loop/REVIEW/homes/` |
| M1-6 | Upgrades | **Done and play-tested:** the server side of all four ladders (`UpgradeService`, `BuyUpgrade`), and **the Lob Rings** in place of the Lift and Altitude machine (`LobRingService`, `LobRingController`): stand on your spot and the ring serves you, a hit every 2 seconds, "+N Lob Power", a quarter speed once your reach passes your farthest biome, the glow that doubles 5 hits, the sign, an Upgrade prompt at the stand, and the bought tier's ring standing at your home. Wrong and junk glow taps are ignored. **The shop menu and the home prompt are done under M1-8.** |
| M1-8 | HUD, toasts and banners | **Done and play-tested:** the stat stack (Lob Power, Stardust, Cash) with count-ups and "+N" pops, one number format, the Index, Shop and Creatures buttons, the toast queue at the top right (it waits out a lob or a scene), "New launcher" toasts with a Shop button, the Shop menu with the Launchers and Orbs shelves, and the Upgrade home prompt. The old fonts are gone from these screens. **Left:** the hand slots, reveal card and catch banners still use the old fonts; icons and button art (G4) |
| M1-9 | Creatures panel and the Index | **Done and play-tested:** the Creatures menu (best earner first, Lock, Sell with "Sure?", lowest earners marked when the home is full, Mythics can't be sold) and the Index (a page per biome, the Hidden page, "???" on the rarity's colour, counts for the page and the book, Golden found or not). The server locks and refuses to sell a locked creature; junk lock requests are refused. **Left:** silhouettes (they need the real models), and the completion reward, which waits on a decision: the plan says a finished page "pays a permanent boost" but not what the boost is |
| M1-10 | First session | **Done and play-tested as a new player with real key presses:** the tips arrive with their moments, once per save, one at a time, skippable, never over a lob or a scene: the first catch, the Reveal Cloud, the first creature in your hands, hands full, the first Index visit, and one for the Lob Rings (added). The Open Orb prompt is now the game's own button, shown whichever way the camera faces (E still works). The toast for a new launcher was done under M1-8. **Left:** the arrow pointing to the Reveal Cloud after the first catch (today it is the tip's words only); measuring the three time targets with testers |

### Waiting (gate)

| ID | Gate | What waits |
| --- | --- | --- |
| M1-8 | G4 | The UI look, first pass: `loop/REVIEW/ui_g4/` |

### Done

| ID | Task | Result |
| --- | --- | --- |
| M1-P | Preflight | Plan read, code audited, tools checked, loop files written (Nov 10) |
| M1-0 | Foundations | `shared/Assets` (IDs in one place, `0`-safe; `Sfx` reads it), `Config/Creatures` (36 + 4, with rig, size and palette), `UiTheme` (Kanit and M PLUS Rounded 1c confirmed in Studio, colours by job, one number format), `StudUI` deleted. Test tools: offline checks (`tools/tests/run.luau`), a Studio-only debug hook and throwaway test saves, so play tests never touch a real save |
| M1-1 | Economy to the Math model | Reach per biome, Luck with its cap and orb tier, new weights, swing tiers at 50 / 500 / 5,000 / 45,000, the four ladders in `Tuning`, Stardust on every open, the Mythic pity, save version 5. Play-tested as a new player: lob 1 lands 19 studs out, lob 2 gives the first catch, the orb opened as a Duck and paid 2 Stardust; six cheat attempts on the remotes were all refused; no script errors. The developer's old test save migrated cleanly (42 creatures named, Index filled) |
| M1-14 | Analytics | `FunnelService` sends Roblox onboarding-funnel steps, each once per save: Joined, First lob, First catch, First reveal, First creature placed, First upgrade bought, Reached the Windy Highlands. Play-tested: the events fire and the save remembers them |
| M1-11 | Leaderboards | The wall at the front of the hub shows Longest Launch (this week, top 3), Luckiest Catch (all time, top 3, as "1 in X") and the countdown to the next Saturday update. Scores live in ordered data stores (Studio has its own), written at most once a minute per player and when they leave. Play-tested: a score showed after a rejoin. Not built: Most Creatures and Top Cash in the UI with your rank (moved to M1-11b) |
| M1-12 | Sound pass | 23 sounds generated through ForgeGUI (one candidate each) into `assets/forge/sfx/` and queued for upload in `IMPORT_QUEUE.md`. 20 are wired by key: each plays once its ID is filled in, and until then the stock sound or silence stays. Play-tested: no errors. Not wired yet: the flight loop, the landing and the catch ambience. Nobody has listened to the files: the developer's ears are the check |
| M1-7 | Lob looks, the free part | The base trail grows with Lob Power (longer, wider, brighter with each tenfold step); a short screen shake at contact from the solid tier up; a readout that climbs with the orb ("416 studs · x2.28 Luck"); the landing's distance shown big, with "NEW RECORD!" in gold when it beats your best. The five swing tiers, the swing streak, the pop at contact and the biome banner were already there. Play-tested at Lob Power 6,000 |
| M1-12b | The three unwired sounds | The flight loop, the landing and the catch ambience are wired by key (silent until uploaded). Music is still to do (G3) |
| M1-15 | Performance pass and test notes | Measured in Studio: 75 moving stand-in creatures add about 0.9 ms of script time a frame on the build machine. `loop/REVIEW/playtest/TEST_BUILD.md` written: what's in, what's a stand-in, what to tell testers, what to watch, known issues. Not measured: frame rate and memory on a phone, five real players, the MicroProfiler (they need a published build) |
| M1-11b | Most Creatures and Top Cash | Two more boards (ordered data stores) and a Ranks menu, opened from a button on the Creatures menu: the top five of each and where you stand. The server's answer was play-tested across a rejoin (rank 1 on both, as the only player). **The Ranks menu itself has not been seen**: Studio's window stopped drawing while in the background, so clicks and screenshots hung. Look at it once Studio is in front |
| M1-D | `docs/ARCHITECTURE.md` | Rewritten from the code as it stands (a helper did it; its review also found five real slips, now fixed: the Mythic pity was one catch early, the flight arc was capped at 120 not 80, Space couldn't leave a ring stand on PC, the Ranks boards needed the wall to exist, and some stale comments) |

## The creature pipeline (runs alongside M1)

| ID | Task | State |
| --- | --- | --- |
| CR-1 | **The griffin into the game.** | Waiting on the developer's import (`loop/REVIEW/creatures/Griffin/IMPORT.md`). Done: `MaP/tools/creature_export.py` (any creature: FBX, keyframe data, test vectors), the griffin's FBX and its six clips as data, `CreatureAnimator` (bones posed from data, no animation uploads; checked against Blender to under 0.001 studs), and the game using a real model wherever one is in `ReplicatedStorage.CreatureModels` (homes: Idle, Walk, TakeOff, Hover, Land; the reveal: Signature) |
| CR-2 | **`creature_rig.py`**: generalize `griffin_rig.py` to the bird, the beast and the drifter | To do |
| CR-3 | **Windy Highlands**: Goose, Ostrich, Crane, Eagle, Thunderbird | Briefs written (`loop/REVIEW/creatures/<Name>/brief.md`), each with its Meshy prompt. Designs wait for the developer's word on who runs Meshy (G1 follows) |
| CR-4 | **Meadow**: Rooster, Duck, Peacock, Swan, Pegasus, Bloom Dragon | To do |

## M2: the full roster

Tundra, Jungle Ruins, Coral Reef, Geyser Flats (a biome per batch, G1 then G2), then Goldens (gold material, 4× Cash) and the four hidden creatures.

## M3: the depth layer

1. Fusing at the Reveal Cloud (carry three, Put back, the Fuse prompt with odds, the dots scene, the server settles and saves before the scene; the Isle Turtle recipe).
2. Stardust's trail shelf: the six-tier ladder, the Epic+ charge, the boom, elemental trails (first set to G3).
3. Lob abilities by reach: Burst, Bounce, Corkscrew, Split, Giant.
4. A settings menu.

## M4: monetization (prices go to G5)

Passes (Lucky, ×2 Cash, More Hand Slots, Auto-Swing), Cash and Stardust packs, special orbs with odds shown, the Limited Pets tab and the Limited Orb, "Can we tempt you?". Placeholder prices, product IDs `0`, random items hidden where restricted.

## M5: the store page

The icon and 5 thumbnails (G1); a capture plan for the gameplay video.
