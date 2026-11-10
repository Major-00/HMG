# Changelog for the Game Plan

Written so it can be pasted into a chat with Claude to update the Game Plan doc. Newest first.

## Nov 10: the quiet UI

- **Changed: the whole UI was restyled** after the first pass read as too bright and too mixed. One deep navy surface for everything, off-white type with no outlines on menus, one soft sky-blue accent for what is selected or on, job colours only as small marks, green only on what you can buy now.
- **Changed: the HUD.** The three stats are one small dark pill (a coloured dot, the number, the name). The side buttons are four identical navy tiles: Index and Shop on the left, Creatures and Settings on the right.
- **Built: a Settings menu**: sound level (0 to 5), sound effects, music (kept for later), fewer effects, hide others' creatures. Saved per player.
- **Built: menus react**: buttons lighten and press, rows lift, switches slide, Escape or a tap outside closes, one menu at a time.
- **To paint into Design (UI rules):** "Chunky and blocky panels", "illustrated buttons, not flat" and coloured stat text no longer describe the UI. The new rules are in `loop/REVIEW/ui_quiet/README.md`.

## Nov 10: Most Creatures and Top Cash

- **Built:** a Ranks menu (a button on the Creatures menu) with Most Creatures and Top Cash, the top five of each and your own rank.

## Nov 10: lob looks, the free part

- **Built:** the base trail grows with Lob Power; the screen shakes briefly at contact from the solid tier up; a readout climbs with the orb during its flight (distance and Luck); the landing shows its distance big, and "NEW RECORD!" in gold when it beats your best.

## Nov 10: the griffin is ready to import

- **The animation route is the no-upload one:** each creature's clips are exported from Blender as keyframe data and played on the skinned mesh's bones by the game. Only the mesh is imported.
- **Ready:** the griffin's FBX and its six clips (Idle, Walk, TakeOff, Hover, Land, Signature). It needs one import through Studio's 3D Importer; after that every Griffin in the game is the real model.
- **Pending item 5 in CLAUDE.md** (the griffin into the game) is done on the code side.

## Nov 10: the sound pass

- **Made:** 23 sound effects for the game (the swing, contact, boom, biome crossing, the catch flash, the orb's return, the reveal's charge, crack, pop and sting, placing, the Collect pad, buying, toasts, menus, buttons, the Lob Rings pop, hands full, plus a flight loop, a landing and a catch ambience). They wait for upload; until then the game sounds as it did.

## Nov 10: leaderboards

- **Built: the leaderboard wall** at the front of the hub: Longest Launch (this week, top 3), Luckiest Catch (all time, shown as "1 in X") and the Next Update countdown, to Saturday 16:00 UTC.
- **Not built:** Most Creatures and Top Cash in the UI.

## Nov 10: the reveal ladder

- **Built: the ladder by rarity.** Epic: the picture tints purple and wind circles the cloud. Legendary: dusk, and a shaft of light from the orb. Mythic: near night, a beat of silence, the burst, a flight lap around the cloud; everyone in the server sees the sky go dark.
- **Built:** the burst is in the creature's own colours; from Epic up the camera drops low and the creature holds a signature pose (a placeholder until each creature has its own).
- **Built:** the card says "NEW CREATURE!" the first time and "ANOTHER ONE!" after, and shows the Stardust the orb paid.
- **Pending item 3 in CLAUDE.md ("the reveal ladder by rarity") is done**, apart from the real signature animations.

## Nov 10: funnel analytics

- **Built:** the first-session funnel is sent to Roblox's analytics (Creator Hub, Analytics, Funnels): Joined, First lob, First catch, First reveal, First creature placed, First upgrade bought, Reached the Windy Highlands.

## Nov 10: the first session

- **Built: the tips**, each once per save, with its moment: "You caught something! Take your orb to the Reveal Cloud", "Open your orb to see who caught it", "Walk into your home to place it", "Open your orbs and take them home to catch again", "Every creature you reveal stays here, even after you sell it" (first Index visit), and one more than the plan lists: "Stand here and your Lob Rings train your Lob Power". A tap moves a tip on; a tip never blocks a lob.
- **Changed: Open Orb is a button** at the bottom of the screen while you stand on the cloud with an orb (E still works). The world prompt is gone: it hid whenever the cloud's middle was off screen.

## Nov 10: the Creatures menu and the Index

- **Built: the Creatures menu** (the feather): every creature you have, best earner first, with Lock and Sell. Sell asks once. A locked creature can't be sold. When the home is full the three lowest earners are marked.
- **Built: the Index** (the book): a page per biome and a Hidden page. Revealed creatures show in their own colours with how many you've revealed; the rest are "???" on a frame in the rarity's colour. Each card says whether its Golden is found. No silhouettes yet (they need the models).
- **Open: the completion reward.** The plan doesn't say what the permanent boost is. The loop proposed +5% creature Cash per finished biome page.

## Nov 10: homes come alive

- **Built: creatures move in their homes**, by type: walkers strut a small loop and rest, hybrids walk and now and then take off, hover and settle, fliers circle above the home, the legless drifters drift low. Fixed loops, inside the fence, each one out of step with the others.
- **Stand-ins for all 40 creatures:** until a creature's real model is in, it shows as a simple blocky body in its own two colours at its Nov 10 size (a Golden in gold). The one-per-rarity stand-ins (Puffwing, Breeze Finch and the rest) are gone, and so are their names.
- **Built: you spawn at your home** once it holds a creature, including the first spawn after joining.
- **Built: the server refuses a lob** that doesn't come from the launch pad.
- **The old fonts are gone** from the hand slots, the reveal card, CAUGHT! and the pad hint.

## Nov 10: the HUD, the Shop and toasts

- **Built: the HUD.** Lob Power, Stardust and Cash stacked at the bottom left (words for now, no icons), counting up when they change. The Index and Shop buttons on the left, Creatures on the right. Cash is mint green, not gold.
- **Built: the Shop menu.** Launchers and Orbs shelves, any affordable tier bought at its own price. It opens from the Shop button and from a prompt at the blue stall.
- **Built: toasts** at the top right, one at a time, never over a lob or a scene. "New launcher: <name>!" with a Shop button appears when Cash covers a better launcher.
- **Built: the Upgrade home prompt** inside your home (10 to 15 slots).
- **The Index and Creatures buttons still do nothing** (their panels are next).

## Nov 10: the Lob Rings are built

- **Built:** the Lob Rings replace the Lift and Altitude machine, the sky gauge and the x2 bubble, which are gone from the code. Stand on your spot in front of your fence: an orb forms on the ring, rides round it, flies to you, your character swings on its own and lobs it back through the middle, where it pops with "+N Lob Power". One hit every 2 seconds at every tier.
- **The cap:** once your reach already lands past the end of your farthest biome, the rings run at a quarter speed (a hit every 8 seconds) and a line says "Lob farther to train at full speed".
- **The glow:** every 20 to 35 seconds the ring glows for 6 seconds with an "x2" button in its middle; a tap doubles the next 5 hits, and the sign counts them down.
- **Upgrading:** an Upgrade prompt at the stand (E, or a tap) buys the best ring you can afford; the new ring stands at your home for everyone.
- **The sign** over each ring reads "Lob Rings" and "Splashy Ring · 3".
- **On screen it now says "Lob Power"**, in Kanit, not "Power".
- **To paint into CLAUDE.md:** its Training paragraph still says the Lob Rings are "decided, not built yet".

## Nov 10: upgrades can be bought (no menu yet)

- **Built, server side:** launchers, orbs, Lob Ring tiers and home slots can be bought with Cash, any affordable tier at its own price. There is no shop menu yet, so players can't reach it.

## Nov 10: to your hand, and placing at home

- **Built: the creature comes to your hand.** After the NEW CREATURE! card it flies to you and its hand slot turns from the orb into the creature. It no longer flies home on its own. Other players see it go to the opener.
- **Built: placing only inside your own home.** The server refuses a placement unless you stand in your home. The "Tap your home to place..." line at the top of the screen is gone. Tapping Place on a creature's card says "Walk into your home to place it" when you aren't there.
- **Pending item 1 and 2 in CLAUDE.md ("Pending for when Studio is back") are done.**

## Nov 10: the economy follows the Math model

- **Distance is by reach now.** Reach is Lob Power times the launcher's multiplier, and each biome has the reach that lands at its start (0; 10; 102; 700; 12,500; 55,500; the cliff at 182,000). The first lob lands 19 studs out and lob 10 reaches the Windy Highlands. Before, Power 181 crossed the whole lane.
- **Luck** is 1 on the pad up to 8 at the cliff, times the orb's Luck. Rarity weights are 60, 25, 10, 4, 0.5, 0.05.
- **Swing tiers** are at 50, 500, 5,000 and 45,000 Lob Power.
- **The roster is in the game's data:** all 36 creatures and the 4 hidden ones, with rarity, home biome, movement, size and rig. A caught orb holds a rarity; which creature it is gets rolled when it opens, and every creature of that rarity is equally likely.
- **Stardust** is paid on every orb opened (2, 5, 15, 40, 120, 400 by rarity). Nothing spends it yet.
- **The Index is saved:** every creature ever revealed is counted, and selling never removes it. No screen for it yet.
- **A Mythic pity:** after 700 catches in a row with no Mythic, the next catch is a Mythic you don't own.
- **The four upgrade ladders** (launchers, orbs, Lob Rings, home slots) are in the tuning with the Math model's prices. Nothing sells them yet.
- **Fonts checked:** Kanit and M PLUS Rounded 1c are both in Roblox's library with the weights the Design tab names.

## Nov 10: the build loop started (preflight)

Nothing in the game changed. The audit found these places where the plan and the build disagree, for the Checklist:

- **Built, though the Checklist may say otherwise:** hand slots (3 slots, a card with Place and Sell), selling a creature, opening an orb at the Reveal Cloud, the first catch guaranteed on lob 2, 2 hours of offline Cash, the griffin's rig and its six animations.
- **Built for a retired design, to be reworked:** the Lift and Altitude training machine (the Lob Rings replace it), the creature flying home after its reveal, placing by tapping your home from anywhere, the fonts (Fredoka One and Bangers are still on every label), gold Cash on the HUD.
- **Not built:** anything that spends Cash (launchers, orbs, ring tiers, home upgrades, the shop), the creature roster in code, the Index and the Creatures panel, Stardust, toasts, leaderboards, first-session tips, analytics.
- **Numbers in the plan that disagree with each other** are listed in `loop/DECISIONS.md` (C1 to C8), each with the value the loop uses until told otherwise.

- **Nov 10, UI look, third pass (mock-ups only):** 20 matched pieces from ForgeGUI in `assets/forge/ui3` (window, shop row, buy and owned buttons, tabs, switch, volume, Index card, stat bar, three side buttons), cut into single images in `loop/REVIEW/ui_bold/art` and laid over a clean launch-pad shot on one page (`loop/REVIEW/ui_bold/index.html`: HUD, Shop, Index, Settings). Not uploaded, not in the game. Decision W14.
- **Nov 10, UI look, fourth pass (mock-ups only):** after two reference recordings from the developer, the page in `loop/REVIEW/ui_bold` now shows: the HUD Shop as a Robux-only shop (one scroll with headed parts, a jump rail, Gift, odds on the Limited Orb), the Cash shop at the blue stall (tabs and table kept), a sell stall, the Index as one scroll of biome blocks with a progress bar each, and My Creatures docked to the right. Waiting on the developer: selling at the second stall (CLAUDE.md says the Creatures panel) and the +5% Cash page reward. New shapes are page-drawn stand-ins, not generated art.
- **Nov 10, hands, selling and the page reward (built):** a hand slot now only holds (tap or 1 to 7; the orb or a small creature shows over your hand; the Place/Sell card is gone); placing needs the creature held; the Reveal Cloud opens the held orb (`OpenOrb(id?)`); a creature leaves its orb already held; the Creatures menu has Pick up (`PickUpCreature`), Lock and Sell; `Formulas.cashRate` adds `Tuning.Index.PAGE_BONUS` (5%) for each finished biome page (`Formulas.pagesDone`). 79 tests pass; played on a throwaway save (pick up, hands full, hold, place). Mock-ups, third pass: no sell stall. Decision W15.
- **Nov 10, UI look, fifth round of mock-ups:** the page in `loop/REVIEW/ui_bold` rebuilt after a second study of the two recordings: dark code-drawn frames with a coloured title bar per menu, and 33 new pictures cut from 8 ForgeGUI sheets in `assets/forge/ui4` (four HUD icons, three stat icons, Cash and Stardust packs, passes, five orbs, four biome islands, six Meadow portraits as stand-ins). Nothing uploaded or wired. Decision W16.
