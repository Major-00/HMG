--!strict
-- LobRingService (Nov 10; replaces the Lift and Altitude machine): training at your home's Lob
-- Rings (Tuning.RingTraining, shared/RingZone).
--   * Each home has a stand and a ring in the map. While the home's owner stands on the stand,
--     the ring serves them: one hit every Formulas.ringBeat (BEAT, or slower past the end of their
--     farthest biome). Each hit gives the ring tier's Lob Power (Tuning.Rings), doubled while a
--     tapped glow lasts. Walking or jumping off the stand stops it. Only the owner trains.
--   * The glow: while training, the ring glows now and then (GLOW_EVERY) and waits GLOW_WAIT. A
--     tap on the shown glow (RingTap) doubles the next GLOW_HITS hits. Missing it costs nothing,
--     and tapping speed never matters.
--   * Everyone sees it: Workspace.LobRings.Lane_<n> carries the state as attributes (Trainee,
--     Beat, Period, Tier, GlowId, GlowUntil, Doubled), and clients draw the orb, the swing and
--     the pop from them (LobRingController). RingHit goes to everyone when a hit lands.
--   * The ring you own shows at your home: tier 1 is the map's own Leafy Ring; a higher tier
--     swaps in its model from ServerStorage.LobRings while you're in the server.
-- The client sends only a glow id; every number is decided here.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage.Shared
local Formulas = require(Shared.Formulas)
local Remotes = require(Shared.Remotes)
local RingZone = require(Shared.RingZone)
local Tuning = require(Shared.Config.Tuning)

local Services = script.Parent
local DataService = require(Services.DataService)
local WorldService = require(Services.WorldService)

local LobRingService = {}

local CHECK = 0.1 -- seconds between checks (five owners at most)

type Session = {
	lane: number,
	beatAt: number, -- os.clock() when the current beat started
	period: number,
	landed: boolean, -- this beat's hit has landed
	doubleLeft: number,
	glowId: number,
	glowUntil: number?,
	nextGlowAt: number,
}

local folder: Folder
local states: { [number]: Configuration } = {} -- by lane: the replicated state
local sessions: { [Player]: Session } = {}
local shownTier: { [number]: number } = {} -- by lane: the ring tier standing there
local swapped: { [number]: Model } = {} -- by lane: the tier model standing in for the map's ring
local parked: { [number]: Instance } = {} -- by lane: the map's own ring, while a tier model stands in
local laneOf: { [Player]: number } = {} -- kept here: WorldService frees the lane as the player leaves
local rng = Random.new()

local function nextGlow(): number
	local r = Tuning.RingTraining.GLOW_EVERY
	return os.clock() + rng:NextNumber(r[1], r[2])
end

-- The ring model at a home: the map's own (tier 1), or that tier's model from ServerStorage.
local function showTier(lane: number, tier: number)
	if shownTier[lane] == tier then
		return
	end
	shownTier[lane] = tier
	states[lane]:SetAttribute("Tier", tier)
	local old = swapped[lane]
	if old then
		old:Destroy()
		swapped[lane] = nil
	end
	local map = workspace:FindFirstChild("Map")
	local hub = map and map:FindFirstChild("Hub")
	local training = hub and hub:FindFirstChild("Training")
	local own = parked[lane] or (training and training:FindFirstChild(`Ring_{lane}`))
	local source: Instance? = nil
	if tier > 1 then
		local models = ServerStorage:FindFirstChild("LobRings")
		for _, m in if models then models:GetChildren() else {} do
			if m:GetAttribute("Tier") == tier then
				source = m
			end
		end
	end
	if source and source:IsA("Model") then
		local model = source:Clone()
		model.Name = `Ring_{lane}_Tier{tier}`
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
			end
		end
		local centre = RingZone.centre(lane)
		-- the stored models face +Z; at a home the ring faces the stand, along X
		model:PivotTo(CFrame.new(centre.X, 0, centre.Z) * CFrame.Angles(0, -math.pi / 2, 0))
		model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		model.Parent = folder
		swapped[lane] = model
		if own and parked[lane] == nil then
			parked[lane] = own
			own.Parent = ServerStorage -- the map's Leafy Ring waits out of sight
		end
	elseif own and parked[lane] then
		own.Parent = training -- back to the map's own ring
		parked[lane] = nil
	end
end

local function stop(player: Player)
	local s = sessions[player]
	if s == nil then
		return
	end
	sessions[player] = nil
	local state = states[s.lane]
	state:SetAttribute("Trainee", nil)
	state:SetAttribute("Beat", nil)
	state:SetAttribute("GlowUntil", nil)
	state:SetAttribute("Doubled", nil)
end

local function start(player: Player, lane: number, data: any)
	local period = Formulas.ringBeat(data)
	sessions[player] = {
		lane = lane,
		beatAt = os.clock(),
		period = period,
		landed = false,
		doubleLeft = 0,
		glowId = 0,
		glowUntil = nil,
		nextGlowAt = nextGlow(),
	}
	local state = states[lane]
	state:SetAttribute("Period", period)
	state:SetAttribute("Beat", workspace:GetServerTimeNow())
	state:SetAttribute("Trainee", player.UserId)
end

local function hit(player: Player, s: Session)
	local data = DataService.Get(player)
	if data == nil then
		return
	end
	local doubled = s.doubleLeft > 0
	local power = Formulas.ring(data).power * (if doubled then 2 else 1)
	if doubled then
		s.doubleLeft -= 1
		states[s.lane]:SetAttribute("Doubled", if s.doubleLeft > 0 then s.doubleLeft else nil)
	end
	DataService.Update(player, "power", function(v)
		return v + power
	end)
	Remotes.Event("RingHit"):FireAllClients({ lane = s.lane, player = player.UserId, power = power, doubled = doubled })
end

local function step()
	local now = os.clock()
	local t = Tuning.RingTraining
	for _, player in Players:GetPlayers() do
		local lane = WorldService.GetLane(player)
		local data = DataService.Get(player)
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local standing = lane ~= nil
			and data ~= nil
			and root ~= nil
			and root:IsA("BasePart")
			and humanoid ~= nil
			and humanoid.Health > 0
			and humanoid.FloorMaterial ~= Enum.Material.Air -- a jump leaves
			and RingZone.onStand(lane, root.Position)
		local s = sessions[player]
		if standing and s == nil and lane and data then
			start(player, lane, data)
		elseif not standing and s then
			stop(player)
		elseif s and data then
			local state = states[s.lane]
			-- the hit lands at POP into the beat; then the next beat starts
			if now >= s.beatAt + s.period then
				s.beatAt += s.period
				s.period = Formulas.ringBeat(data)
				state:SetAttribute("Period", s.period)
				state:SetAttribute("Beat", workspace:GetServerTimeNow() - (now - s.beatAt))
				s.landed = false
			end
			if now >= s.beatAt + t.POP and not s.landed then
				s.landed = true
				hit(player, s)
			end
			if s.glowUntil then
				if now > s.glowUntil then -- missed: it fades, nothing lost
					s.glowUntil = nil
					s.nextGlowAt = nextGlow()
					state:SetAttribute("GlowUntil", nil)
				end
			elseif now >= s.nextGlowAt and s.doubleLeft == 0 then
				s.glowId += 1
				s.glowUntil = now + t.GLOW_WAIT
				state:SetAttribute("GlowId", s.glowId)
				state:SetAttribute("GlowUntil", workspace:GetServerTimeNow() + t.GLOW_WAIT)
			end
		end
	end
end

local function onTap(player: Player, id: unknown)
	local s = sessions[player]
	if s == nil or type(id) ~= "number" or id ~= s.glowId or s.glowUntil == nil then
		return
	end
	if os.clock() > s.glowUntil + 0.3 then
		return
	end
	s.glowUntil = nil
	s.nextGlowAt = nextGlow()
	s.doubleLeft = Tuning.RingTraining.GLOW_HITS
	local state = states[s.lane]
	state:SetAttribute("GlowUntil", nil)
	state:SetAttribute("Doubled", s.doubleLeft)
end

local function refreshTier(player: Player)
	local lane = WorldService.GetLane(player)
	local data = DataService.Get(player)
	if lane and data then
		laneOf[player] = lane
		showTier(lane, data.ring)
	end
end

function LobRingService.Init()
	folder = Instance.new("Folder")
	folder.Name = "LobRings"
	for lane = 1, Tuning.World.LANE_COUNT do
		local state = Instance.new("Configuration")
		state.Name = `Lane_{lane}`
		state:SetAttribute("Tier", 1)
		state.Parent = folder
		states[lane] = state
		shownTier[lane] = 1
	end
	folder.Parent = workspace
end

function LobRingService.Start()
	Remotes.Event("RingTap").OnServerEvent:Connect(onTap)
	DataService.Loaded:Connect(refreshTier)
	DataService.Changed:Connect(function(player, key)
		if key == "ring" then
			refreshTier(player)
		end
	end)
	for _, player in Players:GetPlayers() do
		refreshTier(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		stop(player)
		local lane = laneOf[player]
		laneOf[player] = nil
		if lane then
			showTier(lane, 1) -- the home goes back to the map's own ring
		end
	end)
	task.spawn(function()
		while true do
			task.wait(CHECK)
			step()
		end
	end)
end

return LobRingService
