--!strict
-- TrainingService: the training machine at each home (Nov 6), after Throw Food For Animals.
--   * Each home's machine is in the map (Map.Hub.Training, from MaP/tools/training.py). This adds
--     a Seat at TrainSeat_<lane>, the two arms at TrainHinge_<lane> (they move, so they're an
--     effect: the client swings them) and an invisible zone around the machine.
--   * Walking into your own machine's zone seats you and training starts; jumping (Roblox's own
--     way off a seat) stops it. It seats you again only when you walk into the zone again.
--   * A rep every Training.REP_TIME gives Lift (LIFT_PER_REP for the machine's tier; tier = highest
--     biome reached). Enough Lift climbs one Altitude step (Formulas.liftNeeded), and each step
--     gives POWER_PER_LEVEL Power. Each step needs a little more Lift than the last, and above the
--     machine's sky layer the air is thin (THIN_AIR), so lobbing farther is what lets training
--     climb fast again. Saved as trainLevel (the step) and trainXp (Lift into it).
--   * The x2 bubble: while training, the server shows one now and then (BUBBLE_EVERY). A tap on the
--     shown id doubles the next rep and hops it to a new spot, up to BUBBLE_HOPS taps. It waits
--     BUBBLE_WAIT; missing it costs nothing, and tapping speed never matters.
-- The client sends only a bubble id; every number is decided here.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage.Shared
local Formulas = require(Shared.Formulas)
local Remotes = require(Shared.Remotes)
local Tuning = require(Shared.Config.Tuning)

local Services = script.Parent
local DataService = require(Services.DataService)
local WorldService = require(Services.WorldService)

local TrainingService = {}

local STEEL = Color3.fromRGB(206, 210, 218)
local PAD = Color3.fromRGB(46, 48, 56)
-- Sized to the seated avatar so the hands can hold the handles (TrainingController).
local ARM_REACH = 1.8
local ARM_DROP = 3.0
local PIVOT_OUT = 1.2
local PIVOT_FORWARD = 0.6
local ZONE_CHECK = 0.2 -- seconds between zone checks (five owners at most)

type Machine = { lane: number, seat: Seat, zone: BasePart, arms: Model }
type Trainee = {
	machine: Machine,
	nextRep: number,
	doubleNext: boolean,
	bubbleId: number,
	bubbleUntil: number?,
	hopsLeft: number,
	nextBubbleAt: number,
}

local machines: { [number]: Machine } = {}
local trainees: { [Player]: Trainee } = {}
local inZone: { [Player]: boolean } = {}
local rng = Random.new()

local function part(props: { [string]: any }): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props do
		(p :: any)[k] = v
	end
	return p
end

-- One arm: an invisible pivot (the PrimaryPart), a bar out to the side, a bar down and a handle.
local function buildArm(parent: Model, hinge: Vector3, side: number)
	local arm = Instance.new("Model")
	arm.Name = if side > 0 then "ArmR" else "ArmL"
	local at = hinge + Vector3.new(side * PIVOT_OUT, 0, PIVOT_FORWARD)
	local pivot = part({ Name = "Pivot", Size = Vector3.new(0.6, 0.6, 0.6), CFrame = CFrame.new(at), Transparency = 1 })
	pivot.Parent = arm
	part({ Name = "Bar", Size = Vector3.new(ARM_REACH, 0.5, 0.5), CFrame = CFrame.new(at + Vector3.new(side * ARM_REACH / 2, 0, 0)), Color = STEEL, Parent = arm })
	part({ Name = "Drop", Size = Vector3.new(0.5, ARM_DROP, 0.5), CFrame = CFrame.new(at + Vector3.new(side * ARM_REACH, -ARM_DROP / 2, 0)), Color = STEEL, Parent = arm })
	part({ Name = "Handle", Size = Vector3.new(0.45, 1.6, 0.45), CFrame = CFrame.new(at + Vector3.new(side * (ARM_REACH - 0.1), -ARM_DROP - 0.2, 0.45)), Color = PAD, Parent = arm })
	arm.PrimaryPart = pivot
	arm:SetAttribute("Side", side)
	arm.Parent = parent
end

local function ownerOf(lane: number): Player?
	for _, p in Players:GetPlayers() do
		if WorldService.GetLane(p) == lane then
			return p
		end
	end
	return nil
end

local function bubble(player: Player, t: Trainee, show: boolean)
	Remotes.Event("TrainBubble"):FireClient(player, { id = t.bubbleId, show = show })
end

local function nextBubble(): number
	local r = Tuning.Training.BUBBLE_EVERY
	return os.clock() + rng:NextNumber(r[1], r[2])
end

local function stop(player: Player)
	local t = trainees[player]
	if t == nil then
		return
	end
	trainees[player] = nil
	t.machine.arms:SetAttribute("RepEpoch", nil)
	player.DevCameraOcclusionMode = Enum.DevCameraOcclusionMode.Zoom
	if t.bubbleUntil then
		bubble(player, t, false)
	end
end

local function start(player: Player, m: Machine)
	stop(player)
	trainees[player] = {
		machine = m,
		nextRep = os.clock() + Tuning.Training.REP_TIME,
		doubleNext = false,
		bubbleId = 0,
		bubbleUntil = nil,
		hopsLeft = 0,
		nextBubbleAt = nextBubble(),
	}
	m.arms:SetAttribute("RepEpoch", workspace:GetServerTimeNow())
	-- The machine's post and back pad are right behind a seated trainee and would pull the normal
	-- camera in to the back of their head; while training they turn see-through instead. Only
	-- the server may set this.
	player.DevCameraOcclusionMode = Enum.DevCameraOcclusionMode.Invisicam
end

local function onOccupant(m: Machine)
	local h = m.seat.Occupant
	if h == nil then
		m.seat.Disabled = true
	end
	local player = h and Players:GetPlayerFromCharacter(h.Parent)
	for p, t in trainees do
		if t.machine == m and p ~= player then
			stop(p)
		end
	end
	if player and ownerOf(m.lane) == player then
		start(player, m)
	elseif h then
		local weld = m.seat:FindFirstChild("SeatWeld")
		if weld then
			weld:Destroy() -- not your machine
		end
	end
end

local function buildMachine(lane: number, folder: Folder): Machine?
	local map = workspace:FindFirstChild("Map")
	local seatMark = map and map:FindFirstChild(`TrainSeat_{lane}`, true)
	local hingeMark = map and map:FindFirstChild(`TrainHinge_{lane}`, true)
	if not (seatMark and seatMark:IsA("BasePart") and hingeMark and hingeMark:IsA("BasePart")) then
		return nil
	end
	local model = Instance.new("Model")
	model.Name = `Machine_{lane}`
	local seat = Instance.new("Seat")
	seat.Name = "Seat"
	seat.Anchored = true
	seat.CanTouch = false -- the zone seats the owner; nobody sits by bumping it
	seat.Disabled = true -- off except while the zone seats you (or you'd land back on it after jumping)
	seat.CanCollide = false
	seat.Transparency = 1
	seat.Size = Vector3.new(2.2, 0.4, 2)
	seat.CFrame = CFrame.lookAt(seatMark.Position + Vector3.new(0, 0.2, 0), seatMark.Position + Vector3.new(0, 0.2, 1))
	seat.Parent = model
	local size = Tuning.Training.ZONE_SIZE
	local zone = part({
		Name = "Zone",
		Size = size,
		CFrame = CFrame.new(seatMark.Position.X, size.Y / 2, seatMark.Position.Z - 0.6),
		Transparency = 1,
	})
	zone.Parent = model
	local arms = Instance.new("Model")
	arms.Name = "Arms"
	buildArm(arms, hingeMark.Position, 1)
	buildArm(arms, hingeMark.Position, -1)
	arms.Parent = model
	model:SetAttribute("Lane", lane)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	model.Parent = folder
	local m: Machine = { lane = lane, seat = seat, zone = zone, arms = arms }
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		onOccupant(m)
	end)
	return m
end

-- Walking into your own machine's zone seats you (once per walk-in).
local function checkZones()
	for lane, m in machines do
		local owner = ownerOf(lane)
		local character = owner and owner.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if owner and root and humanoid then
			local p = m.zone.CFrame:PointToObjectSpace(root.Position)
			local half = m.zone.Size / 2
			-- Height doesn't count: a jump off the seat rises above the zone, and landing again must
			-- not count as walking back in.
			local inside = math.abs(p.X) <= half.X and math.abs(p.Z) <= half.Z
			if inside and not inZone[owner] and humanoid.SeatPart == nil and humanoid.Health > 0 and m.seat.Occupant == nil and DataService.Get(owner) then
				m.seat.Disabled = false
				m.seat:Sit(humanoid)
			end
			inZone[owner] = inside
		end
	end
end

local function rep(player: Player, t: Trainee)
	local data = DataService.Get(player)
	if data == nil then
		return
	end
	local tr = Tuning.Training
	local tier = Formulas.machineTier(data.highestBiome)
	local lift = tr.LIFT_PER_REP[tier] * (if t.doubleNext then 2 else 1)
	local doubled = t.doubleNext
	t.doubleNext = false
	local level, have = data.trainLevel, data.trainXp + lift
	local stepsGained = 0
	while have >= Formulas.liftNeeded(level, tier) do
		have -= Formulas.liftNeeded(level, tier)
		level += 1
		stepsGained += 1
	end
	DataService.Update(player, "trainXp", function()
		return have
	end)
	if stepsGained > 0 then
		DataService.Update(player, "trainLevel", function()
			return level
		end)
		DataService.Update(player, "power", function(power)
			return power + stepsGained * tr.POWER_PER_LEVEL
		end)
	end
	Remotes.Event("TrainRep"):FireAllClients({
		lane = t.machine.lane,
		lift = lift,
		doubled = doubled,
		levelUp = if stepsGained > 0 then stepsGained * tr.POWER_PER_LEVEL else nil,
		player = player.UserId,
	})
end

local nextZoneCheck = 0
local function step()
	local now = os.clock()
	if now >= nextZoneCheck then
		nextZoneCheck = now + ZONE_CHECK
		checkZones()
	end
	local tr = Tuning.Training
	for player, t in trainees do
		while now >= t.nextRep do
			rep(player, t)
			t.nextRep += tr.REP_TIME
		end
		if t.bubbleUntil then
			if now > t.bubbleUntil + 0.3 then -- missed: it floats away, nothing lost
				t.bubbleUntil = nil
				t.nextBubbleAt = nextBubble()
				bubble(player, t, false)
			end
		elseif now >= t.nextBubbleAt then
			t.bubbleId += 1
			t.hopsLeft = tr.BUBBLE_HOPS
			t.bubbleUntil = now + tr.BUBBLE_WAIT
			bubble(player, t, true)
		end
	end
end

local function onTap(player: Player, id: unknown)
	local t = trainees[player]
	if t == nil or type(id) ~= "number" or id ~= t.bubbleId or t.bubbleUntil == nil then
		return
	end
	local now = os.clock()
	if now > t.bubbleUntil + 0.3 then
		return
	end
	t.doubleNext = true
	t.hopsLeft -= 1
	t.bubbleId += 1
	if t.hopsLeft > 0 then
		t.bubbleUntil = now + Tuning.Training.BUBBLE_WAIT
		bubble(player, t, true) -- the same bubble, at a new spot
	else
		t.bubbleUntil = nil
		t.nextBubbleAt = nextBubble()
		bubble(player, t, false)
	end
end

function TrainingService.Init() end

function TrainingService.Start()
	local folder = Instance.new("Folder")
	folder.Name = "TrainingMachines"
	for lane = 1, Tuning.World.LANE_COUNT do
		local m = buildMachine(lane, folder)
		if m then
			machines[lane] = m
		end
	end
	folder.Parent = workspace
	Remotes.Event("TrainTap").OnServerEvent:Connect(onTap)
	Players.PlayerRemoving:Connect(function(player)
		stop(player)
		inZone[player] = nil
	end)
	RunService.Heartbeat:Connect(step)
end

return TrainingService
