--!strict
-- CreatureService (Nov 7): opening orbs and the creatures in your home.
--   * OpenOrb: on the Reveal Cloud (within RevealCloud.RADIUS of its middle, checked here), the
--     oldest orb in your hand slots opens: it becomes a creature in the save (`creatures`, not
--     placed yet; it keeps its hand slot until it's placed or sold). At most one every
--     RevealCloud.MIN_GAP seconds. Which creature it is gets rolled here, at the opening, so
--     nothing gives it away before the crack: half the time (Catch.BIOME_LEAN, Nov 12) one of the
--     creatures of the biome the orb landed in, of its rarity; otherwise any of that rarity. It joins the Index and pays Stardust.
--   * PlaceCreature(id, x, z): puts one of your unplaced creatures on your home's floor, inside
--     the fence (Homes, MARGIN), facing the front. Only while you stand inside your own home
--     (Nov 10: placing is something you walk home and do). A home holds Formulas.homeSlots.
--   * LockCreature(id, locked): a locked creature can't be sold or fused.
--   * FuseCreatures({ id, id, id }): on the Reveal Cloud, three creatures from your hand slots fuse
--     by Shared/Fusing's rules (hidden chance rolled here). The three leave the save, the result
--     takes one of their slots (unplaced) and joins the Index ("<id>", "<id>:golden",
--     "<id>:diamond"); all saved before the client plays the scene.
--   * SellCreature(id): sells one of your creatures, in hand or at home, for Formulas.sellPrice
--     (Cash.SELL_SECONDS of its Cash; Mythics can't be sold). With a full home it's the way to
--     free a hand slot.
--   * Every placed creature is in its owner's home for everyone (Workspace.Homes, one model
--     each, CreatureLook), from the moment they join until they leave. Each client moves them
--     by movement type on its own (HomeController); the server only says where each one lives.
--   * A player whose home holds a creature spawns there from then on (WorldService.RefreshSpawn).
-- The client sends only which creature and where; every check is here.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local CreatureLook = require(Shared.CreatureLook)
local Creatures = require(Shared.Config.Creatures)
local Formulas = require(Shared.Formulas)
local Fusing = require(Shared.Fusing)
local HomeZone = require(Shared.HomeZone)
local Remotes = require(Shared.Remotes)
local Tuning = require(Shared.Config.Tuning)

local Services = script.Parent
local DataService = require(Services.DataService)
local FunnelService = require(Services.FunnelService)
local WorldService = require(Services.WorldService)

local CreatureService = {}

local folder: Folder
local lastOpen: { [Player]: number } = {}
local rng = Random.new()

-- Which creature an orb opens as. A pity orb picks among the ones this save has never revealed,
-- while there are any. Otherwise, half the time (Catch.BIOME_LEAN) one of its landing biome's
-- creatures of its rarity, if that biome has any; else any catchable creature of its rarity.
local function rollSpecies(data: any, orb: any): string
	local pool = Creatures.catchable(orb.rank)
	if not orb.pity and type(orb.biomeIndex) == "number" and rng:NextNumber() < Tuning.Catch.BIOME_LEAN then
		local home = {}
		for _, creature in pool do
			if creature.biome == orb.biomeIndex then
				table.insert(home, creature)
			end
		end
		if #home > 0 then
			pool = home
		end
	end
	if orb.pity then
		local fresh = {}
		for _, creature in pool do
			if (data.index[creature.id] or 0) == 0 then
				table.insert(fresh, creature)
			end
		end
		if #fresh > 0 then
			pool = fresh
		end
	end
	return pool[rng:NextInteger(1, #pool)].id
end
local shown: { [Player]: { [number]: Model } } = {}

-- Your home's floor, inside the fence: x0, x1, z0, z1 (lane n's home is home n).
function CreatureService.HomeRect(lane: number): (number, number, number, number)
	return HomeZone.floor(lane)
end

local function show(player: Player, creature: any)
	if creature.x == nil then
		return
	end
	local mine = shown[player]
	if mine == nil then
		mine = {}
		shown[player] = mine
	end
	if mine[creature.id] then
		return
	end
	local model = CreatureLook.build(creature.species, creature.golden, creature.diamond)
	model.Name = `{player.UserId}_{creature.id}`
	model:SetAttribute("Owner", player.UserId)
	model:SetAttribute("Rarity", creature.rarity)
	-- the client moves it from here (HomeController: its spot, its creature, its owner's home)
	model:SetAttribute("Species", creature.species)
	model:SetAttribute("Lane", WorldService.GetLane(player))
	model:SetAttribute("Spot", Vector3.new(creature.x, 0, creature.z))
	model:PivotTo(CFrame.new(creature.x, 0, creature.z) * CFrame.Angles(0, math.pi, 0)) -- facing the front (+Z)
	model.Parent = folder
	mine[creature.id] = model
end

local function showAll(player: Player)
	local data = DataService.Get(player)
	if data then
		for _, c in data.creatures do
			show(player, c)
		end
	end
end

local function placedCount(data: any): number
	local n = 0
	for _, c in data.creatures do
		if c.x ~= nil then
			n += 1
		end
	end
	return n
end

local function onCloud(player: Player): boolean
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root == nil or not root:IsA("BasePart") then
		return false
	end
	local c = Tuning.RevealCloud
	local p = root.Position
	-- a little slack for latency
	return Vector2.new(p.X - c.CENTER.X, p.Z - c.CENTER.Z).Magnitude <= c.RADIUS + 4
end

local function openOrb(player: Player, id: unknown): any
	local data = DataService.Get(player)
	if data == nil then
		return { ok = false, err = "not loaded" }
	end
	if #data.orbag == 0 then
		return { ok = false, err = "empty" }
	end
	if not onCloud(player) then
		return { ok = false, err = "not on the cloud" }
	end
	local now = os.clock()
	if now - (lastOpen[player] or 0) < Tuning.RevealCloud.MIN_GAP then
		return { ok = false, err = "too soon" }
	end
	lastOpen[player] = now
	-- the orb you hold in your hand if you hold one, else the oldest
	local at = 1
	if type(id) == "number" then
		for i, o in data.orbag do
			if o.id == id then
				at = i
			end
		end
	end
	local orb = data.orbag[at]
	DataService.Update(player, "orbag", function(bag)
		table.remove(bag, at)
		return bag
	end)
	local species = rollSpecies(data, orb)
	local creature = { id = orb.id, species = species, rarity = orb.rarity, rank = orb.rank, biomeIndex = orb.biomeIndex }
	DataService.Update(player, "creatures", function(list)
		table.insert(list, creature)
		return list
	end)
	local isNew = (data.index[species] or 0) == 0
	DataService.Update(player, "index", function(index)
		index[species] = (index[species] or 0) + 1
		return index
	end)
	local stardust = Tuning.Stardust.PER_ORB[orb.rank] or 0
	DataService.Update(player, "stardust", function(v)
		return v + stardust
	end)
	-- everyone else sees it opened from where they stand (RevealController, "OtherReveal")
	local seen = { player = player.UserId, rank = orb.rank, species = species }
	for _, other in Players:GetPlayers() do
		if other ~= player then
			Remotes.Event("OtherReveal"):FireClient(other, seen)
		end
	end
	FunnelService.Step(player, "reveal")
	return { ok = true, creature = creature, isNew = isNew, stardust = stardust }
end

local lastFuse: { [Player]: number } = {}

local function fuseCreatures(player: Player, ids: unknown): any
	if type(ids) ~= "table" or #(ids :: any) ~= 3 then
		return { ok = false, err = "bad" }
	end
	local data = DataService.Get(player)
	if data == nil then
		return { ok = false, err = "not loaded" }
	end
	if not onCloud(player) then
		return { ok = false, err = "not on the cloud" }
	end
	local now = os.clock()
	if now - (lastFuse[player] or 0) < Tuning.Fuse.MIN_GAP then
		return { ok = false, err = "too soon" }
	end
	-- three different creatures of yours, all in your hands
	local three, seen = {}, {}
	for _, id in ids :: { any } do
		if type(id) ~= "number" or seen[id] then
			return { ok = false, err = "bad" }
		end
		seen[id] = true
		for _, c in data.creatures do
			if c.id == id and c.x == nil then
				table.insert(three, c)
			end
		end
	end
	if #three ~= 3 then
		return { ok = false, err = "not in your hands" }
	end
	local plan, why = Fusing.plan(three)
	if plan == nil then
		return { ok = false, err = why }
	end
	lastFuse[player] = now
	local species, golden, diamond, hidden = plan.species, false, false, false
	if plan.hidden and math.random(plan.hidden.odds) == 1 then
		species, hidden = plan.hidden.id, true
	elseif plan.kind == "golden" then
		golden = true
	elseif plan.kind == "diamond" then
		diamond = true
	elseif plan.kind == "up" then
		local pool = Creatures.catchable(plan.rank)
		species = pool[math.random(#pool)].id
	elseif plan.kind == "reroll" then
		local pool = Fusing.rerollPool(plan, data.index)
		species = pool[math.random(#pool)].id
	end
	local result = Creatures.get(species) :: any
	local id = data.nextOrbId
	DataService.Update(player, "nextOrbId", function(n)
		return n + 1
	end)
	local creature: any = {
		id = id,
		species = result.id,
		rarity = result.rarity,
		rank = result.rank,
		biomeIndex = three[1].biomeIndex,
		golden = if golden then true else nil,
		diamond = if diamond then true else nil,
	}
	DataService.Update(player, "creatures", function(list)
		for i = #list, 1, -1 do
			if seen[list[i].id] then
				table.remove(list, i)
			end
		end
		table.insert(list, creature)
		return list
	end)
	local key = if diamond then result.id .. ":diamond" elseif golden then result.id .. ":golden" else result.id
	local isNew = (data.index[key] or 0) == 0
	DataService.Update(player, "index", function(index)
		index[key] = (index[key] or 0) + 1
		return index
	end)
	local others = { player = player.UserId, rank = result.rank, species = result.id, fused = true }
	for _, other in Players:GetPlayers() do
		if other ~= player then
			Remotes.Event("OtherReveal"):FireClient(other, others)
		end
	end
	return { ok = true, creature = creature, isNew = isNew, hidden = hidden, kind = plan.kind, gone = ids }
end

local function placeCreature(player: Player, id: unknown, x: unknown, z: unknown): any
	if type(id) ~= "number" or type(x) ~= "number" or type(z) ~= "number" or x ~= x or z ~= z then
		return { ok = false, err = "bad" }
	end
	local data = DataService.Get(player)
	local lane = WorldService.GetLane(player)
	if data == nil or lane == nil then
		return { ok = false, err = "not ready" }
	end
	local x0, x1, z0, z1 = CreatureService.HomeRect(lane)
	if x < x0 or x > x1 or z < z0 or z > z1 then
		return { ok = false, err = "outside" }
	end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root == nil or not root:IsA("BasePart") or not HomeZone.inside(lane, root.Position) then
		return { ok = false, err = "not home" }
	end
	if placedCount(data) >= Formulas.homeSlots(data) then
		return { ok = false, err = "full" }
	end
	local target = nil
	for _, c in data.creatures do
		if c.id == id and c.x == nil then
			target = c
		end
	end
	if target == nil then
		return { ok = false, err = "no such creature" }
	end
	local first = placedCount(data) == 0
	DataService.Update(player, "creatures", function(list)
		for _, c in list do
			if c.id == id then
				c.x = math.floor(x * 10 + 0.5) / 10
				c.z = math.floor(z * 10 + 0.5) / 10
			end
		end
		return list
	end)
	show(player, target)
	FunnelService.Step(player, "placed")
	if first then
		WorldService.RefreshSpawn(player)
	end
	return { ok = true }
end

local function sellCreature(player: Player, id: unknown): any
	if type(id) ~= "number" then
		return { ok = false, err = "bad" }
	end
	local data = DataService.Get(player)
	if data == nil then
		return { ok = false, err = "not ready" }
	end
	local target = nil
	for _, c in data.creatures do
		if c.id == id then
			target = c
		end
	end
	if target == nil then
		return { ok = false, err = "no such creature" }
	end
	if target.locked then
		return { ok = false, err = "locked" }
	end
	local price = Formulas.sellPrice(target)
	if price <= 0 then
		return { ok = false, err = "can't be sold" }
	end
	DataService.Update(player, "creatures", function(list)
		for i, c in list do
			if c.id == id then
				table.remove(list, i)
				break
			end
		end
		return list
	end)
	DataService.Update(player, "cash", function(v)
		return v + price
	end)
	DataService.Update(player, "lifetime", function(lifetime)
		lifetime.cashEarned += price
		return lifetime
	end)
	local mine = shown[player]
	if mine and mine[id] then
		mine[id]:Destroy()
		mine[id] = nil
		WorldService.RefreshSpawn(player) -- the home may be empty now
	end
	return { ok = true, cash = price }
end

-- Pick up (Nov 10): a creature at home goes back into a free hand slot. It stops earning until
-- it's placed again. Only your own, only with a hand free.
local function pickUpCreature(player: Player, id: unknown): any
	if type(id) ~= "number" then
		return { ok = false, err = "bad" }
	end
	local data = DataService.Get(player)
	if data == nil then
		return { ok = false, err = "not ready" }
	end
	local target = nil
	for _, c in data.creatures do
		if c.id == id and c.x ~= nil then
			target = c
		end
	end
	if target == nil then
		return { ok = false, err = "no such creature" }
	end
	if Formulas.handCount(data) >= Formulas.handCap(data) then
		return { ok = false, err = "hands full" }
	end
	DataService.Update(player, "creatures", function(list)
		for _, c in list do
			if c.id == id then
				c.x = nil
				c.z = nil
			end
		end
		return list
	end)
	local mine = shown[player]
	if mine and mine[id] then
		mine[id]:Destroy()
		mine[id] = nil
	end
	WorldService.RefreshSpawn(player) -- the home may be empty now
	return { ok = true }
end

local function lockCreature(player: Player, id: unknown, locked: unknown): any
	if type(id) ~= "number" or type(locked) ~= "boolean" then
		return { ok = false, err = "bad" }
	end
	local data = DataService.Get(player)
	if data == nil then
		return { ok = false, err = "not ready" }
	end
	local found = false
	DataService.Update(player, "creatures", function(list)
		for _, c in list do
			if c.id == id then
				c.locked = if locked then true else nil
				found = true
			end
		end
		return list
	end)
	return if found then { ok = true } else { ok = false, err = "no such creature" }
end

function CreatureService.HasHomeCreature(player: Player): boolean
	local data = DataService.Get(player)
	return data ~= nil and placedCount(data) > 0
end

function CreatureService.Init()
	folder = Instance.new("Folder")
	folder.Name = "Homes"
	folder.Parent = workspace
end

function CreatureService.Start()
	Remotes.Function("OpenOrb").OnServerInvoke = openOrb
	Remotes.Function("PlaceCreature").OnServerInvoke = placeCreature
	Remotes.Function("SellCreature").OnServerInvoke = sellCreature
	Remotes.Function("LockCreature").OnServerInvoke = lockCreature
	Remotes.Function("PickUpCreature").OnServerInvoke = pickUpCreature
	Remotes.Function("FuseCreatures").OnServerInvoke = fuseCreatures
	DataService.Loaded:Connect(function(player)
		showAll(player)
		WorldService.RefreshSpawn(player, true) -- the save arrived after the first spawn: go home now
	end)
	for _, player in Players:GetPlayers() do
		if DataService.Get(player) then
			showAll(player)
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		for _, model in shown[player] or {} do
			model:Destroy()
		end
		shown[player] = nil
		lastOpen[player] = nil
		lastFuse[player] = nil
	end)
end

return CreatureService
