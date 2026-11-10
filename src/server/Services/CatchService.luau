--!strict
-- CatchService: the catch phase. On every final landing it rolls whether a winged creature
-- catches the orb, and which rarity (Formulas.rarityWeights: farther means rarer, and a better
-- orb luckier). Which creature it is gets decided when the orb opens (CreatureService). Luck only,
-- never skill (CLAUDE.md guardrail 5). The client plays the POV catch from the result
-- (CatchController). The caught orb takes a hand slot (save `orbag`; hand slots, Nov 9); while
-- every slot is taken (Formulas.handCount against handCap: orbs not opened yet plus creatures
-- not placed yet), landings catch nothing and pity pauses, until a creature is placed at home
-- or sold. The swing itself is never blocked.
--   A player's first catch comes on hit Catch.FIRST_ON_HIT, is baseline and plays the full POV.
--   PITY: after Catch.PITY - 1 lobs in a row with no catch, the next one catches (per session).
--   MYTHIC PITY: after Catch.MYTHIC_PITY catches in a row with no Mythic (save `mythicDry`), the
--   next catch is a Mythic, and it opens as one you don't own yet.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Formulas = require(Shared.Formulas)
local HookTypes = require(Shared.HookTypes)
local Rarities = require(Shared.Config.Rarities)
local Tuning = require(Shared.Config.Tuning)

local DataService = require(script.Parent.DataService)
local LandingService = require(script.Parent.LandingService)
local LeaderboardService = require(script.Parent.LeaderboardService)

local CatchService = {}

local dry: { [Player]: number } = {} -- hits in a row with no catch, this session
local rng = Random.new()

local function rollRarity(weights: { number }): number
	local total = 0
	for _, w in weights do
		total += w
	end
	local pick = rng:NextNumber() * total
	for i, w in weights do
		pick -= w
		if pick <= 0 then
			return i
		end
	end
	return 1
end

local function catcher(ctx: HookTypes.LandingContext): HookTypes.Catch?
	local data = DataService.Get(ctx.player)
	if data == nil then
		return nil
	end
	local c = Tuning.Catch
	if Formulas.handCount(data) >= Formulas.handCap(data) then
		return nil -- hands full: no catch, and pity waits (dry isn't counted)
	end
	local lifetime = data.lifetime
	local first = lifetime.catches == 0
	local index: number
	local odds = 1
	if first then
		-- The first catch waits for its hit (the first throw just teaches the launch), and it's
		-- always baseline, so it's yours at once at the Reveal Cloud.
		if lifetime.swings + 1 < c.FIRST_ON_HIT then
			return nil
		end
		index = if rng:NextNumber() < 0.5 then 1 else 2
	else
		local misses = dry[ctx.player] or 0
		if misses + 1 < c.PITY and rng:NextNumber() >= c.CHANCE then
			dry[ctx.player] = misses + 1
			return nil
		end
		local weights = Formulas.rarityWeights(ctx.landedAt, data)
		index = rollRarity(weights)
		-- how lucky it was: "1 in X" among catches at this distance with this orb
		local total = 0
		for _, w in weights do
			total += w
		end
		odds = math.max(1, math.floor(total / weights[index] + 0.5))
	end
	dry[ctx.player] = 0
	local pity = false
	if index < #Rarities and data.mythicDry >= c.MYTHIC_PITY then -- 700 catches with no Mythic: the next is one
		index = #Rarities
		pity = true
	end
	DataService.Update(ctx.player, "mythicDry", function(n)
		return if index == #Rarities then 0 else n + 1
	end)
	DataService.Update(ctx.player, "lifetime", function(l)
		l.catches += 1
		return l
	end)
	local rarity = Rarities[index]
	local orbId = data.nextOrbId
	DataService.Update(ctx.player, "nextOrbId", function(n)
		return n + 1
	end)
	DataService.Update(ctx.player, "orbag", function(bag)
		table.insert(bag, {
			id = orbId,
			rarity = rarity.id,
			rank = rarity.rank,
			biomeIndex = ctx.biomeIndex,
			caughtAt = os.time(),
			pity = if pity then true else nil,
			odds = if odds > 1 and not pity then odds else nil,
		})
		return bag
	end)
	if odds > 1 and not pity then
		LeaderboardService.ReportCatch(ctx.player, odds) -- the luckiest catch feeds its board
	end
	return {
		orbId = orbId,
		rarity = rarity.id,
		rank = rarity.rank,
		biomeIndex = ctx.biomeIndex,
		full = first or rarity.rank >= c.FULL_FROM,
		quick = not first and rarity.rank < c.FULL_FROM and lifetime.catches >= c.QUICK_AFTER,
		first = first,
	}
end

function CatchService.Start()
	LandingService.SetCatcher(catcher)
	Players.PlayerRemoving:Connect(function(player)
		dry[player] = nil
	end)
end

return CatchService
