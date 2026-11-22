--!strict
-- Template: the save a brand-new player starts with. On every load, ProfileStore
-- fills in any keys missing from an older save using these values.
-- Keep it in sync with shared/Types (PlayerData) and Migrations.CURRENT_VERSION.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Types = require(ReplicatedStorage.Shared.Types)

local Template: Types.PlayerData = {
	version = 5,

	power = 0,
	highestBiome = 1,
	pitcher = "fungo",
	trainLevel = 1,
	trainXp = 0,
	orbag = {},
	nextOrbId = 1,
	creatures = {},
	launcher = 1,
	orb = 1,
	ring = 1,
	homeTier = 1,
	stardust = 0,
	index = {},
	tips = {},
	funnel = {},
	week = { key = "", best = 0 },
	mythicDry = 0,
	cash = 0,
	homeCash = 0,

	settings = {
		music = true,
		sfx = true,
		lowGraphics = false,
		hideOthers = false,
		volume = 4, -- sound level, 0 to 5
	},

	lifetime = {
		swings = 0,
		bestDistance = 0,
		catches = 0,
		cashEarned = 0,
		homeCashEarned = 0,
		luckiest = 0,
	},

	firstJoin = 0,
	lastJoin = 0,
	lastOnline = 0,
}

return Template
