# Lob an Orb!: Architecture

Status (Nov 10): the whole free loop is built. One tap on the launch pad lobs the orb, every tap
hits, Lob Power goes up by one and the ball-cam follows the orb down the lane. Some landings catch
a creature, seen through its own eyes (the POV catch); the orb comes back to a hand slot, opens at
the Reveal Cloud as one of the roster's creatures, and the creature is placed at home, where it
earns Cash. Cash buys the four upgrade ladders (launchers, orbs, Lob Rings, home slots), and the
Lob Rings at each home train Lob Power. The HUD, the Shop, the Creatures menu, the Index, the
leaderboards, the first-session tips and the funnel analytics are in. What is not built is under
**Planned** at the end. Guardrails and hard rules: [CLAUDE.md](../CLAUDE.md) (its Training
paragraph still describes the Lift machine in its first half; the code has the Lob Rings).

- **Names in the code.** The code still uses the words of the swing that lobs today: a batter,
  a bat, a ball, a pitcher, "Fungo", a hit, a throw. In game terms the ball is the orb and the
  action is a lob. The save field for caught orbs is still `orbag`, and the orb's return timings
  are still `Tuning.Orbag`, from the retired Orbag.
- **Server owns every number.** The client sends ids, a tip name, a creature's spot in its own
  home and which upgrade to buy; never a stat value.
- **Saves use ProfileStore.**
- **One world.** The island's one straight lane leaves the hub through six biomes and ends at the
  Geyser Flats' closing cliff, 2,277 studs past the hit line (`Tuning.LANE_END`).
- **The map.** `Workspace.Map` is built in Studio from `MaP/HubBlock.blend` at 1.25x scale, by the
  steps in [MaP/EXPORT_SPEC.md](../MaP/EXPORT_SPEC.md). Rojo doesn't sync it, so it lives in the
  saved place. The hub has five homes in a row across the back, one per lane, and the launch zone
  in the lane mouth.
- **Things the code expects in the place, not in the repo.** `Workspace.Map` (with
  `Board_Leaderboard`, the `HomeSpawn_<lane>` and `Label_Home<lane>` markers and
  `Map.Hub.Training.Ring_<lane>`), `ServerStorage.LobRings` (ring models with a `Tier` attribute,
  for ring tiers above 1) and `ReplicatedStorage.CreatureModels` (real creature models, by name).
  The game runs without any of them: no board, the map's own ring at every tier, and stand-in
  creatures.

## 1. Folder layout

```
HMG/
├─ CLAUDE.md               design guardrails and hard rules
├─ LOOP.md                 the build loop's instructions
├─ README.md               setup and repo layout
├─ default.project.json    Rojo: maps src/ into the place, plus Workspace and Lighting settings (for rojo serve)
├─ place.project.json      Rojo: the same plus the place/ models, for rojo build of a whole place
├─ place/                  the Studio-only parts as .rbxm (map, creature, bench and element models, sky, studs)
├─ rokit.toml              pinned tools (rojo, selene, stylua)
├─ selene.toml, stylua.toml
├─ docs/                   ARCHITECTURE.md (this file), Design.md and Implementations.md (the game plan's
│                          tabs, exported), and two retired modules kept as text (OrbagController, StudUI)
├─ loop/                   the build loop's notes: STATUS, BACKLOG, CHANGELOG, DECISIONS, IMPORT_QUEUE, REVIEW/
├─ assets/Animations/      → ReplicatedStorage.Animations: the batter's 17 KeyframeSequences (generated)
├─ assets/forge/sfx/       the 23 sounds made for the game, waiting for upload (ids go in shared/Assets)
├─ assets/ui/              button art and its sources
├─ tools/animations/       generate.py (solves and bakes the batter's poses) + rig.json (R15 layout)
├─ tools/tests/run.luau    offline tests for the pure modules, run with Lune (below)
├─ tools/ui/               scripts that made the UI art
├─ MaP/                    the island map in Blender (HubBlock.blend); Rojo never syncs it
│  ├─ tools/               map scripts, and creature_export.py (a creature's FBX and animation data)
│  └─ creatures/           the creature pipeline's files (Griffin_game.blend, export/Griffin.fbx)
└─ src/
   ├─ first/    → ReplicatedFirst.Preload: PreloadStuds (starts the stud textures loading at boot)
   ├─ server/   → ServerScriptService.Server (Script)
   │  ├─ init.server.luau   creates every remote, then loads Services: Init() all, then Start() all
   │  ├─ Services/          Data, Replication, Pitch, Stat, Swing, Landing, Catch, Creature, Cash, Upgrade,
   │  │                     LobRing, Leaderboard, Tip, Funnel, Debug, Bat, World
   │  ├─ Data/              Template (new save) + Migrations
   │  ├─ Pitchers/          Fungo (default, "toss"), PitchingMachine ("throw"; retired, still present)
   │  └─ Packages/          ProfileStore 1.0.3, vendored
   ├─ client/   → StarterPlayer.StarterPlayerScripts.Client (LocalScript)
   │  ├─ init.client.luau   loads Controllers: Init() all, then Start() all
   │  ├─ Controllers/       State, Input, Fungo, Ball, Others, Camera, Catch, Hand, Reveal, Home, Hud, Shop,
   │  │                     Collection, LobRing, Tips, Progress, Cash, Stream, Pitcher (retired)
   │  ├─ Modules/           Ui, Cutscene, Sfx, HeadLook, OrbLook, SwingAnimator, SwingData (generated), BatSwing
   │  └─ PitcherVisuals/    how the retired "throw" pitcher looks when it throws
   └─ shared/   → ReplicatedStorage.Shared (Folder)
      ├─ Remotes, Types, HookTypes, Formulas, Fusing, LauncherLook, Signal, Assets, UiTheme, Tips
      ├─ HitZone, HomeZone, RingZone, BatPose, BatBack (generated)
      ├─ CreatureLook, CreatureAnimator, CreatureAnims/Griffin (generated)
      └─ Config/            Tuning, Biomes, Rarities, Creatures
```

`Init()` sets up state with no calls into other modules. `Start()` may use them. Live servers
delete `ReplicatedStorage.Animations` at startup, so clients never download the Studio previews.

**Offline tests.** `tools/tests/run.luau` checks the pure modules without Studio: distance by
reach, Luck and the rarity weights, home slots, swing tiers, Cash and sell prices, the roster, the
number format and the save migration. From the repo root:

```bash
rojo build default.project.json -o build/test.rbxl && lune run tools/tests/run.luau
```

**Creature export (Nov 11, toy style).** In Blender's creature stage scene, `toy_export.export(spec, Name)` (`MaP/tools/toy_export.py`) writes `MaP/creatures/export/<Name>.fbx` (the skinned mesh and its armature, colour on the vertices, a second `<Name>_Glow` mesh for what glows) and `src/shared/CreatureAnims/<Name>.luau` (every clip as keyframe data, sampled at 15 a second). The FBX goes to the group through Open Cloud as a Model asset (ids in `MaP/creatures/export/_assets.json`) and into `ReplicatedStorage.CreatureModels`, named by `Creatures.key`. `creature_export.py` is the earlier exporter, for the first griffin.

## 2. The loop

```
tap ─▶ InputController ─▶ RevealController.OnTap (placing at home takes the tap first) ─▶ FungoController.Toss()
  │    the toss and swing start on screen at once; Swing(tossId) goes to the server at the tap
  │    Fungo.CONTACT_AT (0.45s) after the tap, the ball leaves the bat
  ▼
SwingService (server)
  │    refuses a lob whose batter isn't on the launch pad (PAD_MARGIN plus 8 studs of slack)
  │    PitchService.ConsumePitch: one hit per cycle (repeats and old ids ignored,
  │    a toss that's a little early is held until its cycle opens)
  │    power += Formulas.powerGain(StatService.GetMultiplier(player))          (+1)
  │    segment 1 = { from 0, to Formulas.distance(power, save), source "hit" }  (studs past the hit line)
  ▼
LandingService.Resolve: on-land handlers (none registered) may push it further
  │    → catch phase (CatchService: a luck roll, farther = rarer; the orb goes into `orbag`) → Landed signal
  ├─ PitchService.QueueNext: next toss allowed after CONTACT_AT + Formulas.ballCamTime(...)
  ├─ save: power, lifetime.swings, lifetime.bestDistance, week (LeaderboardService), highestBiome,
  │        the starter Cash (CashService.LobPaid), funnel steps (FunnelService)
  ├─ HitResult ─▶ the batter's client: BallController flies the ball; CameraController follows it
  └─ OtherHit  ─▶ every other client: OthersController shows the toss, the crack and the flight
```

- **Tap.** A tap on the game view, a left click, Space (it no longer jumps) or gamepad R2. Taps on
  buttons and menus don't count, and an open menu takes every tap. There is no Lob button and no
  timing.
- **Lobs are only from the launch pad.** Anywhere in the hit zone, or within `World.PAD_MARGIN`
  (2 studs) of its edge, lobs. A tap anywhere else shows "Walk to the LAUNCH pad to lob!" and lobs
  nothing. The client checks first; the server checks again with 8 more studs of slack for a
  batter who was still walking. Where you stand on the pad changes only where the orb's line
  starts, never its distance.
- **Toss and swing.** The batter turns to face the field and keeps walking. The tier's swing
  plays: the off hand tosses the ball, the batter loads and swings, and the ball meets the bat.
  Contact plays the crack, sparks, dust, shockwave, camera punch and a short screen shake that is
  harder the bigger the swing, and starts the hit-stop. The swing grows with Lob Power
  (`Fungo.TIERS`: pop, solid from 50, crush from 500, blast from 5,000, launch from 36,000, the cliff), and
  the orb's base trail gets longer, wider and brighter with Lob Power. Visual and audio only.
- **Distance is by reach.** Reach is Lob Power alone (`Formulas.reach`; Nov 12, launchers
  are looks). `Tuning.Reach.BIOMES[i]` is the reach that lands exactly at biome i's start
  and `Reach.CLIFF` the reach that lands at the closing cliff; between two of them the distance
  is a straight line, rounded down (`Formulas.distanceAt`). Nothing lands past the cliff. The
  table is in section 7.
- **Flight.** The ball flies an arc from the bat onto a line straight down +Z from the batter's X
  (`HitZone.lineOrigin`) and lands `segment.to` studs past the hit line, so biome crossings match
  the server. The end of the last descent plays in slow motion. The client flies to the server's
  distance if `HitResult` is already here, else to a predicted one, and re-plans mid-air when the
  result comes. While it flies a readout shows the distance and the Luck there; a banner shows
  each biome's emoji, name and Luck as the orb crosses into it (NEW! the first time).
- **Landing.** The landing shows its distance, with "NEW RECORD!" in gold when it beats your best.
  The camera plays the POV catch (below); a landing that can't catch (full hands, the lob before
  the first catch) is held for `Reveal.EMPTY` (1s).
- **Ball-cam.** Hold on the batter for `Fungo.CAMERA_BEAT` (0.25s, so the follow-through is seen),
  glide onto the ball over `CAMERA_GLIDE` (0.3s), follow, hold on the landing, then swoop back
  (0.35s) or fade-cut back past 250 studs. The camera comes back behind the batter where they
  stand now.
- **The cycle is the tap limit.** The server allows one hit per cycle and times the next from the
  same numbers the camera uses. A tap during the hold skips it and sends `Ready(hitId)`. That
  brings the next toss forward, never sooner than a hold of `Reveal.MIN_SHOWN` (0.3s). A tap that
  comes before that floor is held and tossed then, so it isn't lost.
- **Everyone sees every lob.** Other players get `OtherHit` and see the toss, the crack and the
  orb's flight down that lane, never the batter's camera, catch or banners.
- **Pacing.** A new player spawns on the launch pad (their home is empty), so the first tap can
  lob the moment the save loads. With the starting launcher the first lob lands 19 studs out and
  lob 10 reaches the Windy Highlands (reach 10); `Tuning`'s note puts that about 35 seconds in.
  The first catch is guaranteed on lob 2. Re-measure after any change to Reach, Flight, Camera,
  Fungo, Reveal or the map's `BiomeStarts`.

- **The POV catch.** Every final landing is a catch (Nov 12; the 25% roll and its pity are gone). A
  player's first catch comes on lob `Catch.FIRST_ON_HIT` and is always a Common or an Uncommon;
  the lob before it catches nothing. The rarity comes from
  `Formulas.rarityWeights`: Luck rises with distance, from 1 on the pad to `LUCK_CAP` (8) at the
  cliff, times the orb tier's Luck, and multiplies the weights of Rare and up. A Mythic pity
  (`MYTHIC_PITY` 700, save `mythicDry`) makes a catch a Mythic when the 699 catches before it
  were not. With full hands a landing catches nothing and the Mythic pity waits; the lob is
  never blocked. The landing hold then becomes the creature's view, live in the real scene: it
  flies down and lands near the orb, looks one way, pauses, looks the other, spots the orb, then
  steps in toward it while the orb flashes white with each step; the orb bangs its light into its
  eyes (a white-out) and as it clears the orb glows in the rarity's colour. Timed by
  `Formulas.catchBeats` (`Reveal.LOOK`): the rarer, the longer the look-around and the more
  steps. A tap skips. The creature's body is never shown, and the catch holds only a rarity:
  which creature it is gets rolled when the orb opens.
- **The orb comes back.** After the hold a beam in the rarity's colour rises from the landing with
  "CAUGHT!", then a shot of the batter with the glove hand raised as the orb drops into it,
  shakes and goes into a hand slot (`Tuning.Orbag` timings; the server times the cycle with
  `Formulas.receiveTime`). A tap skips.
- **The Backpack (Nov 13; replaces the hand slots below).** Drawn by Satchel (`ReplicatedStorage.Packages.satchel`, from
  `src/vendor`, with TopbarPlus for its backpack button; started in `client/init.client.luau`): a
  copy of Roblox's backpack with a top bar button, 10 slots on PC and 6 on phones, the rest in its
  inventory (the button or `). `HandController` hides it with `Satchel:SetBackpackEnabled`;
  `Modules/Cutscene` disables its ScreenGuis (`BackpackGui`, `TopbarStandard`, `TopbarCentered`).
  Roblox's own Backpack CoreGui stays off. The Settings gear is a TopbarPlus icon too (`SettingsController`),
  right after the backpack button; it opens our own Settings menu (`Ui.panel`), unchanged. `Services/ToolService` mirrors the save
  into native Tools in `player.Backpack` on every change of `orbag`, `creatures` or `launcher`, on
  load and on every spawn: slot 1 the launcher (`Kind="launcher"`, no handle, icon an `rbxthumb`
  of its LauncherModels `AssetId`), then one Tool per orb (`Kind="orb"`, a Neon ball handle,
  icon `Ui.OrbIcon.<rank>`) or unplaced creature (`Kind="creature"`, its CreatureLook model welded
  to an invisible handle, capped at `Hands.HELD_MAX`, icon an `rbxthumb` of the model's `AssetId`).
  Each item Tool carries `ItemId`, `Kind`, `Rank` and `Look`; an opened orb's Tool is re-dressed in
  place so it keeps its slot. The server trusts no Tool: `OpenOrb`, `PlaceCreature` and
  `FuseCreatures` check the save. `BatService` draws the bat only while the launcher Tool is held.
  The client (`HandController`) equips the launcher on the pad or a ring stand and puts it away
  when you step off, hides the hotbar during a lob, and equips a new creature when it arrives.
  Opening and fusing are one ProximityPrompt on the player (`CloudPrompt`, hold `Prompts.OPEN` or
  `FUSE`); upgrades and the stall hold `Prompts.UPGRADE` and `STALL`.
- **Hand slots (before Nov 13).** A row of tiles at the bottom centre, one for each orb not opened and each
  creature not placed, shown only while you carry something and hidden during a lob. Everyone has
  `Hands.START` (3) slots; `Formulas.handCap` returns that for every save, since no pass exists
  yet. A tap on a slot opens a card: an orb says to open it at the Reveal Cloud; a creature has
  Place and Sell.
- **The reveal.** Standing on the Reveal Cloud with an orb, an "Open Orb" button shows at the
  bottom of the screen (E works too). Each press opens the oldest orb (`OpenOrb`). The server
  rolls which creature it is, every catchable creature of the orb's rarity equally likely (a
  Mythic-pity orb picks among the ones the save has never revealed, while there are any), adds it
  to the Index, pays Stardust (`Stardust.PER_ORB`) and tells everyone else (`OtherReveal`). The
  client plays the scene, paced by rarity (`RevealCloud.PACE`): a cutscene with black bars as the
  arm raises the orb, the orb floats over the cloud, charges and cracks; then the creature shows
  off under its card ("NEW CREATURE!" the first time, "ANOTHER ONE!" after, with the Stardust it
  paid). The ladder by rarity adds to it: from Epic the picture tints and wind circles the cloud,
  the camera drops low and the creature holds a signature pose; a Legendary turns the sky to dusk
  with a shaft of light from the orb; a Mythic goes near night, with a beat of silence and a
  flight lap around the cloud, and other players see the sky darken too. Afterwards the creature
  comes to the opener and its hand slot turns from the orb into the creature. It never flies home
  on its own.
- **Placing.** Placing works only while you stand inside your own home. There, a tap puts a
  creature from your hands on the floor: where you tapped if that is your home's floor, else just
  ahead of you. It is the one picked with Place on its card, else the oldest. The server checks
  the spot, that you stand in your home, and that the home has a free slot
  (`Formulas.homeSlots`, 10 to 15 by home tier). Your first placed creature moves your spawn to
  your home.
- **Homes and Cash.** Every placed creature stands in its owner's home for everyone
  (`Workspace.Homes`), and each client moves it by its movement type on a fixed loop inside the
  fence. Each second every placed creature earns its rarity's Cash (`Cash.PER_SECOND`, a Golden
  `Cash.GOLDEN` times that) into `homeCash`; stepping on the home's Collect pad moves it to
  `cash`. Time away earns too, up to `Cash.OFFLINE_CAP` (2 hours), paid on load. Until a home has
  earned its first Cash, each lob pays `Cash.STARTER_PER_LOB` (5). A creature sells for
  `Cash.SELL_SECONDS` (120) of its Cash; Mythics and locked creatures can't be sold.
- **Upgrades.** Four ladders in `Tuning`, bought with Cash through `BuyUpgrade`, any affordable
  tier above your own at that tier's own price: launchers (looks only) and orbs (the
  multiplier on Luck) in the Shop menu, Lob Ring tiers at the ring's Upgrade prompt, home slots
  at the home's "Upgrade home" prompt.
- **The Lob Rings.** While the owner of a home stands on its stand (in front of the fence, within
  `RingTraining.ZONE`), the ring serves them: an orb forms on the ring, rides round it, flies to
  hang in front of the batter, the character swings on its own and lobs it back through the
  middle, where it pops with "+N Lob Power". One hit every `BEAT` (2s) at every tier; the ring
  tier sets the Lob Power a hit (1, 2, 3, 5, 8, 13). Once the save's reach already lands past the
  end of its farthest biome (`Formulas.ringSlow`), the beat is `BEAT / SLOW` (8s) and a line says
  "Lob farther to train at full speed". Every 20 to 35 seconds the ring glows for 6 seconds with
  an "x2" button; a tap doubles the next 5 hits. Walking off or jumping stops it. Hits at the
  rings never catch.

### Why the built mechanics exist (guardrail 7)

- **One-tap toss and swing.** Waiting for a throw and standing on a mark made the first seconds
  feel like a timing game. A self-toss starts the first launch the moment the save loads and
  lets players walk while they play (**bounce**, **playtime**). The swing's growth with Power is a
  visible sign of progress (**D1**, **D28**). It adds no way to fail.
- **Free movement on the launch pad.** You can tap walking or standing, anywhere on the pad. The
  game answers your movement from the first tap (**bounce**). Where you stand changes only where
  the ball's line starts, never its distance. Lobbing only from the pad (Nov 6) gives the hub a
  clear place to play from; new players spawn there, so it costs the first launch nothing.
- **The Lob Rings (Nov 10; they replaced the Nov 6 training machine).** Power from lobs alone
  grows at one pace; the rings at your home give a second way to grow it and, with better rings
  for Cash, give Cash a job that feeds straight back into distance (creatures earn Cash, Cash
  buys rings, more Power lobs farther, farther lobs catch rarer creatures) (**playtime**, **D1**,
  **D28**). They train on their own, so they add no skill and no way to fail; the glow rewards
  attention, not reflexes (it waits, a miss costs nothing) (**bounce**). Training at your own
  home also puts you in front of your collection, where other players see you. The quarter speed
  past your farthest biome ties the fastest training to lobbing farther, so the rings never
  replace the lob.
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
| Services/DataService | ProfileStore wrapper: load, migrate, autosave (every 120s), release. The only module that touches a player's save. `Update(player, key, fn)` is the only way to change a save; it refuses unknown keys and `version`. A save that won't load kicks the player rather than play on a blank one. `Loaded` and `Changed` signals. Studio uses its own store. Each game-wide reset is a new store name (now `PlayerData_v4` / `PlayerData_Studio_v4`; the `_v4` counts resets and is not the save version); old stores are kept untouched. **Throwaway test saves (Studio only):** while `Workspace` has the attribute `LoopTestSave = "<name>@<os.time() it expires>"`, every save in that play test uses the key `Test_<name>_<userId>` instead of `Player_<userId>`, so play tests never touch a real Studio save. `DataService.TestSave()` returns the name, or nil. |
| Services/ReplicationService | `GetData` returns the caller's own save (it waits for the load). `DataChanged` sends changed top-level keys, once per frame. |
| Services/PitchService | **Pitcher slot.** Each player's active Pitcher and one hit per cycle. "toss" (Fungo): a `Swing(tossId)` counts once the last cycle is over (less `Pitch.TOSS_GRACE` for jitter); ids only go up; one a little early is held up to `Pitch.TOSS_MAX_HOLD`. `Ready` brings the next ball forward, never inside the floor. Publishes the `Pitcher` and `PitcherMode` player attributes. The "throw" mode (the server schedules each `Pitch`) is the retired pitching machine's and is still present. |
| Services/StatService | The Power multiplier per hit (`Formulas.multiplier`: only the pitcher's bonus, which is 1 for Fungo). The launcher multiplies reach, not Power gained. |
| Services/SwingService | Handles `Swing`: refuses it unless the save is loaded and the batter is on the launch pad (`HitZone.clamp`, `PAD_MARGIN` + 8 studs), asks PitchService, adds Power, makes the first flight segment from `Formulas.distance(power, save)`, runs LandingService, queues the next cycle, updates lifetime stats, the weekly best (`LeaderboardService.ReportLob`), funnel steps and `highestBiome`, pays the starter Cash, fires `HitResult` to the batter and `OtherHit` to every other player. |
| Services/LandingService | **On-land hook and catch phase.** Runs each handler (it may push the ball further, never back), then the catcher on the final landing, then fires `Landed`. A failing handler or catcher never stops the hit. No handler is registered today; CatchService is the catcher. |
| Services/CatchService | **The catch phase** (`LandingService.SetCatcher`): no catch while hands are full (`Formulas.handCount` against `handCap`); the first-catch rule (Common or Uncommon, on lob 2); every other landing catches; the rarity from `Formulas.rarityWeights(distance, save)`; the Mythic pity (`mythicDry`); `lifetime.catches`. Each catch becomes an orb in `orbag` (id from `nextOrbId`, with `odds`, the X of its "1 in X", when it was a lucky one, and `pity` for a Mythic-pity orb) and reports its odds to `LeaderboardService.ReportCatch`. |
| Services/ToolService | (Nov 13) The save mirrored into Roblox's Backpack: the launcher in slot 1, then a Tool per orb and per unplaced creature, re-dressed in place when an orb opens, destroyed when placed, fused or sold. `Unequip(player)`. Never trusted for a check. |
| Services/CreatureService | Opening orbs and the creatures at home. `OpenOrb`: on the Reveal Cloud (`RevealCloud.RADIUS` + 4 studs), at most one per `MIN_GAP`; the oldest orb leaves `orbag`, its species is rolled here (`Creatures.catchable(rank)`, equally likely), it joins `creatures` (not placed), the Index (`index[species] += 1`) and pays Stardust; `OtherReveal` goes to everyone else. `PlaceCreature(id, x, z)`: the spot must be on your own home's floor (`HomeZone.floor`), you must stand inside your home (`HomeZone.inside`), and the home must have a free slot (`Formulas.homeSlots`). `SellCreature(id)`: in hand or at home, for `Formulas.sellPrice`; refuses locked creatures and Mythics. `LockCreature(id, locked)`. Every placed creature is a model in `Workspace.Homes` (CreatureLook) with the attributes `Owner`, `Rarity`, `Species`, `Lane` and `Spot`; clients move it. The first placed creature, and a save that loads with one, move the player's spawn home (`WorldService.RefreshSpawn`). |
| Services/CashService | Cash from the creatures at home. Each second every placed creature earns `Formulas.creatureCash` into `homeCash`; standing on your home's Collect pad (`Cash.PAD_BACK` behind the front fence, `PAD_RADIUS`; checked every 0.2s) moves it to `cash`. On load, the time since `lastOnline` (up to `Cash.OFFLINE_CAP`) is paid into `homeCash`. Until `lifetime.homeCashEarned` is above 0, each lob pays `Cash.STARTER_PER_LOB` (`LobPaid`, from SwingService; `HitResult.cashGained`). |
| Services/UpgradeService | `BuyUpgrade(kind, tier)` for the four ladders (`launcher`, `orb`, `ring`, `home` → save keys `launcher`, `orb`, `ring`, `homeTier`). Checks the kind, that the tier is a whole number above your own and exists, the Cash, and a 0.2s gap between purchases; takes the Cash and sets the tier. It does not check where you stand. |
| Services/LobRingService | The Lob Rings (it replaced TrainingService). Ten times a second it checks whether each home's owner stands on their stand (`RingZone.onStand`, on the ground, alive); while they do, a hit lands `RingTraining.POP` into every beat (`Formulas.ringBeat`) and adds the ring tier's Lob Power, doubled while a tapped glow lasts. Times the glow (`GLOW_EVERY`, `GLOW_WAIT`); `RingTap(glowId)` doubles the next `GLOW_HITS` hits. The state everyone draws from is on `Workspace.LobRings.Lane_<n>` as attributes (`Trainee`, `Beat`, `Period`, `Tier`, `GlowId`, `GlowUntil`, `Doubled`); `RingHit` goes to everyone when a hit lands. For a ring tier above 1 it swaps the map's ring (`Map.Hub.Training.Ring_<lane>`) for the model with that `Tier` attribute in `ServerStorage.LobRings`, while the owner is in the server. |
| Services/LeaderboardService | The leaderboard wall (a SurfaceGui on the map part `Board_Leaderboard`): Longest Launch this week and Luckiest Catch of all time (top 3 each, "1 in X" for a catch) and a countdown to the next Saturday 16:00 UTC. `ReportLob` keeps the save's `week` best (the week key changes with the Saturday update); `ReportCatch` keeps `lifetime.luckiest`. Two more boards, Most Creatures (how many creatures the save holds) and Top Cash (Cash in hand), are served to the Ranks menu by `GetRanks`: the top five of each from the last read, the caller's rank if they are in the top 50, and their own live number. Four OrderedDataStores (Studio's have a `Studio_` prefix); a player's writes are at most one a minute per board and flushed when they leave; boards are re-read about every 90 seconds. A failed DataStore call leaves the board as it was. |
| Services/TipService | `TipSeen(name)`: remembers in `tips` that a first-session tip was shown. Only names in `shared/Tips` count. |
| Services/FunnelService | `Step(player, name)` sends a first-session funnel step to Roblox analytics (`LogOnboardingFunnelStepEvent`), each at most once per save (`funnel`): Joined, First lob, First catch, First reveal, First creature placed, First upgrade bought, Reached the Windy Highlands. |
| Services/DebugService | Studio only; it does nothing in a live server. Puts `ServerStorage.LoopDebug` (a BindableFunction) for play tests driven from outside: `Invoke("data", player)` returns a copy of the save; `Invoke("set", player, key, value)` sets one top-level key through `DataService.Update`, and only on a throwaway test save. |
| Services/BatService | Where each bat is: on the back (`BatBack.C0`) except on the launch pad (`HitZone.onPad`) and on any home's Lob Ring stand (`RingZone.onAnyStand`), where it's in the right hand. Checks ten times a second and moves the `BatGrip` when the hand meets the handle in the draw or stow (`BatBack.DRAW_GRAB`, `STOW_RELEASE`). The server owns it, so everyone sees it; the batter's own client moves it at once. Character attribute `BatOut`. |
| Services/WorldService | Five batting lanes across the launch zone (`Workspace.BattingAreas`, a hidden `StrikePoint` each, Persistent). Each lane is also a home, handed out from the middle outward (3, 2, 4, 1, 5); the player's `Lane` attribute says which. A player whose home holds a placed creature spawns at the map's `HomeSpawn_<lane>` marker, anyone else on their lane's spot on the launch pad (`PadSpawn`); `RefreshSpawn` re-reads it. The `Label_Home<lane>` marker shows the owner's name. Also the grey `TestPad` while there's no `Workspace.Map`, and the placeholder bat on every character (a `BatGrip` Motor6D the animations move, `TrailBase`/`TrailTip` for the swoosh). Sets each character's `WalkSpeed` to `World.WALK_SPEED`. Builds the retired pitching machine's pad, plate and model only if it is the default pitcher (it is not). Set the place's Max Players to 5 to match `World.LANE_COUNT`. |
| Pitchers/Fungo | The default Pitcher, mode "toss": no cooldown; `travelTime` is tap to contact (`Fungo.CONTACT_AT`). |
| Pitchers/PitchingMachine | Retired, still present: a Pitcher with mode "throw", fixed cooldown and travel time. Nothing selects it. |
| Data/Template | The save a new player starts with. ProfileStore fills missing keys from it. |
| Data/Migrations | Upgrades older saves one version at a time, on a copy first (section 5). |
| Packages/ProfileStore | ProfileStore 1.0.3, commit `45c9847`, unmodified (Apache-2.0). |

**Client: `src/client/`** (input and drawing only, no stat math)

| Module | Job |
|---|---|
| Controllers/StateController | This player's latest save from the server. Read only. `Get`, `WaitForData`, `Changed`, `Ready`. |
| Controllers/InputController | Turns a tap, left click, Space or R2 into `FungoController.Toss()`. `RevealController.OnTap` gets every tap first (placing at home). While the ball-cam is away, a tap skips the landing hold. It still holds the retired machine path (a tap hits the pitch in play when `PitcherMode` is "throw"). |
| Controllers/FungoController | `Toss()`: one tap is the toss and swing. Only on the launch pad; elsewhere it shows the "Walk to the LAUNCH pad to lob!" hint. Sends `Swing(tossId)` at the tap, turns the batter to face +Z, plays the tier's swing through SwingAnimator (or BatSwing without animations), drops the toss ball onto the moving bat, plays contact effects, the screen shake and the hit-stop, and launches the ball at `CONTACT_AT` with a trail that grows with Lob Power. The white swoosh trail is local only. Also the bat: the draw on stepping onto the pad and the stow off it, moving this player's `BatGrip` at the `Grab` / `Release` marker without waiting for BatService; a tap during the draw waits for the bat. Fires `Contact`. |
| Controllers/BallController | Draws every ball, pooled and capped (`Flight.MAX_BALLS`). Flies the arcs from `HitResult`, re-plans a predicted flight mid-air, slow motion at the end. Fires `Launched` and `Touchdown`; `WatchDistance` calls back when a ball passes a distance. `LaunchOther` flies another player's ball down their lane with no signals, one per player, outside `MAX_BALLS`. It still has the retired machine's `ShowPitch` and `Hit`. |
| Controllers/OthersController | Other players' lobs, from `OtherHit`: their toss ball from the glove hand onto the bat, the crack (from where they stand, quieter) and sparks at contact, and the flight down their lane (`BallController.LaunchOther`). One RenderStepped while a toss is in the air, none otherwise. |
| Controllers/CameraController | The ball-cam: beat, glide, follow, hold, return. Sends `Ready` when the hold is skipped or the result came too late. Fires `RevealStarted` / `RevealEnded`, `Caught` and `Receive` (the two shots a catch adds) and `Back`; `SetRevealCamera` lets the catch view set the shot. `IsActive`, `SkipReveal`. |
| Controllers/CatchController | The POV catch: the landing hold becomes a scripted shot through the creature's eyes, timed by `Formulas.catchBeats` (the server times the next ball by the same total). Rarity vignette throughout. A tap skips (`CameraController.SkipReveal`). |
| Controllers/HandController | (Nov 13: the slot row, number keys and the held model over the shoulder are gone; what you hold is the Tool on the character, the hotbar is Roblox's Backpack, see ToolService. `PlaceId()`/`HeldOrb()` read the held Tool; the launcher equips itself on the pad and ring stands; `Conceal`/`Hide` are no-ops; `Arrive(id)` equips the new creature's Tool.) The catch signal, the orb's return and the hand slots. After a catch's hold a beam in the rarity's colour rises from the landing with "CAUGHT!"; then the return shot: the orb drops into the raised glove hand, shakes, and flies into its hand slot. Hand slots (gui `Hands`): one tile for each orb not opened and each creature not placed, rim in the rarity's colour, shown only while you carry something and hidden during a lob. A slot does one thing: a tap (or its number key, 1 to 7) holds what's in it in your hand, one at a time, shown over the hand (the orb, or the creature made small); a second tap puts it away. `PlaceId()` is the held creature and `HeldOrb()` the held orb, both read by RevealController. No card, no selling here. With full hands a line says what to do and "OPEN YOUR ORBS" bobs over the Reveal Cloud while an orb is among them. `Conceal(id)` keeps a slot showing its orb while it opens; `Arrive(id)` turns it into the creature. `Arrive` also holds the new creature. |
| Controllers/RevealController | (Nov 13: the Open Orb and Fuse buttons and the E key are replaced by one native hold prompt, `CloudPrompt`, on the player.) Opening orbs and placing creatures. On the Reveal Cloud with an orb, its own "Open Orb" button at the bottom of the screen (E too; no world prompt). Each press calls `OpenOrb` and plays the scene by rarity (`RevealCloud.PACE`) inside `Modules/Cutscene`, with the reveal ladder from Epic up (tint and wind, the low camera and the signature pose; dusk and a shaft of light for a Legendary; near night, a silence and a flight lap for a Mythic). The card reads "NEW CREATURE!" or "ANOTHER ONE!" with the Stardust paid. Then the creature comes to you and `HandController.Arrive` turns its slot into it; there is no flight home. A real model plays its `Signature` or `Idle` clip (CreatureAnimator); a stand-in hops and flaps. `OnTap`: while you stand inside your own home, a tap places the creature you hold (`PlaceCreature`); nothing held, nothing placed. The Reveal Cloud opens the held orb if you hold one (`OpenOrb(id)`), else the oldest. Everyone else sees an opening from the world (`OtherReveal`): the orb, the charge, the crack, and the creature under a "<name> got a <creature>!" sign going to the opener. |
| Controllers/HomeController | Moves the creatures in every home (the models in `Workspace.Homes`), each client on its own, by movement type on fixed loops inside the fence: walkers strut a small loop with pauses, hybrids walk and now and then take off, hover and settle, fliers circle above the home, drifters drift a slow loop. A real model (attribute `Skinned`) is posed from its `CreatureAnims` data; a stand-in flaps its wing blocks. One Heartbeat; creatures within 90 studs of the camera move every frame, farther ones about seven times a second. Skips other players' creatures when the save's `settings.hideOthers` is on. |
| Controllers/HudController | The HUD (gui `Hud`): Lob Power, Stardust and Cash stacked at the bottom left, as words and numbers, counting up when they change, with a "+N" off Stardust and Cash. The Index and Shop buttons on the left and Creatures on the right (art from `Assets` when its id is set, else a navy tile with the word); they only fire `IndexPressed`, `ShopPressed`, `CreaturesPressed`. Sets `Ui.Quiet` (true during a lob's ball-cam or a cutscene), so toasts and tips wait. |
| Controllers/ShopController | The Shop menu: a Launchers shelf and an Orbs shelf, each tier with its gain and its price; any tier you can afford can be bought (`BuyUpgrade`). It opens from the HUD's Shop button and from a "Shop" prompt at the blue stall. A "New launcher: <name>!" toast with a Shop button when Cash first covers a better launcher. At your own home, an "Upgrade home" prompt buys the biggest home tier you can afford. |
| Controllers/CollectionController | The Creatures menu (the feather): every creature you have, at home or in hand, best earner first, with Lock and Sell (Sell asks "Sure?"); with a full home the lowest earners are marked. The Index (the book): a page per biome and a Hidden page; every creature shows from the start, five tiles to a row: its real model (`CreatureLook.build` in a ViewportFrame, framed to its bounding box), blacked out under a "?" until revealed, then in colour with its name and count, a star for an owned Golden and a diamond for an owned Diamond; counts for the page and the book. Pictures are built once (two a frame the first time the Index opens) and kept; the Creatures menu shows the same pictures, one per creature owned, in its layer. The Ranks menu (a button on the Creatures menu): Most Creatures and Top Cash, the top five of each and where you stand (`GetRanks`). |
| Controllers/LobRingController | Draws the Lob Rings from the `Workspace.LobRings.Lane_<n>` attributes: the orb's beat for every home, your own character's swing on your beat (SwingAnimator), "+N Lob Power" on `RingHit`, the glow and its "x2" button on your own ring (`RingTap`), a sign over each ring ("Lob Rings", the ring's name and tier, or the doubled hits left), and at your own stand an Upgrade prompt that buys the best ring you can afford (`BuyUpgrade`). One Heartbeat, only while somebody trains. |
| Controllers/TipsController | The first-session tips (`shared/Tips`), one at a time near the top of the screen, each once per save (`TipSeen`). A tap moves a tip on and still does what it does; tips wait while `Ui.Quiet()`. It watches the first catch, the first creature in hand and full hands itself; the cloud, the Index and the rings call `Show`. |
| Controllers/ProgressController | What a lob says while it flies: a readout of the distance and the Luck there; the landing's distance and "NEW RECORD!" when it beats your best; and a banner with each biome's emoji, name and Luck as the orb crosses into it, marked NEW! the first time. (Lob Power is on the HUD.) |
| Controllers/CashController | Over your own home's Collect pad: what's waiting there and the home's Cash a second (hidden while nothing waits; only you see it), and a "+$N" bursting up from the pad when you collect. (Your Cash total is on the HUD.) |
| Controllers/StreamController | On every `BallController.Launched`, asks the engine to stream in the area around the landing. |
| Controllers/PitcherController | Retired, still present: for "throw" pitchers only, draws each `Pitch` and keeps the pitch in play. |
| Modules/Ui | The building blocks every screen uses (fonts and colours from `shared/UiTheme`, no stud texture): `text`, `tile`, `button`, `corner`, `stroke`, `panel(name, title)` (a menu with a title strip and a red Close; while open, a tap outside closes it and no tap reaches the game) and `toast(text, button?, onPress?)` (top right, one at a time, waiting while `Ui.Quiet()`). |
| Modules/Cutscene | The "this is a scene" frame. `Begin()` slides black bars in, hides our HUD ScreenGuis and the world's floating signs, and turns off Roblox's player list, chat, backpack and emotes; `End()` restores what it changed. Counted, so nested scenes are safe. `Active()`. |
| Modules/Sfx | Every sound by name: `play(name, volume?, speed?)`, `loop(name, volume?)`, `id(name)`. Each name maps to a key in `shared/Assets`, with a stock clip to fall back on (or silence) while the game's own sound isn't uploaded. Respects the save's sfx setting. |
| Modules/HeadLook | Your own head follows a target (`Track(fn) -> stop`). Local only. |
| Modules/OrbLook | How a caught orb looks everywhere: `make(rank, size?)`, `color(rank)`, `shake(rank, t, strength?)`, `HAND_SIZE`, `SHOW_SIZE`. |
| Modules/SwingAnimator | The batter's animations on the local character (they replicate): stance, carry, draw and stow, one swing per Power tier (full-body and upper-body), and `OrbHold`, `OrbCatch` and `Cheer`. Published ids come from `Fungo.ANIMATIONS`; in Studio, unpublished ones load from `ReplicatedStorage.Animations`. |
| Modules/SwingData | Generated by `tools/animations/generate.py`: each swing's names, length, marker times and contact point. |
| Modules/BatSwing | The simple tweened bat swing: Fungo's fallback without animations (R6, or no ids in a live server) and the retired machine path. |
| PitcherVisuals/PitchingMachine | Retired, still present: the machine's throw flash. |

**Shared: `src/shared/`**

| Module | Job |
|---|---|
| Remotes | Every remote by name: the client↔server contract (section 4). |
| Types | `Orb`, `Creature` and `PlayerData`, the save shape (section 5). |
| HookTypes | Hook contracts: `Pitch`, `Pitcher`, `FlightSegment`, `LandingContext`, `LandingHandler`, `Catch`, `Catcher`, `BiomeConfig`. |
| Formulas | Pure math shared by server and client: Power gain; the save's upgrade tiers (`launcher`, `orb`, `ring`, `homeSlots`); `reach`, `distanceAt`, `distance`; `reachToLeave`, `ringSlow`, `ringBeat`; the biome at a distance; the swing tier; air time; `catchBeats`, `revealTime`, `receiveTime`, `returnTime`, `ballCamTime`; `handCount`, `handCap`; `creatureCash`, `sellPrice`; `luck`, `rarityWeights`. |
| Signal | Small event helper (`Connect`, `Fire`, `Wait`). |
| Assets | Every uploaded asset id by key (`Assets.id(key)`, `Assets.has(key)`). An id of 0 means not uploaded yet, and the game runs with every id at 0. Today the stock sounds and the Index and Creatures button art have ids; the game's own 23 sounds, the Shop button and the three stat icons are 0. |
| UiTheme | The UI's fonts (Kanit italic for banners and numbers, M PLUS Rounded 1c for everything read or pressed), its colours by job (Cash mint and deep green, Power sky blue, Stardust soft gold, Gold, Close red, navy tiles) and the one number format (`UiTheme.format`: 950, 1.2K, 3.7M, rounded down). |
| Tips | The six first-session tips by name: `catch`, `open`, `place`, `full`, `index`, `rings`. |
| HitZone | The hit zone on the launch strip: `halfWidth()`, `contains(pos)`, `clamp(pos)`, `lineOrigin(x)`, `onPad(pos)` (in it or within `PAD_MARGIN`). |
| HomeZone | Where each home is (`Tuning.Homes`): `floor(lane)` (the floor inside the fence), `inside(lane, pos)` (within the fence, 2 studs of slack), `clamp(lane, pos)`. |
| RingZone | Where each home's Lob Rings are (`Tuning.RingTraining`): `stand(lane)`, `centre(lane)`, `hang(lane)`, `onStand(lane, pos)`, `onAnyStand(pos)`. |
| BatPose | Where the placeholder bat sits in the hand. Shared by WorldService, BatService and BatSwing. |
| BatBack | Generated by `tools/animations/generate.py`: the bat's weld on the back (`C0`) and the draw and stow timing. |
| CreatureLook | `build(species, golden?)` returns a creature's model, per creature. If a Model named after the creature is in `ReplicatedStorage.CreatureModels`, it returns a copy of that, scaled to the creature's size, pivot at its feet, with the attribute `Skinned` (and sets the roster row's `modelReady`). Otherwise it builds the stand-in: a blocky body by rig (two feet, four feet or none) in the creature's two colours, at its size, with a gold crest from Legendary. A Golden is the same body in gold. Used by the reveal, the hand slots and the homes. |
| CreatureAnimator | Plays a creature's clips from keyframe data straight onto its skinned mesh's bones (`Bone.Transform`): `new(model, data)`, `Pose(clip, seconds, blend?)`, `Rest()`. Nothing is uploaded as an animation and nothing replicates; each client poses what it sees. |
| CreatureAnims/Griffin | Generated by `MaP/tools/creature_export.py`: the griffin's 30 bones and six clips (Idle, Walk, TakeOff, Hover, Land, Signature) as keyframe data. |
| Config/Tuning | The game's tunable numbers (section 7). |
| Config/Rarities | The six rarity tiers (Common to Mythic), each with its one colour (Uncommon is teal). |
| Config/Biomes | The six biomes in flight order, each with its emoji: Meadow, Windy Highlands, Tundra, Jungle Ruins, Coral Reef, Geyser Flats. |
| Config/Creatures | The roster: 36 creatures, six per biome, plus the four hidden ones (Cloud Puff, Orb Stag, Sky Whale, Isle Turtle). One row each: id, name, rarity, home biome, movement (`walker`, `hybrid`, `flier`), rig (`bird`, `beast`, `drifter`), size in studs, and two colours. `catchable(rank)` (never a hidden one), `get`, `name`, `withArticle`. The griffin also has `walkSpeed` 3.75 and `hover` 5. |

## 4. Client ↔ server (remotes)

The server creates everything under `ReplicatedStorage.Remotes` at startup (`Remotes.CreateAll`),
so clients never wait on a missing one.

| Direction | Name | Type | Payload and what the server checks |
|---|---|---|---|
| C → S | `Swing` | Event | `tossId` (the client's counter, only goes up). Checks: a number; the save is loaded; the batter is on the launch pad (with slack); one hit per cycle. (The retired machine sends a `pitchId`.) |
| C → S | `Ready` | Event | `hitId`: the landing hold was skipped. Checks: it is the hit the server is waiting on; the next toss never comes before the floor. |
| C → S | `TipSeen` | Event | `name`: a tip was shown. Checks: a known tip name, not already recorded. |
| C → S | `RingTap` | Event | `glowId`: your ring's glow was tapped. Checks: you are training, it is the glow shown now, and it is still up (0.3s of grace). |
| C → S | `GetData` | Function | → the caller's own save, or nil if it never loaded. |
| C → S | `OpenOrb` | Function | → `{ ok, creature?, isNew?, stardust?, err? }`. Opens the oldest orb. Checks: the save holds an orb; you stand on the Reveal Cloud; at most one a second. |
| C → S | `PlaceCreature` | Function | `(id, x, z)` → `{ ok, err? }`. Checks: three real numbers; the spot is on your own home's floor; you stand inside your home; the home has a free slot; the creature is yours and not placed. |
| C → S | `SellCreature` | Function | `(id)` → `{ ok, cash?, err? }`. Checks: the creature is yours, not locked, and has a sell price (Mythics have none). |
| C → S | `LockCreature` | Function | `(id, locked)` → `{ ok, err? }`. Checks: a number and a boolean; the creature is yours. |
| C → S | `BuyUpgrade` | Function | `(kind, tier)` → `{ ok, tier?, err? }`, kind `"launcher"`, `"orb"`, `"ring"` or `"home"`. Checks: a known kind; a whole-number tier above your own that exists; enough Cash; 0.2s since your last purchase. |
| C → S | `GetRanks` | Function | → `{ creatures = { top, rank?, value, beyond }, cash = { ... } }`: the Most Creatures and Top Cash boards and where the caller stands. Takes no arguments. |
| S → C | `Pitch` | Event | `HookTypes.Pitch`. The retired "throw" pitcher only; Fungo sends none. |
| S → C | `HitResult` | Event | `{ hitId, powerGained, pitcherBonus, segments, distance, biomeIndex, catch?, cashGained }` to the batter (`cashGained`: the starter Cash, 0 once your home earns). |
| S → C | `DataChanged` | Event | `{ [topLevelKey]: newValue }` for keys changed since the last frame, to the save's owner. |
| S → C | `RingHit` | Event | `{ lane, player, power, doubled }` a hit at a home's Lob Rings popped, to everyone. |
| S → C | `OtherReveal` | Event | `{ player, rank, species }` someone opened an orb, to everyone else. |
| S → C | `OtherHit` | Event | `{ player, hitId, tier, segments, distance }` another player's lob, to everyone but the batter. |

Rules: the client never sends a number that becomes a stat. The two numbers it does send that are
kept, a creature's `x` and `z`, are checked against the caller's own home and rounded. Every
argument is type-checked. Every remote acts only on the caller's own save. There are no
server → client RemoteFunctions.

## 5. Player save (`src/shared/Types.luau`)

Save version 5.

```lua
{
  version = 5,
  power = 0,
  highestBiome = 1,       -- furthest biome reached (Config/Biomes index)
  pitcher = "fungo",      -- active Pitcher id (server/Pitchers)
  trainLevel = 1, trainXp = 0,  -- left from the retired Lift machine; nothing reads or writes them
  orbag = {},             -- unopened orbs { id, rarity, rank, biomeIndex, caughtAt, odds?, pity? }, oldest first
  nextOrbId = 1,          -- the next orb's id (never reused)
  creatures = {},         -- { id, species, rarity, rank, biomeIndex, golden?, locked?, x?, z? }: x/z once placed at home
  launcher = 1, orb = 1, ring = 1, homeTier = 1,  -- upgrade tiers (Tuning.Launchers, Orbs, Rings, HomeTiers)
  stardust = 0,           -- paid by opening orbs; nothing spends it yet
  index = {},             -- [species id] = how many ever revealed ("<id>:golden" for a Golden); only grows
  tips = {},              -- [tip name] = true once shown
  funnel = {},            -- [step name] = true once sent to analytics
  week = { key = "", best = 0 },  -- this week's longest lob, for the weekly board
  mythicDry = 0,          -- catches since the last Mythic
  cash = 0,               -- Cash in hand
  homeCash = 0,           -- Cash the home earned, waiting at its Collect pad
  settings = { music = true, sfx = true, lowGraphics = false, hideOthers = false },
  lifetime = { swings = 0, bestDistance = 0, catches = 0, cashEarned = 0, homeCashEarned = 0, luckiest = 0 },   -- never reset
  firstJoin = 0, lastJoin = 0,
  lastOnline = 0,         -- os.time() at the last save or leave
}
```

- An orb holds a rarity, not a creature. `odds` is the X of the catch's "1 in X" when it was above
  1; `pity` marks a Mythic-pity orb. A creature's `id` is its orb's id, so it keeps its hand slot.
- **v1 → v2** wiped the first test saves (there were no live players).
- **v2 → v3** moved `pitcher` from "pitching_machine" to "fungo".
- **v3 → v4** removes every key from the earlier game (the list is in `Migrations.luau`) and resets
  `highestBiome`, because the biomes changed.
- **v4 → v5 (Nov 10)** gives every creature without a `species` one of its own rarity, picked by
  its id (`Creatures.catchable(rank)[id % #pool + 1]`, so the same save always gets the same
  ones), and builds `index` from the creatures the save holds. The other new keys (the upgrade
  tiers, `stardust`, `tips`, `funnel`, `week`, `mythicDry`, `settings.hideOthers`,
  `lifetime.luckiest`) are filled in from the Template.
- **To change the shape:** bump `Migrations.CURRENT_VERSION`, add `Steps[old]`, and update
  `Template` and `Types`. A new key with a simple default needs no step: the Template fills it in.
  ProfileStore only adds missing keys, so removing one needs a step.
- There are no Robux fields.

## 6. Hooks

All types are in [HookTypes.luau](../src/shared/HookTypes.luau).

- **Pitcher slot.** `PitchService.SetPitcher(player, pitcher)` swaps the active `Pitcher` (mode,
  cooldown, travel time, optional Power bonus). "toss" means the tap starts each cycle. Fungo is
  the only pitcher in use; the "throw" mode and its files are the retired pitching machine's.
- **On-land handlers.** `LandingService.AddHandler(fn)` registers a `LandingHandler`. After the hit
  lands, each one sees the landing and may return one more `FlightSegment` (a bounce that pushes
  the ball further). The client gets every segment and flies them in order. Handlers must not
  yield. None is registered today.
- **Catch phase.** `LandingService.SetCatcher(fn)` sets one `Catcher`. It runs once, on the
  **final** landing after every handler, so a push changes which biome the catch comes from. Its
  result goes to the client as `HitResult.catch`. `Formulas.revealTime(catch)` gives the hold a
  catch needs (the POV's whole timeline) and `Formulas.receiveTime(catch)` the two shots after it.
  CatchService registers it.
- **Server signals.** `DataService.Loaded (player, data)` and `DataService.Changed (player, key,
  value)`; `LandingService.Landed (ctx)`. `FunnelService.Step`, `LeaderboardService.ReportLob`
  and `ReportCatch` are the calls other services make when something worth counting happens.
- **Client hooks.** `FungoController.Contact` (bat on ball), `BallController.Launched`,
  `Touchdown` and `WatchDistance` (biome crossings), `CameraController.RevealStarted`,
  `RevealEnded`, `Caught`, `Receive`, `Back` and `SetRevealCamera` (the landing hold's shot),
  `HudController.IndexPressed`, `ShopPressed` and `CreaturesPressed`, `HandController.PlaceChanged`,
  `TipsController.Show(name)` and `Ui.Quiet()`. These are the places for visual effects and
  menus. The server has already decided the result.

## 7. Tuning

The game's numbers live in [Config/Tuning.luau](../src/shared/Config/Tuning.luau). A few
positions and rates are still local constants in their own modules (the blue stall's position in
ShopController, the leaderboard's refresh and write gaps, UpgradeService's purchase gap,
SwingService's pad slack, HomeZone's slack, HomeController's distances).

| Section | What |
|---|---|
| `Data` | Autosave period, load timeout, how long before a failed load kicks. |
| `Pitch` | Default pitcher, toss grace and hold, the retired machine's timing. |
| `Power` | `PER_HIT` = 1, before multipliers. |
| `Reach` | `BIOMES` = 0; 8; 60; 370; 4,000; 13,500 (the Power that lands at each biome's start) and `CLIFF` = 36,000 (Nov 13, rescaled to Power). |
| `BiomeStarts`, `LANE_END` | Each biome's floor edge on the island map, in studs from the hit line, at the map's 1.25x scale; the closing cliff at 2,277. |
| `Launchers` | Eight tiers, looks only (Nov 12, built Nov 13): Spikeheart 0; Bloombat 300; Curseblade 7,000; Icespire 84,000; Tidepike 2.4M; Emberclub 7.6M; Stormclub 16M; Starcore 40M (placeholder) Cash. `LauncherLook.KEYS` maps a tier to its model. |
| `Orbs` | Six tiers, the multiplier on Luck: x1, 1.15, 1.3, 1.5, 1.75, 2 for 0; 2,500; 60,000; 530,000; 4.4M; 18M Cash. Placeholder names (Plain to Star Orb). |
| `Rings` | Six tiers, Lob Power a hit: 1, 2, 3, 5, 8, 13 for 0; 9,500; 122,000; 2.7M; 11M; 29M Cash (Nov 13) (Leafy, Fluffy, Splashy, Whirly, Sparkly, Starry Ring). |
| `HomeTiers` | Six tiers, creature slots: 10 to 15 for 0; 10,000; 150,000; 2.6M; 8.5M; 18M Cash. |
| `Stardust` | Paid per orb opened, by rank: 2, 5, 15, 40, 120, 400. |
| `World` | Lanes and homes (5, 15.2 studs apart, so the zone is 76 wide), strike height, the hit zone (the hub's launch zone, Z 3 to 16.5, whose front edge is the hit line) and `PAD_MARGIN` (2: how far off the zone a tap still lobs, and where the bat comes out). `WALK_SPEED` 22 (Roblox's default 16). |
| `RingTraining` | `BEAT` 2s a hit, `SLOW` 0.25 (a quarter speed past the farthest biome), the beat's choreography (ride, serve, hang, contact, the pop at 1.5s), the glow (every 20 to 35s, waits 6s, doubles 5 hits), and where each home's stand and ring are (the stand 40 studs from the home's left edge at z -93.75, the ring 16 studs farther along +X, its centre 4.5 up, radius 3.4, a 3.5-stud zone). |
| `Flight` | Air time, arc height (an eighth of the distance, up to 120 studs), linger time, trail, ball cap. Client visuals only. |
| `Camera` | Ball-cam framing, slow motion, return and cut. The server times the cycle from these. |
| `Swing` | The simple bat swing's timing. |
| `Fungo` | Contact time, camera beat and glide, animation ids, and the five Power tiers' look and sound (from 0, 50, 500, 5,000 and 36,000 Lob Power). |
| `Catch` | Every landing catches; the first catch on lob 2, rarity weights 66.5 / 27.7 / 4 / 1.6 / 0.2 / 0.02 (Nov 13), Luck multiplying Rare and up, `LUCK_PER_STUD` 7 / 2,277 with `LUCK_CAP` 8, `MYTHIC_PITY` 1,050, `BIOME_LEAN` 0.5 (half of all orbs open as their landing biome's own), the full POV from Rare. |
| `Hands` | (Nov 13) 9 to start and at most (the launcher plus 9 fills the 10-slot PC hotbar); `HELD_MAX` 7.5 studs, the biggest a held creature shows. Orbs not opened plus creatures not placed fill them. |
| `Prompts` | (Nov 13) Hold times of the native prompts: open 0.8s, fuse 1.0s, upgrade 0.7s, stall 0.4s. |
| `Orbag` | The orb's return (the name is the retired Orbag's): the signal 0.9s, the return shot 1.3s, and their parts. |
| `RevealCloud` | The cloud's middle and radius (26 studs), the scene's pace for three rarity groups, the card time (1.8s), at most one orb opened a second. |
| `Homes` | The five homes' floors (home n is lane n's: left edges from x -186, 80 apart, 52 wide, front fence at z -101, 40 deep), creatures 3 studs inside the fence. |
| `Cash` | Cash a second by rarity (1, 3, 10, 35, 120, 400), `GOLDEN` x4, 2 hours offline, 5 starter Cash a lob, a sale pays 120 seconds, Mythics can't be sold, the Collect pad's place and radius. |
| `Reveal` | The landing hold: `EMPTY` 1s for a landing that can't catch (full hands, the first lob), the POV catch's pace (`LOOK`), 0.3s floor when skipped. `CATCH` and `FULL` are older fixed lengths that nothing reads now. |

Where the biomes start (from the hit line, Z 16.5), the reach that lands there, and the Luck at
that distance with the starting orb:

| Biome | Starts at | Reach | Luck |
|---|---|---|---|
| Meadow | 0 | 0 | x1.00 |
| Windy Highlands | 190 | 8 | x1.58 |
| Tundra | 440 | 60 | x2.35 |
| Jungle Ruins | 752 | 370 | x3.31 |
| Coral Reef | 1,127 | 4,000 | x4.46 |
| Geyser Flats | 1,596 | 13,500 | x5.91 |
| Closing cliff (lane end) | 2,277 | 36,000 | x8.00 |

With Lob Power only from lobs, the reach is the number of lobs, so the first lob lands 23 studs out
and lob 8 reaches the Windy Highlands.

The numbers in `World`, `BiomeStarts`, `LANE_END`, `Homes` and `RingTraining` must match the map.
If the map's scale changes, they all change with it ([MaP/EXPORT_SPEC.md](../MaP/EXPORT_SPEC.md)).

## 8. Batter animations

`tools/animations/generate.py` writes them. Don't edit the `.rbxmx` files by hand.

- **How they're made.** Each pose is a few readable numbers (hands, bat direction, feet, hips,
  where the head looks) in the batter's own frame. The script solves the joints and bakes every
  swing at 30 frames a second, so hands stay on the bat and feet stay planted. It reads
  `Fungo.CONTACT_AT` and each tier's `hitStop` and `tossHeight` from Tuning, so the `Contact`
  marker always sits at `CONTACT_AT - hitStop`.
- **Markers.** `Release` (the toss), `Contact`, `Finish`, `SwooshOn` and `SwooshOff`.
- **What it writes.** 17 animations: `FungoStance`, `FungoCarry`, `FungoDraw`, `FungoStow`, five full swings
  (`FungoSwingPop`, `Solid`, `Crush`, `Blast`, `Launch`), five upper-body swings
  (`FungoSwingUpperPop` … `FungoSwingUpperLaunch`, the same timeline with the hips facing forward,
  played over the walk), and `OrbHold`, `OrbCatch` and `Cheer`. It also writes `src/client/Modules/SwingData.luau` and `src/shared/BatBack.luau` (the bat's place on the back, solved from the draw's reach pose so the hand meets the handle).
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
| Server owns stats | Only Services write the save, through `DataService.Update`. The client sends ids, a tip name, a spot in its own home and an upgrade's kind and tier; every argument is checked (section 4) and every amount is decided on the server. |
| Every tap succeeds | A lob from the launch pad always hits; the server only refuses repeats inside one cycle and lobs from off the pad. Full hands stop the catch, never the lob. A missed ring glow costs nothing. |
| Mobile-first | One ball part with a short trail, pooled and capped at 6. The swoosh trail is local only and shorter on low graphics; contact effects are halved on low graphics. Home creatures move every frame only near the camera. The Lob Rings draw on one Heartbeat, only while somebody trains. Lanes are a few hidden parts. |
| Money | Nothing is sold for Robux: the code has no products, passes or purchases. Every upgrade is bought with Cash. |
| Odds first | Nothing random is paid for yet. The server rolls rarity with `Formulas.rarityWeights`; an odds screen must show those same numbers. |
| Safe at home | No trading, and every remote acts only on the caller's own save. A creature leaves a save only through its owner's `SellCreature`, and a locked one can't be sold. Placing needs the owner standing in their own home. |
| Homes and Cash | Cash a second, the Collect pad, 2 hours of offline earning and the starter Cash are in CashService. A full home blocks nothing: placing is refused, the Creatures menu marks the lowest earners, and nothing is sold for the player. |
| No Lob button, UI rules | Tapping anywhere lobs (InputController). Fonts, colours and the number format come from `shared/UiTheme`; `Modules/Ui` has no stud texture (`Modules/StudUI` is gone). |
| The map comes from Blender | WorldService builds no map geometry. It only adds the `TestPad` placeholder while `Workspace.Map` is missing. |
| Original assets | The animations are generated in this repo. Sounds are stock Roblox clips until the 23 made for the game are uploaded (`shared/Assets`). No MLB names or logos. |
| Pacing | The first tap lobs as soon as the save loads, on the launch pad, where a new player spawns. Lob 10 reaches the Windy Highlands (section 7). Re-measure after any change to Reach, Flight, Camera, Fungo, Reveal or the map's `BiomeStarts`. |

## 10. Planned (not built)

- **Fusing and Goldens.** There is no fuse remote, service or screen. The data is ready for a
  Golden (`creature.golden`, `Cash.GOLDEN`, the `"<id>:golden"` Index key, the gold look in
  CreatureLook, "Golden found" on the Index card), but nothing makes one. The four hidden
  creatures are in the roster and can't be obtained yet. Fuse isn't on the hand slot's card.
- **The trail shelf and looks.** Stardust is paid and shown, and nothing spends it. The only trail
  is the base one that grows with Lob Power. No charge, no aura.
- **Lob abilities** (Burst, Bounce, Corkscrew, Split, Giant). No on-land handler is registered.
- **Monetization.** No passes, boosts, products, Auto-Swing or offers. `Formulas.handCap` returns
  `Hands.START` for everyone until a pass exists.
- **Limited pets, the Limited Orb and gifting.**
- **The sky event.**
- **Music.** The save has `settings.music`; nothing plays music.
- **A settings menu.** `settings.sfx`, `lowGraphics` and `hideOthers` are read by the client, but
  no screen or remote changes them.
- **Real creature models.** The code shows a real model for any creature that has a Model of its
  name in `ReplicatedStorage.CreatureModels`, and animates it if `shared/CreatureAnims/<Name>`
  exists. Only the griffin has been through the pipeline (its FBX and its animation data are in
  the repo); the other 39 creatures show stand-ins. The signature pose of a stand-in is a
  placeholder.
- **Home upgrades change only the slot count.** The home's width and its fence look don't change
  in code.
- **Orb looks.** An orb tier changes the multiplier only; the names are placeholders.
- **Uploads.** The game's own 23 sounds, the Shop button art and the three stat icons have id 0
  in `shared/Assets`; `OrbHold`, `OrbCatch` and `Cheer` have no published id in
  `Fungo.ANIMATIONS`, so they play only in Studio.
- **Code due for removal.** The retired pitching machine is still present: `server/Pitchers/
  PitchingMachine`, the "throw" mode in PitchService and `HookTypes`, `PitcherController`,
  `PitcherVisuals/PitchingMachine`, the machine path in InputController, BallController and
  WorldService, the `Pitch` remote and `Tuning.Pitch`'s machine numbers. The save still carries
  `trainLevel` and `trainXp` from the Lift machine (removing them needs a migration step), and
  `Tuning.Reveal.CATCH` and `FULL` are unused.

## 11. Parked ideas (not in the main loop)

Ideas that add skill or a way to fail stay here until they fit the guardrails in
[CLAUDE.md](../CLAUDE.md). Nothing here may change main progression.

- **Training Area: optional skill mini-game, no effect on main progression.** A separate cage
  with timed swings: Perfect / Good / early / late windows, one swing per pitch, and a
  lag-tolerant server check of the tap time. It was built and then reverted from the main loop
  (commit `12825eb`, reverted in "Revert timing, add guardrails") because it broke guardrails 1,
  2, 3 and 6. If it returns, its rewards must be cosmetic or separate from Power, distance and
  catches.
