-- Offline tests for the pure modules (no Studio needed). From the repo root:
--   rojo build default.project.json -o build/test.rbxl && lune run tools/tests/run.luau
-- It loads the built place, gives each ModuleScript a working `require`, and checks the numbers
-- the game depends on: distance by reach, Luck, the roster, the number format, save migrations.

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local process = require("@lune/process")

local game = roblox.deserializePlace(fs.readFile("build/test.rbxl"))
local cache = {}

local function requireModule(module)
	if cache[module] == nil then
		local env = {
			script = module,
			game = game,
			require = requireModule,
			Color3 = roblox.Color3,
			Vector3 = roblox.Vector3,
			Vector2 = roblox.Vector2,
			CFrame = roblox.CFrame,
			UDim2 = roblox.UDim2,
			Font = roblox.Font,
			Enum = roblox.Enum,
			Instance = roblox.Instance,
			Random = { new = function()
				return { NextNumber = function() return math.random() end, NextInteger = function(_, a, b) return math.random(a, b) end }
			end },
			warn = print,
		}
		local fn = luau.load(module.Source, { debugName = module:GetFullName(), environment = env })
		cache[module] = { value = fn() }
	end
	return cache[module].value
end

local Shared = game:GetService("ReplicatedStorage").Shared
local Server = game:GetService("ServerScriptService").Server
local failed, passed = 0, 0

local function check(name: string, got: any, want: any)
	if got == want then
		passed += 1
	else
		failed += 1
		print(`FAIL  {name}: got {tostring(got)}, want {tostring(want)}`)
	end
end

local Tuning = requireModule(Shared.Config.Tuning)
local Formulas = requireModule(Shared.Formulas)
local Creatures = requireModule(Shared.Config.Creatures)
local UiTheme = requireModule(Shared.UiTheme)
local Migrations = requireModule(Server.Data.Migrations)

-- Distance by reach (Nov 13: reach is Power alone; launchers are looks)
check("reach 0", Formulas.distanceAt(0), 0)
check("power 1, no launcher", Formulas.distance(1, nil), 23)
check("reach 8 lands in the Highlands", Formulas.distanceAt(8), 190)
check("reach 60 lands in the Tundra", Formulas.distanceAt(60), 440)
check("reach 370 lands in the Jungle Ruins", Formulas.distanceAt(370), 752)
check("reach 4,000 lands in the Coral Reef", Formulas.distanceAt(4000), 1127)
check("reach 13,500 lands in the Geyser Flats", Formulas.distanceAt(13500), 1596)
check("the cliff", Formulas.distanceAt(36000), 2277)
check("past the cliff", Formulas.distanceAt(9e9), 2277)
check("a launcher doesn't change reach", Formulas.distance(8, { launcher = 5 }), Formulas.distance(8, nil))
check("a bad launcher tier changes nothing", Formulas.distance(10, { launcher = 99 }), Formulas.distanceAt(10))
check("eight launchers, one per look", #Tuning.Launchers, 8)
local last = -1
for power = 0, 200000, 97 do
	local d = Formulas.distance(power, nil)
	if d < last then
		check("distance never goes down", power, "monotonic")
	end
	last = d
end
check("biome at 190", Formulas.biomeIndexAt(190), 2)
check("reach to leave the Meadow", Formulas.reachToLeave(1), 8)
check("reach to leave the Geyser Flats", Formulas.reachToLeave(6), 36000)

-- The catch scene's length
local slow = Formulas.catchBeats({ rank = 1, full = false })
local quick = Formulas.catchBeats({ rank = 1, full = false, quick = true })
check("a quick catch is shorter", quick.total < slow.total, true)
check("a quick catch keeps its steps", quick.steps, slow.steps)
check("a Mythic's scene is the longest", Formulas.catchBeats({ rank = 6, full = true }).total > slow.total, true)

-- Luck
check("Luck on the pad", Formulas.luck(0, nil), 1)
check("Luck at the cliff", Formulas.luck(2277, nil), 8)
check("Luck is capped", Formulas.luck(99999, nil), 8)
check("the best orb doubles Luck", Formulas.luck(2277, { orb = 6 }), 16)
local w = Formulas.rarityWeights(2277, nil)
check("Common weight untouched by Luck", w[1], 66.5)
check("Rare weight x8 at the cliff", w[3], 32)

-- Ladders and homes
check("home slots, tier 1", Formulas.homeSlots({ homeTier = 1 }), 10)
check("home slots, tier 6", Formulas.homeSlots({ homeTier = 6 }), 15)
check("home slots never pass 15", Formulas.homeSlots({ homeTier = 40 }), 15)
check("swing tier at 49", select(2, Formulas.swingTier(49)), 1)
check("swing tier at 50", select(2, Formulas.swingTier(50)), 2)
check("swing tier at 36,000 (the cliff)", select(2, Formulas.swingTier(36000)), 5)
check("swing tier just under the cliff", select(2, Formulas.swingTier(35999)), 4)
check("six rings", #Tuning.Rings, 6)

-- Cash
check("a Rare earns 10", Formulas.creatureCash({ rarity = "rare" }), 10)
check("a Diamond Common earns 16 times", Formulas.creatureCash({ rarity = "common", diamond = true }), 16 * Formulas.creatureCash({ rarity = "common" }))
check("Commons have the layers", Creatures.hasLayers("rooster"), true)
check("Rares have no layers", Creatures.hasLayers("swan"), false)
check("Diamond name", Creatures.name("penguin", false, true), "Diamond Penguin")
check("a Golden Rare earns 40", Formulas.creatureCash({ rarity = "rare", golden = true }), 40)
check("a Rare sells for 2 minutes", Formulas.sellPrice({ rarity = "rare" }), 1200)
check("a Mythic can't be sold", Formulas.sellPrice({ rarity = "mythic" }), 0)
-- Fusing (Nov 12; Shared/Fusing)
do
	local Fusing = requireModule(Shared.Fusing)
	local function c(species, extra)
		local t = { species = species }
		for k, v in extra or {} do
			t[k] = v
		end
		return t
	end
	local p = Fusing.plan({ c("penguin"), c("penguin"), c("penguin") })
	check("3 Penguins make a Golden", p and p.kind, "golden")
	check("a Common trio's hidden is the Cloud Puff", p and p.hidden and p.hidden.id, "cloud_puff")
	check("preview", p and Fusing.preview(p), "3 Penguins → Golden Penguin · Hidden: 1 in 50")
	local d = Fusing.plan({ c("penguin", { golden = true }), c("penguin", { golden = true }), c("penguin", { golden = true }) })
	check("3 Goldens make a Diamond", d and d.kind, "diamond")
	check("no hidden chance on Goldens", d and d.hidden, nil)
	check("Diamonds don't fuse", Fusing.plan({ c("penguin", { diamond = true }), c("penguin", { diamond = true }), c("penguin", { diamond = true }) }), nil)
	check("mixed layers don't fuse", Fusing.plan({ c("penguin", { golden = true }), c("penguin"), c("penguin") }), nil)
	check("locked never fuses", Fusing.plan({ c("penguin", { locked = true }), c("penguin"), c("penguin") }), nil)
	local up = Fusing.plan({ c("swan"), c("swan"), c("swan") })
	check("3 Rares fuse up", up and up.kind, "up")
	check("... into an Epic", up and up.rank, 4)
	check("... Orb Stag 1 in 25", up and up.hidden and up.hidden.odds, 25)
	local legend = Fusing.plan({ c("bloom_dragon"), c("bloom_dragon"), c("bloom_dragon") })
	check("3 Legendaries give a different Legendary", legend and legend.kind, "reroll")
	check("... with the Sky Whale chance", legend and legend.hidden and legend.hidden.id, "sky_whale")
	local pool = legend and Fusing.rerollPool(legend, { bloom_dragon = 3 }) or {}
	local same = false
	for _, x in pool do
		same = same or x.id == "bloom_dragon"
	end
	check("never the same one back", same, false)
	check("Mythics don't fuse", Fusing.plan({ c("sky_whale"), c("sky_whale"), c("sky_whale") }), nil)
	local cap = Fusing.plan({ c("orb_stag"), c("cloud_puff"), c("sky_whale") })
	check("the capstone", cap and cap.species, "isle_turtle")
	local hands = { c("penguin", { id = 1 }), c("penguin", { id = 2 }), c("swan", { id = 3 }), c("penguin", { id = 4 }) }
	local trio = Fusing.trio(hands, hands[2])
	check("a trio from the hands", trio and #trio, 3)
	check("no trio for a single", Fusing.trio(hands, hands[3]), nil)
end

-- the Index page reward (Nov 10): +5% creature Cash for each finished biome page
do
	local home = { { rarity = "rare", x = 1, z = 1 }, { rarity = "rare" } } -- one placed, one in hand
	check("only placed creatures earn", Formulas.cashRate({ creatures = home, index = {} }), 10)
	local meadow = { rooster = 1, duck = 2, peacock = 1, swan = 1, pegasus = 1, quail = 1, hoopoe = 1, magpie = 1, golden_pheasant = 1 }
	check("nine of ten is not a page", Formulas.pagesDone({ index = meadow }), 0)
	meadow.bloom_dragon = 1
	check("all ten is a page", Formulas.pagesDone({ index = meadow }), 1)
	check("a finished page adds 5%", Formulas.cashRate({ creatures = home, index = meadow }), 10.5)
end

-- The roster
check("64 creatures", #Creatures.list, 64)
local pyramid = { 17, 15, 13, 8, 4, 3 }
for rank, want in pyramid do
	check(`catchable at rank {rank}`, #Creatures.catchable(rank), want)
end
local perBiome = {}
for _, c in Creatures.list do
	perBiome[c.biome] = (perBiome[c.biome] or 0) + 1
	if c.rank == 1 and c.moves ~= "walker" then
		check(`no Common flies ({c.name})`, c.moves, "walker")
	end
	if c.rank == 6 and c.moves ~= "flier" then
		check(`every Mythic flies ({c.name})`, c.moves, "flier")
	end
end
for biome = 1, 6 do
	check(`ten creatures in biome {biome}`, perBiome[biome], 10)
end
check("four hidden", perBiome[0], 4)
check("name", Creatures.name("griffin"), "Griffin")
check("Golden name", Creatures.name("penguin", true), "Golden Penguin")
check("unknown name", Creatures.name(nil), "Creature")
check("an Eagle", Creatures.withArticle("eagle"), "an Eagle")
check("a Griffin", Creatures.withArticle("griffin"), "a Griffin")
check("a cut creature still resolves", (Creatures.get("puffin") :: any).id, "flying_squid")
check("a key is one word", (Creatures.get("bird_of_paradise") :: any).key, "BirdOfParadise")

-- The number format
for _, pair in { { 0, "0" }, { 950, "950" }, { 1000, "1K" }, { 1234, "1.23K" }, { 34567, "34.5K" }, { 120000, "120K" },
	{ 3700000, "3.7M" }, { 16000000, "16M" }, { 1500000000, "1.5B" }, { 2.5e12, "2.5T" }, { 7e15, "7Qa" }, { 999999, "999K" } } do
	check(`format {pair[1]}`, UiTheme.format(pair[1]), pair[2])
end

-- Save migration, version 4 to 5
local save = {
	version = 4, power = 319, cash = 5112011, orbag = {},
	creatures = { { id = 3, rarity = "common", rank = 1, biomeIndex = 1 }, { id = 8, rarity = "epic", rank = 4, biomeIndex = 2, x = 1, z = 2 } },
}
local ok = Migrations.Run(save)
check("migration runs", ok, true)
check("migrated version", save.version, 5)
check("power kept", save.power, 319)
check("a Common got a Common species", Creatures.byId[save.creatures[1].species].rank, 1)
check("an Epic got an Epic species", Creatures.byId[save.creatures[2].species].rank, 4)
check("placed creature keeps its spot", save.creatures[2].x, 1)
check("index starts with what the save holds", save.index[save.creatures[1].species], 1)
check("current save untouched", Migrations.Run({ version = 5 }), true)
check("a newer save is refused", select(2, Migrations.Run({ version = 6 })), "newer")

print(`{passed} passed, {failed} failed`)
process.exit(if failed > 0 then 1 else 0)
