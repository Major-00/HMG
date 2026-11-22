--!strict
-- Fusing (Nov 9, rules Nov 11): what three creatures fuse into. Pure rules, shared by the server
-- (CreatureService.FuseCreatures settles it) and the client (the cloud's button shows it first).
--   * Three of the same Common or Uncommon, same layer: plain -> its Golden, Golden -> its Diamond.
--   * Three of the same plain Rare or Epic -> a random catchable creature one rarity up.
--   * Three of the same plain Legendary -> a different Legendary, one you don't own yet if there is
--     one (Nov 12: fusing up stops at Legendary, so Mythics stay caught or fused from the hidden ones).
--   * The hidden chance (Tuning.Fuse.HIDDEN) rides only on fuses of plain creatures.
--   * Never fused: Diamonds, Mythics, hidden creatures, locked ones. The one exception is the
--     capstone (Tuning.Fuse.CAPSTONE): one Cloud Puff, one Orb Stag and one Sky Whale make the
--     Isle Turtle, every time.
--   Fusing.plan(three) -> Plan?, reason?   three: { creature } (save entries)
--   Fusing.preview(plan) -> "3 Penguins → Golden Penguin · Hidden: 1 in 50"
--   Fusing.trio(list, pick) -> the two others that fuse with `pick` from `list` (your hands), or nil

local Shared = script.Parent
local Creatures = require(Shared.Config.Creatures)
local Rarities = require(Shared.Config.Rarities)
local Tuning = require(Shared.Config.Tuning)

export type Plan = {
	kind: string, -- "golden" | "diamond" | "up" | "reroll" | "capstone"
	species: string?, -- the result's species when it's known before the roll (not for "up")
	rank: number, -- the result's rank
	from: string, -- the trio's species (the first one's for the capstone)
	hidden: { id: string, odds: number }?,
}

local Fusing = {}

local function layer(c: any): number
	return if c.diamond then 2 elseif c.golden then 1 else 0
end

local function capstone(three: { any }): boolean
	local need = {}
	for _, id in Tuning.Fuse.CAPSTONE.ingredients do
		need[id] = true
	end
	for _, c in three do
		if not need[c.species] or layer(c) ~= 0 then
			return false
		end
		need[c.species] = nil
	end
	return next(need) == nil
end

function Fusing.plan(three: { any }): (Plan?, string?)
	if #three ~= 3 then
		return nil, "needs three"
	end
	for _, c in three do
		if c.locked then
			return nil, "locked"
		end
		if Creatures.get(c.species) == nil then
			return nil, "unknown"
		end
	end
	if capstone(three) then
		local result = Creatures.get(Tuning.Fuse.CAPSTONE.result) :: any
		return { kind = "capstone", species = result.id, rank = result.rank, from = three[1].species }, nil
	end
	local first = three[1]
	local creature = Creatures.get(first.species) :: any
	for _, c in three do
		if Creatures.get(c.species) ~= creature or layer(c) ~= layer(first) then
			return nil, "not the same"
		end
	end
	if creature.hidden or creature.rank >= #Rarities then
		return nil, "can't be fused"
	end
	local l = layer(first)
	if l == 2 then
		return nil, "can't be fused"
	end
	if l == 1 then
		return { kind = "diamond", species = creature.id, rank = creature.rank, from = creature.id }, nil
	end
	local h = Tuning.Fuse.HIDDEN[creature.rank]
	local hidden = if h then { id = h[1], odds = h[2] } else nil
	if creature.rank <= 2 then
		return { kind = "golden", species = creature.id, rank = creature.rank, from = creature.id, hidden = hidden }, nil
	end
	if creature.rank >= 5 then
		return { kind = "reroll", rank = creature.rank, from = creature.id, hidden = hidden }, nil
	end
	return { kind = "up", rank = creature.rank + 1, from = creature.id, hidden = hidden }, nil
end

-- What a Legendary trio gives (the server rolls it): a different Legendary, one missing from
-- `index` if any is.
function Fusing.rerollPool(plan: Plan, index: { [string]: number }): { any }
	local all, missing = {}, {}
	for _, c in Creatures.catchable(plan.rank) do
		if c.id ~= plan.from then
			table.insert(all, c)
			if (index[c.id] or 0) == 0 then
				table.insert(missing, c)
			end
		end
	end
	return if #missing > 0 then missing else all
end

local function plural(name: string): string
	if name:match("[sxz]$") or name:match("[cs]h$") then
		return name .. "es"
	elseif name:match("[^aeiou]y$") then
		return name:sub(1, -2) .. "ies"
	end
	return name .. "s"
end

function Fusing.preview(plan: Plan): string
	local text
	if plan.kind == "capstone" then
		text = `Cloud Puff + Orb Stag + Sky Whale → {Creatures.name(plan.species)}`
	elseif plan.kind == "diamond" then
		text = `3 {plural(Creatures.name(plan.from, true))} → {Creatures.name(plan.species, false, true)}`
	elseif plan.kind == "golden" then
		text = `3 {plural(Creatures.name(plan.from))} → {Creatures.name(plan.species, true)}`
	elseif plan.kind == "reroll" then
		text = `3 {plural(Creatures.name(plan.from))} → a different Legendary`
	else
		local r = Rarities[plan.rank]
		local word = if r then r.displayName else "creature"
		text = `3 {plural(Creatures.name(plan.from))} → a random {word}`
	end
	if plan.hidden then
		text ..= ` · Hidden: 1 in {plan.hidden.odds}`
	end
	return text
end

-- From what you carry, the trio `pick` belongs to: two more of the same species and layer that
-- aren't locked, or the capstone's other two. Nil if `pick` has no trio.
function Fusing.trio(list: { any }, pick: any): { any }?
	if pick == nil then
		return nil
	end
	local same = { pick }
	for _, c in list do
		if c ~= pick and c.id ~= pick.id and c.species == pick.species and layer(c) == layer(pick) and not c.locked then
			table.insert(same, c)
			if #same == 3 then
				break
			end
		end
	end
	if #same == 3 and Fusing.plan(same) then
		return same
	end
	local parts = { pick }
	for _, id in Tuning.Fuse.CAPSTONE.ingredients do
		if id ~= pick.species then
			for _, c in list do
				if c.species == id and layer(c) == 0 and not c.locked then
					table.insert(parts, c)
					break
				end
			end
		end
	end
	if #parts == 3 and Fusing.plan(parts) then
		return parts
	end
	return nil
end

return Fusing
