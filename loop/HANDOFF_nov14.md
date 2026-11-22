# Handoff, Nov 14: the sweep, then the new core loop

For Claude Code, working in this repo (`/Users/majorm/HMG`). The game changed on Nov 13 and 14:
**Lob an Orb!** is now **Throw an Element**. The bat, the orb, the Reveal Cloud, launchers,
Stardust and the Lob Rings are gone; an elemental throw that traps the creature replaces them.

**Read first, in this order:** `docs/RESET_nov14.md` (the new game; it wins over everything
else), then `docs/ARCHITECTURE.md` (the pipeline), then this file. `docs/Implementations.md`,
`docs/Design.md`, `CLAUDE.md` and `LOOP.md` still describe the old game in places: where they
disagree with `RESET_nov14.md`, the reset wins. Numbers come from the Math page
(https://claude.ai/artifact/3CWakEX4dXNSqk5bnh5dG2) and are copied into `RESET_nov14.md`.

The job has two halves: **sweep** the old systems out (code, Studio, saves), then **build** the
new core loop in the order below. Do the sweep first so nothing new is built on retired code.

## House rules (unchanged unless noted)

- The developer commits and publishes himself. Don't commit, push or publish.
- Never delete backups, and ask before deleting any file on his computer. **Retire, don't
  delete:** move retired code to `retired/nov14/` at the repo root (outside the Rojo tree, so it
  stops syncing) with the same relative paths.
- **New (Nov 14):** on screen it's "throw" and "Throw Power", never "lob".
- Assets are uploaded to the group (id 863204023), never a personal account.
- Play tests run on a throwaway save: set the Workspace attribute
  `LoopTestSave = "<name>@<os.time() it expires>"` before pressing Play (`DataService`), use
  `ServerStorage.LoopDebug` (`DebugService`) for save keys, clear the attribute after.
- Don't change a decided rule, price, odds or Math number on your own. Build, measure, and bring
  the decision back.
- Work in the **test sub-place** first. Nothing goes to the main place until the developer
  approves it there.

## Step 0: before touching anything

1. **Uncommitted work.** As of Nov 14 the developer has uncommitted changes in about ten files
   (`CLAUDE.md`, `LOOP.md`, `HubBlock.blend`, `default.project.json`, `docs/`, three controllers
   and more; `git status`). Ask him to commit them before the sweep, so the old game has a clean
   last commit to come back to. Don't start moving files until he says it's done.
2. **Studio.** Check the Rojo sync (it was found disconnected on Nov 11; compare a script's
   `Source` length in Studio with the file's size). Save a version of the place (File, Save to
   Roblox, with a note "before the Nov 14 sweep") before removing anything from it.
3. **Rules files.** Rewrite the rules in `CLAUDE.md` (Hard rules) and `LOOP.md` (section 1, and
   section 8 "What's sold") to match `RESET_nov14.md`. Show the developer the diff before saving.
   At least:
   - The word is **throw** / "Throw Power" (the "lob, never throw" rule is retired).
   - "Every tap hits" becomes **"No tap ever misses; the meter's timing only adds a bonus."**
   - The catch pillar: the player sees only a silhouette in the trap until it breaks at home.
   - After the trap returns it waits in a hand slot; the player walks home and releases it by
     placing it. Placing is never automated, skipped or sped up.
   - Monetization: Robux buys 2x Cash, VIP, Cash packs, boosts, the starter pack and limited
     creatures (odds shown, own page outside the Index, direct-buy fallback where paid random items
     are restricted). Never sold: Power, distance, elements, hand slots, fuse luck, Mythics.
   - The creature style: option D **without the orb core**.
   - Remove: the orb's look rule, Stardust's colour and font use, the Lob Rings, launcher rules,
     the limited pets (replaced by limited creatures).

## Step 1: the sweep

### Code

Classify every file with this table; confirm by reading it (the names alone can mislead). Retire
means move to `retired/nov14/`; rework means keep the file and rewrite the parts named.

| Fate | Files |
| --- | --- |
| **Retire** | `client/Controllers/FungoController`, `client/Controllers/LobRingController`, `client/Controllers/PitcherController`, `client/Modules/BatSwing`, `client/Modules/SwingAnimator`, `client/Modules/SwingData`, `client/Modules/OrbLook`, `client/PitcherVisuals/`, `server/Pitchers/`, `server/Services/BatService`, `server/Services/LobRingService`, `server/Services/PitchService`, `server/Services/SwingService`, `shared/BatBack`, `shared/BatPose`, `shared/LauncherLook`, `shared/RingZone` |
| **Rework** | `client/Controllers/InputController` (tap anywhere throws; the meter), `BallController` (the element's flight, reusing the physics), `CameraController` (ride the element), `CatchController` (the trap POV), `HandController` (traps and their silhouette cards; Ice slots), `RevealController` (becomes the release at home; its build-up ladder and burst are reused; the fuse scene moves to the Fusion Machine), `HudController` (Throw Power, Cash, the Luck counter and landing multiplier, the equipped element; no Stardust), `ShopController` (elements and upgrades at the blue stall), `RobuxShopController` (limited crystals), `TipsController`, `ProgressController`; `server/Services/CatchService` (Luck × Water, Nature's double trap), `UpgradeService` (bench, home, element tiers), `ToolService` (whatever held the bat now holds the element), `WorldService` (the Reveal Cloud builder becomes the Fusion Machine spot; the rings' spot becomes the bench), `CreatureService` (release on placing; limited creatures), `LeaderboardService` (Longest Throw, Rarest Catch); `shared/Config/Tuning`, `Formulas`, `Products`, `Types`, `Remotes`, `Assets`, `HookTypes`, `Tips`, `Fusing` (keep the rules; it runs at the machine), `UiTheme` (drop Stardust), `HitZone` (the throw lane, if that's what it is) |
| **Keep** | `CashController`, `CollectionController`, `HomeController`, `OthersController`, `SettingsController`, `StateController`, `StreamController`, `Cutscene`, `HeadLook`, `Ui`, `Sfx` (rename lob sounds later), `Data/` (plus the migration below), `DebugService`, `FunnelService` (rename the steps), `ReplicationService`, `SettingsService`, `StatService`, `TipService`, `CreatureAnimator`, `CreatureLook` (check it for orb-core glow), `Config/Biomes`, `Config/Creatures`, `Config/Rarities`, `Signal`, `HomeZone`, `CreatureAnims/` |

After the sweep the game must still start with no errors: a player can spawn, walk, see the hub
and their home. The throw comes back in Step 2.

### Studio (the test sub-place)

Move these into `ServerStorage._Retired_Nov14` (don't destroy them): the Reveal Cloud model and
its prompt, the Lob Rings and their stands, the pitching machine, every launcher and bat model,
orb models and the stall's six orb pictures, Stardust labels and icons, any Orbag leftovers.
Keep the map, the hub, the homes, the stalls, the leaderboards and `CreatureModels`.

### Saves

Add migration v5 in `server/Data/Migrations.luau`:
- Drop launcher tier, orb tier, Stardust, trail looks and lob abilities.
- Lob Rings tier becomes bench tier, same index (the Power ladder is the same).
- Add `elements = { water = 1 }` (tiers owned) and `equipped = "water"`.
- Keep Power, furthest biome, creatures, Cash, home tier, hand slots, Index, stats.
Only test saves exist; still, test it on a throwaway save with an old-shape profile.

## Step 2: build the new core loop

In this order. Each step ends with a play test on a throwaway save, a still or short clip in
`loop/REVIEW/<step>/`, and a line in `loop/CHANGELOG.md`.

1. **The throw.** Step into the throw lane, tap anywhere, the throw animation (an overhand throw,
   not a swing), the element leaving the hand. The meter beside the player with "TAP TO THROW":
   it rises and falls, and where it sits at the tap adds a small Power bonus to that throw (put the
   bonus range in `Tuning`, start small, and log it as *assumed* in `DECISIONS.md`). No tap misses,
   no button on screen.
2. **Flight and the Luck counter.** Reuse the flight and camera. The element flies with a trail;
   the counter climbs with distance in the rarity colour, with the biome name; the landing shows
   the final multiplier. Water's look first.
3. **The trap POV.** Rework the catch template: the creature looks around (by rarity), sees the
   element coming, and is engulfed; the trap glows its rarity colour. Water's bubble first.
4. **The return.** The trap hardens into a crystal and flies back to the raised hand (reuse the
   orb's return beam and hand shot); silhouette inside, rarity glow; into a hand slot.
5. **The release at home.** Tap the trap's card, tap anywhere in your home: the break by element,
   the reveal ladder by rarity, the burst, the creature's card, then it settles into its loop.
   Neighbours see it.
6. **The Fusion Machine.** A placeholder machine on the Reveal Cloud's spot; the Fuse prompt, the
   preview line and the dots scene move there from the cloud. Its real look is Gate G3.
7. **The bench press.** A blockout bench at each home (studded foot, touch = studs), the press
   animation in sync (2 seconds a rep, lowering slows by tier inside the beat), plates per tier
   tinted to the equipped element, headphones on, "+N Throw Power" at lockout, the moving ×2
   target, the cap past the farthest biome, upgrades (button, then E). The bench's final look is
   Gate G3.
8. **Elements.** `Config/Elements.luau` with the table in `RESET_nov14.md`; buying at the blue
   stall once the biome is reached; an equip and swap panel; each effect wired (Water Luck, Wind
   reach, Ice hand slots, Nature double trap, Crystal hidden chance at the fuse, Magma Cash). Water
   gets its full look; Wind second; the other four use a plain coloured placeholder for charge,
   trail, trap and break until their looks are approved (Gate G3).
9. **Numbers.** `Tuning` and `Formulas` take every price and value from `RESET_nov14.md` (bench,
   home, the 30 element tiers, Luck, pity). Remove launcher, orb, ring and Stardust numbers.
10. **HUD and words.** Throw Power and Cash at the bottom left, the equipped element's button, no
    Stardust; every "lob" and "Lob an Orb!" string in the UI, tips and toasts becomes "throw" and
    "Throw an Element" (the place's name and the store page are the developer's).
11. **First session and tips.** The first throw under 10 seconds, the first catch under 30, the
    first release under 60, the fusing tip when the first three of a kind happens.
12. **Creatures: remove the orb core** from all 64 models with `MaP/tools/toy_export.py` and the
    creature specs. Show the Eagle without its core first (Gate G3: the developer may want a small
    chest mark in its place); then the rest.
13. **Limited creatures (M4, after the loop works).** The limited crystal in the Robux shop (7
    creatures, odds, stars, 1 / 3 / 10 / 50 crystals), their own page, the direct-buy fallback.
    Waits on the developer for the first set's designs and their Cash a second (Gate G5).

**Done for this handoff** when a new player can go spawn → throw → trap → return → release →
earn → bench → buy an element → throw farther → fuse, with no errors, on the test sub-place.

## Gates (bring these to the developer; carry on with other work meanwhile)

- **G3, looks:** each element's charge, trail, trap and break (Water and Wind first); the bench's
  model; the Fusion Machine; the crystal trap; the Eagle without its orb core.
- **G5, decisions:** the meter's bonus range; limited creatures' Cash a second and first set.

## Out of scope

The map and biomes (unchanged), the Game Plan doc and the Math page (the developer and chat
handle them), the store page, renaming the Roblox place.

## Reporting

Keep `loop/STATUS.md`, `loop/BACKLOG.md` (replace the M1 rows that the reset retired; keep the
history in Done), `loop/DECISIONS.md` and `loop/CHANGELOG.md` up to date as before.
