# Lob an Orb!: Architecture

Status: only the core loop is built. One tap launches, every tap hits, Power goes up by one, and
the ball-cam follows the throw down the lane. Each home's training machine adds Power faster while
you sit at it (Nov 6). Some landings catch a winged creature, seen through
its own eyes (the POV catch). Power, best distance and the catch count are saved. Everything else
is under **Planned** at the end. Guardrails and hard rules: [CLAUDE.md](../CLAUDE.md).

- **Names in the code.** The code still uses the words of the swing that throws today: a batter,
  a bat, a ball, a pitcher, "Fungo". In game terms the ball is the orb.
- **Server owns every number.** The client sends ids only, never values.
- **Saves use ProfileStore.**
- **One world.** The island's one straight lane leaves the hub through six biomes and ends at the
  Geyser Flats' giant geyser and closing cliff.
- **The map.** `Workspace.Map` is built in Studio from `MaP/HubBlock.blend` at 1.25x scale, by the
  steps in [MaP/EXPORT_SPEC.md](../MaP/EXPORT_SPEC.md). Rojo doesn't sync it, so it lives in the
  saved place. Since Nov 6 the hub is laid out after Steal An Egg: five homes in a row across the
  back, one per lane, where each player spawns, and the launch zone in the lane mouth.

## 1. Folder layout

```
HMG/
├─ CLAUDE.md               design guardrails and hard rules
├─ README.md               setup and repo layout
├─ default.project.json    Rojo: maps src/ and assets/ into the place, plus Workspace and Lighting settings
├─ rokit.toml              pinned tools: rojo 7.7.1, selene 0.32.0, stylua 2.6.0
├─ selene.toml, stylua.toml
├─ docs/ARCHITECTURE.md
├─ assets/Animations/      → ReplicatedStorage.Animations: the batter's 12 KeyframeSequences (generated)
├─ tools/animations/       generate.py (solves and bakes the swing poses) + rig.json (R15 layout)
├─ MaP/                    the island map in Blender (HubBlock.blend); Rojo never syncs it
└─ src/
   ├─ server/   → ServerScriptService.Server (Script)
   │  ├─ init.server.luau   creates every remote, then loads Services: Init() all, then Start() all
   │  ├─ Services/          Data, Replication, Pitch, Stat, Swing, Landing, World
   │  ├─ Data/              Template (new save) + Migrations
   │  ├─ Pitchers/          Fungo (default, "toss"), PitchingMachine ("throw")
   │  └─ Packages/          ProfileStore 1.0.3, vendored
   ├─ client/   → StarterPlayer.StarterPlayerScripts.Client (LocalScript)
   │  ├─ init.client.luau   loads Controllers: Init() all, then Start() all
   │  ├─ Controllers/       Input, Fungo, Ball, Others, Camera, Pitcher, State, ...
   │  ├─ Modules/           SwingAnimator, SwingData (generated), BatSwing
   │  └─ PitcherVisuals/    how each "throw" pitcher looks when it throws
   └─ shared/   → ReplicatedStorage.Shared (Folder)
      ├─ Remotes, Types, HookTypes, Formulas, Signal, BatPose, BatBack, HitZone
      └─ Config/            Tuning, Biomes
```

`Init()` sets up state with no calls into other modules. `Start()` may use them. Live servers
delete `ReplicatedStorage.Animations` at startup, so clients never download the Studio previews.

## 2. The loop

```
tap ─▶ InputController ─▶ FungoController.Toss()
  │    the toss and swing start on screen at once; Swing(tossId) goes to the server at the tap
  │    Fungo.CONTACT_AT (0.45s) after the tap, the ball leaves the bat
  ▼
SwingService (server)
  │    PitchService.ConsumePitch: one hit per cycle (repeats and old ids ignored,
  │    a toss that's a little early is held until its cycle opens)
  │    power += Formulas.powerGain(StatService.GetMultiplier(player))
  │    segment 1 = { from 0, to Formulas.distance(power), source "hit" }   (studs past the hit line)
  ▼
LandingService.Resolve: on-land handlers (none yet) may push it further
  │    → catch phase (CatchService: a luck roll, farther = rarer) → Landed signal
  ├─ PitchService.QueueNext: next toss allowed after CONTACT_AT + Formulas.ballCamTime(...)
  ├─ save: power, lifetime.swings, lifetime.bestDistance, highestBiome
  └─ HitResult ─▶ client: BallController flies the ball; CameraController follows it
```

- **Tap.** A tap on the game view, a left click, Space (it no longer jumps) or gamepad R2. Taps on
  buttons and menus don't count. There is no SWING button and no timing.
- **Toss and swing.** The batter turns to face the field and keeps walking. The tier's swing
  plays: the off hand tosses the ball, the batter loads and swings, and the ball meets the bat.
  Contact plays the crack, sparks, dust, shockwave and camera punch, and starts the hit-stop. The
  swing grows with Power (`Fungo.TIERS`: pop, solid, crush, blast, launch). Visual and audio only.
- **Flight.** The ball flies an arc from the bat onto a line straight down +Z from the batter's X
  (`HitZone.lineOrigin`) and lands `segment.to` studs past the hit line, so biome crossings match
  the server. The end of the last descent plays in slow motion. The client flies to the server's
  distance if `HitResult` is already here, else to a predicted one (`Formulas.distance(power + last
  gain)`), and re-plans mid-air when the result comes.
- **Landing.** The ball stays on the ground for `Flight.LINGER_TIME`. The camera holds on it for
  `Reveal.SHORT` (1s), or plays the POV catch when the landing caught something (below).
- **Ball-cam.** Hold on the batter for `Fungo.CAMERA_BEAT` (0.25s, so the follow-through is seen),
  glide onto the ball over `CAMERA_GLIDE` (0.3s), follow, hold on the landing, then swoop back
  (0.35s) or fade-cut back past 250 studs. The camera comes back behind the batter where they
  stand now.
- **The cycle is the tap limit.** The server allows one hit per cycle and times the next from the
  same numbers the camera uses. A tap during the hold skips it and sends `Ready(hitId)`. That
  brings the next toss forward, never sooner than a hold of `Reveal.MIN_SHOWN` (0.3s). A tap that
  comes before that floor is held and tossed then, so it isn't lost.
- **Every tap on the launch pad is a hit.** No misses, no mark to stand on: anywhere in the hit
  zone, or within `World.PAD_MARGIN` (2 studs) of its edge, throws. A tap anywhere else shows
  "Walk to the LAUNCH pad to throw!" and throws nothing (Nov 6). The check is on the client; the
  server never reads where the player stands (a throw from elsewhere would gain nothing).
- **Pacing.** A new player spawns on the launch pad (their home is empty), so the first tap can
  launch the moment the save loads. Windy Highlands (190 studs) comes on hit 14, about 59s in with
  the 1s hold, the first catch's full POV (5.5s) on hit 2 and about three 3s catches after it,
  about 40s with every hold skipped (estimated from the 15-hit measurement before the Nov 6 hub;
  close to the 60s limit; this is pre-tutorial timing, and a tap skips any POV, so it's revisited with the tutorial).

- **The POV catch.** On the final landing the server rolls a catch (`Catch.CHANCE`, a pity count,
  and a player's first catch guaranteed on hit `Catch.FIRST_ON_HIT`). The rarity comes from
  `Formulas.rarityWeights`: Luck rises with distance and multiplies the weights of Rare and up.
  The landing hold then becomes the creature's view, live in the real scene: it flies down from
  about 16 studs up and lands near the orb with a small thud, looks one way, pauses, looks the
  other (a little nod as each turn stops), spots the orb with a snap of the head and a tilt, then
  steps in toward it a step at a time while the orb flashes white with each step; the orb bangs
  its light into its eyes (a white-out, eyes shut) and as it clears the orb glows in the rarity's
  colour. Timed by `Formulas.catchBeats` (Nov 7, slowed; `Reveal.LOOK`): the rarer, the longer
  the look-around and the more steps, from about 5.6s for a Common to about 10.8s for a Mythic.
  A tap skips.
  The creature's body is never shown, so no model is needed. The catch isn't kept yet (the orb
  bag is next), only counted.

### Why the built mechanics exist (guardrail 7)

- **One-tap toss and swing.** Waiting for a throw and standing on a mark made the first seconds
  feel like a timing game. A self-toss starts the first launch the moment the save loads and
  lets players walk while they play (**bounce**, **playtime**). The swing's growth with Power is a
  visible sign of progress (**D1**, **D28**). It adds no way to fail.
- **Free movement on the launch pad.** You can tap walking or standing, anywhere on the pad. The
  game answers your movement from the first tap (**bounce**). Where you stand changes only where
  the ball's line starts, never its distance. Throwing only from the pad (Nov 6) gives the hub a
  clear place to play from; new players spawn there, so it costs the first launch nothing.
- **The training machine (Nov 6).** Power from throws alone grows at one pace; a machine at your
  home gives a second, faster way to grow it and, with better machines for Cash later, gives Cash
  a job that feeds straight back into distance (creatures earn Cash, Cash buys machines, machines
  throw farther, farther throws catch rarer creatures) (**playtime**, **D1**, **D28**). It trains
  on its own, so it adds no skill and no way to fail; the x2 bubble rewards attention, not
  reflexes (it waits, misses cost nothing) (**bounce**). Training at your own home also puts you
  in front of your collection, where other players see you. Lift and Altitude (our own take on
  XP and levels, in the game's sky language) slow it down on its own as you climb, and thin air
  above the machine's sky layer ties the fastest climbing to lobbing farther, so it speeds the
  climb without ever replacing the lob; each "HIGHER!" is a steady stream of small wins
  (**playtime**).
- **The POV catch.** It's the game's own moment (the Implementations tab), and the suspense in
  stages starts here: the colour hints before the Reveal Cloud confirms (**bounce**, **D1**).
  Common catches get the short version, so the loop stays every few seconds (**playtime**). A
  luck roll on stats only; it adds no way to fail.
- **Camera beat before the ball-cam.** The camera holds on the batter for 0.25s, then glides to the
  ball, so every launch's payoff is seen (**bounce**, **playtime**). It runs inside the flight, so
  pacing is unchanged. Visual only.

## 3. Modules

**Server: `src/server/`** (the only code that changes stats)

| Module | Job |
|---|---|
| Services/DataService | ProfileStore wrapper: load, migrate, autosave (every 120s), release. The only module that touches DataStores. `Update(player, key, fn)` is the only way to change a save. A save that won't load kicks the player rather than play on a blank one. Studio uses its own store. Each game-wide reset is a new store name (Nov 6: `_v2` for training, `_v3` for bench levels, `_v4` for XP and levels, now `PlayerData_v4` / `PlayerData_Studio_v4`); old stores are kept untouched, so renaming back undoes one. |
| Services/ReplicationService | `GetData` returns the caller's own save. `DataChanged` sends changed top-level keys, once per frame. |
| Services/PitchService | **Pitcher slot.** Each player's active Pitcher and one hit per cycle. "toss" (Fungo): a `Swing(tossId)` counts once the last cycle is over (less `Pitch.TOSS_GRACE` for jitter); ids only go up; one a little early is held up to `Pitch.TOSS_MAX_HOLD`. "throw" (machine): schedules each `Pitch`. `Ready` brings the next ball forward, never inside the floor. Publishes the `Pitcher` and `PitcherMode` player attributes. |
| Services/StatService | The Power multiplier per hit (`Formulas.multiplier`: today only the pitcher's bonus). |
| Services/SwingService | Handles `Swing`: asks PitchService, adds Power, makes the first flight segment, runs LandingService, queues the next cycle, updates lifetime stats and `highestBiome`, fires `HitResult` to the batter and `OtherHit` (the swing tier, segments and distance) to every other player, so they see the lob too. |
| Services/CatchService | **The catch phase** (`LandingService.SetCatcher`): the catch roll and its rarity, the first-catch guarantee, the per-session pity count, and `lifetime.catches`. Each catch goes into the Orbag (`orbag`, ids from `nextOrbId`; `Catch.orbId` names it); while the bag holds `Orbag.CAP` orbs a landing catches nothing and pity waits. |
| Services/LandingService | **On-land hook and catch phase.** Runs each handler (it may push the ball further, never back), then the catcher on the final landing, then fires `Landed`. A failing handler or catcher never stops the hit. |
| Services/BatService | Where each bat is (Nov 7): on the back (the UpperTorso, `BatBack.C0`) except on the launch pad (`HitZone.onPad`), where it's in the right hand; on the back while seated. Checks ten times a second and moves the `BatGrip` when the hand meets the handle in the draw or stow (`BatBack.DRAW_GRAB`, `STOW_RELEASE`). The server owns it, so everyone sees it; the batter's own client moves it at once. Character attribute `BatOut`. |
| Services/CreatureService | Opening orbs and the creatures at home (Nov 7). `OpenOrb`: on the Reveal Cloud (`RevealCloud.RADIUS`, checked here), at most one per `MIN_GAP`, the oldest orb leaves `orbag` and becomes a creature in `creatures` (not placed). Every rarity is yours at once until taming exists. `PlaceCreature(id, x, z)`: inside your own home's fence (`Homes`, home n is lane n's), up to `Homes.SLOTS`. Every placed creature stands in its owner's home for everyone (`Workspace.Homes`, CreatureLook). Your first placed creature moves your respawn home (`WorldService.RefreshSpawn`). |
| Services/CashService | Cash from the creatures at home (Nov 7). Each second every placed creature earns `Cash.PER_SECOND[rarity]` into `homeCash`, which waits at your home; standing on your home's Collect pad (`Cash.PAD_BACK` behind the front fence, `PAD_RADIUS`; checked every 0.2s) moves it to `cash`. On load, the time since `lastOnline` (up to `Cash.OFFLINE_CAP`, 2 hours) is paid into `homeCash`. Until `lifetime.homeCashEarned` is above 0, each lob pays `Cash.STARTER_PER_LOB` (`LobPaid`, from SwingService; `HitResult.cashGained`). |
| Services/WorldService | Five batting lanes across the launch zone (a hidden `StrikePoint` each, `Lane` attributes). Each lane is also a home, handed out from the middle outward (3, 2, 4, 1, 5) so the first players get the closest homes: its player spawns at the map's `HomeSpawn_<lane>` marker once the home holds a creature (else a `Spawn` marker, else the middle of the launch zone with no map), and on their lane's spot on the launch pad (`PadSpawn`) until then; nobody's home holds one until the homes system is built (`spawnsAtHome`), and the `Label_Home<lane>` marker shows their name over it while they're in the server. Also the grey `TestPad` while there's no `Workspace.Map`, and the placeholder bat on every character (a `BatGrip` Motor6D the animations move, `TrailBase`/`TrailTip` for the swoosh; BatService decides where it sits). Sets each character's `WalkSpeed` to `World.WALK_SPEED`. The pitching machine's pad, plate and model only when it's the default pitcher. Set the place's Max Players to 5 to match `World.LANE_COUNT`. |
| Services/TrainingService | Each home's training machine (`Workspace.TrainingMachines`, Persistent): a Seat at `TrainSeat_<lane>` (disabled except while it seats you, so a jump never lands you back on it), two arms at `TrainHinge_<lane>` and an invisible zone (`Training.ZONE_SIZE`). Walking into your own zone seats you (checked five times a second, height ignored); jumping off stops it. A rep every `REP_TIME` gives the machine tier's Lift (`LIFT_PER_REP`, tier = highest biome); Altitude steps come from `Formulas.liftNeeded` (thin air, `THIN_AIR`x, above the machine's layer), each +`POWER_PER_LEVEL` Power; saves `trainLevel` (the step) and `trainXp` (Lift into it). Sets `DevCameraOcclusionMode` to Invisicam while training (only the server may) so the back pad doesn't pull the camera in. Times the x2 bubble (`TrainBubble`); a tap on the shown id (`TrainTap`) doubles the next rep. |
| Pitchers/Fungo | The default Pitcher, mode "toss": no cooldown; `travelTime` is tap to contact (`Fungo.CONTACT_AT`). |
| Pitchers/PitchingMachine | A Pitcher with mode "throw": fixed cooldown and travel time. Kept as a second slot implementation; not built in the scene. |
| Data/Template | The save a new player starts with. ProfileStore fills missing keys from it. |
| Data/Migrations | Upgrades older saves one version at a time, on a copy first. |
| Packages/ProfileStore | ProfileStore 1.0.3, commit `45c9847`, unmodified (Apache-2.0). |

**Client: `src/client/`** (input and drawing only, no stat math)

| Module | Job |
|---|---|
| Controllers/StateController | This player's latest save from the server. Read only. `Get`, `WaitForData`, `Changed`, `Ready`. |
| Controllers/InputController | Turns a tap, left click, Space or R2 into `FungoController.Toss()` (or, with the machine, a hit on the pitch in play). While the ball-cam is away, a tap skips the landing hold. |
| Controllers/FungoController | `Toss()`: one tap is the toss and swing. Sends `Swing(tossId)` at the tap, turns the batter to face +Z, plays the tier's swing through SwingAnimator (or BatSwing without animations), drops the toss ball onto the moving bat, plays contact effects and the hit-stop, and launches the ball at `CONTACT_AT`. The white swoosh trail is local only. Also the bat: the draw on stepping onto the pad and the stow off it (SwingAnimator), moving this player's `BatGrip` at the `Grab` / `Release` marker without waiting for BatService; a tap during the draw waits for the bat. Auto-Swing will call `Toss` too. Fires `Contact`. |
| Controllers/BallController | Draws every ball, pooled and capped (`Flight.MAX_BALLS`). Flies the arcs from `HitResult`, re-plans a predicted flight mid-air, slow motion at the end. Fires `Launched` and `Touchdown`; `WatchDistance` calls back when a ball passes a distance. `LaunchOther` flies another player's ball down their lane with no signals (never the camera, a catch or a banner), one per player, outside `MAX_BALLS`. |
| Controllers/OthersController | Other players' lobs (Nov 7), from `OtherHit`: their toss ball from the glove hand onto the bat, the crack (positional, 60% volume) and sparks at contact, and the flight down their lane at `CONTACT_AT` (`BallController.LaunchOther`). Timed from the message, which travels the same way as their replicated swing animation. One RenderStepped while a toss is in the air, none otherwise. |
| Controllers/CameraController | The ball-cam: beat, glide, follow, hold, return. Sends `Ready` when the hold is skipped or the result came too late. Fires `RevealStarted` / `RevealEnded`; `SetRevealCamera` lets a future catch view set the shot. |
| Controllers/CatchController | The POV catch: the landing hold becomes a scripted shot through the creature's eyes, timed by `Formulas.catchBeats` (`Tuning.Reveal.LOOK`; the server times the next ball by the same total). It flies down and lands, looks one way, pauses, looks the other (longer the rarer), snaps onto the orb and sizes it up, then steps in toward it a step at a time (more steps the rarer) while the orb flashes white with each step; then the orb bangs its light into its eyes (a white-out, the view recoils, the eyes shut) and as the white clears it backs off to see the orb glowing in the rarity's colour. Rarity vignette throughout. A tap skips (`CameraController.SkipReveal`). |
| Controllers/RevealController | Opening orbs and placing creatures (Nov 7; scene sharpened in pass 2). On the Reveal Cloud with orbs in the bag, an "Open Orb" ProximityPrompt (E, a tap button on phones, a controller button). Each press opens one orb as a scene paced by rarity (`RevealCloud.PACE`: Common/Uncommon, Rare/Epic, Legendary/Mythic). The suspense is a cutscene (`Modules/Cutscene`, you hold still): over-the-shoulder as your glove arm raises the orb (`Modules/OrbLook`); it floats to the imprint; the charge (push-in until it fills about a quarter of the screen, harder shake and glow, sparkles drawn in, a ring on the cloud, the picture dims via a `ColorCorrectionEffect`, the camera trembles); a beat, then the crack (white flash, shockwave, burst, a pop of colour). At the crack the bars go, you can move, and the camera is knocked back then eases behind you and follows you again, while the creature hops and flaps under its "NEW CREATURE!" card, then flies off to your home. A tap jumps straight to the crack; on the card, a tap closes it. Then a line says to tap your home (hidden while the ball-cam is away); a tap on your home's floor places the next one. `OnTap` gets every tap first (InputController). Everyone else sees your opening from the world (`OtherReveal`). |
| Controllers/HandController | The catch signal, the orb's return and the hand slots (Nov 10; it replaces OrbagController, kept as `docs/OrbagController_retired_nov10.luau.txt`). After a catch's hold the camera pulls back and a beam in the rarity's colour rises from the landing with "CAUGHT!"; then the return shot: the orb drops into the raised glove hand, shakes, and flies as a dot into its hand slot. Hand slots are a row of navy tiles at the bottom centre (gui `Hands`), one for each orb not opened and each creature not placed, oldest catch first, rim in the rarity's colour (Mythic's a rainbow), shown only while you carry something and hidden from your hit until the camera is back. An opened orb's creature keeps its slot (same id). A tap on a slot opens a card: an orb says where to open it; a creature has Place (`HandController.PlaceId()`, read by RevealController: the next tap in your home places that one) and Sell (two taps, `SellCreature`). Full hands (`Formulas.handCount` against `handCap`: `Tuning.Hands`, 3 to start, 7 at most): a line says what to do and "OPEN YOUR ORBS" bobs over the Reveal Cloud while an orb is among them. Fuse isn't on the card yet. |
| Controllers/TrainingController | Swings every machine's arms in time with its reps (the `RepEpoch` attribute: a quick squeeze, a short straining hold, a slower release, peaking as the server counts the rep), keeps every trainee's hands on the handles with two IKControls, leans the chest and dips the head, puts the bat away while training, a "+N Lift" by the trainee on each rep ("x2!" and a purple flash when doubled), and the x2 bubble beside your character. |
| Controllers/ProgressController | Power, always, bottom-left; the Altitude gauge while you sit at a machine (a sky column at the left, the orb climbing it, a marker and name per sky layer, layers above the machine dimmed, feet above it and Lift below, "Thin air" past the machine's layer; `Formulas.altitude`); "HIGHER!  +N Lob Power"; "Your machine reaches <layer>!" when a lob reaches a new biome, shown after that reveal (`CameraController.RevealEnded`) or at the next seat; and during each lob a banner with each biome's name, emoji and Luck as the ball crosses into it, marked NEW! (green) the first time. The banners are our own look (the orb's sky glow, the Bangers font; one emoji after the name; up for 1.1s, then a 0.2s fade), and the game's word is "lob", never "throw". |
| Controllers/CashController | Cash on screen (Nov 7): your Cash in gold just after Power's text, with a "+$N" floating off it whenever it grows; over your own home's Collect pad, what's waiting there and the home's Cash a second (hidden while nothing waits; only you see it); a "+$N" bursting up from the pad when you collect. |
| Controllers/IndexController | The Index button (Nov 7): the book (`assets/ui/IndexButton.png`, drawn by `tools/ui/index_make.py` into `assets/ui/source/IndexButton.svg`; faceted like the Orbag and feather art) on the left side, a little above the middle; the Shop button goes under it. The Index itself comes with the creature rosters; the button does nothing yet. |
| Controllers/CreaturesController | The Creatures button (Nov 7): the feather (`assets/ui/CreaturesButton.png`) in the middle of the right side. It will open your home's creatures (what each earns, pick up, sell); the list isn't built yet, so the button does nothing yet. |
| Controllers/PitcherController | "throw" pitchers only: draws each `Pitch` with that pitcher's visual and keeps the pitch in play. |
| Modules/Cutscene | The "this is a scene" frame (Nov 7). `Begin()` slides black bars in (letterbox, `BARS` of the screen each), disables the HUD ScreenGuis, hides every floating sign (world BillboardGuis and ours in PlayerGui) and other players' name tags, and turns off Roblox's player list, chat, backpack and emotes; `End()` restores exactly what it changed. Counted, so nested scenes are safe. `Active()` lets others (the Collect sign) stay hidden meanwhile. |
| Modules/Sfx | Every sound of the catch and reveal scenes in one table (`Sfx.IDS`; Pro Sound Effects clips from the Creator Store, free to use in any experience), `play(name, volume?, speed?)` and `loop(name, volume?)`. Respects the save's sfx setting. |
| Modules/HeadLook | Your own head follows a target (`Track(fn) -> stop`): the orb dropping into your hand, the orb floating to the cloud. Bends the neck on top of any animation, eased and limited; works with Motor6D necks and the newer AnimationConstraint ones (turns the torso's NeckRigAttachment). Local only. |
| Modules/OrbLook | How a caught orb looks everywhere (Nov 7): `make(rank, size?)`, `color(rank)`, `shake(rank, t, strength?)`, `HAND_SIZE`, `SHOW_SIZE`. Used by the return (OrbagController) and the Reveal Cloud scene (RevealController). |
| Modules/StudUI | Our map's studs on screen (Nov 7), one stud size everywhere (`STUD`, 10 points). `apply(frame, "raised" or "sunk", opacity?)` tiles the studs under a frame's children, following its rounded corners: raised on buttons, cards and bars, sunk on a menu's body, title strips plain. The tiles (`assets/ui/StudTile_*.png`) are shading only, made from the map's stud normal maps by `tools/ui/tile.py`. The side buttons have the same studs baked into their art by `tools/ui/bake.py` (behind the icon, in the box only). |
| Modules/SwingAnimator | The batter's animations on the local character (they replicate): `FungoStance` (idle loop), `FungoCarry` (loop while walking on the pad: chest, head and bat arm only, so the walk swings the free arm; stance and carry only while the bat is out), `FungoDraw` / `FungoStow` (Action2: the bat off the back and onto it, markers `Grab` / `Release`) and one swing per Power tier, full-body and upper-body, two pairs per tier used in turn. Finish pose held until the camera is back; walking out of it ends it at once (0.15s), so the walk takes over. Published ids come from `Fungo.ANIMATIONS`; in Studio, unpublished ones load from `ReplicatedStorage.Animations`. |
| Modules/SwingData | Generated by `tools/animations/generate.py`: each swing's names, length, marker times and contact point. |
| Modules/BatSwing | The simple tweened bat swing: Fungo's fallback without animations (R6, or no ids in a live server) and the machine path. |
| PitcherVisuals/PitchingMachine | The machine's throw flash (only when the machine is the pitcher). |

**Shared: `src/shared/`**

| Module | Job |
|---|---|
| Remotes | Every remote by name: the client↔server contract (section 4). |
| Types | `PlayerData`, the save shape (section 5). |
| HookTypes | Hook contracts: `Pitch`, `Pitcher`, `FlightSegment`, `LandingContext`, `LandingHandler`, `Catch`, `Catcher`, `BiomeConfig`. |
| Formulas | Pure math shared by server and client: Power multiplier and gain, distance from Power, the biome at a distance, the swing tier, air time, landing hold, return time and `ballCamTime`. |
| Signal | Small event helper used by the hooks (`Connect`, `Fire`, `Wait`). |
| BatPose | Where the placeholder bat sits in the hand. Shared by WorldService and BatSwing. |
| HitZone | The hit zone on the launch strip: `halfWidth()`, `contains(pos)`, `clamp(pos)`, `lineOrigin(x)`, `onPad(pos)` (in it or within `PAD_MARGIN`: lob here, bat out here). |
| CreatureLook | The stand-in creatures until the rosters (Nov 7): one name and one blocky big-head bird per rarity, in its colour, bigger the rarer, a gold crest from Legendary. Shared by the reveal and the homes. |
| BatBack | Generated by `tools/animations/generate.py`: the bat's weld on the back (`C0`, in the UpperTorso's frame) and the draw and stow timing. |
| Config/Tuning | **Every tunable number** (section 7). |
| Config/Rarities | The six rarity tiers (Common to Mythic), each with its one colour. |
| Config/Biomes | The six biomes in flight order: Meadow, Windy Highlands, Tundra, Jungle Ruins, Coral Reef, Geyser Flats. |

## 4. Client ↔ server (remotes)

The server creates everything under `ReplicatedStorage.Remotes` at startup (`Remotes.CreateAll`),
so clients never wait on a missing one.

| Direction | Name | Type | Payload |
|---|---|---|---|
| C → S | `Swing` | Event | Fungo: `tossId` (the client's counter, only goes up). Machine: `pitchId`. |
| C → S | `Ready` | Event | `hitId`: the landing hold was skipped; the next toss may come sooner, never before the floor. |
| C → S | `TrainTap` | Event | `bubbleId`: the x2 bubble the server showed was tapped; the next rep counts double. Any other id is ignored. |
| C → S | `GetData` | Function | → the caller's own save, or nil if it never loaded. |
| S → C | `Pitch` | Event | `HookTypes.Pitch`. "throw" pitchers only; Fungo sends none. |
| S → C | `HitResult` | Event | `{ hitId, powerGained, pitcherBonus, segments, distance, biomeIndex, catch?, cashGained }` (`cashGained`: the starter Cash, 0 once your home earns) |
| S → C | `DataChanged` | Event | `{ [topLevelKey]: newValue }` for keys changed since the last frame. |
| S → C | `TrainRep` | Event | `{ lane, lift, doubled, levelUp?, player }` a rep at a home's machine, to everyone (for the "+Lift"); `levelUp` is the Power an Altitude step gave. |
| S → C | `OtherReveal` | Event | `{ player, rank }` someone opened an orb, to everyone else: they see it in the world (no camera): the orb out of the opener's hand to the cloud, the charge, the crack heard from where they stand, the creature under a "<name> got a <creature>!" sign, then off to the opener's home (RevealController). |
| S → C | `OtherHit` | Event | `{ player, hitId, tier, segments, distance }` another player's lob, to everyone but the batter (OthersController). |
| S → C | `TrainBubble` | Event | `{ id, show }` the trainee's x2 bubble: show it (at a new spot) or hide it. |

Rules: the client never sends a number that becomes a stat. Every argument is type-checked.
There are no server → client RemoteFunctions.

## 5. Player save (`src/shared/Types.luau`)

Save version 4.

```lua
{
  version = 4,
  power = 0,
  highestBiome = 1,       -- furthest biome reached (Config/Biomes index)
  pitcher = "fungo",      -- active Pitcher id (server/Pitchers)
  trainLevel = 1, trainXp = 0,  -- training: the Altitude step and the Lift into it
  orbag = {},             -- unopened orbs { id, rarity, rank, biomeIndex, caughtAt }, they take hand slots (Tuning.Hands)
  nextOrbId = 1,          -- the next orb's id (never reused)
  creatures = {},         -- { id, rarity, rank, biomeIndex, x?, z? }: opened; x/z once placed at home
  cash = 0,               -- Cash in hand
  homeCash = 0,           -- Cash the home earned, waiting at its Collect pad
  settings = { music = true, sfx = true, lowGraphics = false },
  lifetime = { swings = 0, bestDistance = 0, catches = 0, cashEarned = 0, homeCashEarned = 0 },   -- never reset
  firstJoin = 0, lastJoin = 0,
  lastOnline = 0,         -- os.time() at the last save or leave
}
```

- **v1 → v2** wiped the first test saves (there were no live players).
- **v2 → v3** moved `pitcher` from "pitching_machine" to "fungo".
- **v3 → v4** removes every key from the earlier game (the list is in `Migrations.luau`) and resets
  `highestBiome`, because the biomes changed.
- **To change the shape:** bump `Migrations.CURRENT_VERSION`, add `Steps[old]`, and update
  `Template` and `Types`. A new key with a simple default needs no step: the Template fills it in.
  ProfileStore only adds missing keys, so removing one needs a step.
- There are no Robux fields.

## 6. Hooks

All types are in [HookTypes.luau](../src/shared/HookTypes.luau).

- **Pitcher slot.** `PitchService.SetPitcher(player, pitcher)` swaps the active `Pitcher` (mode,
  cooldown, travel time, optional Power bonus). "toss" means the tap starts each cycle; "throw"
  means the server throws each `Pitch`. A new pitcher is a new file in `server/Pitchers/` (plus one
  in `client/PitcherVisuals/` with the same id for a "throw" pitcher). No other code changes.
- **On-land handlers.** `LandingService.AddHandler(fn)` registers a `LandingHandler`. After the hit
  lands, each one sees the landing and may return one more `FlightSegment` (a bounce that pushes
  the ball further). The client gets every segment and flies them in order. Handlers must not yield.
- **Catch phase.** `LandingService.SetCatcher(fn)` sets one `Catcher`. It runs once, on the
  **final** landing after every handler, so a push changes which biome the catch comes from. Its
  result goes to the client as `HitResult.catch`. `Formulas.revealTime(catch)` is where a catch
  asks for the longer hold (`Reveal.FULL`). CatchService registers it.
- **Client hooks.** `FungoController.Contact` (bat on ball), `BallController.Launched`,
  `Touchdown` and `WatchDistance` (biome crossings), `CameraController.RevealStarted`,
  `RevealEnded` and `SetRevealCamera` (the landing hold's shot). These are the places for visual
  effects. The server has already decided the result.

## 7. Tuning

Every number lives in [Config/Tuning.luau](../src/shared/Config/Tuning.luau). Code never hard-codes
them.

| Section | What |
|---|---|
| `Data` | Autosave period, load timeout, how long before a failed load kicks. |
| `Pitch` | Default pitcher, toss grace and hold, the machine's timing. |
| `Power` | `PER_HIT` = 1, before multipliers. |
| `Distance` | `distance = BASE + PER_POWER × power ^ EXPONENT` (25 + 12.5 × power today, scaled with the map). |
| `BiomeStarts` | Each biome's floor edge on the island map, in studs from the hit line, at the map's 1.25x scale. |
| `World` | Lanes and homes (5, 15.2 studs apart, so the zone is 76 wide), strike height, the hit zone (the hub's launch zone, Z 3 to 16.5, whose front edge is the hit line) and `PAD_MARGIN` (2: how far off the zone a tap still throws, and where the bat comes out). `WALK_SPEED` 22 (Roblox's default 16). |
| `Flight` | Air time, arc height (an eighth of the distance, up to 120 studs, since Nov 6), linger time, trail, ball cap. Client visuals only. |
| `Camera` | Ball-cam framing, slow motion, return and cut. The server times the cycle from these. |
| `Swing` | The simple bat swing's timing. |
| `Fungo` | Contact time, camera beat and glide, animation ids, and the five Power tiers' look and sound. |
| `Training` | **Placeholders**: a rep a second; the first Altitude step needs 10 Lift and each one 2 more; 250 ft a step, 8 steps a sky layer; +3 Power a step; 1 to 6 Lift a rep at machine tiers 1 to 6; thin air 4x above the machine's layer; the six layer names; a 9-stud zone; an x2 bubble every 15 to 25s, 6s a spot, 3 taps. |
| `Catch` | **Placeholders** until the Checklist decision on the base catch rate and pity: chance 25%, pity 8, the first catch on hit 2, rarity weights 60/25/10/4/0.9/0.1, Luck +1 per 600 studs. |
| `Orbag` | **Placeholders**: the orb takes 0.9s to fly back and shakes in the hand for 1.4s. |
| `Hands` | Hand slots: 3 to start, 7 at most. Orbs not opened plus creatures not placed fill them. |
| `RevealCloud` | **Placeholders**: stand within 26 studs of its middle; an orb shakes 2.5s, +0.5s per rank above Rare; the card stays 1.8s; at most one opened a second. |
| `Homes` | The five homes' floors (home n is lane n's: left edges from x -186, 80 apart, 52 wide, front fence at z -101, 40 deep), creatures 3 studs inside the fence, 10 a home. |
| `Reveal` | The landing hold: 1s with no catch, 3s for a low catch's POV, 5.5s for the full POV, 0.3s floor when skipped. |

Where the biomes start (from the hit line, Z 16.5 since the Nov 6 hub), and the hit that first
reaches each one from zero Power:

| Biome | Starts at | First reached on hit |
|---|---|---|
| Meadow | 0 | 1 |
| Windy Highlands | 190 | 14 |
| Tundra | 440 | 34 |
| Jungle Ruins | 752 | 59 |
| Coral Reef | 1,127 | 89 |
| Geyser Flats | 1,596 | 126 |
| Giant geyser (the finale) | 2,177 | 173 |
| Closing cliff (lane end) | 2,277 | 181 |

The numbers in `World`, `BiomeStarts` and `Distance` must match the map. If the map's scale
changes, they all change with it ([MaP/EXPORT_SPEC.md](../MaP/EXPORT_SPEC.md)).

## 8. Batter animations

`tools/animations/generate.py` writes them. Don't edit the `.rbxmx` files by hand.

- **How they're made.** Each pose is a few readable numbers (hands, bat direction, feet, hips,
  where the head looks) in the batter's own frame. The script solves the joints and bakes every
  swing at 30 frames a second, so hands stay on the bat and feet stay planted. It reads
  `Fungo.CONTACT_AT` and each tier's `hitStop` and `tossHeight` from Tuning, so the `Contact`
  marker always sits at `CONTACT_AT - hitStop`.
- **Markers.** `Release` (the toss), `Contact`, `Finish`, `SwooshOn` and `SwooshOff`.
- **What it writes.** 14 animations: `FungoStance`, `FungoCarry`, `FungoDraw`, `FungoStow`, five full swings
  (`FungoSwingPop`, `Solid`, `Crush`, `Blast`, `Launch`) and five upper-body swings
  (`FungoSwingUpperPop` … `FungoSwingUpperLaunch`, the same timeline with the hips facing forward,
  played over the walk). It also writes `src/client/Modules/SwingData.luau` and `src/shared/BatBack.luau` (the bat's place on the back, solved from the draw's reach pose so the hand meets the handle).
- **When to run it.** `python3 tools/animations/generate.py` after changing poses or those Tuning
  numbers.
- **Avatar settings.** The experience must be **R15** (Game Settings → Avatar → Avatar Type). R6
  gets the simple swing. Poses fit best with default scales (Height 100%, Width 100%, Head 100%,
  Body Type 0%, Proportions 0%); on other scales the ball still launches from the bat's real
  position at `Contact`.

### Publishing the animations

They must be owned by the experience's owner (here, a **group**) or the experience must be given
access to them, or they won't play in live servers. Until then they play only in Studio.

1. In Studio, with the place synced, find `ReplicatedStorage.Animations`.
2. For each KeyframeSequence, right-click → **Save to Roblox…** (newer Studio: **Publish to
   Roblox**), choose **Creator** = the group, keep the same name, and submit. Copy the id it shows
   (or find it in Creator Hub → Development Items → Animations). Animations published under your
   own account work too, once the experience has access: Creator Hub → this experience →
   Configure → Permissions → **Assets** → enter the ids → Add → **Save Changes**. A Studio play test
   warns about any animation that can't load.
3. Paste each id into `Tuning.Fungo.ANIMATIONS` as `"rbxassetid://<id>"`: `stance`, `carry`,
   `draw`, `stow`, `swings` and `upperSwings` in tier order (Pop, Solid, Crush, Blast, Launch).
   All fourteen are published (Nov 6: the stance, carry and swings re-published, the upper-body
   swings first published; Nov 7: `FungoDraw` and `FungoStow`). `OrbHold` (Nov 7: the glove arm
   raised for the orb) goes in `orbHold`, `OrbCatch` (the raised hand gives as the orb lands, over
   OrbHold) in `orbCatch`, and `Cheer` (both fists up, two pumps, as a creature pops out) in
   `cheer`. Until they're published the scenes play without them in live servers (the orb gives by
   itself instead of OrbCatch).
4. Commit. A set id always wins over the Studio preview, unless it's out of date (below).

**After regenerating a swing:** re-publish each changed swing over its existing asset (**Save to
Roblox…** → overwrite the same asset), so the id and access stay and Tuning doesn't change. A new
swing is published as a new asset: paste its id and grant access (step 2).

**Stale guard.** `SwingData` records each swing's length. A published track whose length differs
by more than 0.02s is treated as out of date. In Studio that tier plays the repo's
KeyframeSequence instead; in a live server every tier plays the simple swing. One warning per
session names every out-of-date swing. A missing
upper-body track just means the full-body swing plays while walking.

## 9. How the hard rules are enforced

| Rule ([CLAUDE.md](../CLAUDE.md)) | Where |
|---|---|
| Server owns stats | Only Services write the save, through `DataService.Update`. The client sends a toss id (or pitch id), never a value. |
| Mobile-first | One ball part with a short trail, pooled and capped at 6. The swoosh trail is local only and shorter on low graphics; contact effects are halved on low graphics. Lanes are a few hidden parts. |
| Money | Nothing is sold yet. No product may touch Power, distance or catches. |
| Odds first | No luck boosts yet. The server rolls rarity with `Formulas.rarityWeights`; an odds screen must show those same numbers. |
| Safe at home | No trading and nothing another player can reach. Only stats are owned so far. |
| The map comes from Blender | WorldService builds no map geometry. It only adds the `TestPad` placeholder while `Workspace.Map` is missing. |
| Original assets | The animations are generated in this repo. Sounds are built into the Roblox client. No MLB names or logos. |
| Pacing | The first tap launches as soon as the save loads, on the launch pad, where a new player spawns. Windy Highlands on hit 14, about 59s (close to the limit) (section 7). Re-measure after any change to Distance, Flight, Camera, Fungo, Reveal or the map's `BiomeStarts`. |

## 10. Planned (not built)

- **The Reveal Cloud** (the Reveal Ring until Nov 7). The caught orb is cracked open there, in the
  hub. The cloud itself is built, with an imprint of its own shape in the middle where the orb will
  be set down (the decorative orb was removed Nov 7); the opening isn't.
- **Homes (Nov 6).** The five homes are built, each with its owner's name over it; a player will
  spawn at theirs once it holds a creature (`WorldService` `spawnsAtHome`). Creatures are opened,
  placed and earn Cash a second (CreatureService, CashService; Nov 7). Still to come: upgrades
  (slots and Cash a second) and selling.
- **Next for creatures:** taming for Rare and up (the Checklist decision), the real species per biome (rosters), and moving or releasing a placed one.
- **Machine tiers for Cash.** The tiers exist (they rise with the biomes reached); a Cash price per
  tier is added once Cash exists, and the machine's look should change per tier.
- **Suggested numbers for the next steps (Nov 6, placeholders to tune).**
  - Catch and Orbag: 25% a landing, pity 8, first catch on hit 2, Orbag cap 3. When the Orbag is
    full, landings stop catching and the bag pulses "Full: open at the Reveal Cloud"; pity pauses;
    throws still hit. The orb flies back to your hand in 0.8s during the camera's return, shaking
    harder the rarer it is.
  - Reveal Cloud: orbs open one by one, 2.5s each plus 0.5s per rank above Rare, tap to skip; one
    stand-in species per rarity until the roster (rarities and species are planned with it).
  - Homes and Cash: Cash a second Common 1, Uncommon 3, Rare 10, Epic 35, Legendary 120, Mythic
    400; starter Cash 5 a throw until the first creature is placed; offline at full rate for 2 hours.
  - Upgrades and selling: slots 11 to 15 cost 500, 2,000, 8,000, 30,000, 120,000 Cash, each also
    +10% Cash a second for the home; a creature sells for 2 minutes of its Cash.
- **Launchers.** A stat that multiplies distance. It joins `Formulas.multiplier`.
- **Pal training (Update 7).**
- **Trails.** Tamed creatures paint every orb you throw with their trail.
- **The leaderboard.** The map has its one board face, `Board_Leaderboard` (tagged `BoardFace`), on
  the front wall by the new stall. Which board it shows is open (the old hub had three: Luckiest
  Catch, Longest Launch and Next Update).

## 11. Parked ideas (not in the main loop)

Ideas that add skill or a way to fail stay here until they fit the guardrails in
[CLAUDE.md](../CLAUDE.md). Nothing here may change main progression.

- **Training Area: optional skill mini-game, no effect on main progression.** A separate cage
  with timed swings: Perfect / Good / early / late windows, one swing per pitch, and a
  lag-tolerant server check of the tap time. It was built and then reverted from the main loop
  (commit `12825eb`, reverted in "Revert timing, add guardrails") because it broke guardrails 1,
  2, 3 and 6. If it returns, its rewards must be cosmetic or separate from Power, distance and
  catches.
