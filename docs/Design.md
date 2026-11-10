# Design (exported from the Game Plan, Nov 10 2026; plain text)

Everything about how Lob an Orb! looks: the world, the animals, the effects and the UI. Implementations says how things work; this tab says how they look. If a look rule here and a line elsewhere disagree, this tab wins and the other line gets fixed.
Identity (Nov 10)
The catch is a mystery and the reveal is the payoff: that is what Lob an Orb! is, and every look, sound and screen serves it. Decided Nov 10 after a review of why the game read as many directions at once (pieces were designed alone and borrowed from whichever reference was nearest). Every later design choice is checked against this section first.
The pillar: the catch is a mystery, the reveal is the payoff. The player never sees who caught the orb (the POV hides it) and finds out only when it cracks at the Reveal Cloud. The lob and the home are the genre's common ground: done well, done familiarly, never the pillar. The test for any choice: does it make the catch more suspenseful, or the reveal more rewarding?

One tone per owner. Creatures are awe: majestic, powerful, a little impressive. Limited pets are delight: charming, expressive, they make you smile. Laughter is parked; if it comes, it lives in moments (a near-miss, a pet's reaction), not in a creature set, so it never pulls against awe. Awe also means every creature is winged by nature, a bird or a mythical being, never a real animal with wings added (Nov 10).

No main reference game. Steal An Egg stopped being the main reference on Nov 10. Kept from it, as structure: the five homes in a row, the lane leaving from the middle of the front wall, and spawning at your home once it holds a creature (Throw Food for Animals shares all three). Throw Food for Animals fits our way of working, and like every reference it gives structure only, never its look (Borrow structure, never the look).

Three materials. The ground is studded blocks, creatures are faceted (flat-shaded planes, no studs), and the magic is smooth (orbs, rings, effects). A creature is a different material from the world it stands on, which is what makes it feel special when it appears.

The hero creature is the griffin (Epic, Windy Highlands, a hybrid). It sets the bar for every creature, and a new player can meet it within the first minute. Its reference: heraldic in pose, elegant in line, faceted in build (below).

The griffin reference

What every creature takes from it:
Pose: heraldic and proud. Head high, chest out, one forepaw raised, wing lifted. Never slouched.

Line: elegant, not heavy. An S-curve neck to a small head with a swept-back crest, long legs, the body angled upward. Elegance comes from the angle, not from size.

Build: faceted. Feathers as layered pointed shards, flat shading, no studs. Reads sharp from far away and stays cheap in triangles.

Silhouette: recognisable as a solid black shape (crest, raised wing fanning into points, long feathered tail tip).

Colour: two-tone with hot tips. A light head and chest, a warm body, a saturated gradient toward the wing and tail tips. Each creature keeps its own palette; rarity never recolours it.

Eye: small and sharp, never big and cute. Big eyes are the pets' signature.

Size: creatures fit the plot (Nov 10)
Every creature is clearly bigger than the player and always fits inside its own home. Awe comes from presentation, pose, silhouette and finish, not from sheer size. This replaces the Nov 9 ladder (Mythics 25 to 40 times the player) and its rule that the biggest creatures stand behind the hub wall on their own cloud bank.
Rarity
Length, × the player
Length, studs

Common
1.25 to 1.75
6 to 9

Uncommon
1.75 to 2.25
9 to 11

Rare
2.25 to 3
11 to 15

Epic
3 to 4
15 to 20

Legendary
4 to 5
20 to 25

Mythic
5 to 6
25 to 30

The player is about 5 studs tall; a home is 52 by 40 studs, so a Mythic fills a little over half its width. A creature's home biome still sets its place in its rarity's range, Meadow at the bottom, Geyser Flats at the top. Length is head to tail for walkers and hybrids, wingtip to wingtip or nose to tail (whichever is longer) for fliers.
The reveal ladder (Nov 10)
The build-up is in the rarity's colour, because that is the suspense (this one's big). The burst is in the creature's own colours, because that is the payoff (it's a griffin). Each step up the ladder adds to the one below.
Rarity
Build-up
Burst and entrance

Common, Uncommon
As built: short and quick
A pop, the card

Rare
The charge ring and sparkles in blue, a light dim
A burst in its colours, a short hop

Epic
The sky tints purple, wind gathers around the cloud
The camera drops low; the creature strikes its signature pose

Legendary
The sky goes to dusk, light shafts from the orb
A beat of slow motion at the crack, then the pose

Mythic
Near night: only the orb is lit, then a beat of silence
The burst, one flight lap around the cloud, then the pose; everyone in the server sees the sky change

The signature pose. From Epic up, every creature has one entrance pose that shows off its silhouette; the griffin's is its reference. One animation per creature, and it is where the awe lands.

Then to your hand, never home on its own. After its show the creature comes to the player and goes into its hand slot (the same slot its orb had). It does not fly home by itself. Tapping the slot shows its card; the player walks into their home and places it there themselves. Placing is part of the experience: it is never automated, skipped or sped up.

Making a creature: the Meshy pipeline (Nov 10)
Every creature is made this way, one at a time, with the developer approving each step. It replaces the Nov 9 autonomous creature loop, which had a rubric but no target look. The griffin was the first through it, at 5,199 triangles from an 888,000-triangle original.
The design (developer). The developer makes or picks the reference image and runs it through Meshy image-to-3D on the paid plan, which carries commercial rights. The design is checked against Identity first: faceted, its own palette, a small sharp eye, no studs, a strong silhouette.

Game-ready (Claude). A copy goes into MaP/creatures/; the original is never edited. Scaled to its size on the ladder, facing -Y in Blender. Reduced to about 5,000 triangles, given new UVs, and its colour rebaked from the original at 1024 px. Flat (faceted) shading. The original stays hidden in the file for future rebakes. A before-and-after sheet goes to the developer for approval.

The rig (Claude). One of the three body plans: the bird, the beast or the drifter. Automatic weights, at most 4 bones per vertex, then test poses (its signature pose and a bend test) for approval.

The animations (Claude). By movement type, each shown as a short clip and approved before the next:
walkers: idle, walk;

hybrids: idle, walk, take-off, hover and land (over their own home), signature;

fliers: hover idle, flight loop, signature. The signature is played on the reveal from Epic up.


Into the game. Exported as a skinned mesh and checked in Studio on a home plot, next to an avatar.

Budget, per creature
Limit

Triangles
About 5,000; never over 6,000 (Roblox allows 20,000 per mesh, but up to 75 creatures can be on screen)

Texture
One colour map, 1024 px (Roblox's maximum)

Bones
About 30

Bone influences
At most 4 per vertex

Files per creature, in MaP/creatures/: &lt;Name&gt;_meshy_source.blend (an untouched copy of the Meshy file), &lt;Name&gt;_game.blend (the working file), &lt;Name&gt;_Color.png (the baked texture). The scripts that do the work (review_render.py, griffin_rig.py) are reused for each one.
Art rules
Decided, and they apply to every screen, model and effect.
Touch = studs, see = paint. Anything you stand on or touch is studs (the Nov 3 vote). The sky, trails, impacts and glow are painted, and they stay the developer's call.

The orb is ours. One glowing sphere of a single color, made of glass or light, with the catch glowing inside. No split two-color halves, no band, no button. The trail is the one cosmetic; orb skins were cut Nov 7.

Creatures are winged, original and true to life (Nov 9). Faceted low-poly in flat colour with painted patterns (stripes, swirls, markings), built like the real animal, proud and elegant after the griffin reference (Identity): no big heads, no big cartoon eyes. The eyes and the face carry the mood (a glow, a snarl, a sleepy blink), and they doze with Zs when idle. Sized by rarity, always bigger than the player and always fitting inside its home (Identity, Nov 10), moving as walkers, hybrids or fliers. Rarity shows in what a creature wears and gives off: richer patterns, glowing eyes, then glowing wings, an aura, a crown on the very top tiers. Faceted, no studs, and each creature keeps its own palette. Birds first, plus dragons, griffins and the winged horse (Nov 5, both co-founders). Every bird is told apart by its outline (crest, tail, beak, size), never by colour alone, and plain brown birds stay out. The blocky, big-headed look belonged to the ability era, when creatures had to act; our reference games validate the change, and we take only the approach from them, never their creatures, colours or the crown-and-chains look.

Limited pets have their own look (Nov 9). Small, stylized and big-headed, with big eyes that show how they feel: the opposite of the true-to-life creatures, so a pet never reads as a creature and a creature never reads as a pet.

No eggs, no nests. The reveal is an orb cracking open at the Reveal Cloud.

Mythic moments stay personal. The slow-mo and sky tint play on the thrower's screen; everyone else sees the trail. The Mythic reveal is the exception: everyone in the server sees its sky change (Identity, the reveal ladder).

Borrow structure, never the look. From any reference we take layouts and flows, never its colors, frames, icons or fonts. Pulling from several games makes the mix ours.

The ground is blocks, the magic is smooth (Nov 9). Terrain and anything that stands on it (floors, walls, a machine's foot, pool or plinth) is studded blocks on the stud grid. Creatures are faceted (Nov 10: flat-shaded planes, no studs). Anything elemental (orbs, effects and the Lob Rings) is smooth. Studs never wrap a curved shape: they would stretch and break the one stud grid. The Lob Rings show it best: a smooth ring of leaves, cloud, water, wind, crystal or moon on a studded block foot (Implementations, Lob training).

Nothing human-made in the world. Biomes are natural, mythical, historic or space. No cities, farms, boardwalks, sweets or buildings; the Jungle Ruins, a historic place, are the exception. This holds for every hero item too: a building reads as a place people made, which pulls players out of the natural-places identity, so on Nov 6 the Meadow's windmill became a giant sunflower and the Tundra's igloo an ice-crystal spire.

Each launch biome carries an element: Meadow is Nature, Windy Highlands is Air, Tundra is Ice, Jungle Ruins is Earth, Coral Reef is Water, and the Geyser Flats are Fire, the finale, carried by heat rather than lava. It's an art-direction lens for identity, not a game mechanic.

The map formula (Nov 6). The map is a backdrop for the core loop, not the product, so three rules decide it: maps are disposable and interchangeable; creatures aren't placed on the map (no habitats, no clustering), though each has a themed home biome (Nov 9); and if a player can't understand something the moment it's announced, it isn't considered. Biomes 1 to 4 share one shape after Steal An Egg (a checkered floor, two checkered walls with a cap, a threshold strip, four trees and one hero item) and differ only by floor, walls and atmosphere. Atmosphere stays light in biomes 1 to 3 and is clearly noticeable from biome 4. The Coral Reef and the Geyser Flats are the crafted, interchangeable showpieces. The colours, the stud look and the sky are fixed and sit outside these rules. This replaces the Nov 5 detail ladder.

Effects carry the motion. Anything that moves, floats or glows in the air (smoke, embers, mist, bubbles, petals, sandstorms, light shafts, falling water) is an effect, never modeled geometry. Effects sit on the paint side of touch = studs, see = paint, so they're the developer's. They run only in the biome the orb is in, use a few big flipbook particles over many small ones, and stay light inside the catch close-up, where the camera gets near.

Studs in Roblox (Nov 4, set on the whole map Nov 5):
Square studs, two kinds, plus smooth. Read from the Steal An Egg reference: what you stand on or lean on pops up; designed objects carry their studs sunk in, with a raised lip, so they separate from the walls behind them.

Raised: floors, walls and terrain. Grass, stone, ridges, strata, snow, moss, paving, ruin walls, reef rock, volcanic ash, basalt, crust and obsidian, ice sheets, cave walls, the Coral Reef's sand floor and wall tiers (studded since Nov 9), and the Pyramids' sand, limestone and lapis. Rocks count as walls once they're cliff-sized.

Sunk: designed objects. Trunks, leaves, hedges, ivy, heather, gorse, pines, boulders, the hub's clouds and the stall.

Smooth: water, light and small things. Water and frozen falls, flowers, gems, gold, crystals, corals, kelp, starfish, icicles, cracks, the far pyramids, billboard faces, anything thinner than about a stud, and every imported mesh. Lights stay Neon.

In game, a custom material. Two MaterialVariants in Studio's Material Manager, each a stud color map and a normal map. The normal map makes the bumps catch light and cast small shadows, so they read as raised, not painted on. Raised overrides Plastic, so every Plastic part gets it with no per-part work; sunk parts name their variant.

The trick: one stud is the same size on every surface (4 studs per tile at the map's 1.25 scale), and the normal map stays subtle, so it reads as texture up close and stays clean from a distance.

No two faces in the same place. Where two parts share a face, Studio flickers between them, and with studs two grids shimmer. The bigger part steps back a hair so the detail always draws on top.

Thumbnails only, real modeled studs. The crisp, chunky studs in hit-game thumbnails are rendered in Blender with real geometry and studio lighting. Fine for marketing art, never in game.

Map
The home is a floating island in the sky. Since Nov 6 the hub on top of it is a modest walled rectangle in the lane's style, open on the lane side, so the hub and the biome run read as one continuous straight path. Its decoration and layout stayed. Players never leave the island. The source is HubBlock.blend.
The official map (Nov 9). The Nov 8 trial (its Sky version) was approved and merged into HubBlock.blend, which stays the source; the old biomes are archived in the file, not exported, and the double-deck try was deleted. What it brought: walls that climb biome by biome (wall tops 46, 55, 61, 66, 71 and 74–78 studs, the closing cliff tallest at 88), the Coral Reef and the Geyser Flats reshaped to the lane's family (floors 120 and 160 studs, 30-stud walls, totals 180 and 220 against 145 for biomes 1 to 4, the Geyser's four colour tiers stacked in its wall), varied trees, softer clouds, lighter Tundra rocks, the Meadow's sunflower at the far end of the Meadow, the hub's new bushes and upper wall tiers, and props along the base of both walls where the catch shot looks (plus a light fill at the Geyser Flats' start). Filling the band beside the open centre is still open. Rebuilt in Studio on Nov 9 (about 11,500 parts; the hub's fences and the Reveal Cloud stay studded blocks, the wall clouds are smooth meshes). The ground and water design (tiled rugs, spring channels and pools) is retired.
The island
Area
What it is
Status

Island
The hub floor on a floating block of rock, enclosed since Nov 6 by the lane's own walls (30 studs tall, checkered, with a grass cap) and open where the lane starts. The crater rim, its sky windows, the island underside and the rim's falls and trees are archived in the map file, not exported. The cloud sea is painted into the sky, not modeled
Rebuilt Nov 6

Homes
Five homes in a row, one per player (the B9 layout); you spawn at your own. Each upgrade widens a home a little and changes its fence's look, inside space reserved at full size. Homes keep their size: a creature whose footprint is bigger than its home (the Mythics and the biggest hidden creatures) stands behind it, outside the hub's back wall, on its own cloud bank, and fliers hover above their home (Nov 9). Crowding in a full home is accepted
Hub rebuilt Nov 6; home look still to design

Blue stall
The one shop: launchers, orbs and upgrades in scrollable sections, with a shopkeeper. It stands at the front, angled toward the Reveal Cloud; the second stall, also empty, stands across with the leaderboards. No sell stall; selling is in the Creatures panel
Designed; empty for now (Nov 9)

Reveal Cloud (was the Reveal Ring)
The cloud in the middle of the hub where orbs are opened and creatures are fused. The Nov 4 stone basin, its spring ring, bridges and gem pedestals are retired
Reveal built Nov 7; the old basin is retired (Nov 9)

Launch zone
A lined strip, 36 by 10 studs, facing the gap
Blocked out

Leaderboard wall
Three boards: Longest Launch (weekly), Luckiest Catch and the Next update countdown. They stood in the crater's east rim; in the walled hub they stand at the front beside the second stall
Blocked out

Sky
A painted skybox per biome, with haze and lighting
Not started

The avatar is 5 studs tall; walk times from the homes to the launch strip get re-measured in the walled hub.
The hub's identity (Nov 4): Orb Sanctuary. Cool grey stone, cream inlays, sky-blue water, and gold for the orb as the only bright accent. Its touch of Cloud Meadow (the sky windows and the puff flowers along the rim) went with the crater rim on Nov 6. The layout borrows how Steal An Egg works, not how it looks: the floor does the zoning, one axis runs from spawn to the exit, water frames the walk, and one emblem repeats. Their white-and-gold palace stays out.
Every wooden piece earns its place. Each one must answer why it is there and what it does for the player, or it goes: the Orb Tree, the Index tree and the log tunnel were all cut (the Orb Tree on Nov 9, when the stall became the shop). The biomes are the show; the hub is where kids play and where their animals live.
The biome run
One straight lane runs on from the hub, 85 studs wide between walls 30 studs thick and 30 tall, and every biome keeps that shape. A biome is named at a glance by its floor and wall colours, its tree and its one hero item; the colours change at every border, and when the orb crosses one, the biome's name is announced as an effect. Creatures aren't placed on the map: the catch is seen through a creature's eyes near wherever the orb lands.
#
Biome
Starts at (studs)
Floor and walls
Trees
Hero item

1
Meadow
0
Green checker floor, brown earth walls, grass cap
Oaks
A giant sunflower, with a small one beside it

2
Windy Highlands
206
Green floor, blue-grey stone walls, grass cap
Wind-bent trees
A ring of pale standing stones around a great gate

3
Tundra
456
White and ice-blue floor, blue ice walls, snow cap
Snowy pines
An ice-crystal spire rising out of a frozen pool

4
Jungle Ruins
769
Lime floor, dark stone walls, grass cap; the first with clear atmosphere (mist)
Palms
A sandstone step temple with braziers and a fire on top

5
Coral Reef
1,144
Crafted: a blue sand floor and blue rock walls in several shades; pink and coral stay on the coral and objects
Coral and kelp
The crafted coral scene

6
Geyser Flats
1,613, to the closing cliff at 2,294
Crafted: a hot-spring floor with real stepped basins, basalt walls
White-socked dead trees
The giant geyser and its steam plume

Each creature has a themed home biome (Nov 9). Players can guess where a creature comes from (a penguin from the Tundra), and rare creatures are spread across every biome, so each biome has its own flavour. It's a theme, not a lock: creatures aren't placed on the map, and rarity still climbs with distance and Luck. The Index reads biome by biome (Implementations, Creatures). This replaces the Nov 6 rule of no creature lists per biome.
The launch lane ends about 2,294 studs out, at the Geyser Flats' finale: the giant geyser and its steam plume, closed by a basalt cliff. The Pyramids ending (the dune, the sandstorm and the sealed gate) was scrapped for now on Nov 5; its blockout is parked in the map file and not exported. Any biome can be rebuilt or swapped without touching the game.
The biome kit
Biomes 1 to 4 come from one script in the map tools (formula.py), so they're identical in shape and differ only in what you see:
Ground: a studded checker of 21.25-stud tiles in two shades of the biome's floor colour, and a 2.5-stud threshold strip where the biome starts.

Walls: one straight wall on each side, checkered in two 15-stud rows, with a cap in the biome's top colour.

Trees: four of one kind per biome, by the walls; the centre stays open for the orb.

Hero item: one per biome, mid-biome on one side, a bit more detailed so it's recognised at once.

Atmosphere: light in biomes 1 to 3, clearly noticeable from biome 4, growing toward the showpieces.

Nothing else: no habitats, no creature spots, no set dressing the formula doesn't name.

Colour: the fixed Nov 6 palette, bright with contrast after Steal An Egg.

The Geyser Flats (Fire, the finale)
Chosen Nov 5 over two other blockouts in the same slot (Ashfall Caldera, Wildfire Steppe). It replaces the Volcano and closes the lane. Fire lives in the heat: glowing vents, the eternal flame and the Crown Geyser's heart, never lava everywhere.
Floor: real depth (Nov 6; the painted runoff read as a flat design). The eight springs are stepped basins cut into the floor, and the colour changes as they get deeper: rust at the rim, then orange, yellow, green, turquoise and deep blue at the bottom. A crusted apron rings the giant geyser.

Walls: four tiers, warm near the lane to cool at the back: cream sinter, ochre, blue-grey slate, dark basalt. A rust band and a pale mineral line give them rhythm.

Figures: geyser cones, mud pots, glowing vents with sulfur crusts, a basalt column field, groves of white-socked dead trees, turquoise shelf pools, travertine cascades, steaming chimneys on the skyline.

Hero: an eternal flame burning in a grotto behind a thin waterfall.

Finale: the giant geyser, a low, wide, lumpy mound of seven alternating tiers with a turquoise crater and a glowing core. The landmark is its tall steam plume, seen from far down the lane. The stepped prism terraces and the Crown Geyser were archived on Nov 6: a volcano of steps dripping boiling water made no sense to anyone.

Effects (the developer's call): steam wisps over the springs, chimney steam, the giant geyser's plume (two particle layers, set in Studio), warm mist rolling around its base, mist over the falls, a few vent embers, short geyser bursts. Anchors are placed in HubBlock.blend.

Size: about 3,400 parts after the Nov 6 rework, the richest biome by design.

The grand updates
Each grand update extends the lane past the last biome as a full build: themed walls, its own sky and particles, and a hero landmark. They're the farthest stretch of the lane, so Luck is highest there and the farthest throws catch the rarest creatures; no creature lives in a place (map rule 1). Cosmic and constellation creatures are the one exception to animals only, and they're rare tiers reached by Luck, not by landing in one update's biome. Their starting kits sit in the map file in a hidden group that isn't exported.
Order
Update
Type
Look
Built entrance

1
Pyramids (on hold since Nov 5)
Historic
Ivory limestone, gold capstones, lapis-blue bands and a Nile-green oasis; never the beige desert
Scrapped for now with the lane-end sandstorm; the blockout is parked, not exported

2
Galaxy
Space
Star river, the ringed planet, constellations overhead
The edge of the sky, a ring of light

3
Heaven
Mythical
A cloud realm in golden light
None

UI
UI rules
Chunky and blocky panels and buttons, so the UI matches the studs world.

The paint lives in the light: glow, rarity colors and orb icons carry the painted, sky-lit feel.

One rarity color per tier, used everywhere: the trail, the orb's shake, the reveal pop, the Index frame and the name text all share it.

A light HUD: the Index and Shop buttons on the left, the Creatures button on the right, Power, Stardust and Cash stacked at the bottom left, and the hand slots at the bottom centre only while you hold something. The Orbag and its button are retired (Nov 9). Nothing else on screen during a lob.

No Lob button (a hard rule, Nov 9). Tapping anywhere lobs. Nothing on screen is ever the thing you press to lob.

Hand slots, not a bag (Nov 9). What you carry shows as a row of small slots at the bottom centre: an orb glowing in its rarity colour, then the creature it held. Only filled slots show (3 to start, 7 at most), and the row hides during a lob. Tapping a slot shows what's in it.

Two voices of type (Nov 9). The slanted face, Kanit italic, is for anything that moves or counts: banners (Black Italic), Cash, Power, Stardust and every number that pops up (ExtraBold Italic). The round face, M PLUS Rounded 1c, is for everything you read or press: names, titles, buttons, labels (Black), tips over the world (ExtraBold) and menu text (Bold). Both are in Roblox's font library. They replace Fredoka One and Bangers, the genre's default pairing.

Colour by job (Nov 9). Cash is green: a bright mint over the world, a deep green inside menus, and it is only ever a number. Buttons that say yes are grass green. Power is sky blue. Stardust is a soft gold, with its icon of one star and two small ones. Strong gold is kept for the orb and the big moments. Red is Close and the new-item dot.

Rarity colours (Nov 9): Common grey, Uncommon teal (moved off green so it can't be read as Cash), Rare blue, Epic purple, Legendary gold, Mythic rainbow.

No stud texture on the UI (Nov 9). Buttons, icons, panels and bars have plain faces. This reverses the Nov 7 stud texture for buttons and menus. The studs belong to the world.

In progress on the design board: one deep-navy tile behind every icon and the same navy for menus, and the icon set (the Shop's red basket, Power, Stardust, Cash) painted to the finish of the book and the feather.

Screens for launch
Screen
What it shows
Status

HUD
Power, Stardust and Cash, the Index, Shop and Creatures buttons, the hand slots. No Lob button
Partly built Nov 7

Reveal Cloud
The E prompt, the cutscene build-up, the crack and the NEW CREATURE! card
Built Nov 7

Index
Silhouettes, rarity frames, completion reward
Not started

Shop
Tabs, trails, passes, Gift button
Not started

Toasts and banners
Catches, rare reveals, server-wide Mythic trail call-outs
Not started

First session
The glowing line and its prompts
Not started

Reference board
Each game we study gets a row: what we take (structure) and what we leave (look). Screenshots go under the table.
Game
What we take
What we leave
Screens studied

Steal An Egg
The live POV catch and the optional opening (see Studies); the lane formula, one simple shape for the early biomes (Nov 6)
Its egg and hatch look
Catch, reveal, the biome lane

Next game

Next game

Effects
Trail ladder, six tiers: sets the brush language for every effect. Its colors are the rarity colors above.

Impacts and the reveal pop follow the same brush and colors.

Trails are the one cosmetic: the base trail grows with Power, and the shop shelf gives it its look. Since Nov 9 the look styles the whole lob: a streak behind the swing, an elemental impact at contact, from Epic up a charge only the lobber sees, then the boom and the trail everyone sees (Implementations, Lob looks). Orb skins were cut Nov 7.

Biome reveal: when the orb crosses into a biome, its name is announced and shown. This takes the place of built entrances and distance markers.

Open design questions
Question
Notes

The six rarity colors
Decided Nov 9: grey, teal, blue, purple, gold, rainbow (UI rules)

Button and panel style
No stud texture on the UI (Nov 9). The tile and panel style is in progress on the design board

Font
Decided Nov 9: M PLUS Rounded 1c and Kanit italic (UI rules). Still to check in Studio at phone size

Orb base color
The orb's one color, since there are no orb skins

Icon and thumbnails
Concepts due Nov 6; listing rules are in Store Page

Orb flight height
Proposed Nov 5: cap the arc at 80 studs, an eighth of the hit's distance, so the walls frame the flight. Undecided

