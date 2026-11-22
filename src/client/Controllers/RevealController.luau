--!strict
-- RevealController (Nov 7): opening orbs at the Reveal Cloud, and placing new creatures at home.
--   * On the Reveal Cloud with orbs in your hotbar, Roblox's prompt shows beside you (Nov 13: hold
--     E or press and hold until its ring fills; it was our own "Open Orb" button) at the bottom
--     of the screen (our own: a world prompt hides whenever the cloud is off screen, which could
--     strand a new player on a phone). E works too.
--     Each press opens one orb (OpenOrb; the server checks you're on the cloud) as a scene, paced
--     by rarity (RevealCloud.PACE). The suspense is a cutscene (Modules/Cutscene: black bars, HUD
--     and signs hidden, you hold still): a cut over your glove-side shoulder as your arm raises
--     the orb (Modules/OrbLook, the same look as when you caught it); it floats to hover over the
--     imprint; the charge (the camera pushes in, the orb shakes and glows harder, sparkles rush
--     in, a ring lights the cloud, the picture dims, the camera trembles); a beat, then the crack
--     (white flash, shockwave, burst, a pop of colour). The moment it's open the bars go, you can
--     move and the camera eases back behind you and follows you again, while the creature hops
--     and flaps under its "NEW CREATURE!" card (CARD_TIME), then comes to you and goes into its
--     hand slot, the one its orb had (Nov 10: it never flies home on its own). Until then that
--     slot keeps showing the orb (HandController.Conceal), so nothing gives the creature away.
--     A tap jumps straight to the crack; on the card, a tap closes it.
--   * Then home, and you place it yourself: placing works only while you stand inside your own
--     home. There, a tap puts a creature from your hands on the floor (PlaceCreature): where you
--     tapped if that's your home's floor, else just ahead of you (no aim needed). It's the one
--     you hold in your hand (tap its hand slot; HandController.PlaceId). Nothing held, nothing placed.
--     Anywhere else a tap is never taken for placing.
--   * Fusing (Nov 12; rules in Shared/Fusing): carry three of the same creature (or the capstone's
--     three) onto the cloud and the button reads "Fuse" instead, with what's coming over it
--     ("3 Penguins → Golden Penguin · Hidden: 1 in 50"). The one you hold picks the trio; holding
--     nothing, the first trio in your hands goes, unless you carry orbs (they open first). The
--     server settles it (FuseCreatures) before the scene: the three rise off you, circle over
--     the cloud, spin faster and shrink into dots in the coming colour (gold, ice blue, the next
--     rarity's), which flicker into another colour on a hidden result; then the same crack as an
--     orb and a "FUSED!" card, and the new creature comes to your hand.
-- InputController asks OnTap first for every tap. No per-frame work except during the scene;
-- the button is checked five times a second.
--   RevealController.OnTap(position: Vector2?, viewport: boolean) -> true if the tap was used here

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local CreatureLook = require(Shared:WaitForChild("CreatureLook"))
local CreatureAnimator = require(Shared:WaitForChild("CreatureAnimator"))
local Creatures = require(Config:WaitForChild("Creatures"))
local Fusing = require(Shared:WaitForChild("Fusing"))
local HitZone = require(Shared:WaitForChild("HitZone"))
local HomeZone = require(Shared:WaitForChild("HomeZone"))
local Rarities = require(Config:WaitForChild("Rarities"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tuning = require(Config:WaitForChild("Tuning"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Cutscene = require(Modules:WaitForChild("Cutscene"))
local HeadLook = require(Modules:WaitForChild("HeadLook"))
local OrbLook = require(Modules:WaitForChild("OrbLook"))
local Sfx = require(Modules:WaitForChild("Sfx"))
local Ui = require(Modules:WaitForChild("Ui"))
local SwingAnimator = require(Modules:WaitForChild("SwingAnimator"))

local CameraController = require(script.Parent.CameraController)
local HandController = require(script.Parent.HandController)
local StateController = require(script.Parent.StateController)
local TipsController = require(script.Parent.TipsController)

local player = Players.LocalPlayer

local INK = UiTheme.Color.Navy
local ORB = UiTheme.Color.Rim
local POP_SOUND = "rbxasset://sounds/electronicpingshort.wav"
local CHECK = 0.2
local ORB_Y = 10 -- the orb floats this high over the imprint, clear of the opener's head
local SHOW_SCALE = 1 -- the new creature shows at its true size, out of the orb, in mid-air

local RevealController = {}

local busy = false
local skip: (() -> ())? = nil -- set while something can be skipped by a tap
local gui: ScreenGui
local card: Frame
local cardTitle: TextLabel
local cardName: TextLabel
local cardRarity: TextLabel
local tip: TextLabel
local burst: Part
local flash: Frame -- the white flash at the crack
local sparks: ParticleEmitter
local nextCheck = 0
-- A tap during the scene jumps straight to the result (the crack and the card): every wait up to
-- the card is cut short. On the card, a tap closes it.
local rushing = false
local onCard = false
-- Roblox's own prompt (Nov 13: testers wanted the hold ring that says "you're about to do this").
-- It sits beside you, not on the cloud, so it never hides when the cloud is off screen.
local cloudPrompt: ProximityPrompt? = nil
local GOLD = Color3.fromRGB(255, 205, 70)
local ICE = Color3.fromRGB(150, 220, 255)
local placing = false -- a PlaceCreature call is on its way

local function rarity(rank: number): any
	return Rarities[math.clamp(rank, 1, #Rarities)]
end

local function label(parent: Instance, props: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = UiTheme.Font.Title
	t.TextScaled = true
	t.TextColor3 = Color3.new(1, 1, 1)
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

local function sound(id: string, volume: number)
	if StateController.Get() and (StateController.Get() :: any).settings.sfx == false then
		return
	end
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = volume
	s.Parent = gui
	s:Play()
	s.Ended:Once(function()
		s:Destroy()
	end)
end

local function showTip(text: string)
	tip.Text = text
	tip.Visible = true
	local id = (tip:GetAttribute("Shown") or 0) + 1
	tip:SetAttribute("Shown", id)
	task.delay(2, function()
		if tip:GetAttribute("Shown") == id then
			tip.Visible = false
		end
	end)
end

local function unplaced(): { any }
	local data = StateController.Get()
	local list = {}
	if data and data.creatures then
		for _, c in data.creatures do
			if c.x == nil then
				table.insert(list, c)
			end
		end
	end
	-- only the one you hold in your hand can be set down (Nov 10): pick it in the hotbar first
	local pick = HandController.PlaceId()
	for _, c in list do
		if c.id == pick then
			return { c }
		end
	end
	return {}
end

local function root(): BasePart?
	local character = player.Character
	local r = character and character:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

-- Waits `seconds`, or less if a tap skips it (one timer, no per-frame wait). While rushing (a tap
-- asked for the result) it doesn't wait at all.
local function wait(seconds: number)
	if rushing then
		return
	end
	local thread = coroutine.running()
	local resumed = false
	local function go()
		if not resumed then
			resumed = true
			skip = nil
			task.spawn(thread)
		end
	end
	skip = go
	task.delay(seconds, go)
	coroutine.yield()
end

local function onCloud(): boolean
	local r = root()
	if busy or r == nil or CameraController.IsActive() then
		return false
	end
	local c = Tuning.RevealCloud
	return Vector2.new(r.Position.X - c.CENTER.X, r.Position.Z - c.CENTER.Z).Magnitude <= c.RADIUS
end

-- The trio in your hands that would fuse now, and what it makes: the one you hold picks it;
-- holding an orb, nothing fuses; holding nothing, the first trio found (only if no orbs wait).
local function fuseTrio(): ({ any }?, Fusing.Plan?)
	local data = StateController.Get()
	if data == nil or data.creatures == nil then
		return nil, nil
	end
	local hands = {}
	for _, c in data.creatures do
		if c.x == nil then
			table.insert(hands, c)
		end
	end
	local pickId = HandController.PlaceId()
	if pickId then
		for _, c in hands do
			if c.id == pickId then
				local trio = Fusing.trio(hands, c)
				return trio, if trio then (Fusing.plan(trio)) else nil
			end
		end
		return nil, nil
	end
	if HandController.HeldOrb() or (data.orbag and #data.orbag > 0) then
		return nil, nil
	end
	for _, c in hands do
		local trio = Fusing.trio(hands, c)
		if trio then
			return trio, (Fusing.plan(trio))
		end
	end
	return nil, nil
end

-- What the cloud's button does right now: "fuse", "open" or nil.
local function mode(): string?
	if not onCloud() then
		return nil
	end
	if fuseTrio() then
		return "fuse"
	end
	local data = StateController.Get()
	return if data and data.orbag and #data.orbag > 0 then "open" else nil
end

-- the coming colour of a fuse: gold, ice blue, or the next rarity's
local function comingColor(plan: Fusing.Plan): Color3
	return if plan.kind == "golden" then GOLD elseif plan.kind == "diamond" then ICE else rarity(plan.rank).color
end

-- The prompt shows whenever you can open or fuse, whichever way the camera faces: hold E, or
-- hold it on a phone, until its ring fills.
local function step()
	local now = os.clock()
	if now < nextCheck then
		return
	end
	nextCheck = now + CHECK
	local p = cloudPrompt
	if p == nil or p.Parent == nil then
		return
	end
	local m = mode()
	local show = m ~= nil
	if show ~= p.Enabled then
		p.Enabled = show
		if m == "open" then
			TipsController.Show("open")
		end
	end
	if m == "fuse" then
		local _, plan = fuseTrio()
		p.ActionText = "Fuse"
		p.ObjectText = if plan then Fusing.preview(plan) else ""
		p.HoldDuration = Tuning.Prompts.FUSE
	elseif m == "open" then
		local data = StateController.Get()
		local count = if data then #data.orbag else 0
		p.ActionText = "Open Orb"
		p.ObjectText = if count > 1 then `{count} orbs` else ""
		p.HoldDuration = Tuning.Prompts.OPEN
	end
end

local function palm(h: BasePart): Vector3
	return h.Position + h.CFrame.UpVector * (h.Size.Y / 2 + OrbLook.HAND_SIZE * 0.45)
end

-- How long each part of the scene takes, by rarity (Tuning.RevealCloud.PACE): short for the
-- common ones, longest for the rarest.
local function pace(rank: number): any
	local p = Tuning.RevealCloud.PACE
	return if rank <= 2 then p[1] elseif rank <= 4 then p[2] else p[3]
end

-- The top of the cloud under the imprint, for the glow ring and the shockwave.
local function floorY(center: Vector3): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character :: Instance }
	local hit = workspace:Raycast(Vector3.new(center.X, center.Y + 2, center.Z), Vector3.new(0, -40, 0), params)
	return if hit then hit.Position.Y else 0.5
end

-- A flat glowing disc lying on the floor (a cylinder stood on its side).
local function disc(at: Vector3, diameter: number, color: Color3): Part
	local d = Instance.new("Part")
	d.Name = "RevealRing"
	d.Shape = Enum.PartType.Cylinder
	d.Material = Enum.Material.Neon
	d.Color = color
	d.Anchored = true
	d.CanCollide = false
	d.CanQuery = false
	d.CanTouch = false
	d.CastShadow = false
	d.Size = Vector3.new(0.12, diameter, diameter)
	d.CFrame = CFrame.new(at) * CFrame.Angles(0, 0, math.pi / 2)
	d.Parent = workspace
	return d
end

-- The colour grade over the whole picture: dimmed for the build-up, a pop of colour at the crack.
local function grade(): ColorCorrectionEffect
	local g = Lighting:FindFirstChild("RevealGrade")
	if g == nil then
		g = Instance.new("ColorCorrectionEffect")
		g.Name = "RevealGrade"
		g.Parent = Lighting
	end
	return g :: ColorCorrectionEffect
end

-- The reveal ladder's sky (Design, Nov 10), from Epic up: the picture tints toward the rarity's
-- colour and the day turns (purple for an Epic, dusk for a Legendary, near night for a Mythic,
-- where only the orb is lit). Local to this client; `seconds` to get there. skyBack() undoes it.
local skyWas: { clock: number, brightness: number }? = nil
local function skyFor(rank: number, color: Color3, seconds: number)
	if rank < 4 then
		return
	end
	if skyWas == nil then
		skyWas = { clock = Lighting.ClockTime, brightness = Lighting.Brightness }
	end
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local g = Lighting:FindFirstChild("RevealSky") :: ColorCorrectionEffect?
	if g == nil then
		local made = Instance.new("ColorCorrectionEffect")
		made.Name = "RevealSky"
		made.Parent = Lighting
		g = made
	end
	local tint = Color3.new(1, 1, 1):Lerp(color, if rank == 4 then 0.45 elseif rank == 5 then 0.3 else 0.2)
	TweenService:Create(g :: ColorCorrectionEffect, info, { TintColor = tint }):Play()
	if rank == 5 then
		TweenService:Create(Lighting, info, { ClockTime = 17.85 }):Play() -- dusk
	elseif rank >= 6 then
		TweenService:Create(Lighting, info, { ClockTime = 23.5, Brightness = 0.4 }):Play() -- near night
	end
end

local function skyBack(seconds: number)
	local was = skyWas
	skyWas = nil
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
	local g = Lighting:FindFirstChild("RevealSky")
	if g and g:IsA("ColorCorrectionEffect") then
		TweenService:Create(g, info, { TintColor = Color3.new(1, 1, 1) }):Play()
	end
	if was then
		TweenService:Create(Lighting, info, { ClockTime = was.clock, Brightness = was.brightness }):Play()
	end
end

-- Wind gathering around the cloud (Epic up): pale streaks circling the orb. Returns its stop.
local function wind(center: Vector3, color: Color3): () -> ()
	local arm = Instance.new("Part")
	arm.Name = "RevealWind"
	arm.Anchored = true
	arm.CanCollide = false
	arm.CanQuery = false
	arm.CanTouch = false
	arm.Transparency = 1
	arm.Size = Vector3.one
	arm.Position = center
	local emitters = {}
	for i = 1, 3 do
		local at = Instance.new("Attachment")
		at.Position = CFrame.Angles(0, i * math.pi * 2 / 3, 0):VectorToWorldSpace(Vector3.new(13, -3 + i, 0))
		at.Parent = arm
		local e = Instance.new("ParticleEmitter")
		e.Rate = 26
		e.Lifetime = NumberRange.new(0.5, 0.8)
		e.Speed = NumberRange.new(0)
		e.Size = NumberSequence.new(0.9, 0)
		e.Transparency = NumberSequence.new(0.35, 1)
		e.LightEmission = 0.8
		e.Color = ColorSequence.new(Color3.new(1, 1, 1), color)
		e.LockedToPart = false
		e.Parent = at
		table.insert(emitters, e)
	end
	arm.Parent = workspace
	local spin = RunService.Heartbeat:Connect(function(dt)
		arm.CFrame *= CFrame.Angles(0, dt * 4.5, 0)
	end)
	return function()
		spin:Disconnect()
		for _, e in emitters do
			e.Enabled = false
		end
		task.delay(1, arm.Destroy, arm)
	end
end

-- A shaft of light rising from the orb (Legendary up). Returns the part; the caller fades it.
local function shaft(center: Vector3, color: Color3, seconds: number): Part
	local beam = Instance.new("Part")
	beam.Name = "RevealShaft"
	beam.Shape = Enum.PartType.Cylinder
	beam.Material = Enum.Material.Neon
	beam.Color = color:Lerp(Color3.new(1, 1, 1), 0.5)
	beam.Anchored = true
	beam.CanCollide = false
	beam.CanQuery = false
	beam.CanTouch = false
	beam.CastShadow = false
	beam.Transparency = 1
	beam.Size = Vector3.new(1, 0.6, 0.6)
	beam.CFrame = CFrame.new(center) * CFrame.Angles(0, 0, math.pi / 2)
	beam.Parent = workspace
	TweenService:Create(beam, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		Size = Vector3.new(120, 1.1, 1.1),
		CFrame = CFrame.new(center + Vector3.new(0, 60, 0)) * CFrame.Angles(0, 0, math.pi / 2),
		Transparency = 0.6,
	}):Play()
	return beam
end

-- Sparkles drawn into the orb from all around while it charges.
local function chargeField(center: Vector3, color: Color3): (Part, ParticleEmitter)
	local field = Instance.new("Part")
	field.Name = "ChargeField"
	field.Shape = Enum.PartType.Ball
	field.Size = Vector3.one * 14
	field.Transparency = 1
	field.Anchored = true
	field.CanCollide = false
	field.CanQuery = false
	field.CanTouch = false
	field.Position = center
	local e = Instance.new("ParticleEmitter")
	e.Shape = Enum.ParticleEmitterShape.Sphere
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	e.Speed = NumberRange.new(16, 20)
	e.Lifetime = NumberRange.new(0.38, 0.42) -- about the time to reach the middle
	e.Size = NumberSequence.new(0.35, 0.05)
	e.Transparency = NumberSequence.new(0.1, 0.6)
	e.LightEmission = 1
	e.Color = ColorSequence.new(Color3.new(1, 1, 1), color)
	e.Rate = 0
	e.Parent = field
	field.Parent = workspace
	return field, e
end

-- The creature's little show while its card is up: a hop as it lands, then a bob, wings flapping.
local function pose(model: Model, base: CFrame, until_: () -> boolean, signature: boolean?)
	local body = model:FindFirstChild("Body") :: BasePart?
	local wings = {}
	if body then
		for _, w in model:GetChildren() do
			if w.Name == "Wing" and w:IsA("BasePart") then
				local side = if body.CFrame:PointToObjectSpace(w.Position).X >= 0 then 1 else -1
				table.insert(wings, { part = w, rel = body.CFrame:ToObjectSpace(w.CFrame), side = side })
			end
		end
	end
	-- a real model plays its own clip: its Signature from Epic up, else its Greet
	local animator: CreatureAnimator.Animator? = nil
	local anims = Shared:FindFirstChild("CreatureAnims")
	local data = anims and anims:FindFirstChild(model.Name)
	if model:GetAttribute("Skinned") and data and data:IsA("ModuleScript") then
		local ok, loaded = pcall(require, data)
		if ok then
			animator = CreatureAnimator.new(model, loaded)
		end
	end
	local t0 = os.clock()
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function()
		if until_() or model.Parent == nil then
			connection:Disconnect()
			return
		end
		local t = os.clock() - t0
		if animator then
			-- Epic and up strike their Signature once; the rest play their Greet, their own move
			local clips = animator.clips
			local clip = if signature and clips.Signature then "Signature" elseif clips.Greet then "Greet" elseif clips.Idle then "Idle" else "Hover"
			model:PivotTo(base)
			animator:Pose(clip, if clip == "Signature" then math.min(t, clips.Signature.time - 0.001) else t, true)
			return
		end
		local hop = if t < 0.45 then math.sin(t / 0.45 * math.pi) * 1.4 else math.abs(math.sin(t * 3)) * 0.3
		if signature then
			-- the signature pose (Epic up): reared up, chest out, wings spread wide and held
			local rear = math.rad(-22) * math.min(t / 0.5, 1)
			model:PivotTo((base + Vector3.new(0, hop * 0.4, 0)) * CFrame.Angles(rear, 0, 0))
		else
			model:PivotTo(base + Vector3.new(0, hop, 0))
		end
		if body then
			local flap = if signature
				then math.rad(-48) * math.min(t / 0.5, 1) + math.rad(4) * math.sin(t * 3)
				else math.rad(35) * math.sin(t * (if t < 0.6 then 22 else 9))
			for _, w in wings do
				w.part.CFrame = body.CFrame * w.rel * CFrame.Angles(0, 0, w.side * flap)
			end
		end
	end)
end

-- To your hand (Nov 10): after its show the creature comes to whoever opened it, shrinking as
-- it goes, and is gone when it gets there (it's in their hand slot now). `target` follows them
-- if they walk; `eachFrame` is the frame signal to ride (RenderStepped for your own).
local function toHand(model: Model, grow: NumberValue, target: () -> Vector3, eachFrame: RBXScriptSignal, done: (() -> ())?)
	local from = model:GetPivot().Position
	local start = grow.Value
	local t0 = os.clock()
	local seconds = 0.6
	local connection: RBXScriptConnection
	connection = eachFrame:Connect(function()
		local a = math.clamp((os.clock() - t0) / seconds, 0, 1)
		local e = a * a
		local to = target()
		local top = from:Lerp(to, 0.5) + Vector3.new(0, 5, 0)
		local p = from:Lerp(top, e):Lerp(top:Lerp(to, e), e)
		if model.Parent then
			local face = Vector3.new(to.X, p.Y, to.Z)
			model:PivotTo(if (face - p).Magnitude > 0.05 then CFrame.lookAt(p, face) else CFrame.new(p))
			grow.Value = start + (0.12 - start) * a
		end
		if a >= 1 then
			connection:Disconnect()
			model:Destroy()
			grow:Destroy()
			if done then
				done()
			end
		end
	end)
end

-- The scene (Nov 7; sharpened, pass 2): from your hand to the cloud as a cutscene, the build-up,
-- the crack; then the bars go, you're free and the camera follows you again while the new
-- creature shows off and comes to your hand.
local function scene(creature: any, res: any)
	local r0 = root()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local camera = workspace.CurrentCamera
	local c = Tuning.RevealCloud
	local r = rarity(creature.rank)
	local pc = pace(creature.rank)
	local center = c.CENTER + Vector3.new(0, ORB_Y, 0)
	local rank = creature.rank
	local kind = Creatures.get(creature.species)
	-- a fuse (res.fuse = { three, color, flicker? }): its three creatures take the orb's way in
	local fuse = if type(res) == "table" then res.fuse else nil
	local tint = if fuse then fuse.color else r.color
	-- the burst and the entrance are in the creature's own colours: that's the payoff
	local own = if kind then kind.color else r.color
	local ownTip = if kind then kind.tip else r.color
	if creature.diamond then
		own, ownTip = Color3.fromRGB(150, 220, 255), Color3.fromRGB(255, 255, 255)
	elseif creature.golden then
		own, ownTip = Color3.fromRGB(255, 205, 70), Color3.fromRGB(255, 240, 170)
	end
	-- hold still for the cutscene part (your own character; the speeds come back at the crack)
	local walk, jump = 0, 0
	if humanoid then
		walk, jump = humanoid.WalkSpeed, humanoid.JumpHeight
		humanoid.WalkSpeed = 0
		humanoid.JumpHeight = 0
	end
	local freed = false
	local function free()
		if freed then
			return
		end
		freed = true
		if humanoid then
			humanoid.WalkSpeed = walk
			humanoid.JumpHeight = jump
		end
	end
	rushing = false
	Cutscene.Begin() -- black bars in, HUD and floating signs out: this part is the suspense
	local orb = OrbLook.make(creature.rank)
	local light = orb:FindFirstChild("Glow") :: PointLight
	-- the cloud's name sign floats right where the orb opens: hide it for the scene (locally)
	local markers = workspace:FindFirstChild("Map") and workspace.Map:FindFirstChild("Markers")
	local labels = markers and markers:FindFirstChild("Label")
	local sign = labels and labels:FindFirstChild("Label_RevealCloud")
	local signGui = sign and sign:FindFirstChildOfClass("BillboardGui")
	if signGui then
		signGui.Enabled = false
	end
	local dir = Vector3.zAxis
	local sideways = Vector3.xAxis
	camera.CameraType = Enum.CameraType.Scriptable
	if r0 then
		-- face the cloud
		r0.AssemblyLinearVelocity = Vector3.zero
		r0.CFrame = CFrame.lookAt(r0.Position, Vector3.new(center.X, r0.Position.Y, center.Z))
		local flat = Vector3.new(center.X - r0.Position.X, 0, center.Z - r0.Position.Z)
		dir = if flat.Magnitude > 0.1 then flat.Unit else Vector3.zAxis
		-- your left: the glove side, so the raised hand and the orb are nearest the camera
		sideways = -dir:Cross(Vector3.yAxis).Unit
		-- A cut while the bars slide in (they hide it): over your glove-side shoulder, the raised
		-- orb in the foreground and the cloud it's going to ahead.
		task.wait(0.12)
		camera.CFrame = CFrame.lookAt(
			r0.Position + sideways * 5 - dir * 3.5 + Vector3.new(0, 2.4, 0),
			r0.Position + dir * 8 + Vector3.new(0, 3.4, 0)
		)

		-- the arm rises with the orb in it (not for a fuse: the three rise off you instead)
		if not fuse then
		SwingAnimator.OrbHold(true)
		local h = character and (character:FindFirstChild("LeftHand") or character:FindFirstChild("Left Arm"))
		local hand = if h and h:IsA("BasePart") then h else r0
		orb.Size = Vector3.one * 0.1
		orb.Position = palm(hand)
		orb.Parent = workspace
		TweenService:Create(orb, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Size = Vector3.one * OrbLook.HAND_SIZE }):Play()
		Sfx.play("chime", 0.45, 1.2)
		local t0 = os.clock()
		local holding = RunService.RenderStepped:Connect(function()
			orb.Position = palm(hand) + OrbLook.shake(creature.rank, os.clock() - t0)
		end)
		wait(pc.hold)
		holding:Disconnect()
		end
	elseif not fuse then
		orb.Parent = workspace
	end
	if fuse then
		orb.Color = Color3.new(1, 1, 1):Lerp(fuse.flicker or tint, 0.85)
		light.Color = fuse.flicker or tint
	end

	local stopLook = HeadLook.Track(function() -- your head follows the orb up and over to the cloud
		return if orb.Parent then orb.Position else nil
	end)

	-- It floats out of the hand to hover over the imprint, growing as it goes; the camera turns
	-- to follow it and ends on the charge shot.
	local far = center + sideways * 15 - dir * 4 + Vector3.new(0, 0.5, 0)
	local near = center + sideways * 7.5 - dir * 2 + Vector3.new(0, -0.6, 0)
	local aim = center - Vector3.new(0, 0.6, 0)
	if fuse then
		-- The three rise off you, circle over the cloud, spin faster and shrink into dots glowing
		-- in the coming colour; on a hidden result the dots flicker into its colour at the end.
		local from = if r0 then r0.Position + Vector3.new(0, 1, 0) else center
		local models, scales = {}, {}
		for i, c in fuse.three do
			local m = CreatureLook.build(c.species, c.golden, c.diamond)
			local ext = m:GetExtentsSize()
			local base = m:GetScale() * 4 / math.max(ext.X, ext.Y, ext.Z, 0.1) -- about 4 studs each
			m:ScaleTo(base)
			m:PivotTo(CFrame.new(from))
			m.Parent = workspace
			models[i], scales[i] = m, base
		end
		local dots = {}
		for i = 1, 3 do
			local d = Instance.new("Part")
			d.Shape = Enum.PartType.Ball
			d.Material = Enum.Material.Neon
			d.Color = tint
			d.Size = Vector3.one * 0.9
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
			d.Transparency = 1
			d.Parent = workspace
			dots[i] = d
		end
		local seconds = pc.float + pc.charge * 0.6
		local shotFrom = camera.CFrame
		local shotTo = CFrame.lookAt(far, aim)
		local t1 = os.clock()
		local spin = 0
		local last = t1
		Sfx.play("zoom", 0.45, 0.8)
		local hum = Sfx.loop("charge", 0.25)
		local circling = RunService.RenderStepped:Connect(function()
			local now = os.clock()
			local a = math.clamp((now - t1) / seconds, 0, 1)
			spin += (1.5 + 14 * a * a) * (now - last)
			last = now
			local e = a * a * (3 - 2 * a)
			camera.CFrame = shotFrom:Lerp(shotTo, math.min(e * 1.6, 1))
			if hum then
				hum.PlaybackSpeed = 0.8 + 0.8 * a
			end
			local up = math.min(a / 0.3, 1)
			local radius = 7 * (1 - math.max(a - 0.3, 0) / 0.7)
			for i = 1, 3 do
				local angle = spin + (i - 1) * math.pi * 2 / 3
				local ring = center + Vector3.new(math.cos(angle) * radius, math.sin(now * 3 + i) * 0.4, math.sin(angle) * radius)
				local at = from:Lerp(ring, up * up * (3 - 2 * up))
				local m = models[i]
				if a < 0.8 then
					if m.Parent then
						local ahead = Vector3.new(-math.sin(angle), 0, math.cos(angle))
						m:ScaleTo(scales[i] * math.max(1 - 0.85 * math.max(a - 0.35, 0) / 0.45, 0.15))
						m:PivotTo(CFrame.lookAt(at, at + ahead))
					end
				elseif m.Parent then
					m:Destroy()
				end
				local d = dots[i]
				d.Transparency = if a < 0.75 then 1 else 0
				d.Position = at
				if fuse.flicker and a > 0.85 then
					d.Color = if math.floor(now * 14) % 2 == 0 or a > 0.97 then fuse.flicker else tint
				end
			end
		end)
		wait(seconds)
		circling:Disconnect()
		if hum then
			hum:Destroy()
		end
		for i = 1, 3 do
			models[i]:Destroy()
			dots[i]:Destroy()
		end
		camera.CFrame = shotTo
		orb.Size = Vector3.one * 0.5
		orb.Position = center
		orb.Parent = workspace
		TweenService:Create(orb, TweenInfo.new(0.3, Enum.EasingStyle.Back), { Size = Vector3.one * OrbLook.SHOW_SIZE }):Play()
		Sfx.play("chime", 0.5, 1.3)
	else
		local from = orb.Position
		local lift = from:Lerp(center, 0.5) + Vector3.new(0, 6, 0)
		local shotFrom = camera.CFrame
		local shotTo = CFrame.lookAt(far, aim)
		local t1 = os.clock()
		local floating = RunService.RenderStepped:Connect(function()
			local a = math.clamp((os.clock() - t1) / pc.float, 0, 1)
			local e = a * a * (3 - 2 * a)
			orb.Position = from:Lerp(lift, e):Lerp(lift:Lerp(center, e), e)
			orb.Size = Vector3.one * (OrbLook.HAND_SIZE + (OrbLook.SHOW_SIZE - OrbLook.HAND_SIZE) * e)
			camera.CFrame = shotFrom:Lerp(shotTo, e)
		end)
		Sfx.play("zoom", 0.45, 0.8)
		task.delay(0.3, function()
			SwingAnimator.OrbHold(false) -- the hand lets go and comes down
		end)
		wait(pc.float)
		floating:Disconnect()
		SwingAnimator.OrbHold(false)
	end
	orb.Size = Vector3.one * OrbLook.SHOW_SIZE
	orb.Position = center

	-- The charge: the camera pushes in slowly until the orb fills about a quarter of the
	-- screen; the orb shakes harder and glows brighter, sparkles rush into it, a ring lights up
	-- on the cloud under it, the picture dims around it and the camera starts to tremble.
	local floor = floorY(center)
	local ring = disc(Vector3.new(center.X, floor + 0.08, center.Z), 12, tint)
	ring.Transparency = 1
	local field, emitter = chargeField(center, tint)
	local g = grade()
	local charge = if fuse then pc.charge * 0.4 else pc.charge
	TweenService:Create(g, TweenInfo.new(charge, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		Brightness = -0.12,
		Saturation = -0.35,
	}):Play()
	-- the charge's shimmer speeds up and swells as it builds
	local hum = Sfx.loop("charge", 0.2)
	-- the ladder (Nov 10): each step up adds to the one below
	skyFor(rank, tint, charge * 0.8) -- Epic: the sky tints; Legendary: dusk; Mythic: near night
	local stopWind = if rank >= 4 then wind(center, tint) else nil
	local light2 = if rank >= 5 then shaft(center, tint, charge) else nil
	do
		local t0 = os.clock()
		local charging = RunService.RenderStepped:Connect(function()
			local a = math.clamp((os.clock() - t0) / charge, 0, 1)
			if hum then
				hum.PlaybackSpeed = 0.8 + 0.8 * a * a
				hum.Volume = 0.2 + 0.6 * a
			end
			local amp = (0.08 + 0.05 * creature.rank) * (0.3 + a)
			local k = os.clock() * (30 + 25 * a)
			orb.Position = center + Vector3.new(math.sin(k) * amp, math.abs(math.sin(k * 0.7)) * amp, math.cos(k * 1.2) * amp)
			light.Brightness = 1.5 + 4 * a
			light.Range = 10 + 8 * a
			ring.Transparency = 1 - 0.75 * a
			ring.Size = Vector3.new(0.12, 12 + 4 * a, 12 + 4 * a)
			emitter.Rate = 10 + 50 * a
			local e = a * a * (3 - 2 * a)
			local quake = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * pc.shake * a * a
			camera.CFrame = CFrame.lookAt(far:Lerp(near, e), aim) + quake
		end)
		wait(charge)
		charging:Disconnect()
	end
	emitter.Rate = 0
	if hum then
		hum:Destroy()
	end
	if stopWind then
		stopWind()
	end
	if rank >= 6 then
		-- Mythic: a beat of silence in the dark, only the orb lit
		task.wait(0.7)
	end

	-- The crack: everything holds for a beat (longer the rarer), then a white flash, a
	-- shockwave across the cloud, the burst and a pop of colour.
	TweenService:Create(orb, TweenInfo.new(pc.hitstop, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * OrbLook.SHOW_SIZE * 1.3,
	}):Play()
	light.Brightness = 8
	task.wait(pc.hitstop) -- not skippable: it's a beat, not a wait
	rushing = false
	stopLook()
	Sfx.play("crack", 0.9, 1.1 - 0.05 * creature.rank)
	Sfx.play("whoosh", 0.5, 0.9)
	flash.BackgroundTransparency = 0
	TweenService:Create(flash, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	g.Brightness = 0.1
	g.Saturation = 0.25
	TweenService:Create(g, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0, Saturation = 0 }):Play()
	local wave = disc(Vector3.new(center.X, floor + 0.1, center.Z), 4, tint)
	wave.Transparency = 0.1
	TweenService:Create(wave, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(0.12, 70, 70),
		Transparency = 1,
	}):Play()
	task.delay(0.6, wave.Destroy, wave)
	TweenService:Create(ring, TweenInfo.new(0.3), { Transparency = 1 }):Play()
	task.delay(0.35, ring.Destroy, ring)
	task.delay(0.5, field.Destroy, field)
	burst.Position = center
	sparks.Color = ColorSequence.new(own, ownTip)
	sparks:Emit(30 + 12 * creature.rank)
	skyBack(1.4)
	if light2 then
		TweenService:Create(light2, TweenInfo.new(0.5), { Transparency = 1 }):Play()
		task.delay(0.55, light2.Destroy, light2)
	end
	TweenService:Create(orb, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * 8,
		Transparency = 1,
	}):Play()
	TweenService:Create(light, TweenInfo.new(0.25), { Brightness = 0 }):Play()
	task.delay(0.3, orb.Destroy, orb)

	-- The creature pops out, facing you.
	local model = CreatureLook.build(creature.species, creature.golden, creature.diamond)
	local feet = Vector3.new(c.CENTER.X, ORB_Y - 3, c.CENTER.Z)
	local you = if r0 then r0.Position else camera.CFrame.Position
	local look = Vector3.new(you.X, feet.Y, you.Z)
	if (look - feet).Magnitude < 0.5 then
		look = feet + Vector3.zAxis
	end
	local base = CFrame.lookAt(feet, look)
	local full = model:GetScale() -- its true size (ScaleTo is absolute, and a real model's true size isn't scale 1)
	model:ScaleTo(full * 0.2)
	model:PivotTo(base)
	model.Parent = workspace
	local grow = Instance.new("NumberValue")
	grow.Value = 0.2
	grow.Changed:Connect(function(v)
		if model.Parent then
			model:ScaleTo(full * math.max(v, 0.05))
		end
	end)
	TweenService:Create(grow, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Value = SHOW_SCALE }):Play()
	local posing = true
	local signature = rank >= 4 -- from Epic up it strikes its signature pose
	task.spawn(function()
		task.wait(0.36)
		if rank >= 6 and model.Parent then
			-- Mythic: one flight lap around the cloud before the pose
			local t0 = os.clock()
			local lap = 2.2
			local radius = 15
			local start = math.atan2(base.Position.Z - c.CENTER.Z, base.Position.X - c.CENTER.X)
			local flying: RBXScriptConnection
			local arrived = false
			flying = RunService.RenderStepped:Connect(function()
				local a = math.clamp((os.clock() - t0) / lap, 0, 1)
				local e = a * a * (3 - 2 * a)
				local out = math.sin(a * math.pi) -- out to the lap and back to the middle
				local angle = start + e * math.pi * 2
				local at = Vector3.new(c.CENTER.X + math.cos(angle) * radius * out, feet.Y + 5 * out, c.CENTER.Z + math.sin(angle) * radius * out)
				local ahead = Vector3.new(-math.sin(angle), 0, math.cos(angle))
				if model.Parent then
					model:PivotTo(if out > 0.05 then CFrame.lookAt(at, at + ahead) * CFrame.Angles(0, 0, math.rad(-18) * out) else base)
				end
				if a >= 1 then
					flying:Disconnect()
					arrived = true
				end
			end)
			while not arrived do
				task.wait()
			end
		end
		pose(model, base, function()
			return not posing
		end, signature)
	end)
	Sfx.play("revealPop", 0.6)
	task.delay(0.25, Sfx.play, "revealSting", 0.7)
	task.delay(0.2, SwingAnimator.Cheer) -- you cheer as it pops out

	-- Opened: the suspense is over. The bars go, the HUD comes back, you can move, and the
	-- camera eases back behind you and follows you again while the card is up.
	if signGui then
		signGui.Enabled = true
	end
	Cutscene.End()
	free()
	if r0 and r0.Parent then
		-- The shockwave knocks the camera back out of the way first (the creature appears where it
		-- was), then it eases round to behind you, the creature in view ahead.
		-- From Epic up the camera drops low, so the creature towers in its pose.
		local back = if signature
			then CFrame.lookAt(
				-- low and off to your side, so you don't stand between the camera and the creature
				r0.Position - dir * 5 + sideways * 9 + Vector3.new(0, 0.8 - r0.Position.Y + feet.Y - 2, 0),
				Vector3.new(c.CENTER.X, feet.Y + (if kind then kind.size * 0.28 else 4), c.CENTER.Z)
			)
			else CFrame.lookAt(r0.Position - dir * 12 + Vector3.new(0, 5, 0), r0.Position + dir * 6 + Vector3.new(0, 3, 0))
		local from = camera.CFrame
		local kick = CFrame.lookAt(far + sideways * 6 + Vector3.new(0, 3, 0), aim)
		local t2 = os.clock()
		local easing: RBXScriptConnection
		easing = RunService.RenderStepped:Connect(function()
			local t = os.clock() - t2
			if t < 0.2 then
				local k = t / 0.2
				camera.CFrame = from:Lerp(kick, 1 - (1 - k) * (1 - k))
				return
			end
			local a = math.clamp((t - 0.2) / 0.6, 0, 1)
			camera.CFrame = kick:Lerp(back, a * a * (3 - 2 * a))
			-- the low shot holds a moment (longer for a Mythic's lap) before the camera is yours again
			if a >= 1 and t >= 0.8 + (if signature then (if rank >= 6 then 3.2 else 1.3) else 0) then
				easing:Disconnect()
				camera.CameraType = Enum.CameraType.Custom
				if humanoid then
					camera.CameraSubject = humanoid
				end
			end
		end)
	else
		camera.CameraType = Enum.CameraType.Custom
	end

	-- the card, while the creature shows off
	cardTitle.TextColor3 = if fuse and not res.hidden then tint else r.color
	cardName.Text = Creatures.name(creature.species, creature.golden, creature.diamond)
	local dust = if type(res) == "table" and type(res.stardust) == "number" then res.stardust else 0
	cardRarity.Text = if dust > 0 then `{r.displayName}  ·  +{dust} Stardust` else r.displayName
	cardRarity.TextColor3 = r.color
	cardTitle.Text = if fuse and res.hidden then "HIDDEN CREATURE!"
		elseif fuse then "FUSED!"
		elseif type(res) == "table" and res.isNew == false then "ANOTHER ONE!"
		else "NEW CREATURE!"
	card.Visible = true
	local scale = card:FindFirstChildOfClass("UIScale") :: UIScale
	scale.Scale = 0.6
	TweenService:Create(scale, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	onCard = true
	wait(c.CARD_TIME + (if rank >= 6 then 2.4 elseif signature then 0.8 else 0)) -- the show earns its time
	onCard = false
	card.Visible = false
	posing = false
	Sfx.play("zoom", 0.35, 1.1)
	toHand(model, grow, function()
		local r1 = root()
		return if r1 then r1.Position + Vector3.new(0, 1, 0) else feet
	end, RunService.RenderStepped, function()
		Sfx.play("smack", 0.4, 1.2)
		HandController.Arrive(creature.id) -- its slot turns from the orb into the creature
	end)
end

-- Someone else opened an orb (OtherReveal): you see it from wherever you are, in the world only,
-- no camera, no bars. Their orb rises out of their raised hand to the cloud, charges, cracks, and
-- their creature hops under a "<name> got a <creature>!" sign, then goes to their hand. Timed by
-- the same PACE, so it lines up with what they see. Their own arm pose replicates by itself.
local function otherReveal(info: any)
	if type(info) ~= "table" or type(info.player) ~= "number" or type(info.rank) ~= "number" then
		return
	end
	local opener = Players:GetPlayerByUserId(info.player)
	if opener == nil or opener == player then
		return
	end
	local rank = math.clamp(math.floor(info.rank), 1, #Rarities)
	local r = rarity(rank)
	local pc = pace(rank)
	local c = Tuning.RevealCloud
	local center = c.CENTER + Vector3.new(0, ORB_Y, 0)
	local orb = OrbLook.make(rank)
	local light = orb:FindFirstChild("Glow") :: PointLight
	local function handAt(): Vector3
		local ch = opener.Character
		local h = ch and (ch:FindFirstChild("LeftHand") or ch:FindFirstChild("Left Arm"))
		if h and h:IsA("BasePart") then
			return h.Position + h.CFrame.UpVector * (h.Size.Y / 2 + OrbLook.HAND_SIZE * 0.45)
		end
		return center
	end
	task.spawn(function()
		-- in the hand (the bars' cut takes them 0.12s first)
		task.wait(0.12)
		orb.Position = handAt()
		orb.Parent = workspace
		local t0 = os.clock()
		local follow = RunService.Heartbeat:Connect(function()
			orb.Position = handAt() + OrbLook.shake(rank, os.clock() - t0)
		end)
		task.wait(pc.hold)
		follow:Disconnect()
		-- up and over to the cloud
		local from = orb.Position
		local lift = from:Lerp(center, 0.5) + Vector3.new(0, 6, 0)
		local t1 = os.clock()
		local floating = RunService.Heartbeat:Connect(function()
			local a = math.clamp((os.clock() - t1) / pc.float, 0, 1)
			local e = a * a * (3 - 2 * a)
			orb.Position = from:Lerp(lift, e):Lerp(lift:Lerp(center, e), e)
			orb.Size = Vector3.one * (OrbLook.HAND_SIZE + (OrbLook.SHOW_SIZE - OrbLook.HAND_SIZE) * e)
		end)
		task.wait(pc.float)
		floating:Disconnect()
		-- the charge (a Mythic's sky goes near night for everyone in the server)
		if rank >= 6 then
			skyFor(rank, r.color, pc.charge * 0.8)
		end
		local t2 = os.clock()
		local charging = RunService.Heartbeat:Connect(function()
			local a = math.clamp((os.clock() - t2) / pc.charge, 0, 1)
			local amp = (0.08 + 0.05 * rank) * (0.3 + a)
			local k = os.clock() * (30 + 25 * a)
			orb.Position = center + Vector3.new(math.sin(k) * amp, math.abs(math.sin(k * 0.7)) * amp, math.cos(k * 1.2) * amp)
			light.Brightness = 1.5 + 4 * a
		end)
		task.wait(pc.charge + pc.hitstop + (if rank >= 6 then 0.7 else 0))
		charging:Disconnect()
		if rank >= 6 then
			skyBack(1.4)
		end
		-- the crack, heard from where you stand
		local here = Instance.new("Attachment")
		here.WorldPosition = center
		here.Parent = workspace.Terrain
		local crack = Instance.new("Sound")
		crack.SoundId = Sfx.id("crack")
		crack.Volume = 0.5
		crack.RollOffMaxDistance = 220
		crack.Parent = here
		crack:Play()
		task.delay(4, here.Destroy, here)
		local wave = disc(Vector3.new(center.X, floorY(center) + 0.1, center.Z), 4, r.color)
		wave.Transparency = 0.2
		TweenService:Create(wave, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(0.12, 50, 50),
			Transparency = 1,
		}):Play()
		task.delay(0.6, wave.Destroy, wave)
		TweenService:Create(orb, TweenInfo.new(0.25), { Size = Vector3.one * 7, Transparency = 1 }):Play()
		task.delay(0.3, orb.Destroy, orb)
		-- their creature, with a sign
		local model = CreatureLook.build(info.species)
		local feet = Vector3.new(c.CENTER.X, ORB_Y - 3, c.CENTER.Z)
		local ch = opener.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart")
		local look = if root and root:IsA("BasePart") then Vector3.new(root.Position.X, feet.Y, root.Position.Z) else feet + Vector3.zAxis
		if (look - feet).Magnitude < 0.5 then
			look = feet + Vector3.zAxis
		end
		local base = CFrame.lookAt(feet, look)
		local full = model:GetScale() -- its true size (ScaleTo is absolute, and a real model's true size isn't scale 1)
		model:ScaleTo(full * 0.2)
		model:PivotTo(base)
		model.Parent = workspace
		local grow = Instance.new("NumberValue")
		grow.Value = 0.2
		grow.Changed:Connect(function(v)
			if model.Parent then
				model:ScaleTo(full * math.max(v, 0.05))
			end
		end)
		TweenService:Create(grow, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Value = SHOW_SCALE }):Play()
		local tag = Instance.new("BillboardGui")
		tag.Name = "OtherRevealSign"
		tag.Size = UDim2.fromOffset(320, 56)
		tag.StudsOffsetWorldSpace = Vector3.new(0, 11, 0)
		tag.MaxDistance = 300
		tag.Adornee = model.PrimaryPart
		local text = label(tag, {
			Size = UDim2.fromScale(1, 1),
			Text = `{opener.DisplayName} got {Creatures.withArticle(info.species)}!`,
			TextColor3 = Color3.new(1, 1, 1),
		})
		local stroke = text:FindFirstChildOfClass("UIStroke")
		if stroke then
			stroke.Color = r.color:Lerp(Color3.new(0, 0, 0), 0.35)
		end
		tag.Parent = player:WaitForChild("PlayerGui")
		local posing = true
		task.delay(0.36, function()
			pose(model, base, function()
				return not posing
			end)
		end)
		task.wait(Tuning.RevealCloud.CARD_TIME + 0.4)
		posing = false
		tag:Destroy()
		-- to their hand
		toHand(model, grow, function()
			local oc = opener.Character
			local or_ = oc and oc:FindFirstChild("HumanoidRootPart")
			return if or_ and or_:IsA("BasePart") then or_.Position + Vector3.new(0, 1, 0) else feet
		end, RunService.Heartbeat)
	end)
end

-- After a failed scene: bars, sky, grade, camera and walking back to normal.
local function recover()
	rushing, onCard = false, false
	skyBack(0.2)
	Cutscene.End()
	local g = Lighting:FindFirstChild("RevealGrade")
	if g and g:IsA("ColorCorrectionEffect") then
		g.Brightness, g.Saturation = 0, 0
	end
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.WalkSpeed = Tuning.World.WALK_SPEED
		humanoid.JumpHeight = game:GetService("StarterPlayer").CharacterJumpHeight
	end
end

local FUSE_TIPS: { [string]: string } = {
	["not on the cloud"] = "Step onto the Reveal Cloud to fuse",
	locked = "Unlock them in Creatures to fuse them",
	["not in your hands"] = "Carry all three to fuse them",
}

local function fuse()
	if busy then
		return
	end
	local trio, plan = fuseTrio()
	if trio == nil or plan == nil then
		return
	end
	busy = true
	if cloudPrompt then
		cloudPrompt.Enabled = false
	end
	-- put away what you hold: the scene shows the three itself
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid:UnequipTools()
	end
	-- the result's slot stays hidden until it comes to your hand (its id is the next one)
	local data = StateController.Get()
	local nextId = if data and type(data.nextOrbId) == "number" then data.nextOrbId else nil
	if nextId then
		HandController.Hide(nextId)
	end
	local ids = {}
	for _, c in trio do
		table.insert(ids, c.id)
	end
	local ok, res = pcall(function()
		return Remotes.Function("FuseCreatures"):InvokeServer(ids)
	end)
	if ok and type(res) == "table" and res.ok and type(res.creature) == "table" then
		local id = res.creature.id
		if id ~= nextId then
			HandController.Hide(id)
			if nextId then
				HandController.Arrive(nextId)
			end
		end
		res.fuse = {
			three = trio,
			color = comingColor(plan),
			flicker = if res.hidden then rarity(res.creature.rank).color else nil,
		}
		local done, err = pcall(scene, res.creature, res)
		if not done then
			warn(`[RevealController] The fusing scene failed: {err}`)
			HandController.Arrive(id)
			recover()
		end
	else
		local why = if ok and type(res) == "table" then FUSE_TIPS[res.err] else nil
		if why then
			showTip(why)
		end
		if nextId then
			HandController.Arrive(nextId)
		end
	end
	busy = false
end

local function open()
	if busy then
		return
	end
	busy = true
	if cloudPrompt then
		cloudPrompt.Enabled = false
	end
	-- the orb that's about to open: the one you hold, else the oldest
	local data = StateController.Get()
	local first = data and data.orbag and data.orbag[1]
	local orbId = HandController.HeldOrb() or (if type(first) == "table" then first.id else nil)
	-- put it away: the scene shows the orb itself, and its Tool turns into the creature
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid:UnequipTools()
	end
	if orbId then
		HandController.Conceal(orbId)
	end
	local ok, res = pcall(function()
		return Remotes.Function("OpenOrb"):InvokeServer(orbId)
	end)
	if ok and type(res) == "table" and res.ok and type(res.creature) == "table" then
		local done, err = pcall(scene, res.creature, res)
		if not done then
			warn(`[RevealController] The opening scene failed: {err}`)
			HandController.Arrive(res.creature.id)
			recover()
		end
	elseif ok and type(res) == "table" and res.err == "not on the cloud" then
		showTip("Step onto the Reveal Cloud to open it")
	end
	if orbId and not (ok and type(res) == "table" and res.ok) then
		HandController.Arrive(orbId) -- it didn't open: nothing to hide
	end
	busy = false
end

local function place(at: Vector3, creature: any)
	placing = true
	task.spawn(function()
		local ok, res = pcall(function()
			return Remotes.Function("PlaceCreature"):InvokeServer(creature.id, at.X, at.Z)
		end)
		placing = false
		if ok and type(res) == "table" and res.ok then
			if Sfx.play("place", 0.6) == nil then
				sound(POP_SOUND, 0.4) -- (the built-in pop until the game's own is uploaded)
			end
		elseif ok and type(res) == "table" and res.err == "full" then
			showTip("Your home is full: sell one in Creatures, or upgrade your home")
		elseif ok and type(res) == "table" and res.err == "not home" then
			showTip("Walk into your home to place it")
		end
	end)
end

function RevealController.OnTap(position: Vector2?, viewport: boolean): boolean
	if skip then
		if not onCard then
			rushing = true -- straight to the result
		end
		skip()
		return true
	end
	if busy then
		return true -- the orb is opening: nothing else this tap
	end
	local list = unplaced()
	if #list == 0 and not placing then
		-- a creature waits in a hand slot, you're home, but you hold nothing: say how
		local data = StateController.Get()
		local r0 = root()
		local lane0 = player:GetAttribute("Lane")
		if data and r0 and type(lane0) == "number" and HomeZone.inside(lane0, r0.Position) then
			for _, c in data.creatures or {} do
				if c.x == nil then
					showTip("Pick a creature from your hotbar, then tap your home")
					break
				end
			end
		end
	end
	if #list == 0 or placing then
		return false
	end
	-- Placing: only while you stand inside your own home (Nov 10). Anywhere else the tap isn't ours.
	local r = root()
	local lane = player:GetAttribute("Lane")
	if r == nil or type(lane) ~= "number" or HitZone.onPad(r.Position) or not HomeZone.inside(lane, r.Position) then
		return false
	end
	-- Where: the spot you tapped if it's on your home's floor, else a few studs ahead of you
	-- (no aim needed; Space or a controller has no spot at all).
	local at = HomeZone.clamp(lane, r.Position + r.CFrame.LookVector * 6)
	if position then
		local camera = workspace.CurrentCamera
		local ray = if viewport
			then camera:ViewportPointToRay(position.X, position.Y)
			else camera:ScreenPointToRay(position.X, position.Y)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { player.Character :: Instance, workspace:FindFirstChild("Homes") :: Instance }
		local hit = workspace:Raycast(ray.Origin, ray.Direction * 600, params)
		local x0, x1, z0, z1 = HomeZone.floor(lane)
		if hit and hit.Position.X >= x0 and hit.Position.X <= x1 and hit.Position.Z >= z0 and hit.Position.Z <= z1 then
			at = hit.Position
		end
	end
	place(at, list[1])
	return true
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Reveal"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 25

	card = Instance.new("Frame")
	card.Name = "Card"
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.Position = UDim2.fromScale(0.5, 0.74)
	card.Size = UDim2.fromScale(0.34, 0.2)
	card.BackgroundColor3 = INK
	card.BackgroundTransparency = 0.15
	card.Visible = false
	card.Parent = gui
	Instance.new("UIScale").Parent = card
	local cc = Instance.new("UICorner")
	cc.CornerRadius = UDim.new(0.12, 0)
	cc.Parent = card
	local cs = Instance.new("UIStroke")
	cs.Thickness = 1.5
	cs.Color = ORB
	cs.Parent = card
	cardTitle = label(card, { Size = UDim2.fromScale(0.9, 0.36), Position = UDim2.fromScale(0.05, 0.06), FontFace = UiTheme.Font.Banner, Text = "NEW CREATURE!" })
	cardName = label(card, { Size = UDim2.fromScale(0.9, 0.3), Position = UDim2.fromScale(0.05, 0.44) })
	cardRarity = label(card, { Size = UDim2.fromScale(0.9, 0.2), Position = UDim2.fromScale(0.05, 0.76) })

	tip = label(gui, {
		Name = "Tip",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.26),
		Size = UDim2.fromScale(0.5, 0.045),
		Visible = false,
	})
	gui.Parent = player:WaitForChild("PlayerGui")

	local flashGui = Instance.new("ScreenGui")
	flashGui.Name = "RevealFlash"
	flashGui.IgnoreGuiInset = true
	flashGui.ResetOnSpawn = false
	flashGui.DisplayOrder = 46 -- over the bars
	flash = Instance.new("Frame")
	flash.Size = UDim2.fromScale(1, 1)
	flash.BackgroundColor3 = Color3.new(1, 1, 1)
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.Active = false
	flash.Parent = flashGui
	flashGui.Parent = player:WaitForChild("PlayerGui")

	-- the prompt (Roblox's own, with its hold ring), on an attachment beside you, made again with
	-- every new character
	local function press()
		local m = mode()
		if m == "fuse" then
			task.spawn(fuse)
		elseif m == "open" then
			task.spawn(open)
		end
	end
	local function makePrompt(character: Model)
		local r = character:WaitForChild("HumanoidRootPart", 10)
		if r == nil then
			return
		end
		local at = Instance.new("Attachment")
		at.Name = "CloudPromptAt"
		at.Position = Vector3.new(1.6, 0.6, -1.2) -- in front, by the right hand
		at.Parent = r
		local p = Instance.new("ProximityPrompt")
		p.Name = "CloudPrompt"
		p.ActionText = "Open Orb"
		p.KeyboardKeyCode = Enum.KeyCode.E
		p.HoldDuration = Tuning.Prompts.OPEN
		p.MaxActivationDistance = 12
		p.RequiresLineOfSight = false
		p.Enabled = false
		p.Parent = at
		p.Triggered:Connect(press)
		cloudPrompt = p
	end
	player.CharacterAdded:Connect(function(character)
		task.spawn(makePrompt, character)
	end)
	if player.Character then
		task.spawn(makePrompt, player.Character)
	end

	burst = Instance.new("Part")
	burst.Name = "RevealBurst"
	burst.Anchored = true
	burst.CanCollide = false
	burst.CanQuery = false
	burst.CanTouch = false
	burst.Transparency = 1
	burst.Size = Vector3.new(0.2, 0.2, 0.2)
	burst.Parent = workspace
	sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Rate = 0
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.6, 0)
	sparks.Lifetime = NumberRange.new(0.4, 0.8)
	sparks.Speed = NumberRange.new(12, 24)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Drag = 3
	sparks.Parent = burst
end

function RevealController.Init() end

function RevealController.Start()
	build()
	RunService.Heartbeat:Connect(step)
	-- the first time you own three of a kind, one tip says what to do with them
	local function three()
		local data = StateController.Get()
		if data == nil or data.creatures == nil then
			return
		end
		for _, c in data.creatures do
			if Fusing.trio(data.creatures, c) then
				TipsController.Show("fuse")
				return
			end
		end
	end
	StateController.Changed:Connect(function(key)
		if key == "creatures" then
			three()
		end
	end)
	three()
	Remotes.Event("OtherReveal").OnClientEvent:Connect(otherReveal)
end

return RevealController
