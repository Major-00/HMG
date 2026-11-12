--!strict
-- HomeController (Nov 10): the creatures in every home, moving. The server puts one model per
-- placed creature in Workspace.Homes and says where it lives (attributes Species, Lane, Spot);
-- each client moves them on its own, by movement type (Config/Creatures), on fixed loops with
-- no pathfinding, always inside their own home's fence:
--   walkers   strut a small loop around their spot, with pauses
--   hybrids   walk like walkers, and now and then take off, hover over their spot and settle
--   fliers    circle high above their home, banking, and never land
--   drifters  (no legs) drift a slow loop above their home, bobbing
-- Two of the same creature run out of step (each one's clock starts at a different point).
-- Cost: one Heartbeat connection. A creature near the camera moves every frame; farther ones
-- move a few times a second; wings flap only up close. The setting that hides other players'
-- creatures (save `settings.hideOthers`) skips them entirely.
-- Visual only: where a creature lives and what it earns is the server's.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local CreatureAnimator = require(Shared:WaitForChild("CreatureAnimator"))
local Creatures = require(Config:WaitForChild("Creatures"))
local HomeZone = require(Shared:WaitForChild("HomeZone"))

local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer

local NEAR = 90 -- studs from the camera: closer moves every frame and flaps its wings
local FAR_RATE = 0.15 -- seconds between moves beyond NEAR
local WALK_TIME, REST_TIME = 8, 3 -- a walker's loop: walk, then stand
local FLIGHT_EVERY, RISE, HOVER = 30, 1.5, 6 -- a hybrid's flight: every so often, up, hover, down

local HomeController = {}

type Wing = { part: BasePart, rel: CFrame, side: number }
type Entry = {
	model: Model,
	creature: Creatures.Creature,
	spot: Vector3,
	centre: Vector3, -- the middle of its home
	clock: number, -- its own offset, so no two move in step
	owner: number,
	nextAt: number,
	wings: { Wing },
	body: BasePart?,
	hidden: boolean,
	animator: CreatureAnimator.Animator?, -- a real model's bones, in place of the wing blocks
}

local entries: { [Model]: Entry } = {}
local hideOthers = false

-- A steady number from a model's name, 0 to 1.
local function seed(name: string): number
	local h = 0
	for i = 1, #name do
		h = (h * 31 + string.byte(name, i)) % 9973
	end
	return h / 9973
end

local function setHidden(entry: Entry, hidden: boolean)
	if entry.hidden == hidden then
		return
	end
	entry.hidden = hidden
	for _, d in entry.model:GetDescendants() do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = if hidden then 1 else 0
		end
	end
end

-- Where a creature is at time t (its own clock), whether it's in the air, and (for a real model)
-- which of its clips it's in and how far into it.
local function place(entry: Entry, t: number): (CFrame, boolean, string, number)
	local c = entry.creature
	local size = c.size
	if c.moves == "flier" then
		local legless = c.rig == "drifter"
		local radius = math.min(8 + size * 0.25, 15)
		local height = if legless then 6 + size * 0.3 else 12 + size * 0.4
		local speed = (if legless then 2.2 else 4.5) / radius -- bigger circles turn slower
		local a = t * speed
		local at = entry.centre + Vector3.new(math.cos(a) * radius, height + math.sin(t * 0.8) * (if legless then 1.2 else 0.5), math.sin(a) * radius)
		local ahead = Vector3.new(-math.sin(a), 0, math.cos(a))
		return CFrame.lookAt(at, at + ahead) * CFrame.Angles(0, 0, math.rad(if legless then -6 else -16)), true, "Hover", t
	end
	-- walkers and hybrids: a small loop around their spot, walking then resting
	local radius = math.clamp(size * 0.22, 1.5, 5)
	local speed = (c.walkSpeed or (2.4 + size * 0.07)) / radius -- a real walk cycle sets the pace
	local cycle = WALK_TIME + REST_TIME
	local walked = math.floor(t / cycle) * WALK_TIME + math.min(t % cycle, WALK_TIME)
	local moving = t % cycle < WALK_TIME
	local a = walked * speed
	local lane = entry.model:GetAttribute("Lane")
	local at = entry.spot + Vector3.new(math.cos(a) * radius, 0, math.sin(a) * radius)
	if type(lane) == "number" then
		at = HomeZone.clamp(lane, at)
	end
	local ahead = Vector3.new(-math.sin(a), 0, math.cos(a))
	local y = if moving then math.abs(math.sin(t * 7)) * 0.04 * size else 0 -- the strut's bob
	local air = false
	local clip, clipTime = if moving then "Walk" else "Idle", if moving then walked else t
	if c.moves == "hybrid" then
		local f = t % FLIGHT_EVERY
		local total = RISE * 2 + HOVER
		if f < total then
			air = true
			local top = c.hover or (4 + size * 0.2)
			local lift = if f < RISE then f / RISE elseif f > RISE + HOVER then (total - f) / RISE else 1
			y = top * (lift * lift * (3 - 2 * lift)) + math.sin(t * 2.4) * 0.3 * lift
			if f < RISE then
				clip, clipTime = "TakeOff", f
			elseif f > RISE + HOVER then
				clip, clipTime = "Land", f - RISE - HOVER
			else
				clip, clipTime = "Hover", f - RISE
			end
		end
	end
	return CFrame.lookAt(at + Vector3.new(0, y, 0), at + Vector3.new(0, y, 0) + ahead), air, clip, clipTime
end

local function flap(entry: Entry, t: number, air: boolean)
	local body = entry.body
	if body == nil then
		return
	end
	-- bigger wings beat slower; on the ground they only twitch
	local rate = if air then math.clamp(14 - entry.creature.size * 0.3, 4, 12) else 1.5
	local reach = if air then 32 else 5
	local angle = math.rad(reach) * math.sin(t * rate)
	for _, w in entry.wings do
		w.part.CFrame = body.CFrame * w.rel * CFrame.Angles(0, 0, w.side * angle)
	end
end

local function step()
	local camera = workspace.CurrentCamera
	if camera == nil then
		return
	end
	local eye = camera.CFrame.Position
	local now = os.clock()
	for model, entry in entries do
		if model.Parent == nil then
			entries[model] = nil
			continue
		end
		local hide = hideOthers and entry.owner ~= player.UserId
		setHidden(entry, hide)
		if hide or now < entry.nextAt then
			continue
		end
		local near = (entry.spot - eye).Magnitude < NEAR
		entry.nextAt = if near then 0 else now + FAR_RATE
		local t = now + entry.clock
		local cf, air, clip, clipTime = place(entry, t)
		model:PivotTo(cf)
		local animator = entry.animator
		if animator then
			-- a real model: its own clip (TakeOff and Land play once; the rest loop). Far ones
			-- snap to the nearest sample at the slower rate.
			if clip == "Hover" and entry.creature.moves == "flier" and animator.clips.Flight then
				clip = "Flight" -- a flier circling its home glides, where it has the clip for it
			end
			local known = animator.clips[clip]
			if known == nil then
				clip, clipTime = if animator.clips.Idle then "Idle" else "Hover", t
			elseif clip == "TakeOff" or clip == "Land" then
				clipTime = math.min(clipTime, known.time - 0.001)
			end
			animator:Pose(clip, clipTime, near)
		elseif near then
			flap(entry, t, air)
		end
	end
end

local function add(model: Instance)
	if not model:IsA("Model") then
		return
	end
	local creature = Creatures.get(model:GetAttribute("Species"))
	local spot = model:GetAttribute("Spot")
	local lane = model:GetAttribute("Lane")
	if creature == nil or typeof(spot) ~= "Vector3" then
		return
	end
	local centre = spot
	if type(lane) == "number" then
		local x0, x1, z0, z1 = HomeZone.floor(lane)
		centre = Vector3.new((x0 + x1) / 2, 0, (z0 + z1) / 2)
	end
	local body = model:FindFirstChild("Body")
	local wings: { Wing } = {}
	if body and body:IsA("BasePart") then
		for _, w in model:GetChildren() do
			if w.Name == "Wing" and w:IsA("BasePart") then
				local side = if body.CFrame:PointToObjectSpace(w.Position).X >= 0 then 1 else -1
				table.insert(wings, { part = w, rel = body.CFrame:ToObjectSpace(w.CFrame), side = side })
			end
		end
	end
	-- a real model (CreatureLook marks it): play its bones from its own keyframe data
	local animator: CreatureAnimator.Animator? = nil
	local anims = Shared:FindFirstChild("CreatureAnims")
	local data = anims and anims:FindFirstChild(creature.key)
	if model:GetAttribute("Skinned") and data and data:IsA("ModuleScript") then
		local ok, loaded = pcall(require, data)
		if ok then
			animator = CreatureAnimator.new(model, loaded)
		end
	end
	local owner = model:GetAttribute("Owner")
	entries[model] = {
		model = model,
		creature = creature,
		spot = spot,
		centre = centre,
		clock = seed(model.Name) * 600,
		owner = if type(owner) == "number" then owner else 0,
		nextAt = 0,
		wings = wings,
		body = if body and body:IsA("BasePart") then body else nil,
		hidden = false,
		animator = animator,
	}
end

function HomeController.Init() end

function HomeController.Start()
	task.spawn(function()
		local homes = workspace:WaitForChild("Homes")
		homes.ChildAdded:Connect(function(child)
			task.defer(add, child) -- once its parts and attributes are in
		end)
		for _, child in homes:GetChildren() do
			add(child)
		end
		RunService.Heartbeat:Connect(step)
	end)
	task.spawn(function()
		local data = StateController.WaitForData()
		hideOthers = data.settings ~= nil and data.settings.hideOthers == true
		StateController.Changed:Connect(function(key, value)
			if key == "settings" and type(value) == "table" then
				hideOthers = value.hideOthers == true
			end
		end)
	end)
end

return HomeController
