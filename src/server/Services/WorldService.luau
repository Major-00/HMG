--!strict
-- WorldService: gives each player a batting lane and puts them on the island map.
--   * Lanes sit side by side along X across the launch strip (Tuning.World). The client starts
--     the ball inside the strip (shared/HitZone) and flies it straight down +Z from the batter's X.
--     Each lane has a hidden StrikePoint on the hit line; the pitching machine (when it's the
--     pitcher, Tuning.Pitch.DEFAULT_PITCHER) gets its pad, plate and machine.
--   * Each lane is also a home (Nov 6 hub: five homes in a row at the back). A player whose home
--     holds a creature spawns there (the map's HomeSpawn_<lane> marker); anyone else spawns on
--     their lane's spot on the launch pad (spawnsAtHome). The home's owner label (the Label_Home<lane>
--     marker's BillboardGui) shows their name while they're in the server. Without those markers
--     they spawn at the map's "Spawn" marker; until the map is in the place, a plain test pad stands
--     at the launch strip so the swing still plays.
--   * Every character gets the placeholder bat the swing animations move, on its back until
--     the launch pad (BatService).
-- Lane models are Persistent so streaming never hides them.
--   WorldService.GetLane(player)                  -> lane number or nil
--   WorldService.GetLandingPosition(player, dist) -> world position `dist` studs down the lane
--   WorldService.RefreshSpawn(player)             -> re-reads where they respawn (home or pad)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BatPose = require(ReplicatedStorage.Shared.BatPose)
local BatService = require(script.Parent.BatService)
local LauncherLook = require(ReplicatedStorage.Shared.LauncherLook)
local DataService = require(script.Parent.DataService)
local Tuning = require(ReplicatedStorage.Shared.Config.Tuning)

local FOLDER_NAME = "BattingAreas"
local TEST_PAD_NAME = "TestPad"
local BAT_NAME = "Bat"

local WorldService = {}

local laneModels: { Model } = {}
local laneOwner: { [number]: Player } = {}
local playerLane: { [Player]: number } = {}

local function part(props: { [string]: any }): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for key, value in props do
		(p :: any)[key] = value
	end
	return p
end

local function plateOrigin(lane: number): Vector3
	local w = Tuning.World
	return Vector3.new((lane - (w.LANE_COUNT + 1) / 2) * w.LANE_SPACING, 0, w.HIT_ZONE.front)
end

-- Where a lane's player spawns, facing the lane: their home's HomeSpawn_<lane> marker, else the
-- map's Spawn marker, else (no map yet) the middle of the launch strip.
local function spawnCFrame(lane: number): CFrame
	local map = workspace:FindFirstChild("Map")
	local marker = map and (map:FindFirstChild(`HomeSpawn_{lane}`, true) or map:FindFirstChild("Spawn", true))
	if marker and marker:IsA("BasePart") then
		return CFrame.lookAt(marker.Position, marker.Position + Vector3.zAxis)
	end
	local zone = Tuning.World.HIT_ZONE
	local at = Vector3.new(0, 0.1, (zone.back + zone.front) / 2)
	return CFrame.lookAt(at, at + Vector3.zAxis)
end

-- A plain floor under the launch strip, only while the place has no map.
local function buildTestPad(): Part?
	if workspace:FindFirstChild("Map") then
		return nil
	end
	return part({
		Name = TEST_PAD_NAME,
		Size = Vector3.new(60, 1, 60),
		Position = Vector3.new(0, -0.5, -20), -- top at Y = 0, the hit line's height
		Color = Color3.fromRGB(150, 155, 165),
	})
end

-- The pitching machine (a "throw" pitcher, not the default): the machine and its release point.
local function buildPitchingMachine(model: Model, origin: Vector3)
	local w = Tuning.World
	local machine = Instance.new("Model")
	machine.Name = "PitchingMachine"
	local machineAt = origin + Vector3.new(0, 0, w.PITCH_DISTANCE)
	part({
		Name = "Base",
		Size = Vector3.new(3, 2.5, 3),
		Position = machineAt + Vector3.new(0, 1.25, 0),
		Color = Color3.fromRGB(90, 96, 110),
		Parent = machine,
	})
	local barrel = part({
		Name = "Barrel",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(2.5, 1.2, 1.2),
		-- Cylinders run along X; turn it to run along Z, pointing at the plate.
		CFrame = CFrame.new(machineAt + Vector3.new(0, w.STRIKE_HEIGHT, -1))
			* CFrame.Angles(0, math.rad(90), 0),
		Color = Color3.fromRGB(240, 140, 40),
		Parent = machine,
	})
	local release = Instance.new("Attachment")
	release.Name = "ReleasePoint"
	release.Parent = barrel
	release.WorldPosition = machineAt + Vector3.new(0, w.STRIKE_HEIGHT, -2.4)
	machine.Parent = model
end

local function buildLane(lane: number): Model
	local w = Tuning.World
	local origin = plateOrigin(lane)
	local useMachine = Tuning.Pitch.DEFAULT_PITCHER == "pitching_machine"

	local model = Instance.new("Model")
	model.Name = `Lane{lane}`
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	model:SetAttribute("Lane", lane)

	-- The lane's centre on the hit line: the machine's pitches fly here. Hidden, so it's on an
	-- invisible anchor that never collides or blocks the camera.
	local anchor = part({
		Name = "StrikeAnchor",
		Size = Vector3.new(0.2, 0.2, 0.2),
		Position = origin,
		Transparency = 1,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Parent = model,
	})
	local strike = Instance.new("Attachment")
	strike.Name = "StrikePoint"
	strike.Parent = anchor
	strike.WorldPosition = origin + Vector3.new(0, w.STRIKE_HEIGHT, 0)

	if useMachine then
		local padFront = w.PITCH_DISTANCE + 7
		part({
			Name = "Pad",
			Size = Vector3.new(18, 1, padFront),
			Position = origin + Vector3.new(0, -0.5, padFront / 2),
			Color = Color3.fromRGB(150, 155, 165),
			Parent = model,
		})
		part({
			Name = "Plate",
			Size = Vector3.new(2.5, 0.2, 2.5),
			Position = origin + Vector3.new(0, 0.1, 0),
			Color = Color3.fromRGB(245, 245, 245),
			CanCollide = false,
			Parent = model,
		})
		buildPitchingMachine(model, origin)
	end

	-- Each lane spawns at its home; the pad is invisible so whatever is under it shows.
	local function spawnPad(name: string, cf: CFrame)
		local spawn = Instance.new("SpawnLocation")
		spawn.Name = name
		spawn.Anchored = true
		spawn.CastShadow = false
		spawn.Size = Vector3.new(4, 0.2, 4)
		spawn.CFrame = cf
		spawn.Transparency = 1
		spawn.CanCollide = false
		spawn.Duration = 0 -- no spawn forcefield
		spawn.Neutral = true
		spawn.Parent = model
	end
	spawnPad("BatterSpawn", spawnCFrame(lane))
	-- The lane's spot on the launch pad, for players whose home is still empty.
	local zone = w.HIT_ZONE
	local onPad = Vector3.new(origin.X, 0.4, (zone.back + zone.front) / 2)
	spawnPad("PadSpawn", CFrame.lookAt(onPad, onPad + Vector3.zAxis))
	return model
end

-- The home's owner label (a BillboardGui on the map's Label_Home<lane> marker): the owner's name,
-- or hidden while the home is free.
local function setOwnerLabel(lane: number, player: Player?)
	local map = workspace:FindFirstChild("Map")
	local marker = map and map:FindFirstChild(`Label_Home{lane}`, true)
	local gui = marker and marker:FindFirstChildOfClass("BillboardGui")
	local text = gui and gui:FindFirstChildOfClass("TextLabel")
	if gui and text then
		text.Text = if player then player.DisplayName else ""
		gui.Enabled = player ~= nil
	end
end

-- Homes are handed out from the middle outward (3, 2, 4, 1, 5 with five lanes), so the first
-- players get the homes closest to the launch zone and the Reveal Cloud.
local function laneOrder(count: number): { number }
	local order = {}
	local mid = (count + 1) // 2
	table.insert(order, mid)
	for step = 1, count do
		for _, lane in { mid - step, mid + step } do
			if lane >= 1 and lane <= count then
				table.insert(order, lane)
			end
		end
	end
	return order
end

-- Where a player spawns: at their home once it holds a creature, else on the launch pad, so a
-- new player's first throw is a tap away (CLAUDE.md: first launch within 10s) and an empty
-- home isn't the first thing they see. Nobody's home holds creatures until the homes system
-- (docs/ARCHITECTURE.md, Planned) is built, so for now everyone spawns on the pad; that system
-- answers this question when it lands.
-- Home once it holds a creature (CreatureService places them; Nov 7), else the launch pad.
local function spawnsAtHome(player: Player): boolean
	local data = DataService.Get(player)
	if data == nil then
		return false
	end
	for _, c in data.creatures do
		if c.x ~= nil then
			return true
		end
	end
	return false
end

local function laneSpawn(player: Player, lane: number): SpawnLocation
	local name = if spawnsAtHome(player) then "BatterSpawn" else "PadSpawn"
	return laneModels[lane]:FindFirstChild(name) :: SpawnLocation
end

local function assignLane(player: Player)
	for _, lane in laneOrder(#laneModels) do
		if laneOwner[lane] == nil then
			laneOwner[lane] = player
			playerLane[player] = lane
			player:SetAttribute("Lane", lane)
			player.RespawnLocation = laneSpawn(player, lane)
			setOwnerLabel(lane, player)
			return
		end
	end
	-- They still swing normally (the ball flies from their own X).
	player:SetAttribute("Lane", nil)
	warn(`[WorldService] No free lane for {player.Name}; raise Tuning.World.LANE_COUNT or lower max players`)
end

local function releaseLane(player: Player)
	local lane = playerLane[player]
	playerLane[player] = nil
	if lane and laneOwner[lane] == player then
		laneOwner[lane] = nil
		setOwnerLabel(lane, nil)
	end
end

-- Placeholder bat in the right hand: a handle plus a thicker barrel, held up over the right
-- shoulder (BatPose.READY) so it's visible from the camera behind the batter.
-- Cosmetic; the client swings it locally.
local function batPart(name: string, length: number, width: number, color: Color3): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(length, width, width)
	p.Color = color
	p.Material = Enum.Material.Wood
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.CastShadow = false
	return p
end

local function giveBat(character: Model)
	local hand = character:WaitForChild("RightHand", 5) or character:FindFirstChild("Right Arm")
	if hand == nil or not hand:IsA("BasePart") then
		return
	end
	local handle = batPart(BAT_NAME, BatPose.HANDLE_LENGTH, BatPose.HANDLE_WIDTH, Color3.fromRGB(120, 80, 45))
	local barrel =
		batPart("BatBarrel", BatPose.BARREL_LENGTH, BatPose.BARREL_WIDTH, Color3.fromRGB(200, 155, 95))

	local join = Instance.new("Weld")
	join.Part0 = handle
	join.Part1 = barrel
	join.C0 = CFrame.new((BatPose.HANDLE_LENGTH + BatPose.BARREL_LENGTH) / 2 - 0.1, 0, 0)
	join.Parent = barrel

	-- A Motor6D, so the swing animations can move the bat (a pose named "Bat" under RightHand).
	local grip = Instance.new("Motor6D")
	grip.Name = "BatGrip"
	grip.Part0 = hand
	grip.Part1 = handle
	grip.C0 = BatPose.grip(BatPose.READY, hand.Name == "Right Arm")
	grip.Parent = handle

	-- The client's swing trail runs between these (along the bat, +X is toward the tip).
	local tipX = (BatPose.HANDLE_LENGTH + BatPose.BARREL_LENGTH) / 2 - 0.1 + BatPose.BARREL_LENGTH / 2
	local trailBase = Instance.new("Attachment")
	trailBase.Name = "TrailBase"
	trailBase.Position = Vector3.new((tipX - BatPose.HANDLE_LENGTH / 2) / 2, 0, 0) -- mid-bat
	trailBase.Parent = handle
	local trailTip = Instance.new("Attachment")
	trailTip.Name = "TrailTip"
	trailTip.Position = Vector3.new(tipX, 0, 0)
	trailTip.Parent = handle

	handle.Parent = character
	barrel.Parent = character
	-- The launcher's own model over the plain bat (Nov 12; the bat stays as the skeleton).
	local owner = Players:GetPlayerFromCharacter(character)
	local data = owner and DataService.Get(owner)
	LauncherLook.apply(handle, barrel, LauncherLook.keyFor(if data then data.launcher else 1))
	-- On the back until the batter steps onto the launch pad (BatService, Nov 7).
	BatService.Track(character)
end

local function onCharacterAdded(player: Player, character: Model)
	-- Backup for the spawn: if the character didn't appear there, move it there.
	local lane = playerLane[player]
	if lane then
		local spawn = laneSpawn(player, lane)
		task.defer(function()
			if character.Parent and (character:GetPivot().Position - spawn.Position).Magnitude > 8 then
				character:PivotTo(spawn.CFrame * CFrame.new(0, 3, 0))
			end
		end)
	end
	giveBat(character)
	local humanoid = character:FindFirstChildOfClass("Humanoid") or character:WaitForChild("Humanoid", 5)
	if humanoid and humanoid:IsA("Humanoid") then
		humanoid.WalkSpeed = Tuning.World.WALK_SPEED
	end
end

local function onPlayerAdded(player: Player)
	assignLane(player)
	player.CharacterAdded:Connect(function(character)
		onCharacterAdded(player, character)
	end)
	if player.Character then
		onCharacterAdded(player, player.Character)
	end
end

-- Where the player respawns, re-read (their home got its first creature, or their save loaded).
-- `moveNow`: the save loaded after the character first appeared (on the launch pad, before the
-- game knew their home holds a creature), so if they're still standing on that spot and they
-- spawn at home, put them there now.
function WorldService.RefreshSpawn(player: Player, moveNow: boolean?)
	local lane = playerLane[player]
	if lane == nil then
		return
	end
	local spawn = laneSpawn(player, lane)
	player.RespawnLocation = spawn
	local character = player.Character
	if moveNow and character and spawn.Name == "BatterSpawn" then
		local pad = laneModels[lane]:FindFirstChild("PadSpawn")
		if pad and pad:IsA("BasePart") and (character:GetPivot().Position - pad.Position).Magnitude < 10 then
			character:PivotTo(spawn.CFrame * CFrame.new(0, 3, 0))
		end
	end
end

function WorldService.GetLane(player: Player): number?
	return playerLane[player]
end

-- The lane-centre approximation of where a hit lands. The client flies the ball from the
-- batter's own X; the server never uses (or checks) the client's position.
function WorldService.GetLandingPosition(player: Player, distance: number): Vector3
	local lane = playerLane[player] or 1
	return plateOrigin(lane) + Vector3.new(0, 0, distance)
end

function WorldService.Init()
	local pad = buildTestPad()
	if pad then
		pad.Parent = workspace
	end
	local folder = Instance.new("Folder")
	folder.Name = FOLDER_NAME
	for lane = 1, Tuning.World.LANE_COUNT do
		local model = buildLane(lane)
		model.Parent = folder
		laneModels[lane] = model
	end
	folder.Parent = workspace
end

function WorldService.Start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(releaseLane)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

return WorldService
