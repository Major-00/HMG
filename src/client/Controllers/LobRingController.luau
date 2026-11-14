--!strict
-- LobRingController (Nov 10): what the Lob Rings look like (the server runs them, LobRingService).
-- Each home's state is on Workspace.LobRings.Lane_<n> as attributes; this draws from them:
--   * While someone trains, the beat (Tuning.RingTraining): an orb forms at the top of the ring,
--     rides round it, flies to hang beside the batter, gets lobbed back through the middle and
--     pops there. On your own beat your character swings on its own (SwingAnimator), timed so
--     the bat meets the orb. Everyone sees every home's orb; each player's swing replicates.
--   * "+N Lob Power" over the batter's head when a hit lands (RingHit).
--   * The glow: the ring glows for a while now and then. On your own ring it's a button; a tap
--     doubles your next few hits (RingTap). Missing it costs nothing.
--   * A sign over each ring: "Lob Rings", the ring's name and tier.
--   * At your own stand, an Upgrade prompt (E, or a tap on phones): buys the best ring you can
--     afford (BuyUpgrade), or says what the next one costs.
-- One Heartbeat connection, and only while somebody is training. Visual only: every number comes
-- from the server.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Formulas = require(Shared:WaitForChild("Formulas"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local RingZone = require(Shared:WaitForChild("RingZone"))
local Tuning = require(Config:WaitForChild("Tuning"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Sfx = require(Modules:WaitForChild("Sfx"))
local SwingAnimator = require(Modules:WaitForChild("SwingAnimator"))
local SwingData = require(Modules:WaitForChild("SwingData"))

local StateController = require(script.Parent.StateController)
local TipsController = require(script.Parent.TipsController)

local player = Players.LocalPlayer

local ORB_COLOR = Color3.fromRGB(190, 245, 255)
local ORB_SIZE = 1.3
local AHEAD = Vector3.xAxis -- every stand faces its ring along +X

local LobRingController = {}

type View = {
	lane: number,
	state: Instance,
	orb: Part?,
	beat: number?, -- the Beat this view last drew
	swung: boolean,
	struck: boolean,
	popped: boolean,
	released: boolean,
	signName: TextLabel?,
	glow: BillboardGui?,
	glowId: number?,
}

local views: { [number]: View } = {}
local stepping: RBXScriptConnection? = nil
local gui: ScreenGui
local tip: TextLabel
local prompt: ProximityPrompt? = nil
local saidSlow = false

local function showTip(text: string)
	tip.Text = text
	tip.Visible = true
	local id = (tip:GetAttribute("Shown") or 0) + 1
	tip:SetAttribute("Shown", id)
	task.delay(2.5, function()
		if tip:GetAttribute("Shown") == id then
			tip.Visible = false
		end
	end)
end

local function text(parent: Instance, font: Font, props: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextScaled = true
	t.TextColor3 = UiTheme.Color.Text
	for k, v in props do
		(t :: any)[k] = v
	end
	local s = Instance.new("UIStroke")
	s.Thickness = 1.5
	s.Color = UiTheme.Color.Stroke
	s.Parent = t
	t.Parent = parent
	return t
end

local function trainee(view: View): Player?
	local id = view.state:GetAttribute("Trainee")
	return if type(id) == "number" then Players:GetPlayerByUserId(id) else nil
end

local function rootOf(who: Player?): BasePart?
	local character = who and who.Character
	local r = character and character:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

-- Where the served orb hangs: where the batter's swing meets it (the animation's contact point,
-- beside a batter who faces the ring).
local function hangAt(view: View): Vector3
	local r = rootOf(trainee(view))
	local at = if r then r.Position else RingZone.stand(view.lane) + Vector3.new(0, 3, 0)
	return CFrame.lookAt(at, at + AHEAD):PointToWorldSpace(SwingData.TIERS[1].point)
end

local function makeOrb(): Part
	local orb = Instance.new("Part")
	orb.Name = "RingOrb"
	orb.Shape = Enum.PartType.Ball
	orb.Material = Enum.Material.Neon
	orb.Color = ORB_COLOR
	orb.Size = Vector3.one * ORB_SIZE
	orb.Anchored = true
	orb.CanCollide = false
	orb.CanQuery = false
	orb.CanTouch = false
	orb.CastShadow = false
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(0, ORB_SIZE * 0.4, 0)
	a0.Parent = orb
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, -ORB_SIZE * 0.4, 0)
	a1.Parent = orb
	local trail = Instance.new("Trail")
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Lifetime = 0.18
	trail.Color = ColorSequence.new(ORB_COLOR)
	trail.Transparency = NumberSequence.new(0.2, 1)
	trail.LightEmission = 1
	trail.Enabled = false
	trail.Parent = orb
	local pop = Instance.new("ParticleEmitter")
	pop.Name = "Pop"
	pop.Enabled = false
	pop.Rate = 0
	pop.LightEmission = 1
	pop.Color = ColorSequence.new(Color3.new(1, 1, 1), ORB_COLOR)
	pop.Size = NumberSequence.new(0.5, 0)
	pop.Lifetime = NumberRange.new(0.25, 0.5)
	pop.Speed = NumberRange.new(8, 16)
	pop.SpreadAngle = Vector2.new(180, 180)
	pop.Drag = 4
	pop.Parent = orb
	orb.Parent = workspace
	return orb
end

-- Your own swing for this beat, started so the bat meets the orb at CONTACT.
local function swing()
	local data = StateController.Get()
	if data == nil then
		return
	end
	local _, tierIndex = Formulas.swingTier(data.power)
	if SwingAnimator.HasSwing(tierIndex) then
		SwingAnimator.Swing(tierIndex, { release = function() end, contact = function() end })
	end
end

local function swingLead(): number
	local data = StateController.Get()
	local _, tierIndex = Formulas.swingTier(if data then data.power else 0)
	local tier = SwingData.TIERS[tierIndex]
	return if tier then tier.contact else Tuning.Fungo.CONTACT_AT
end

local function drawBeat(view: View, now: number)
	local t = Tuning.RingTraining
	local beat = view.state:GetAttribute("Beat")
	if type(beat) ~= "number" then
		return
	end
	if beat ~= view.beat then
		view.beat = beat
		view.swung, view.struck, view.popped, view.released = false, false, false, false
	end
	local orb = view.orb
	if orb == nil then
		orb = makeOrb()
		view.orb = orb
	end
	local trail = orb:FindFirstChildOfClass("Trail") :: Trail
	local s = now - beat
	local centre = RingZone.centre(view.lane)
	local mine = trainee(view) == player
	if mine and not view.swung and s >= t.CONTACT - swingLead() and s < t.POP then
		view.swung = true
		swing()
	end
	if s < 0 or s >= t.POP then
		-- between beats: nothing in the air
		if not view.popped and s >= t.POP then
			view.popped = true
			orb.Position = centre
			orb.Transparency = 1
			trail.Enabled = false;
			(orb:FindFirstChild("Pop") :: ParticleEmitter):Emit(14)
			if mine then
				Sfx.play("ringPop", 0.3, 1.2)
			end
		end
		if mine and not view.released and s >= t.POP + 0.15 then
			view.released = true
			SwingAnimator.CancelHold() -- back to the stance for the next one
		end
		return
	end
	orb.Transparency = 0
	if s < t.RIDE then
		-- forms at the top of the ring and rides round its near side to the bottom
		local a = s / t.RIDE
		local angle = math.pi / 2 - math.pi * a
		orb.Size = Vector3.one * ORB_SIZE * math.min(a / 0.3, 1)
		orb.Position = centre + Vector3.new(0, math.sin(angle), math.cos(angle)) * t.RING_RADIUS
		trail.Enabled = false
	elseif s < t.SERVE then
		-- flies off the bottom to the batter, in a low arc
		local a = (s - t.RIDE) / (t.SERVE - t.RIDE)
		local from = centre + Vector3.new(0, -t.RING_RADIUS, 0)
		local to = hangAt(view)
		local top = from:Lerp(to, 0.5) + Vector3.new(0, 2.5, 0)
		orb.Size = Vector3.one * ORB_SIZE
		orb.Position = from:Lerp(top, a):Lerp(top:Lerp(to, a), a)
		trail.Enabled = true
	elseif s < t.CONTACT then
		-- hangs for a beat
		orb.Position = hangAt(view) + Vector3.new(0, math.sin(s * 14) * 0.08, 0)
		trail.Enabled = false
	else
		-- lobbed back, straight through the middle of the ring
		local a = (s - t.CONTACT) / (t.POP - t.CONTACT)
		orb.Position = hangAt(view):Lerp(centre, a)
		trail.Enabled = true
		if mine and not view.struck then
			view.struck = true
			Sfx.play("smack", 0.35, 1.3)
		end
	end
end

local function clearBeat(view: View)
	if view.orb then
		view.orb:Destroy()
		view.orb = nil
	end
	view.beat = nil
end

local function step()
	local now = workspace:GetServerTimeNow()
	local any = false
	for _, view in views do
		if view.state:GetAttribute("Trainee") ~= nil then
			any = true
			drawBeat(view, now)
		elseif view.orb then
			clearBeat(view)
		end
	end
	if not any and stepping then
		stepping:Disconnect()
		stepping = nil
	end
end

local function watch()
	if stepping == nil then
		stepping = RunService.Heartbeat:Connect(step)
	end
end

-- The glow on a ring: a pulsing gold disc in its middle; on your own, a button.
local function setGlow(view: View)
	local untilAt = view.state:GetAttribute("GlowUntil")
	local id = view.state:GetAttribute("GlowId")
	local on = type(untilAt) == "number" and untilAt > workspace:GetServerTimeNow()
	if view.glow and (not on or id ~= view.glowId) then
		view.glow:Destroy()
		view.glow = nil
	end
	if not on or view.glow then
		return
	end
	view.glowId = if type(id) == "number" then id else nil
	local mine = trainee(view) == player
	local board = Instance.new("BillboardGui")
	board.Name = "RingGlow"
	board.Size = UDim2.fromScale(5.4, 5.4)
	board.StudsOffsetWorldSpace = RingZone.centre(view.lane)
	board.AlwaysOnTop = mine -- yours is a button: nothing may cover it
	board.Active = true
	board.MaxDistance = 160
	board.ResetOnSpawn = false
	local disc = Instance.new("TextButton")
	disc.Name = "Tap"
	disc.Size = UDim2.fromScale(1, 1)
	disc.BackgroundColor3 = UiTheme.Color.Gold
	disc.BackgroundTransparency = 0.35
	disc.AutoButtonColor = false
	disc.Active = mine
	disc.FontFace = UiTheme.Font.Banner
	disc.Text = "x2"
	disc.TextScaled = true
	disc.TextColor3 = UiTheme.Color.Text
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = disc
	local rim = Instance.new("UIStroke")
	rim.Thickness = 4
	rim.Color = UiTheme.Color.Gold
	rim.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	rim.Parent = disc
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0.28, 0), UDim.new(0.28, 0)
	pad.Parent = disc
	local scale = Instance.new("UIScale")
	scale.Parent = disc
	TweenService:Create(scale, TweenInfo.new(0.45, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.12 }):Play()
	disc.Parent = board
	if mine then
		disc.Activated:Connect(function()
			if view.glowId then
				Remotes.Event("RingTap"):FireServer(view.glowId)
				Sfx.play("chime", 0.5, 1.1)
			end
		end)
	end
	board.Parent = gui
	view.glow = board
	-- it fades by itself when its time is up, tapped or not
	task.delay(math.max((untilAt :: number) - workspace:GetServerTimeNow(), 0) + 0.1, function()
		setGlow(view)
	end)
end

local function setSign(view: View)
	local label = view.signName
	if label == nil then
		return
	end
	local tier = view.state:GetAttribute("Tier")
	local row = Tuning.Rings[if type(tier) == "number" then math.clamp(tier, 1, #Tuning.Rings) else 1]
	local doubled = view.state:GetAttribute("Doubled")
	if type(doubled) == "number" and doubled > 0 then
		label.Text = if doubled == 1 then "x2 for 1 hit" else `x2 for {doubled} hits`
		label.TextColor3 = UiTheme.Color.Gold
	else
		label.Text = `{row.name} · {tier or 1}`
		label.TextColor3 = UiTheme.Color.Text
	end
end

local function buildSign(view: View)
	local board = Instance.new("BillboardGui")
	board.Name = `RingSign_{view.lane}`
	board.Size = UDim2.fromScale(9, 2.6)
	board.StudsOffsetWorldSpace = RingZone.centre(view.lane) + Vector3.new(0, 6.6, 0)
	board.MaxDistance = 110
	board.ResetOnSpawn = false
	text(board, UiTheme.Font.Title, { Size = UDim2.fromScale(1, 0.55), Text = "Lob Rings", TextColor3 = UiTheme.Color.Text })
	view.signName = text(board, UiTheme.Font.Title, { Size = UDim2.fromScale(1, 0.42), Position = UDim2.fromScale(0, 0.58) })
	board.Parent = gui
	setSign(view)
end

-- "+N Lob Power" over the batter's head.
local function onHit(info: any)
	if type(info) ~= "table" or type(info.player) ~= "number" or type(info.power) ~= "number" then
		return
	end
	local r = rootOf(Players:GetPlayerByUserId(info.player))
	if r == nil then
		return
	end
	local board = Instance.new("BillboardGui")
	board.Name = "RingPower"
	board.Size = UDim2.fromScale(7, 1.5)
	board.StudsOffsetWorldSpace = r.Position + Vector3.new(0, 4.5, 0)
	board.AlwaysOnTop = true
	board.MaxDistance = 120
	board.ResetOnSpawn = false
	local label = text(board, UiTheme.Font.Number, {
		Size = UDim2.fromScale(1, 1),
		Text = `+{UiTheme.format(info.power)} Lob Power`,
		TextColor3 = if info.doubled then UiTheme.Color.Gold else UiTheme.Color.Power,
	})
	board.Parent = gui
	local rise = TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(board, rise, { StudsOffsetWorldSpace = r.Position + Vector3.new(0, 7.5, 0) }):Play()
	TweenService:Create(label, TweenInfo.new(0.3, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, 0.5), { TextTransparency = 1 }):Play()
	local stroke = label:FindFirstChildOfClass("UIStroke")
	if stroke then
		TweenService:Create(stroke, TweenInfo.new(0.3, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, 0.5), { Transparency = 1 }):Play()
	end
	task.delay(0.85, board.Destroy, board)
end

-- Your own ring's Upgrade prompt: its text follows your ring and your Cash.
local function refreshPrompt()
	local data = StateController.Get()
	if prompt == nil or data == nil then
		return
	end
	local nextRow = Tuning.Rings[data.ring + 1]
	prompt.Enabled = nextRow ~= nil
	if nextRow then
		prompt.ObjectText = `{nextRow.name} · {UiTheme.format(nextRow.cost)} Cash`
	end
end

local function upgrade()
	local data = StateController.Get()
	if data == nil then
		return
	end
	local best: number? = nil
	for tier = data.ring + 1, #Tuning.Rings do
		if Tuning.Rings[tier].cost <= data.cash then
			best = tier -- skip ahead to the best one you can afford
		end
	end
	if best == nil then
		local nextRow = Tuning.Rings[data.ring + 1]
		if nextRow then
			showTip(`The {nextRow.name} costs {UiTheme.format(nextRow.cost)} Cash`)
		end
		return
	end
	local ok, res = pcall(function()
		return Remotes.Function("BuyUpgrade"):InvokeServer("ring", best)
	end)
	if ok and type(res) == "table" and res.ok then
		Sfx.play("buy", 0.6, 1)
		showTip(`{Tuning.Rings[best].name}!  +{Tuning.Rings[best].power} Lob Power a hit`)
	end
end

local function buildPrompt(lane: number)
	local anchor = Instance.new("Part")
	anchor.Name = "RingUpgradePrompt"
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.Position = RingZone.stand(lane) + AHEAD * 5 + Vector3.new(0, 3, 0)
	anchor.Parent = workspace
	local p = Instance.new("ProximityPrompt")
	p.ActionText = "Upgrade"
	p.KeyboardKeyCode = Enum.KeyCode.E
	p.HoldDuration = Tuning.Prompts.UPGRADE -- held until its ring fills (Nov 13)
	p.MaxActivationDistance = 9
	p.RequiresLineOfSight = false
	p.Enabled = false
	p.Parent = anchor
	p.Triggered:Connect(function()
		task.spawn(upgrade)
	end)
	prompt = p
	refreshPrompt()
end

-- Stepping onto your stand: turn to face your ring (the swing is drawn for a batter who does).
local function onMine(view: View)
	if trainee(view) ~= player then
		return
	end
	local r = rootOf(player)
	if r then
		r.CFrame = CFrame.lookAt(r.Position, r.Position + AHEAD)
	end
	TipsController.Show("rings")
	local period = view.state:GetAttribute("Period")
	if not saidSlow and type(period) == "number" and period > Tuning.RingTraining.BEAT then
		saidSlow = true
		showTip("Lob farther to train at full speed")
	end
end

local function attach(lane: number, state: Instance)
	local view: View = { lane = lane, state = state, swung = false, struck = false, popped = false, released = false }
	views[lane] = view
	buildSign(view)
	state:GetAttributeChangedSignal("Trainee"):Connect(function()
		if state:GetAttribute("Trainee") ~= nil then
			watch()
			onMine(view)
		end
		setGlow(view)
	end)
	state:GetAttributeChangedSignal("GlowUntil"):Connect(function()
		setGlow(view)
	end)
	state:GetAttributeChangedSignal("Tier"):Connect(function()
		setSign(view)
	end)
	state:GetAttributeChangedSignal("Doubled"):Connect(function()
		setSign(view)
	end)
	if state:GetAttribute("Trainee") ~= nil then
		watch()
	end
	setGlow(view)
end

function LobRingController.Init() end

function LobRingController.Start()
	gui = Instance.new("ScreenGui")
	gui.Name = "LobRings"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 21
	tip = text(gui, UiTheme.Font.Tip, {
		Name = "Tip",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.2),
		Size = UDim2.fromScale(0.6, 0.055),
		Visible = false,
	})
	gui.Parent = player:WaitForChild("PlayerGui")

	Remotes.Event("RingHit").OnClientEvent:Connect(onHit)
	task.spawn(function()
		local folder = workspace:WaitForChild("LobRings")
		for lane = 1, Tuning.World.LANE_COUNT do
			attach(lane, folder:WaitForChild(`Lane_{lane}`))
		end
	end)
	task.spawn(function()
		StateController.WaitForData()
		local lane = player:GetAttribute("Lane")
		while type(lane) ~= "number" do
			player:GetAttributeChangedSignal("Lane"):Wait()
			lane = player:GetAttribute("Lane")
		end
		buildPrompt(lane)
		StateController.Changed:Connect(function(key)
			if key == "ring" or key == "cash" then
				refreshPrompt()
			end
		end)
	end)
end

return LobRingController
