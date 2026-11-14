--!strict
-- ToolService (Nov 13): what you carry, as Roblox's own Backpack. The developer's call after
-- testers found our own hand slots foreign: the native hotbar (1 to 0 on a keyboard, what fits on
-- a phone, the rest in Roblox's inventory behind the backpack button in the top bar) holds
--   slot 1: your launcher (a Tool with no handle: equipping it draws the bat, BatService);
--   then one Tool for each orb you carry (its icon an orb in the rarity's colour), which turns
--   into the creature once the orb is opened (its icon the creature's own picture), until the
--   creature is placed at home, fused or sold.
-- The save stays the truth (orbag, creatures with x == nil): this only mirrors it, every time
-- either changes, and again on every respawn (Roblox empties the Backpack then). A Tool keeps its
-- instance while its orb turns into its creature, so it keeps its slot.
-- Held, a Tool shows in the right hand for everyone, at its real size: the orb as a glowing ball,
-- the creature as itself, no bigger than Hands.HELD_MAX (a Mythic dragon would cover the screen).
-- The client says what to do with it (HandController, RevealController); the server never
-- trusts a Tool for anything: OpenOrb, PlaceCreature and FuseCreatures check the save as before.
--   ToolService.Unequip(player)  -> puts away whatever the character holds (an opening orb)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = Shared.Config
local Assets = require(Shared.Assets)
local CreatureLook = require(Shared.CreatureLook)
local Creatures = require(Config.Creatures)
local LauncherLook = require(Shared.LauncherLook)
local Rarities = require(Config.Rarities)
local Tuning = require(Config.Tuning)

local DataService = require(script.Parent.DataService)

local ToolService = {}

type Want = {
	id: number,
	kind: string, -- "orb" | "creature"
	rank: number,
	species: any?,
	golden: boolean?,
	diamond: boolean?,
}

local WHITE = Color3.new(1, 1, 1)
local ORB_SIZE = 1.1

local function rarity(rank: number): any
	return Rarities[math.clamp(rank, 1, #Rarities)]
end

-- "rbxthumb" pictures of a Model asset: Roblox renders them itself, so a creature or a launcher
-- needs no picture of its own.
local function thumb(assetId: any): string
	local id = tonumber(assetId) -- (the creature models keep theirs as text)
	return if id and id > 0 then `rbxthumb://type=Asset&id={string.format("%d", id)}&w=150&h=150` else ""
end

local function creatureIcon(w: Want): string
	local creature = Creatures.get(w.species)
	if creature == nil then
		return ""
	end
	local models = ReplicatedStorage:FindFirstChild("CreatureModels")
	local key = (creature :: any).key
	local suffix = if w.diamond then "_Diamond" elseif w.golden then "_Golden" else ""
	local model = models and (models:FindFirstChild(key .. suffix) or models:FindFirstChild(key))
	return thumb(model and model:GetAttribute("AssetId"))
end

local function clear(tool: Tool)
	for _, child in tool:GetChildren() do
		child:Destroy()
	end
end

local function handle(tool: Tool, size: Vector3): Part
	local h = Instance.new("Part")
	h.Name = "Handle"
	h.Size = size
	h.Transparency = 1
	h.CanCollide = false
	h.CanQuery = false
	h.CanTouch = false
	h.Massless = true
	h.CastShadow = false
	h.Parent = tool
	return h
end

-- The orb, held: a glowing ball in its rarity's colour (the look of Modules/OrbLook).
local function dressOrb(tool: Tool, w: Want)
	local r = rarity(w.rank)
	local h = handle(tool, Vector3.one * ORB_SIZE)
	h.Shape = Enum.PartType.Ball
	h.Transparency = 0
	h.Material = Enum.Material.Neon
	h.Color = WHITE:Lerp(r.color, 0.85)
	local light = Instance.new("PointLight")
	light.Color = r.color
	light.Range = 7
	light.Brightness = 1.2
	light.Parent = h
	-- resting on the open palm (Nov 13): the grip point is the bottom of the hand, so the ball's
	-- centre goes up by its radius and a little more, and a touch forward, clear of the wrist.
	-- (A Tool's handle sits at the grip with GripPos taken away: a negative Y lifts it.)
	tool.GripPos = Vector3.new(0, -(ORB_SIZE / 2 + 0.15), 0.1)
	tool.Name = `{r.displayName} Orb`
	tool.ToolTip = "Open it at the Reveal Cloud"
	tool.TextureId = Assets.image(`Ui.OrbIcon.{w.rank}`)
end

-- The creature, held: its own model at its real size (capped), in front of the hand.
local function dressCreature(tool: Tool, w: Want)
	local h = handle(tool, Vector3.one * 0.4)
	local model = CreatureLook.build(w.species, w.golden, w.diamond)
	local size = model:GetExtentsSize()
	local biggest = math.max(size.X, size.Y, size.Z, 0.1)
	local cap = Tuning.Hands.HELD_MAX
	if biggest > cap then
		model:ScaleTo(model:GetScale() * cap / biggest) -- ScaleTo is absolute: relative to the scale it was built at
		size = model:GetExtentsSize()
	end
	model.Name = "Held"
	-- Carried on the hand (Nov 13): its feet on the palm, so it rises from the hand instead of
	-- hanging to the ground in front of you; its back just over the forearm and a little out to the
	-- right, so it never covers you or the way ahead. It faces back, toward the camera. The
	-- handle's -Z points where the arm points (forward), +Y up.
	local cf, box = model:GetBoundingBox()
	local bottom = model:GetPivot():ToObjectSpace(cf).Position.Y - box.Y / 2 -- the pivot over its lowest point
	local at = h.CFrame
		* CFrame.new(size.X * 0.2, 0.3 - bottom, -(size.Z * 0.5 - 0.6))
		* CFrame.Angles(0, math.pi, 0)
	model:PivotTo(at)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.Massless = true
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = h
			weld.Part1 = d
			weld.Parent = d
		end
	end
	model.Parent = tool
	tool.GripPos = Vector3.zero
	tool.Name = Creatures.name(w.species, w.golden, w.diamond)
	tool.ToolTip = "Walk into your home and tap its floor to set it down"
	tool.TextureId = creatureIcon(w)
end

local function dress(tool: Tool, w: Want)
	clear(tool)
	tool.RequiresHandle = true
	tool.CanBeDropped = false
	tool:SetAttribute("ItemId", w.id)
	tool:SetAttribute("Kind", w.kind)
	tool:SetAttribute("Rank", w.rank)
	tool:SetAttribute("Look", `{w.kind}|{w.species}|{w.golden}|{w.diamond}`)
	if w.kind == "orb" then
		dressOrb(tool, w)
	else
		dressCreature(tool, w)
	end
end

local function launcherTool(player: Player, data: any): Tool
	local tool = Instance.new("Tool")
	tool.RequiresHandle = false
	tool.CanBeDropped = false
	tool:SetAttribute("Kind", "launcher")
	local function look()
		local tier = data.launcher or 1
		local row = Tuning.Launchers[tier] or Tuning.Launchers[1]
		tool.Name = row.name
		tool.ToolTip = "Your launcher: lob from the launch pad"
		local models = ReplicatedStorage:FindFirstChild("LauncherModels")
		local template = models and models:FindFirstChild(LauncherLook.keyFor(tier))
		tool.TextureId = thumb(template and template:GetAttribute("AssetId"))
		tool:SetAttribute("Tier", tier)
	end
	look()
	return tool
end

-- What should be carried, oldest catch first (a creature keeps its orb's id, so its slot).
local function wants(data: any): { Want }
	local list: { Want } = {}
	for _, orb in data.orbag or {} do
		table.insert(list, { id = orb.id, kind = "orb", rank = orb.rank })
	end
	for _, c in data.creatures or {} do
		if c.x == nil then
			table.insert(list, { id = c.id, kind = "creature", rank = c.rank, species = c.species, golden = c.golden, diamond = c.diamond })
		end
	end
	table.sort(list, function(a, b)
		return a.id < b.id
	end)
	return list
end

-- Every Tool this player owns, wherever it is (the Backpack, or held by the character).
local function owned(player: Player): { Tool }
	local list = {}
	for _, where in { player:FindFirstChildOfClass("Backpack"), player.Character } do
		if where then
			for _, child in where:GetChildren() do
				if child:IsA("Tool") and child:GetAttribute("Kind") ~= nil then
					table.insert(list, child)
				end
			end
		end
	end
	return list
end

local syncing: { [Player]: boolean } = {}

local function sync(player: Player)
	local data = DataService.Get(player)
	local backpack = player:FindFirstChildOfClass("Backpack")
	if data == nil or backpack == nil or syncing[player] then
		return
	end
	syncing[player] = true
	local byId: { [number]: Tool } = {}
	local launcher: Tool? = nil
	for _, tool in owned(player) do
		local id = tool:GetAttribute("ItemId")
		if tool:GetAttribute("Kind") == "launcher" then
			if launcher then
				tool:Destroy()
			else
				launcher = tool
			end
		elseif type(id) == "number" and byId[id] == nil then
			byId[id] = tool
		else
			tool:Destroy()
		end
	end
	-- slot 1: the launcher (made first, so Roblox puts it first)
	if launcher == nil then
		launcher = launcherTool(player, data)
		launcher.Parent = backpack
	elseif launcher:GetAttribute("Tier") ~= (data.launcher or 1) then
		launcher:Destroy()
		launcher = launcherTool(player, data)
		launcher.Parent = backpack
	end
	local keep: { [number]: boolean } = {}
	for _, w in wants(data) do
		keep[w.id] = true
		local look = `{w.kind}|{w.species}|{w.golden}|{w.diamond}`
		local tool = byId[w.id]
		if tool == nil then
			tool = Instance.new("Tool")
			dress(tool, w)
			tool.Parent = backpack
		elseif tool:GetAttribute("Look") ~= look then
			-- the orb was opened: same Tool, same slot, now its creature. Put away first if held,
			-- so the reveal at the cloud isn't given away in your hand.
			if tool.Parent ~= backpack then
				tool.Parent = backpack
			end
			dress(tool, w)
		end
	end
	for id, tool in byId do
		if not keep[id] then
			tool:Destroy() -- placed, fused or sold
		end
	end
	syncing[player] = false
end

function ToolService.Unequip(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid:UnequipTools()
	end
end

function ToolService.Init() end

function ToolService.Start()
	DataService.Changed:Connect(function(player: Player, key: string)
		if key == "orbag" or key == "creatures" or key == "launcher" then
			sync(player)
		end
	end)
	local function watch(player: Player)
		player.CharacterAdded:Connect(function()
			-- the Backpack is new and empty on every spawn
			player:WaitForChild("Backpack", 10)
			task.defer(sync, player)
		end)
		if player.Character then
			task.defer(sync, player)
		end
	end
	DataService.Loaded:Connect(function(player: Player)
		sync(player)
	end)
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		syncing[player] = nil
	end)
end

return ToolService
