--!strict
-- Creatures: the launch roster (Implementations, "Launch roster"): 60 winged creatures, ten per
-- biome (Nov 11), plus the four hidden ones that only come from fusing. One row each; everything
-- else about a creature (Cash a second, its Golden, its rarity colour) follows from its rarity.
--   biome     its themed home biome (Config/Biomes order); a theme, not a lock. 0: hidden, none.
--   moves     "walker" (never flies), "hybrid" (walks, sometimes hovers over its home) or
--             "flier" (always in the air)
--   rig       "bird" (two legs), "beast" (four legs and wings) or "drifter" (no legs, moved by code)
--   size      its size in studs, as built (Nov 11): nose to tail, or standing height if `tall`
--   tall      sized by standing height (upright creatures: ostrich, penguin, owl, flamingo...)
--   key       its name as one word, each word capitalised ("BirdOfParadise"): what its model
--             (ReplicatedStorage.CreatureModels) and its animation data (shared/CreatureAnims) are called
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
	tall: boolean,
	key: string,
	hidden: boolean,
	modelReady: boolean,
	walkSpeed: number?, -- studs a second its walk cycle plants its feet at (real models only)
	hover: number?, -- studs above the floor a hybrid hovers at (real models only)
}

local RANK = { common = 1, uncommon = 2, rare = 3, epic = 4, legendary = 5, mythic = 6 }

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- { id, name, rarity, biome, moves, rig, size, body colour, tip colour, tall? }
local ROWS: { { any } } = {
	-- Meadow (Nature)
	{ "rooster", "Rooster", "common", 1, "walker", "bird", 6, rgb(206, 124, 69), rgb(48, 149, 139) },
	{ "duck", "Duck", "common", 1, "walker", "bird", 6, rgb(223, 221, 215), rgb(173, 121, 93) },
	{ "quail", "Quail", "common", 1, "walker", "bird", 6, rgb(162, 181, 209), rgb(191, 149, 108) },
	{ "peacock", "Peacock", "uncommon", 1, "walker", "bird", 9, rgb(56, 188, 129), rgb(48, 124, 229) },
	{ "hoopoe", "Hoopoe", "uncommon", 1, "hybrid", "bird", 9, rgb(63, 63, 75), rgb(252, 203, 155) },
	{ "magpie", "Magpie", "uncommon", 1, "hybrid", "bird", 9, rgb(56, 56, 75), rgb(80, 144, 246) },
	{ "swan", "Swan", "rare", 1, "hybrid", "bird", 11, rgb(252, 252, 249), rgb(236, 241, 247) },
	{ "golden_pheasant", "Golden Pheasant", "rare", 1, "hybrid", "bird", 11, rgb(80, 134, 234), rgb(247, 89, 75) },
	{ "pegasus", "Pegasus", "epic", 1, "hybrid", "beast", 15, rgb(234, 243, 255), rgb(231, 218, 229) },
	{ "bloom_dragon", "Bloom Dragon", "legendary", 1, "hybrid", "beast", 20, rgb(255, 212, 231), rgb(56, 162, 139) },
	-- Windy Highlands (Air)
	{ "goose", "Goose", "common", 2, "walker", "bird", 7, rgb(158, 132, 101), rgb(200, 173, 134) },
	{ "ostrich", "Ostrich", "common", 2, "walker", "bird", 7, rgb(63, 63, 72), rgb(243, 203, 196), true },
	{ "skylark", "Skylark", "common", 2, "walker", "bird", 7, rgb(209, 181, 137), rgb(158, 129, 97) },
	{ "crane", "Crane", "uncommon", 2, "hybrid", "bird", 9, rgb(250, 250, 248), rgb(56, 56, 66), true },
	{ "capercaillie", "Capercaillie", "uncommon", 2, "walker", "bird", 9, rgb(89, 97, 118), rgb(56, 56, 69) },
	{ "eagle", "Eagle", "rare", 2, "flier", "bird", 12, rgb(104, 70, 46), rgb(246, 240, 226) },
	{ "peregrine", "Peregrine", "rare", 2, "flier", "bird", 12, rgb(144, 162, 194), rgb(101, 115, 149) },
	{ "griffin", "Griffin", "epic", 2, "hybrid", "beast", 16, rgb(231, 188, 105), rgb(249, 243, 229) },
	{ "huma", "Huma", "epic", 2, "flier", "bird", 16, rgb(215, 173, 253), rgb(173, 105, 236) },
	{ "thunderbird", "Thunderbird", "mythic", 2, "flier", "bird", 26, rgb(89, 101, 181), rgb(53, 60, 124) },
	-- Tundra (Ice)
	{ "penguin", "Penguin", "common", 3, "walker", "bird", 7, rgb(63, 80, 134), rgb(253, 253, 250), true },
	{ "arctic_bumblebee", "Arctic Bumblebee", "common", 3, "walker", "beast", 7, rgb(255, 229, 80), rgb(69, 63, 69) },
	{ "loon", "Loon", "common", 3, "walker", "bird", 7, rgb(63, 69, 85), rgb(253, 253, 250) },
	{ "snowy_owl", "Snowy Owl", "uncommon", 3, "hybrid", "bird", 9, rgb(101, 129, 173), rgb(253, 253, 250), true },
	{ "raven", "Raven", "uncommon", 3, "hybrid", "bird", 10, rgb(60, 60, 82), rgb(101, 89, 184) },
	{ "waxwing", "Waxwing", "uncommon", 3, "hybrid", "bird", 10, rgb(226, 194, 188), rgb(173, 173, 188) },
	{ "ice_wyvern", "Ice Wyvern", "rare", 3, "hybrid", "bird", 13, rgb(105, 89, 177), rgb(149, 236, 255) },
	{ "pink_prominent", "Pink Prominent", "rare", 3, "flier", "bird", 13, rgb(255, 170, 212), rgb(255, 236, 124) },
	{ "frost_roc", "Frost Roc", "epic", 3, "hybrid", "bird", 13, rgb(39, 134, 153), rgb(25, 93, 115), true },
	{ "frost_dragon", "Frost Dragon", "legendary", 3, "hybrid", "beast", 22, rgb(69, 166, 246), rgb(249, 252, 255) },
	-- Jungle Ruins (Earth)
	{ "dodo", "Dodo", "common", 4, "walker", "bird", 8, rgb(158, 173, 197), rgb(249, 243, 223) },
	{ "hoatzin", "Hoatzin", "common", 4, "walker", "bird", 8, rgb(191, 121, 101), rgb(134, 93, 85) },
	{ "cassowary", "Cassowary", "common", 4, "walker", "bird", 8, rgb(63, 63, 80), rgb(80, 158, 250), true },
	{ "toucan", "Toucan", "uncommon", 4, "hybrid", "bird", 10, rgb(60, 60, 75), rgb(69, 89, 162) },
	{ "shoebill", "Shoebill", "uncommon", 4, "walker", "bird", 10, rgb(177, 196, 218), rgb(137, 155, 182), true },
	{ "macaw", "Macaw", "rare", 4, "flier", "bird", 14, rgb(48, 162, 249), rgb(255, 226, 69) },
	{ "hummingbird", "Hummingbird", "rare", 4, "flier", "bird", 14, rgb(162, 105, 241), rgb(223, 206, 255) },
	{ "bird_of_paradise", "Bird of Paradise", "rare", 4, "hybrid", "bird", 14, rgb(48, 48, 63), rgb(63, 134, 229) },
	{ "ruin_gargoyle", "Ruin Gargoyle", "epic", 4, "hybrid", "beast", 18, rgb(223, 203, 166), rgb(173, 151, 118) },
	{ "feathered_serpent", "Feathered Serpent", "legendary", 4, "flier", "drifter", 23, rgb(248, 89, 97), rgb(255, 221, 80) },
	-- Coral Reef (Water)
	{ "seagull", "Seagull", "common", 5, "walker", "bird", 8, rgb(253, 253, 250), rgb(162, 170, 188) },
	{ "oystercatcher", "Oystercatcher", "common", 5, "walker", "bird", 8, rgb(63, 63, 80), rgb(253, 253, 250) },
	{ "flying_fish", "Flying Fish", "common", 5, "walker", "bird", 8, rgb(255, 149, 56), rgb(255, 162, 206) },
	{ "flying_squid", "Flying Squid", "uncommon", 5, "walker", "beast", 10, rgb(248, 124, 105), rgb(206, 75, 89), true },
	{ "pelican", "Pelican", "uncommon", 5, "walker", "bird", 11, rgb(255, 241, 236), rgb(254, 252, 249) },
	{ "frigatebird", "Frigatebird", "uncommon", 5, "hybrid", "bird", 11, rgb(56, 56, 75), rgb(101, 89, 153) },
	{ "flamingo", "Flamingo", "rare", 5, "hybrid", "bird", 14, rgb(255, 158, 188), rgb(248, 105, 158), true },
	{ "albatross", "Albatross", "rare", 5, "flier", "bird", 10, rgb(124, 126, 144), rgb(253, 253, 250) },
	{ "sky_manta", "Sky Manta", "epic", 5, "flier", "drifter", 19, rgb(255, 158, 124), rgb(255, 248, 231) },
	{ "tide_dragon", "Tide Dragon", "mythic", 5, "flier", "drifter", 29, rgb(255, 218, 153), rgb(218, 101, 56) },
	-- Geyser Flats (Fire)
	{ "cardinal", "Cardinal", "common", 6, "walker", "bird", 9, rgb(248, 63, 80), rgb(196, 48, 69) },
	{ "ground_hornbill", "Ground Hornbill", "common", 6, "walker", "bird", 9, rgb(63, 63, 75), rgb(97, 97, 108) },
	{ "vulture", "Vulture", "uncommon", 6, "hybrid", "bird", 11, rgb(93, 85, 89), rgb(144, 121, 101) },
	{ "roller", "Roller", "uncommon", 6, "hybrid", "bird", 11, rgb(69, 231, 239), rgb(80, 129, 241) },
	{ "secretary_bird", "Secretary Bird", "rare", 6, "walker", "bird", 15, rgb(221, 227, 236), rgb(63, 63, 80), true },
	{ "bennu", "Bennu", "rare", 6, "hybrid", "bird", 15, rgb(158, 179, 212), rgb(115, 134, 173), true },
	{ "cockatrice", "Cockatrice", "epic", 6, "hybrid", "bird", 20, rgb(39, 162, 166), rgb(255, 221, 80) },
	{ "stymphalian_bird", "Stymphalian Bird", "epic", 6, "hybrid", "bird", 16, rgb(173, 239, 221), rgb(218, 177, 89), true },
	{ "magma_dragon", "Magma Dragon", "legendary", 6, "hybrid", "beast", 25, rgb(89, 85, 89), rgb(134, 126, 126) },
	{ "phoenix", "Phoenix", "mythic", 6, "flier", "bird", 30, rgb(221, 173, 63), rgb(149, 111, 63) },
	-- Hidden (fusing only; no home biome)
	{ "cloud_puff", "Cloud Puff", "rare", 0, "flier", "drifter", 14, rgb(254, 254, 255), rgb(229, 240, 255) },
	{ "orb_stag", "Orb Stag", "legendary", 0, "hybrid", "beast", 18, rgb(89, 93, 177), rgb(139, 153, 231), true },
	{ "sky_whale", "Sky Whale", "mythic", 0, "flier", "drifter", 28, rgb(105, 184, 250), rgb(253, 253, 255) },
	{ "isle_turtle", "Isle Turtle", "mythic", 0, "flier", "drifter", 30, rgb(188, 144, 97), rgb(252, 247, 229) },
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
		tall = row[10] == true,
		key = (string.gsub(string.gsub(row[2], "(%a)(%a*)", function(a: string, b: string): string
			return string.upper(a) .. b
		end), " ", "")),
		hidden = row[4] == 0,
		modelReady = false,
	}
	table.insert(Creatures.list, creature)
	Creatures.byId[creature.id] = creature
	if not creature.hidden then
		table.insert(catchable[creature.rank], creature)
	end
end

-- Creatures cut from the roster keep working in old saves as the one that took their place.
local REPLACED: { [string]: string } = { puffin = "flying_squid" }

-- The creatures of a rank that a catch can give (never a hidden one).
function Creatures.catchable(rank: number): { Creature }
	return catchable[math.clamp(rank, 1, #catchable)]
end

function Creatures.get(id: any): Creature?
	return if type(id) == "string" then Creatures.byId[id] or Creatures.byId[REPLACED[id]] else nil
end

-- Whether a creature has the fused layers, Golden and Diamond (Nov 11: Common and Uncommon only,
-- the ones caught most often).
function Creatures.hasLayers(id: any): boolean
	local creature = Creatures.get(id)
	return creature ~= nil and creature.rank <= 2 and not creature.hidden
end

-- A creature's name for the screen. A Golden reads "Golden <name>", a Diamond "Diamond <name>".
function Creatures.name(id: any, golden: boolean?, diamond: boolean?): string
	local creature = Creatures.get(id)
	local name = if creature then creature.name else "Creature"
	return if diamond then `Diamond {name}` elseif golden then `Golden {name}` else name
end

-- The name with its article, for a sentence: "a Griffin", "an Eagle", "a Golden Penguin".
function Creatures.withArticle(id: any, golden: boolean?, diamond: boolean?): string
	local name = Creatures.name(id, golden, diamond)
	return if name:match("^[AEIOU]") then `an {name}` else `a {name}`
end

return Creatures
