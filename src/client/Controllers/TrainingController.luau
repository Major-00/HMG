--!strict
-- TrainingController: the training machines on this client (TrainingService on the server).
--   * Swings every machine's arms in time with its reps (the Arms model's RepEpoch attribute and
--     Training.REP_TIME), local only: a quick squeeze, a straining hold, a slower release, peaking
--     as the server counts the rep. The trainee's hands hold the handles through IKControls (so
--     they move with the arms exactly), the chest leans into each squeeze, the head dips, and the
--     bat is put away while training.
--   * A "+N Lift" rises by the trainee on each rep ("x2!" and a purple flash when it was doubled).
--   * The x2 bubble: the server says when it shows; it pops up beside your character, a tap sends
--     its id (TrainTap) and the server answers with the next spot or hides it.
-- Getting on and off needs nothing here: the server seats you in the zone, and jumping stands you
-- up (Space is a jump while seated, InputController). Altitude and Power are ProgressController's.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tuning = require(Shared:WaitForChild("Config"):WaitForChild("Tuning"))

local player = Players.LocalPlayer
local rng = Random.new()

local TrainingController = {}

local folder: Instance? = nil
local bubbleButton: TextButton
local shownId: number? = nil
local PURPLE = Color3.fromRGB(176, 92, 255)
local INK = Color3.fromRGB(38, 44, 66)

local function machineFor(lane: number): Instance?
	return folder and folder:FindFirstChild(`Machine_{lane}`)
end

-- One rep, as 0 (arms open) to 1 (squeezed), with a little tremble at the squeeze. `p` runs 0..1
-- over Training.REP_TIME: a quick, hard squeeze, a short straining hold, then a slower release.
-- It's shifted so the squeeze peaks just as the server counts the rep (its "+Lift" pops on the peak).
local SQUEEZE, HOLD = 0.24, 0.16
local PEAK_SHIFT = SQUEEZE + 0.04
local function repCurve(epoch: number?): (number, number)
	if epoch == nil then
		return 0, 0
	end
	local rep = Tuning.Training.REP_TIME
	local p = (((workspace:GetServerTimeNow() - epoch) / rep) + PEAK_SHIFT) % 1
	local a, strain = 0, 0
	if p < SQUEEZE then
		local t = p / SQUEEZE
		a = 1 - (1 - t) ^ 3 -- snaps in, slows at the end
	elseif p < SQUEEZE + HOLD then
		local t = (p - SQUEEZE) / HOLD
		strain = math.sin(t * math.pi)
		a = 1 - 0.03 * strain + 0.015 * math.sin(t * 40) * strain -- held hard, shaking a little
	else
		local t = (p - SQUEEZE - HOLD) / (1 - SQUEEZE - HOLD)
		a = 1 - t * t * (3 - 2 * t) -- a controlled release
	end
	return a, strain
end

local pivots: { [Instance]: CFrame } = {}
local squeeze: { [Instance]: number } = {} -- machine -> its curve this frame (for the body)
local function swingArms()
	if folder == nil then
		return
	end
	for _, m in folder:GetChildren() do
		local arms = m:FindFirstChild("Arms")
		if arms and arms:IsA("Model") then
			local a = repCurve(arms:GetAttribute("RepEpoch") :: number?)
			squeeze[m] = a
			local angle = math.rad(Tuning.Training.ARM_CLOSE) * a
			for _, arm in arms:GetChildren() do
				if arm:IsA("Model") and arm.PrimaryPart then
					local home = pivots[arm]
					if home == nil then
						home = arm.PrimaryPart.CFrame
						pivots[arm] = home
					end
					local side = (arm:GetAttribute("Side") :: number?) or 1
					arm:PivotTo((home :: CFrame) * CFrame.Angles(0, -side * angle, 0))
				end
			end
		end
	end
end

-- The trainee's hands hold the handles (IKControl, local on every client), so they move with the
-- machine's arms exactly; the body leans into each squeeze and the head dips with it.
type Rig = { humanoid: Humanoid, iks: { IKControl }, machine: Instance }
local rigs: { [Instance]: Rig } = {} -- machine -> its trainee's rig

local function grip(handle: BasePart, name: string, offset: Vector3): Attachment
	local a = handle:FindFirstChild(name)
	if a and a:IsA("Attachment") then
		return a
	end
	local att = Instance.new("Attachment")
	att.Name = name
	att.Position = offset
	att.Parent = handle
	return att
end

-- The bat is put away (hidden, local) while both hands are on the machine.
local function showBat(character: Instance?, visible: boolean)
	if character == nil then
		return
	end
	for _, name in { "Bat", "BatBarrel" } do
		local p = character:FindFirstChild(name)
		if p and p:IsA("BasePart") then
			p.LocalTransparencyModifier = if visible then 0 else 1
		end
	end
end

local function unrig(m: Instance)
	local r = rigs[m]
	if r then
		rigs[m] = nil
		for _, ik in r.iks do
			ik:Destroy()
		end
		showBat(r.humanoid.Parent, true)
	end
end

local function rig(m: Instance, humanoid: Humanoid)
	unrig(m)
	local character = humanoid.Parent
	local arms = m:FindFirstChild("Arms")
	if character == nil or arms == nil then
		return
	end
	local iks = {}
	for _, side in { "Right", "Left" } do
		-- Each hand takes the arm on its own side of the seat (the seat faces the way you sit).
		local upper = character:FindFirstChild(side .. "UpperArm")
		local seat = m:FindFirstChild("Seat")
		local arm: Instance? = nil
		if seat and seat:IsA("BasePart") then
			local want = if side == "Right" then 1 else -1
			for _, candidate in arms:GetChildren() do
				local pivot = candidate:IsA("Model") and candidate.PrimaryPart
				if pivot and math.sign((pivot.Position - seat.Position):Dot(seat.CFrame.RightVector)) == want then
					arm = candidate
				end
			end
		end
		local handle = arm and arm:FindFirstChild("Handle")
		local drop = arm and arm:FindFirstChild("Drop")
		local hand = character:FindFirstChild(side .. "Hand")
		if handle and handle:IsA("BasePart") and drop and drop:IsA("BasePart") and upper and hand then
			local ik = Instance.new("IKControl")
			ik.Name = "TrainGrip" .. side
			ik.Type = Enum.IKControlType.Position
			ik.ChainRoot = upper
			ik.EndEffector = hand
			ik.Target = grip(handle, "Grip", Vector3.new(0, 0.1, 0))
			ik.Pole = grip(drop, "Elbow", Vector3.new(0, 0.6, -1.4)) -- elbows out and back
			ik.SmoothTime = 0
			ik.Weight = 1
			ik.Parent = humanoid
			table.insert(iks, ik)
		end
	end
	rigs[m] = { humanoid = humanoid, iks = iks, machine = m }
	showBat(character, false)
end

local function watchMachine(m: Instance)
	local seat = m:WaitForChild("Seat", 10)
	if seat == nil or not seat:IsA("Seat") then
		return
	end
	local function update()
		local h = seat.Occupant
		if h then
			rig(m, h)
		else
			unrig(m)
		end
	end
	seat:GetPropertyChangedSignal("Occupant"):Connect(update)
	update()
end

-- After the animations each frame: lean the torso and dip the head with the squeeze.
local function poseBodies()
	for m, r in rigs do
		local a = squeeze[m] or 0
		local character = r.humanoid.Parent
		showBat(character, false) -- every frame: the camera scripts reset local transparency
		local torso = character and character:FindFirstChild("UpperTorso")
		local head = character and character:FindFirstChild("Head")
		local waist = torso and torso:FindFirstChild("Waist")
		local neck = head and head:FindFirstChild("Neck")
		if waist and waist:IsA("Motor6D") then
			waist.Transform = CFrame.Angles(math.rad(-6) * a, 0, 0) -- chest forward into the squeeze
		end
		if neck and neck:IsA("Motor6D") then
			neck.Transform = CFrame.Angles(math.rad(-7) * a, 0, 0)
		end
	end
end

-- "+N Lift" by the trainee's head, rising and fading.
local function popup(m: Instance, lift: number, doubled: boolean)
	local r = rigs[m]
	local character = r and r.humanoid.Parent
	local headPart = character and character:FindFirstChild("Head")
	if headPart == nil or not headPart:IsA("BasePart") then
		return
	end
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(150, 40)
	bb.StudsOffsetWorldSpace = Vector3.new(rng:NextNumber(-1.6, 1.6), 1.2, 0)
	bb.AlwaysOnTop = true
	bb.MaxDistance = 90
	bb.Adornee = headPart
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.TextColor3 = if doubled then PURPLE else Color3.fromRGB(120, 210, 255)
	t.Text = if doubled then `x2!  +{lift} Lift` else `+{lift} Lift`
	local s = Instance.new("UIStroke")
	s.Thickness = 2
	s.Color = INK
	s.Parent = t
	t.Parent = bb
	bb.Parent = player:FindFirstChildOfClass("PlayerGui")
	local info = TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(bb, info, { StudsOffsetWorldSpace = bb.StudsOffsetWorldSpace + Vector3.new(0, 2.2, 0) }):Play()
	TweenService:Create(t, info, { TextTransparency = 1 }):Play()
	TweenService:Create(s, info, { Transparency = 1 }):Play()
	task.delay(0.85, function()
		bb:Destroy()
	end)
	if doubled and character then
		local glow = Instance.new("Highlight")
		glow.FillColor = PURPLE
		glow.FillTransparency = 0.2
		glow.OutlineTransparency = 1
		glow.Parent = character
		TweenService:Create(glow, TweenInfo.new(0.45), { FillTransparency = 1 }):Play()
		task.delay(0.5, function()
			glow:Destroy()
		end)
	end
end

-- The bubble pops up beside your character on screen, a little away from it each time.
local function placeBubble()
	local camera = workspace.CurrentCamera
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local at = Vector2.new(camera.ViewportSize.X / 2, camera.ViewportSize.Y / 2)
	if root and root:IsA("BasePart") then
		local p = camera:WorldToViewportPoint(root.Position)
		at = Vector2.new(p.X, p.Y)
	end
	local size = camera.ViewportSize
	local angle = rng:NextNumber(0, math.pi * 2)
	local reach = size.Y * rng:NextNumber(0.14, 0.24)
	local x = math.clamp(at.X + math.cos(angle) * reach, size.X * 0.1, size.X * 0.9)
	local y = math.clamp(at.Y + math.sin(angle) * reach, size.Y * 0.15, size.Y * 0.85)
	bubbleButton.Position = UDim2.fromOffset(x, y)
	bubbleButton.Size = UDim2.fromScale(0, 0)
	bubbleButton.Visible = true
	TweenService:Create(bubbleButton, TweenInfo.new(0.22, Enum.EasingStyle.Back), { Size = UDim2.fromScale(0.12, 0.12) }):Play()
end

local function onBubble(payload: any)
	if type(payload) ~= "table" then
		return
	end
	if payload.show then
		shownId = payload.id
		placeBubble()
	else
		shownId = nil
		bubbleButton.Visible = false
	end
end

local function buildGui()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Training"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 35
	gui.IgnoreGuiInset = true

	bubbleButton = Instance.new("TextButton")
	bubbleButton.Name = "X2"
	bubbleButton.AnchorPoint = Vector2.new(0.5, 0.5)
	bubbleButton.SizeConstraint = Enum.SizeConstraint.RelativeYY
	bubbleButton.BackgroundColor3 = PURPLE
	bubbleButton.Font = Enum.Font.FredokaOne
	bubbleButton.TextScaled = true
	bubbleButton.TextColor3 = Color3.new(1, 1, 1)
	bubbleButton.Text = "x2"
	bubbleButton.Visible = false
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = bubbleButton
	local ring = Instance.new("UIStroke")
	ring.Thickness = 4
	ring.Color = Color3.new(1, 1, 1)
	ring.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	ring.Parent = bubbleButton
	local textStroke = Instance.new("UIStroke")
	textStroke.Thickness = 3
	textStroke.Color = INK
	textStroke.Parent = bubbleButton
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0.22, 0)
	pad.PaddingBottom = UDim.new(0.22, 0)
	pad.Parent = bubbleButton
	bubbleButton.Parent = gui
	bubbleButton.Activated:Connect(function()
		local id = shownId
		if id == nil then
			return
		end
		shownId = nil
		bubbleButton.Visible = false -- the server sends the next spot (or hides it)
		Remotes.Event("TrainTap"):FireServer(id)
	end)

	gui.Parent = player:WaitForChild("PlayerGui")
end

function TrainingController.Init() end

function TrainingController.Start()
	buildGui()
	folder = workspace:WaitForChild("TrainingMachines", 30)
	if folder then
		folder.ChildAdded:Connect(function(m)
			task.spawn(watchMachine, m)
		end)
		for _, m in folder:GetChildren() do
			task.spawn(watchMachine, m)
		end
	end
	Remotes.Event("TrainRep").OnClientEvent:Connect(function(payload: any)
		if type(payload) ~= "table" then
			return
		end
		local m = machineFor(payload.lane)
		if m then
			popup(m, payload.lift, payload.doubled == true)
		end
	end)
	Remotes.Event("TrainBubble").OnClientEvent:Connect(onBubble)
	-- The arms move before the animation step, so the hands' IK solves against this frame's
	-- handles; the lean goes on after it.
	RunService.PreAnimation:Connect(swingArms)
	RunService.Stepped:Connect(poseBodies)
end

return TrainingController
