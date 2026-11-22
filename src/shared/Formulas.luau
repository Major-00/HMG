--!strict
-- Formulas: pure math for the core loop. Every number comes from Config/Tuning.
-- The server uses these to decide stats; the client only uses them to draw the hit at once.

local Config = script.Parent.Config
local HookTypes = require(script.Parent.HookTypes)
local Tuning = require(Config.Tuning)
local Biomes = require(Config.Biomes)
local Creatures = require(Config.Creatures)

local Formulas = {}

-- A player's total Power multiplier. For now only the pitcher's bonus; launchers and boosts join
-- the product when they exist. Shared so the client can predict a hit exactly.
function Formulas.multiplier(_data: any, pitcherBonus: number): number
	return pitcherBonus
end

-- Power gained from one hit, given the player's total multiplier.
function Formulas.powerGain(multiplier: number): number
	return Tuning.Power.PER_HIT * multiplier
end

-- A save's upgrade tiers, clamped to the ladders (Tuning.Launchers, Orbs, Rings, HomeTiers).
local function tier(ladder: { any }, value: any): any
	local index = if type(value) == "number" then math.clamp(math.floor(value), 1, #ladder) else 1
	return ladder[index]
end

function Formulas.launcher(data: any): any
	return tier(Tuning.Launchers, data and data.launcher)
end

function Formulas.orb(data: any): any
	return tier(Tuning.Orbs, data and data.orb)
end

function Formulas.ring(data: any): any
	return tier(Tuning.Rings, data and data.ring)
end

-- Creature slots in this save's home.
function Formulas.homeSlots(data: any): number
	return tier(Tuning.HomeTiers, data and data.homeTier).slots
end

-- Reach: Power alone (Nov 12: launchers are looks). Distance comes from reach alone. `data` is
-- kept so callers needn't change if anything multiplies reach again.
function Formulas.reach(power: number, _data: any): number
	return math.max(power, 0)
end

-- Where a reach lands, in whole studs past the hit line: Reach.BIOMES[i] lands at biome i's
-- start, Reach.CLIFF at the closing cliff, a straight line between two of them. Nothing lands
-- past the cliff.
function Formulas.distanceAt(reach: number): number
	local starts = Tuning.BiomeStarts
	local needs = Tuning.Reach.BIOMES
	for i = #needs, 1, -1 do
		if reach >= needs[i] then
			local nextNeed = needs[i + 1] or Tuning.Reach.CLIFF
			local nextStart = starts[i + 1] or Tuning.LANE_END
			local share = math.clamp((reach - needs[i]) / (nextNeed - needs[i]), 0, 1)
			return math.floor(starts[i] + share * (nextStart - starts[i]))
		end
	end
	return 0
end

-- Lob distance in whole studs for a total Power (after the lob's own +Power) on this save.
function Formulas.distance(power: number, data: any): number
	return Formulas.distanceAt(Formulas.reach(power, data))
end

-- The reach that lands at the far end of biome `biomeIndex` (the next biome's start, or the
-- cliff). The Lob Rings train at full speed up to the end of your farthest biome.
function Formulas.reachToLeave(biomeIndex: number): number
	local needs = Tuning.Reach.BIOMES
	return needs[math.clamp(biomeIndex, 1, #needs) + 1] or Tuning.Reach.CLIFF
end

-- The Lob Rings run slow once your reach already lands past the end of your farthest biome:
-- hits at home never catch, so training alone never carries you through the lane.
function Formulas.ringSlow(data: any): boolean
	return Formulas.reach(data.power, data) >= Formulas.reachToLeave(data.highestBiome)
end

-- Seconds between hits at the Lob Rings for this save.
function Formulas.ringBeat(data: any): number
	local t = Tuning.RingTraining
	return if Formulas.ringSlow(data) then t.BEAT / t.SLOW else t.BEAT
end

-- The world a save plays. There is one world: the island's lane.
function Formulas.world(_data: any): number
	return 1
end

-- The biome list for `world` (default 1; past the last world, the last one).
function Formulas.biomes(world: number?): { HookTypes.BiomeConfig }
	return Biomes[math.clamp(world or 1, 1, #Biomes)]
end

-- Index (1-based, Config/Biomes order) of the biome at `distance` in `world` (default 1).
function Formulas.biomeIndexAt(distance: number, world: number?): number
	local starts = Tuning.BiomeStarts
	local index = 1
	for i = 1, math.min(#starts, #Formulas.biomes(world)) do
		if distance >= starts[i] then
			index = i
		end
	end
	return index
end

function Formulas.biomeNameAt(distance: number, world: number?): string
	return Formulas.biomes(world)[Formulas.biomeIndexAt(distance, world)].displayName
end

-- The Fungo swing tier for a Power total (Tuning.Fungo.TIERS): the last tier whose minPower it
-- reaches, and its number. Visual and audio only; it never changes a result or the cycle time.
function Formulas.swingTier(power: number): (any, number)
	local tiers = Tuning.Fungo.TIERS
	local index = 1
	for i, tier in tiers do
		if power >= tier.minPower then
			index = i
		end
	end
	return tiers[index], index
end

-- Seconds the ball is in the air for a hit, before slow-motion.
function Formulas.airTime(distance: number): number
	local f = Tuning.Flight
	return math.clamp(f.MIN_TIME + math.max(distance, 0) * f.SECONDS_PER_STUD, f.MIN_TIME, f.MAX_TIME)
end

-- Seconds the ball is in the air including the slow-motion at the end.
function Formulas.slowedAirTime(distance: number): number
	local c = Tuning.Camera
	local base = Formulas.airTime(distance)
	return base + base * c.SLOWMO_PORTION * (1 / c.SLOWMO_SPEED - 1)
end

-- The POV catch's timeline (Nov 7, slowed): when each beat happens, in seconds from the landing
-- hold's start. It flies down (longer in the full POV: Rare and up, or a player's first), settles,
-- looks one way, pauses, looks the other (all longer the rarer: Tuning.Reveal.LOOK), snaps onto
-- the orb and sizes it up, then steps in toward it, a step at a time, while the orb flashes with
-- each step; at `grab` the orb bangs its light into its eyes (a white-out, blinded, caught) and
-- the view comes back on the orb glowing in the rarity's colour. The client plays it
-- (CatchController); the server times the next ball by `total` (revealTime), so both agree.
export type CatchBeats = {
	total: number,
	land: number,
	settle: number,
	look1: number,
	hold: number,
	look2: number,
	spot: number,
	lock: number,
	go: number,
	steps: number,
	grab: number,
	blink: number?,
}

function Formulas.catchBeats(catch: any): CatchBeats
	local r = Tuning.Reveal
	local L = r.LOOK
	local rank = math.clamp(if type(catch.rank) == "number" then catch.rank else 1, 1, 6)
	local full = catch.full == true
	local up = rank - 1
	local land = if full then L.FLY_FULL else L.FLY
	local settle = land + 0.3
	local look1 = settle + L.LOOK1 + L.PER_RANK1 * up
	local hold = look1 + L.PAUSE + L.PER_RANK_PAUSE * up
	local look2 = hold + L.LOOK2 + L.PER_RANK2 * up
	local spot = look2 + 0.1
	local lock = spot + 0.22
	local go = lock + L.SIZE_UP + L.PER_RANK_SIZE * up
	local steps = L.STEPS + math.floor(rank / 2)
	local grab = go + L.STEP_TIME * steps
	-- A quick catch (a Common or Uncommon once you've seen a few): the same scene, played faster.
	local k = if catch.quick == true then r.QUICK else 1
	return {
		total = (grab + L.AFTER) * k,
		land = land * k,
		settle = settle * k,
		look1 = look1 * k,
		hold = hold * k,
		look2 = look2 * k,
		spot = spot * k,
		lock = lock * k,
		go = go * k,
		steps = steps,
		grab = grab * k,
		blink = if full then (land + 0.45) * k else nil,
	}
end

-- Seconds the camera holds on the landing: the POV catch's whole timeline (catchBeats) for a
-- catch, else the short hold of a landing that can't catch (full hands, the lob before the
-- first catch).
function Formulas.revealTime(catch: any?): number
	if type(catch) == "table" then
		return Formulas.catchBeats(catch).total
	end
	return Tuning.Reveal.EMPTY
end

-- Seconds a catch adds after the landing hold (Nov 7): the signal at the landing and the return
-- shot at the batter (Tuning.Orbag). Nothing when nothing was caught.
function Formulas.receiveTime(catch: any?): number
	if type(catch) == "table" and type(catch.orbId) == "number" then
		return Tuning.Orbag.SIGNAL_TIME + Tuning.Orbag.RECEIVE_TIME
	end
	return 0
end

-- Hand slots (Nov 9): how many are taken (orbs not opened yet, plus creatures not placed yet) ...
function Formulas.handCount(data: any): number
	local n = #data.orbag
	for _, c in data.creatures do
		if c.x == nil then
			n += 1
		end
	end
	return n
end

-- ... and how many this save has. Everyone has Hands.START until a pass raises it (to Hands.MAX
-- at most).
function Formulas.handCap(_data: any): number
	return math.min(Tuning.Hands.START, Tuning.Hands.MAX)
end

-- Cash a second one creature earns in a home: by rarity, x Cash.GOLDEN for a Golden, x Cash.DIAMOND for a Diamond.
function Formulas.creatureCash(creature: any): number
	local base = Tuning.Cash.PER_SECOND[creature.rarity] or 0
	return if creature.diamond then base * Tuning.Cash.DIAMOND elseif creature.golden then base * Tuning.Cash.GOLDEN else base
end

-- How many biome pages of the Index this save has finished: every catchable creature of that
-- biome revealed at least once (the hidden ones never count).
function Formulas.pagesDone(data: any): number
	local index = (data and data.index) or {}
	local total: { [number]: number } = {}
	local found: { [number]: number } = {}
	for _, c in Creatures.list do
		if not c.hidden then
			total[c.biome] = (total[c.biome] or 0) + 1
			if (index[c.id] or 0) > 0 then
				found[c.biome] = (found[c.biome] or 0) + 1
			end
		end
	end
	local done = 0
	for biome, n in total do
		if (found[biome] or 0) >= n then
			done += 1
		end
	end
	return done
end

-- Cash a second from this save's home: every creature placed there, plus Index.PAGE_BONUS for
-- each finished biome page.
function Formulas.cashRate(data: any): number
	local rate = 0
	for _, c in data.creatures do
		if c.x ~= nil then
			rate += Formulas.creatureCash(c)
		end
	end
	return rate * (1 + Tuning.Index.PAGE_BONUS * Formulas.pagesDone(data))
end

-- Cash a creature sells for: Cash.SELL_SECONDS of what it earns. 0: it can't be sold.
function Formulas.sellPrice(creature: any): number
	if Tuning.Cash.NO_SELL[creature.rarity] then
		return 0
	end
	return Formulas.creatureCash(creature) * Tuning.Cash.SELL_SECONDS
end

-- Luck at a landing distance: farther lobs catch rarer creatures, up to Catch.LUCK_CAP at the
-- cliff, times the orb's Luck (Tuning.Orbs). `data` nil: the distance's Luck alone.
function Formulas.luck(distance: number, data: any?): number
	local c = Tuning.Catch
	local base = math.min(1 + math.max(distance, 0) * c.LUCK_PER_STUD, c.LUCK_CAP)
	return base * Formulas.orb(data).luck
end

-- The rarity weights at a landing distance (Tuning.Catch.WEIGHTS with Luck applied). The server
-- rolls with these, and an odds screen must show these same numbers (CLAUDE.md, odds first).
function Formulas.rarityWeights(distance: number, data: any?): { number }
	local c = Tuning.Catch
	local luck = Formulas.luck(distance, data)
	local weights = table.clone(c.WEIGHTS)
	for i = c.LUCKY_FROM, #weights do
		weights[i] *= luck
	end
	return weights
end

-- Seconds the camera takes to come back to the batter after the hold: a swoop, or a fade cut
-- for long hits.
function Formulas.returnTime(distance: number): number
	local c = Tuning.Camera
	return if distance > c.CUT_BEYOND then c.CUT_TIME else c.RETURN_TIME
end

-- Seconds from contact until the ball-cam is back on the batter, with a hold of `reveal` seconds
-- at the landing (default Reveal.EMPTY). The server uses this to time the next pitch, so it must
-- match the client's camera.
function Formulas.ballCamTime(distance: number, reveal: number?): number
	return Formulas.slowedAirTime(distance) + (reveal or Tuning.Reveal.EMPTY) + Formulas.returnTime(distance)
end

return Formulas
