--!strict
-- Creatures: the launch roster (Implementations, "Launch roster (Nov 9)"): 36 winged creatures,
-- six per biome, plus the four hidden ones that only come from fusing. One row each; everything
-- else about a creature (Cash a second, its Golden, its rarity colour) follows from its rarity.
--   biome     its themed home biome (Config/Biomes order); a theme, not a lock. 0: hidden, none.
--   moves     "walker" (never flies), "hybrid" (walks, sometimes hovers over its home) or
--             "flier" (always in the air)
--   rig       "bird" (two legs), "beast" (four legs and wings) or "drifter" (no legs, moved by code)
--   size      its length in studs (Nov 10 ladder: head to tail, or wingtip to wingtip for fliers)
--   color, tip  its own two-tone palette, for the stand-in and its reveal burst. Rarity never
--             recolours a creature.
--   hidden    only made by fusing; never rolled by a catch
--   modelReady  set by CreatureLook when the creature's real model is in the place
--             (ReplicatedStorage.CreatureModels.<Name>); until then the game shows its stand-in.

export type Creature = {
	id: string,
	name: string,
	rarity: string, -- Config/Rarities id
	rank: number, -- 1 (Common) to 6 (Mythic)
	biome: number,
	moves: "walker" | "hybrid" | "flier",
	rig: "bird" | "beast" | "drifter",
	size: number,
	color: Color3,
	tip: Color3,
	hidden: boolean,
	modelReady: boolean,
	walkSpeed: number?, -- studs a second its walk cycle plants its feet at (real models only)
	hover: number?, -- studs above the floor a hybrid hovers at (real models only)
}

local RANK = { common = 1, uncommon = 2, rare = 3, epic = 4, legendary = 5, mythic = 6 }

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- { id, name, rarity, biome, moves, rig, size, body colour, tip colour }
local ROWS: { { any } } = {
	-- Meadow (Nature)
	{ "rooster", "Rooster", "common", 1, "walker", "bird", 6, rgb(196, 92, 48), rgb(52, 110, 86) },
	{ "duck", "Duck", "common", 1, "walker", "bird", 6, rgb(238, 230, 206), rgb(38, 132, 92) },
	{ "peacock", "Peacock", "uncommon", 1, "walker", "bird", 9, rgb(32, 104, 190), rgb(38, 190, 130) },
	{ "swan", "Swan", "rare", 1, "hybrid", "bird", 11, rgb(244, 246, 250), rgb(240, 150, 60) },
	{ "pegasus", "Pegasus", "epic", 1, "hybrid", "beast", 15, rgb(246, 244, 238), rgb(140, 200, 255) },
	{ "bloom_dragon", "Bloom Dragon", "legendary", 1, "hybrid", "beast", 20, rgb(96, 176, 84), rgb(250, 120, 170) },
	-- Windy Highlands (Air)
	{ "goose", "Goose", "common", 2, "walker", "bird", 7, rgb(214, 214, 208), rgb(238, 150, 60) },
	{ "ostrich", "Ostrich", "common", 2, "walker", "bird", 7, rgb(60, 54, 58), rgb(240, 236, 228) },
	{ "crane", "Crane", "uncommon", 2, "hybrid", "bird", 9, rgb(236, 238, 242), rgb(206, 50, 54) },
	{ "eagle", "Eagle", "rare", 2, "flier", "bird", 12, rgb(104, 70, 46), rgb(246, 240, 226) },
	{ "griffin", "Griffin", "epic", 2, "hybrid", "beast", 16, rgb(214, 160, 84), rgb(72, 130, 220) },
	{ "thunderbird", "Thunderbird", "mythic", 2, "flier", "bird", 26, rgb(52, 70, 140), rgb(255, 224, 80) },
	-- Tundra (Ice)
	{ "penguin", "Penguin", "common", 3, "walker", "bird", 7, rgb(44, 50, 66), rgb(246, 246, 250) },
	{ "snowy_owl", "Snowy Owl", "uncommon", 3, "hybrid", "bird", 10, rgb(244, 246, 250), rgb(96, 104, 120) },
	{ "raven", "Raven", "uncommon", 3, "hybrid", "bird", 10, rgb(38, 40, 56), rgb(96, 110, 190) },
	{ "ice_wyvern", "Ice Wyvern", "rare", 3, "hybrid", "bird", 13, rgb(150, 206, 236), rgb(240, 250, 255) },
	{ "frost_roc", "Frost Roc", "epic", 3, "hybrid", "bird", 17, rgb(226, 236, 246), rgb(90, 170, 240) },
	{ "frost_dragon", "Frost Dragon", "legendary", 3, "hybrid", "beast", 22, rgb(120, 180, 232), rgb(232, 246, 255) },
	-- Jungle Ruins (Earth)
	{ "dodo", "Dodo", "common", 4, "walker", "bird", 8, rgb(140, 150, 160), rgb(236, 200, 96) },
	{ "toucan", "Toucan", "uncommon", 4, "hybrid", "bird", 10, rgb(34, 36, 44), rgb(250, 170, 40) },
	{ "macaw", "Macaw", "rare", 4, "flier", "bird", 14, rgb(214, 48, 48), rgb(48, 120, 220) },
	{ "hummingbird", "Hummingbird", "rare", 4, "flier", "bird", 14, rgb(40, 168, 120), rgb(220, 60, 130) },
	{ "ruin_gargoyle", "Ruin Gargoyle", "epic", 4, "hybrid", "beast", 18, rgb(120, 124, 116), rgb(110, 190, 96) },
	{ "feathered_serpent", "Feathered Serpent", "legendary", 4, "flier", "drifter", 23, rgb(40, 160, 110), rgb(240, 70, 60) },
	-- Coral Reef (Water)
	{ "seagull", "Seagull", "common", 5, "walker", "bird", 8, rgb(240, 242, 246), rgb(150, 160, 176) },
	{ "puffin", "Puffin", "uncommon", 5, "walker", "bird", 11, rgb(36, 38, 48), rgb(244, 120, 50) },
	{ "pelican", "Pelican", "uncommon", 5, "walker", "bird", 11, rgb(240, 236, 226), rgb(240, 170, 70) },
	{ "flamingo", "Flamingo", "rare", 5, "hybrid", "bird", 14, rgb(250, 140, 160), rgb(230, 60, 100) },
	{ "sky_manta", "Sky Manta", "epic", 5, "flier", "drifter", 19, rgb(50, 90, 170), rgb(120, 220, 240) },
	{ "tide_dragon", "Tide Dragon", "mythic", 5, "flier", "drifter", 29, rgb(30, 130, 170), rgb(150, 250, 220) },
	-- Geyser Flats (Fire)
	{ "cardinal", "Cardinal", "common", 6, "walker", "bird", 9, rgb(214, 44, 44), rgb(40, 34, 40) },
	{ "vulture", "Vulture", "uncommon", 6, "hybrid", "bird", 11, rgb(60, 52, 54), rgb(220, 110, 100) },
	{ "secretary_bird", "Secretary Bird", "rare", 6, "walker", "bird", 15, rgb(206, 208, 214), rgb(240, 120, 50) },
	{ "cockatrice", "Cockatrice", "epic", 6, "hybrid", "bird", 20, rgb(170, 60, 50), rgb(70, 150, 90) },
	{ "magma_dragon", "Magma Dragon", "legendary", 6, "hybrid", "beast", 25, rgb(60, 44, 48), rgb(255, 130, 40) },
	{ "phoenix", "Phoenix", "mythic", 6, "flier", "bird", 30, rgb(250, 110, 40), rgb(255, 220, 90) },
	-- Hidden (fusing only; no home biome)
	{ "cloud_puff", "Cloud Puff", "rare", 0, "flier", "drifter", 14, rgb(246, 248, 252), rgb(250, 170, 200) },
	{ "orb_stag", "Orb Stag", "legendary", 0, "hybrid", "beast", 22, rgb(236, 226, 206), rgb(255, 205, 70) },
	{ "sky_whale", "Sky Whale", "mythic", 0, "flier", "drifter", 28, rgb(80, 120, 190), rgb(220, 240, 255) },
	{ "isle_turtle", "Isle Turtle", "mythic", 0, "flier", "drifter", 30, rgb(90, 150, 110), rgb(255, 205, 70) },
}

local Creatures = {}

Creatures.list = {} :: { Creature } -- in roster order
Creatures.byId = {} :: { [string]: Creature }
local catchable: { { Creature } } = { {}, {}, {}, {}, {}, {} } -- by rank, never the hidden ones

for _, row in ROWS do
	local creature: Creature = {
		id = row[1],
		name = row[2],
		rarity = row[3],
		rank = RANK[row[3]],
		biome = row[4],
		moves = row[5],
		rig = row[6],
		size = row[7],
		color = row[8],
		tip = row[9],
		hidden = row[4] == 0,
		modelReady = false,
	}
	table.insert(Creatures.list, creature)
	Creatures.byId[creature.id] = creature
	if not creature.hidden then
		table.insert(catchable[creature.rank], creature)
	end
end

-- Numbers that come with a creature's real model (its walk cycle and hover were made for these).
Creatures.byId.griffin.walkSpeed = 3.75
Creatures.byId.griffin.hover = 5

-- The creatures of a rank that a catch can give (never a hidden one).
function Creatures.catchable(rank: number): { Creature }
	return catchable[math.clamp(rank, 1, #catchable)]
end

function Creatures.get(id: any): Creature?
	return if type(id) == "string" then Creatures.byId[id] else nil
end

-- A creature's name for the screen. A Golden reads "Golden <name>".
function Creatures.name(id: any, golden: boolean?): string
	local creature = Creatures.get(id)
	local name = if creature then creature.name else "Creature"
	return if golden then `Golden {name}` else name
end

-- The name with its article, for a sentence: "a Griffin", "an Eagle", "a Golden Penguin".
function Creatures.withArticle(id: any, golden: boolean?): string
	local name = Creatures.name(id, golden)
	return if name:match("^[AEIOU]") then `an {name}` else `a {name}`
end

return Creatures
