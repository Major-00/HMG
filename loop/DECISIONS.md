# Decisions

Every default the loop assumed. Each stays **assumed** until the developer confirms or changes it; then it is marked **confirmed** or **changed** with the date.

## Defaults from LOOP.md section 6 (the Math model's Nov 9 retune)

| # | Default | Status |
| --- | --- | --- |
| D1 | Catch chance 25% a lob, pity after 8 misses, first catch guaranteed on lob 2 | assumed |
| D2 | Rarity weights Common → Mythic: 60, 25, 10, 4, 0.5, 0.05. Luck multiplies Rare and up: Luck = min(1 + distance × 7/2,277, 8) × orb tier × pass | assumed |
| D3 | Reach to land at each biome, Meadow → Geyser Flats: 0; 10; 102; 700; 12,500; 55,500. The closing cliff at 182,000. Reach = Power × launcher multiplier | assumed |
| D4 | Swing tiers at 50, 500, 5,000 and 45,000 Power | assumed |
| D5 | Launchers ×1, 1.25, 1.6, 2, 2.5, 3.2, 4 for 0; 300; 7,000; 85,000; 2.6M; 9.3M; 25M Cash | assumed |
| D6 | Orbs ×1, 1.15, 1.3, 1.5, 1.75, 2 Luck for 0; 2,500; 60,000; 530,000; 4.4M; 18M Cash | assumed |
| D7 | Lob Rings +1, +2, +3, +5, +8, +13 a hit, 30 hits a minute, for 0; 2,500; 38,000; 345,000; 3.7M; 16M Cash. A quarter speed past the farthest biome reached | assumed |
| D8 | Home 10 → 15 slots for 0; 10,000; 150,000; 2.6M; 8.5M; 18M Cash | assumed |
| D9 | Cash a second by rarity: 1, 3, 10, 35, 120, 400. Golden ×4. Starter Cash 5 a lob until the first creature earns. 2 hours offline | assumed |
| D10 | Stardust an orb by rarity: 2, 5, 15, 40, 120, 400. Look prices: 50; 200; 700; 2,500; 8,000; 25,000 | assumed |
| D11 | Hidden chance a trio: Cloud Puff 1 in 50, Orb Stag 1 in 25, Sky Whale 1 in 12 with a pity after 15 Legendary trios. A Mythic you don't own is guaranteed after 700 catches | assumed |
| D12 | Paid: Lucky pass ×2 Luck, ×2 Cash pass, More Hand Slots to 7 | assumed |
| D13 | Creature sizes as in the launch roster table (Implementations) | assumed |
| D14 | Orb flight height capped at 80 studs, an eighth of the hit's distance | assumed |
| D15 | Stardust keeps its working name | assumed |
| D16 | Login streak, timed gifts and free-gift timers are not built | assumed |
| D17 | Fusing, Stardust's shelf, the trail shelf and lob abilities come in M3, after the playtest build. Stardust is still paid out on every open from M1 | assumed |

## Conflicts found in the plan (the loop's pick, for the developer to confirm)

| # | Conflict | The loop uses | Status |
| --- | --- | --- | --- |
| C1 | Sky Whale chance: Implementations and CLAUDE.md say 1 in 10 and no pity; the Math model says 1 in 12 with a pity after 15 Legendary trios | The Math numbers (LOOP.md section 6) | assumed |
| C2 | Lane length: CLAUDE.md and the Luck formula say 2,277 studs past the hit line; Design and Implementations say 2,294 | 2,277, the code's measure from the hit line | assumed |
| C3 | Stardust icon: Implementations says a cyan or white sparkle; Design says soft gold, one star with two small ones | Design (it wins for anything visual) | assumed |
| C4 | Passes: Implementations' Monetization table lists a 2x Power pass; the money rule says Power is never sold | No 2x Power pass is built | assumed |
| C5 | Isle Turtle size: one line in Implementations says 225 studs; the roster table and the Nov 10 ladder say 6×, 30 studs | 30 studs | assumed |
| C6 | Design's Homes row still says creatures bigger than a home stand behind the hub wall; Nov 10 cut that | Every creature fits inside its home | assumed |
| C7 | LOOP.md says the griffin's rig is next; the file already holds a 30-bone rig and six animations (Idle, Walk, TakeOff, Hover, Land, Signature) | The griffin's next step is the export into the game | assumed |
| C8 | Metrics table lists login streak and timed gifts as D1 levers; LOOP.md section 6 says they are not built | Not built | assumed |

## Working assumptions made by the loop

| # | Assumption | Status |
| --- | --- | --- |
| W1 | Play tests in Studio use Studio's own save store (`PlayerData_Studio_v4`), separate from live saves. The loop tests on the developer's Studio save and never wipes it | assumed |
| W2 | Which creature an orb holds is rolled when it opens, not when it is caught, and every creature of the orb's rarity is equally likely whatever biome it landed in (the Math model's assumption; a home biome is a theme, not a lock). Rolling at the opening also means nothing a client can read gives the creature away early | assumed |
| W3 | Launcher and orb tiers need names for the shop, and the plan has none. Placeholders: Twig, Oak, Stone, Frost, Coral, Ember, Sky Launcher; Plain, Bright, Lucky, Charmed, Wonder, Star Orb | assumed |
| W4 | Distance between two biome starts is a straight line in reach (the Math model's formula), so the very first lob lands 19 studs out and lob 10 reaches the Windy Highlands | assumed |
| W5 | Each creature has a two-colour palette in the roster table for its stand-in and its reveal burst. The loop picked them from the real animal; the real models replace them | assumed |
| W6 | Rigs by creature: the six drifters as listed in the plan; beasts are the Pegasus, Bloom Dragon, Griffin, Frost Dragon, Ruin Gargoyle, Magma Dragon and Orb Stag; every other creature, the Ice Wyvern and Cockatrice included, is a bird (two legs) | assumed |
| W7 | Existing Studio test saves: each old creature (a rarity only) becomes a creature of that rarity, and the Index starts from what the save holds | assumed |
| W8 | The server doesn't check where you stand when you buy an upgrade (the stall, the rings and the home each open their own menu on the client). Buying from elsewhere gains nothing, so the check would only add ways to fail | assumed |
| W9 | Lob Rings details the plan leaves open: you leave by walking or jumping off the stand (no seat); a quarter speed means a hit every 8 seconds; the glow comes every 20 to 35 seconds, waits 6 seconds and doubles 5 hits; the Upgrade prompt buys the best ring you can afford in one press | assumed |
| W10 | Meshy: "yes proceed" (Nov 10) is read as yes to generating creature designs through the Blender add-on, at most 3 candidates a creature, each batch shown for a pick (G1) | assumed |
| W11 | Leaderboards: the weekly board resets with the Saturday update (16:00 UTC); the countdown runs to the same moment; a catch's "1 in X" is its rarity's share of the roll at that distance with that orb; the wall shows a top 3 so the text stays readable | assumed |
| W12 | Creature animation uses the no-upload route (keyframe data played on `Bone.Transform` by each client), as LOOP.md prefers. It still has to be judged on a phone with the real griffin; the fallback is the Animation Editor route | assumed |
| W13 | The quiet UI (Nov 10, after the developer found the first pass too bright, distracting and incoherent): one navy surface, off-white type, one sky-blue accent, job colours only as small marks, green only for "you can buy this now". Design's "Cash is green, Power sky blue, Stardust soft gold" is kept as the colour of each stat's mark, not of its text. Design's "illustrated buttons, not flat" is not met yet: the menus are flat code-drawn tiles until the picked art is uploaded | assumed |
| W14 | The bold, matched UI (Nov 10, replaces W13's look after the developer called the quiet restyle bland and chose "bold and colourful, but matched"): glossy royal-blue panels with a thick navy outline, sky-blue title bar, red close, green for "buy now", yellow for the selected tab and the volume level, every piece generated from one reference (the basket tile). Judged from still mock-ups first (`loop/REVIEW/ui_bold`), nothing uploaded and nothing wired until the developer picks. W13's behaviour (one menu at a time, hover and press, Escape closes, the Settings menu) stays | waiting on the developer |
| W15 | Decided by the developer, Nov 10 (after two reference recordings): (1) hand slots do one thing, tap or number key holds the item in your hand, one at a time; no Place/Sell card; the place you stand does the rest. (2) Selling only in the Creatures menu, which also has Pick up; no sell stall. (3) The HUD Shop button is the Robux shop only; the Cash shop is at the blue stall (the HUD button still opens the Cash shop in code until the Robux shop is built). (4) The Index is one scroll of biome blocks, no tabs (mock-up only so far). (5) +5% creature Cash for each finished biome page: approved and built | decided |
| W16 | UI look, fourth pass (Nov 10, mock-up only; replaces W14's glossy blue panels after the developer asked for the look of the two reference games and new icons): frames are code-drawn shapes (near-black navy body, one coloured title bar per menu with a diagonal sheen: gold Shop, green Shop Stall, blue Index, violet Creatures, slate Settings; flat two-tone buttons with a dark lip; striped rarity tiles with a light inner rim), so nothing of the frame needs uploading; generated art is spent on icons and item pictures only (`assets/forge/ui4`). Stats are an icon and a big number, no plate | waiting on the developer |

- **W17 (Nov 10).** The bold UI look is approved and wired in: `UiTheme` (dark frames, a title-bar colour per menu), `Modules/Ui` (bubbly buttons, switches, slider, blurred world behind menus), `HudController` (plateless stats, picture buttons). Index icon = book option 3, Shop icon = red basket option 3 (`assets/forge/ui8/Hud_3.png`; the developer asked for red here, an exception to "red is for Close"). Settings is a small gear in the top bar beside Roblox's menus, not a side button. Pictures wait in `assets/ui_final` for upload (IMPORT_QUEUE). Not yet built in the new layouts: Robux shop on the HUD button, one-scroll Index, docked Creatures panel.

- **W18 (Nov 10).** Built in the new layouts and play-tested: the Index as one scroll (biome tile, six rarity tiles, a bar ending in "+5% Cash"; hidden creatures last), My Creatures docked at the right (`Ui.panel(..., { dock = true })`: no dim, no blur), and the Robux shop on the HUD Shop button (`RobuxShopController`, `Config/Products`). The Cash shop opens only at the blue stall. Nothing in the Robux shop can be bought: every id is 0, buttons read "Soon", no prices shown, and no purchase prompt may open until the server can grant a purchase (M4, G5). Creature portraits are two-colour discs until real portraits exist.

- **W19 (Nov 11).** Pictures to import: everything made so far except the orbs (developer). Queued: the ten Robux-shop item pictures and four biome islands for the Index (`assets/ui_final`). Orbs are Cash-only (blue stall) and never appear in the Shop menu. Hover feel approved ("stamped"): growth capped in pixels, springy.
- **Questions from LOOP.md section 8 against what is built (for the developer, not changed yet):** (1) section 8 gives the new-launcher toast a Shop button; the built toast has none since the Cash shop opens only at the stall. (2) Section 8 mentions selling "on a creature's hand-slot card"; W15 removed that card (hands only hold). (3) Section 8's Shop menu has five tabs (Featured, Limited Pets, Trails, Packs, Passes) and a Gift button; the built Robux shop is one scroll of Passes, Cash, Stardust. (4) Passes: section 8 lists 2x Cash, Lucky, More Hand Slots, Auto-Swing; built list has 2x Cash, 2x Luck, Auto-Swing. (5) Section 8 says "Coming soon"; the buttons read "Soon".

- **W20 (Nov 11).** The developer said yes to bringing the game in line with LOOP.md section 8. Done: the new-launcher toast has its Shop button again (it opens the stall's menu); the Shop menu has five tabs (Featured, Limited Pets, Trails, Packs, Passes) and a Gift button on every card; passes are 2x Cash, Lucky, More Hand Slots, Auto-Swing; the wording is "Coming soon". **Not changed:** selling from a hand-slot card. `CLAUDE.md` (W15, the developer's own later decision) says nothing is sold from hand slots, and section 8 says CLAUDE.md wins a clash; it goes to G5 as a question. New pictures made for approval (`assets/forge/ui9`): Coral Reef, Geyser Flats and Hidden islands, six plain orbs for the stall.

- **W21 (Nov 11).** Developer: hand-slot selling stays out; section 8's two mentions were a mishap and are corrected in `LOOP.md`. Approved: option 1 of the Coral Reef, Geyser Flats and Hidden islands and of the six plain stall orbs (queued in `assets/ui_final`); the passes list, "Coming soon" and the launcher toast's Shop button.
