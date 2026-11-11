# Import queue

Assets for the developer to upload to the **team's Roblox group** (not a personal account). After uploading, write the asset ID in the last column; the loop copies it into `Assets.luau`.

| Done | File | Asset type | Key in `Assets.luau` | Asset ID |
| --- | --- | --- | --- | --- |
| [ ] | `assets/ui/old/CreaturesButton_nostuds.png` | Image | `Ui.Button.Creatures` (replaces the studded feather) | |
| [ ] | `MaP/creatures/export/Griffin.fbx` (3D Importer; steps in `loop/REVIEW/creatures/Griffin/IMPORT.md`) | Model (skinned mesh) | none: it goes into `ReplicatedStorage.CreatureModels.Griffin` | n/a |
| [ ] | `assets/forge/sfx/LobContact.mp3` | Audio | `Sfx.Lob.Contact` (the bat on the orb) | |
| [ ] | `assets/forge/sfx/LobWhoosh.mp3` | Audio | `Sfx.Lob.Whoosh` (the swing) | |
| [ ] | `assets/forge/sfx/LobBoom.mp3` | Audio | `Sfx.Lob.Boom` (under the big swing tiers) | |
| [ ] | `assets/forge/sfx/OrbFlight.mp3` | Audio | `Sfx.Orb.Flight` (the orb in the air (loop; not wired yet)) | |
| [ ] | `assets/forge/sfx/OrbLand.mp3` | Audio | `Sfx.Orb.Land` (a landing (not wired yet)) | |
| [ ] | `assets/forge/sfx/BiomeCross.mp3` | Audio | `Sfx.Biome.Cross` (crossing into a biome) | |
| [ ] | `assets/forge/sfx/CatchAmbience.mp3` | Audio | `Sfx.Catch.Ambience` (the catch POV (loop; not wired yet)) | |
| [ ] | `assets/forge/sfx/CatchFlash.mp3` | Audio | `Sfx.Catch.Flash` (the bang in the catch POV) | |
| [ ] | `assets/forge/sfx/ReturnZip.mp3` | Audio | `Sfx.Return.Zip` (the orb streaking back) | |
| [ ] | `assets/forge/sfx/ReturnCatch.mp3` | Audio | `Sfx.Return.Catch` (the orb in your hand) | |
| [ ] | `assets/forge/sfx/RevealCharge.mp3` | Audio | `Sfx.Reveal.Charge` (the charge (loop)) | |
| [ ] | `assets/forge/sfx/RevealCrack.mp3` | Audio | `Sfx.Reveal.Crack` (the crack) | |
| [ ] | `assets/forge/sfx/RevealPop.mp3` | Audio | `Sfx.Reveal.Pop` (the creature pops out) | |
| [ ] | `assets/forge/sfx/RevealSting.mp3` | Audio | `Sfx.Reveal.Sting` (NEW CREATURE!) | |
| [ ] | `assets/forge/sfx/HomePlace.mp3` | Audio | `Sfx.Home.Place` (placing a creature) | |
| [ ] | `assets/forge/sfx/CashCollect.mp3` | Audio | `Sfx.Cash.Collect` (the Collect pad) | |
| [ ] | `assets/forge/sfx/ShopBuy.mp3` | Audio | `Sfx.Shop.Buy` (an upgrade bought) | |
| [ ] | `assets/forge/sfx/UiToast.mp3` | Audio | `Sfx.Ui.Toast` (a toast) | |
| [ ] | `assets/forge/sfx/UiOpen.mp3` | Audio | `Sfx.Ui.Open` (a menu opens) | |
| [ ] | `assets/forge/sfx/UiClose.mp3` | Audio | `Sfx.Ui.Close` (a menu closes) | |
| [ ] | `assets/forge/sfx/UiClick.mp3` | Audio | `Sfx.Ui.Click` (a button) | |
| [ ] | `assets/forge/sfx/RingPop.mp3` | Audio | `Sfx.Ring.Pop` (a Lob Ring hit pops) | |
| [ ] | `assets/forge/sfx/HandsFull.mp3` | Audio | `Sfx.Hands.Full` (hands full) | |

The 23 sounds are first candidates, one each, and nobody has listened to them yet (the loop can't hear). Play each before uploading; tell the loop which to redo and it will make up to two more candidates.
| [ ] | `assets/forge/ui/ShopButton_<your pick>.png` | Image | `Ui.Button.Shop` | |
| [ ] | `assets/forge/ui/IconPower_<your pick>.png` | Image | `Ui.Icon.Power` | |
| [ ] | `assets/forge/ui/IconStardust_<your pick>.png` | Image | `Ui.Icon.Stardust` | |
| [ ] | `assets/forge/ui/IconCash_<your pick>.png` | Image | `Ui.Icon.Cash` | |
| [ ] | `assets/forge/ui2/IconIndex_<your pick>.png` | Image | `Ui.Button.Index2` | |
| [ ] | `assets/forge/ui2/IconShop_<your pick>.png` | Image | `Ui.Button.Shop2` | |
| [ ] | `assets/forge/ui2/IconCreatures_<your pick>.png` | Image | `Ui.Button.Creatures2` | |
| [ ] | `assets/forge/ui2/IconSettings_<your pick>.png` | Image | `Ui.Button.Settings2` | |

The four rows above replace the earlier Shop button and Creatures button rows (the bright first-pass art is no longer used). Hold the three stat-icon rows too: the loop suggests redoing those quieter.


## UI pictures, the bold look (Nov 10, approved)

These replace every UI image row above (those are no longer used by the game). The frames, bars and buttons are drawn by the game, so only these 11 pictures need uploading. Until an ID is in, the game shows a name or a coloured dot in its place.

| Done | File | Asset type | Key in `Assets.luau` | Asset ID |
| --- | --- | --- | --- | --- |
| [x] | `assets/ui_final/Index.png` | Image | `Ui.Button.Index3` | 85505858868828 |
| [x] | `assets/ui_final/Shop.png` | Image | `Ui.Button.Shop3` | 85922423398915 |
| [x] | `assets/ui_final/Creatures.png` | Image | `Ui.Button.Creatures3` | 92698925842427 |
| [x] | `assets/ui_final/Settings.png` | Image | `Ui.Button.Settings3` | 85147776107835 |
| [x] | `assets/ui_final/Power.png` | Image | `Ui.Icon.Power2` | 121310333266436 |
| [x] | `assets/ui_final/Stardust.png` | Image | `Ui.Icon.Stardust2` | 87007093397768 |
| [x] | `assets/ui_final/Cash.png` | Image | `Ui.Icon.Cash2` | 110889314527263 |
| [x] | `assets/ui_final/Lock.png` | Image | `Ui.Icon.Lock` | 107472710293908 |
| [x] | `assets/ui_final/Unlock.png` | Image | `Ui.Icon.Unlock` | 133198010389189 |
| [x] | `assets/ui_final/Volume.png` | Image | `Ui.Icon.Volume` | 108755335117515 |
| [x] | `assets/ui_final/Music.png` | Image | `Ui.Icon.Music` | 125874014431493 |

The Robux shop's item pictures (the shop works without them; each card just has no picture):

| Done | File | Asset type | Key in `Assets.luau` | Asset ID |
| --- | --- | --- | --- | --- |
| [x] | `assets/ui_final/PassCash.png` | Image | `Ui.Shop.PassCash` | 114033616879512 |
| [x] | `assets/ui_final/PassLuck.png` | Image | `Ui.Shop.PassLuck` | 135020497247121 |
| [ ] | `assets/ui_final/PassAuto.png` | Image | `Ui.Shop.PassAuto` | |
| [x] | `assets/ui_final/Cash1.png` | Image | `Ui.Shop.Cash1` | 95564654251811 |
| [x] | `assets/ui_final/Cash2.png` | Image | `Ui.Shop.Cash2` | 140044621383162 |
| [x] | `assets/ui_final/Cash3.png` | Image | `Ui.Shop.Cash3` | 104713968040155 |
| [x] | `assets/ui_final/Cash4.png` | Image | `Ui.Shop.Cash4` | 82830233357713 |
| [x] | `assets/ui_final/Dust1.png` | Image | `Ui.Shop.Dust1` | 127334203941026 |
| [x] | `assets/ui_final/Dust2.png` | Image | `Ui.Shop.Dust2` | 121193439036308 |
| [x] | `assets/ui_final/Dust3.png` | Image | `Ui.Shop.Dust3` | 99682326223787 |

The Index's biome pictures:

| Done | File | Asset type | Key in `Assets.luau` | Asset ID |
| --- | --- | --- | --- | --- |
| [x] | `assets/ui_final/BiomeMeadow.png` | Image | `Ui.Biome.meadow` | 103040890476681 |
| [x] | `assets/ui_final/BiomeHighlands.png` | Image | `Ui.Biome.windy_highlands` | 106964274082094 |
| [x] | `assets/ui_final/BiomeTundra.png` | Image | `Ui.Biome.tundra` | 107418801156367 |
| [x] | `assets/ui_final/BiomeJungle.png` | Image | `Ui.Biome.jungle_ruins` | 100734621745030 |


Approved Nov 11 (option 1 of each): the last three biome pictures and the blue stall's six plain orbs.

| Done | File | Asset type | Key in `Assets.luau` | Asset ID |
| --- | --- | --- | --- | --- |
| [x] | `assets/ui_final/BiomeCoral.png` | Image | `Ui.Biome.coral_reef` | 135253262614607 |
| [x] | `assets/ui_final/BiomeGeyser.png` | Image | `Ui.Biome.geyser_flats` | 112018375375741 |
| [x] | `assets/ui_final/BiomeHidden.png` | Image | `Ui.Biome.hidden` | 101335650714478 |
| [x] | `assets/ui_final/Orb1.png` | Image | `Ui.Orb.1` | 89029245650149 |
| [x] | `assets/ui_final/Orb2.png` | Image | `Ui.Orb.2` | 133943877215279 |
| [x] | `assets/ui_final/Orb3.png` | Image | `Ui.Orb.3` | 92756688936457 |
| [x] | `assets/ui_final/Orb4.png` | Image | `Ui.Orb.4` | 135914865268368 |
| [x] | `assets/ui_final/Orb5.png` | Image | `Ui.Orb.5` | 91903828651068 |
| [x] | `assets/ui_final/Orb6.png` | Image | `Ui.Orb.6` | 92850756226577 |
