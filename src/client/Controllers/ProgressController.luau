--!strict
-- ProgressController: the progress pieces on screen (Nov 6; Lift and Altitude, Nov 7).
--   * Power, always, bottom-left.
--   * While you train: the Altitude gauge at the left, a sky column with your orb climbing it, a
--     marker at each sky layer, the feet above and the Lift into this step below. Layers above
--     your machine's are dimmed; past it the air is thin (Formulas.liftNeeded).
--   * "HIGHER!  +N Lob Power" when a rep climbs a step.
--   * "Your machine reaches <layer>!" when a lob reaches a new biome, once that catch's reveal
--     is over (or the next time you sit at the machine).
--   * During a lob: as the ball crosses into each biome, a banner with its emoji, name and the
--     Luck there (Formulas.luck), so you see the reward climb with the distance. The first time a
--     player's lob reaches a biome, it's marked NEW! (in green).
-- Visual only: every number comes from the save, Tuning and the server's results.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Biomes = require(Config:WaitForChild("Biomes"))
local Formulas = require(Shared:WaitForChild("Formulas"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tuning = require(Config:WaitForChild("Tuning"))

local BallController = require(script.Parent.BallController)
local CameraController = require(script.Parent.CameraController)
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer
-- Our own look for the banners (not the reference game's gold and blue): the orb's sky glow,
-- in Bangers (not the reference game's rounded font). "Lob" is the game's word, so it's "Lob Power", never "Throw Power".
local BLUE = Color3.fromRGB(80, 170, 255)
local INK = Color3.fromRGB(38, 44, 66)
local ORB = Color3.fromRGB(150, 240, 255) -- the orb's glow
local ORB_DEEP = Color3.fromRGB(40, 70, 160) -- its outline
local NEW = Color3.fromRGB(120, 255, 170) -- a biome reached for the first time
local SKY_LOW = Color3.fromRGB(150, 215, 255) -- the gauge's bottom ...
local SKY_HIGH = Color3.fromRGB(18, 22, 58) -- ... and top (the edge of space)
local THIN = Color3.fromRGB(190, 200, 230) -- thin-air text
local BANNER_FONT = Enum.Font.Bangers

local ProgressController = {}

local powerLabel: TextLabel
local gauge: Frame
local gaugeFill: Frame
local gaugeOrb: Frame
local feetText: TextLabel
local liftText: TextLabel
local layerLabels: { TextLabel } = {}
local levelBanner: TextLabel
local levelSub: TextLabel
local biomeName: TextLabel
local biomeLuck: TextLabel
local levelToken, biomeToken = 0, 0
local knownTier = 1 -- the machine tier the gauge last showed
local pendingUpgrade: number? = nil -- a machine tier still to announce

-- 12500 -> "12,500"
local function commas(n: number): string
	local s = tostring(math.floor(n))
	while true do
		local k
		s, k = string.gsub(s, "^(%d+)(%d%d%d)", "%1,%2")
		if k == 0 then
			return s
		end
	end
end

local function label(parent: Instance, props: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.TextColor3 = Color3.new(1, 1, 1)
	for k, v in props do
		(t :: any)[k] = v
	end
	local s = Instance.new("UIStroke")
	s.Thickness = 3
	s.Color = INK
	s.Parent = t
	t.Parent = parent
	return t
end

local function refresh()
	local data = StateController.Get()
	if data == nil then
		return
	end
	powerLabel.Text = `Power {data.power}`
	local tr = Tuning.Training
	local tier = Formulas.machineTier(data.highestBiome)
	local need = Formulas.liftNeeded(data.trainLevel, tier)
	local feet = Formulas.altitude(data.trainLevel, data.trainXp, tier)
	local top = #tr.LAYERS * tr.STEPS_PER_LAYER * tr.FEET_PER_STEP
	local share = math.clamp(feet / top, 0, 1)
	feetText.Text = `{commas(feet)} ft`
	local thin = data.trainLevel > tier * tr.STEPS_PER_LAYER
	liftText.Text = if thin then `Thin air  {data.trainXp}/{need} Lift` else `{data.trainXp}/{need} Lift`
	liftText.TextColor3 = if thin then THIN else Color3.new(1, 1, 1)
	local info = TweenInfo.new(0.3, Enum.EasingStyle.Quad)
	TweenService:Create(gaugeFill, info, { Size = UDim2.fromScale(1, share) }):Play()
	TweenService:Create(gaugeOrb, info, { Position = UDim2.fromScale(0.5, 1 - share) }):Play()
	for k, l in layerLabels do
		l.TextTransparency = if k <= tier then 0 else 0.55
		local stroke = l:FindFirstChildOfClass("UIStroke")
		if stroke then
			stroke.Transparency = if k <= tier then 0 else 0.55
		end
	end
end

local showUpgrade: () -> ()

-- The gauge shows only while you sit at a training machine.
local function watchSeat(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid == nil or not humanoid:IsA("Humanoid") then
		return
	end
	humanoid.Seated:Connect(function(active, seat)
		local machines = workspace:FindFirstChild("TrainingMachines")
		gauge.Visible = active and seat ~= nil and machines ~= nil and seat:IsDescendantOf(machines)
		if gauge.Visible then
			showUpgrade()
		end
	end)
end

-- Pop in, hold BANNER_HOLD, then fade text and outline together over BANNER_FADE (the outline
-- is a UIStroke, which doesn't fade with the text by itself).
local BANNER_HOLD, BANNER_FADE = 1.1, 0.2
local function flash(main: TextLabel, sub: TextLabel, token: number, getToken: () -> number)
	local labels = { main, sub }
	for _, l in labels do
		l.Visible = true
		l.TextTransparency = 0
		local stroke = l:FindFirstChildOfClass("UIStroke")
		if stroke then
			stroke.Transparency = 0
		end
	end
	local scale = main:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	scale.Scale = 1.4
	scale.Parent = main
	TweenService:Create(scale, TweenInfo.new(0.2, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	task.delay(BANNER_HOLD, function()
		if getToken() ~= token then
			return -- a newer banner took over
		end
		local fade = TweenInfo.new(BANNER_FADE)
		for _, l in labels do
			TweenService:Create(l, fade, { TextTransparency = 1 }):Play()
			local stroke = l:FindFirstChildOfClass("UIStroke")
			if stroke then
				TweenService:Create(stroke, fade, { Transparency = 1 }):Play()
			end
		end
		task.delay(BANNER_FADE, function()
			if getToken() == token then
				main.Visible, sub.Visible = false, false
			end
		end)
	end)
end

local function onRep(payload: any)
	if type(payload) ~= "table" or payload.player ~= player.UserId or payload.levelUp == nil then
		return
	end
	levelToken += 1
	levelBanner.Text = "HIGHER!"
	levelSub.Text = `+{payload.levelUp} Lob Power`
	flash(levelBanner, levelSub, levelToken, function()
		return levelToken
	end)
end

-- A new biome lifts the machine a layer; it's announced when nothing else is on screen.
showUpgrade = function()
	local tier = pendingUpgrade
	if tier == nil then
		return
	end
	pendingUpgrade = nil
	levelToken += 1
	levelBanner.Text = `Your machine reaches {Tuning.Training.LAYERS[tier]}!`
	levelSub.Text = `+{Tuning.Training.LIFT_PER_REP[tier]} Lift a rep`
	flash(levelBanner, levelSub, levelToken, function()
		return levelToken
	end)
end

local function onTier(highestBiome: number)
	local tier = Formulas.machineTier(highestBiome)
	if tier > knownTier then
		pendingUpgrade = tier
	end
	knownTier = math.max(knownTier, tier)
end

-- Each throw: a banner as the ball crosses into each biome it reaches. The result can come
-- before or after the flight starts, so the banners are set up once both are known.
local distances: { [number]: number } = {}
local newestSeen = 1 -- the farthest biome this player has had a banner for (from the save at start)
local launched: { [number]: boolean } = {}

local function watchBiomes(hitId: number, distance: number)
	local names = Biomes[1]
	for b = 2, #names do
		local start = Tuning.BiomeStarts[b]
		if start and distance >= start then
			BallController.WatchDistance(hitId, start, function()
				biomeToken += 1
				local fresh = b > newestSeen -- the newest zone yet: marked NEW
				newestSeen = math.max(newestSeen, b)
				biomeName.Text = `{names[b].displayName} {names[b].emoji}`
				biomeName.TextColor3 = if fresh then NEW else Color3.new(1, 1, 1)
				biomeLuck.Text = if fresh
					then string.format("NEW!  %.2fx LUCK", Formulas.luck(start, StateController.Get()))
					else string.format("%.2fx LUCK", Formulas.luck(start, StateController.Get()))
				flash(biomeLuck, biomeName, biomeToken, function()
					return biomeToken
				end)
			end)
		end
	end
end

local function onHit(result: any)
	if type(result) ~= "table" or type(result.distance) ~= "number" or type(result.hitId) ~= "number" then
		return
	end
	if launched[result.hitId] then
		launched[result.hitId] = nil
		watchBiomes(result.hitId, result.distance)
	else
		distances[result.hitId] = result.distance
	end
end

local function onLaunched(hitId: number)
	local d = distances[hitId]
	if d then
		distances[hitId] = nil
		watchBiomes(hitId, d)
	else
		launched[hitId] = true
	end
end

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Progress"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	powerLabel = label(gui, {
		Name = "Power", -- CashController sits Cash just after its text
		Text = "Power", -- until the save arrives (never Roblox's default "Label")
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 16, 1, -16),
		Size = UDim2.fromScale(0.22, 0.07),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = BLUE,
	})

	-- The Altitude gauge: a sky column, light at the bottom and dark at the top, with a marker
	-- and name at each sky layer and the orb climbing it.
	gauge = Instance.new("Frame")
	gauge.Name = "Altitude"
	gauge.AnchorPoint = Vector2.new(0, 0.5)
	gauge.Position = UDim2.new(0, 22, 0.47, 0)
	gauge.Size = UDim2.new(0, 26, 0.5, 0)
	gauge.BackgroundColor3 = Color3.new(1, 1, 1)
	gauge.Visible = false
	gauge.Parent = gui
	local gc = Instance.new("UICorner")
	gc.CornerRadius = UDim.new(0.5, 0)
	gc.Parent = gauge
	local gs = Instance.new("UIStroke")
	gs.Thickness = 3
	gs.Color = INK
	gs.Parent = gauge
	local grad = Instance.new("UIGradient")
	grad.Rotation = -90 -- bottom to top
	grad.Color = ColorSequence.new(SKY_LOW, SKY_HIGH)
	grad.Parent = gauge
	gaugeFill = Instance.new("Frame")
	gaugeFill.Name = "Climbed"
	gaugeFill.AnchorPoint = Vector2.new(0, 1)
	gaugeFill.Position = UDim2.fromScale(0, 1)
	gaugeFill.Size = UDim2.fromScale(1, 0)
	gaugeFill.BackgroundColor3 = ORB
	gaugeFill.BackgroundTransparency = 0.45
	gaugeFill.Parent = gauge
	local fc = Instance.new("UICorner")
	fc.CornerRadius = UDim.new(0.5, 0)
	fc.Parent = gaugeFill
	local layers = Tuning.Training.LAYERS
	for k, name in layers do
		local y = 1 - k / #layers
		local marker = Instance.new("Frame")
		marker.AnchorPoint = Vector2.new(0, 0.5)
		marker.Position = UDim2.new(1, -4, y, 0)
		marker.Size = UDim2.fromOffset(14, 4)
		marker.BackgroundColor3 = Color3.new(1, 1, 1)
		marker.BorderSizePixel = 0
		marker.ZIndex = 2
		marker.Parent = gauge
		layerLabels[k] = label(gauge, {
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(1, 14, y, 0),
			Size = UDim2.fromOffset(120, 18),
			TextXAlignment = Enum.TextXAlignment.Left,
			Text = name,
		})
	end
	gaugeOrb = Instance.new("Frame")
	gaugeOrb.Name = "Orb"
	gaugeOrb.AnchorPoint = Vector2.new(0.5, 0.5)
	gaugeOrb.Position = UDim2.fromScale(0.5, 1)
	gaugeOrb.Size = UDim2.fromOffset(30, 30)
	gaugeOrb.BackgroundColor3 = ORB
	gaugeOrb.ZIndex = 3
	gaugeOrb.Parent = gauge
	local oc = Instance.new("UICorner")
	oc.CornerRadius = UDim.new(1, 0)
	oc.Parent = gaugeOrb
	local orbStroke = Instance.new("UIStroke")
	orbStroke.Thickness = 3
	orbStroke.Color = ORB_DEEP
	orbStroke.Parent = gaugeOrb
	feetText = label(gauge, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, -8, 0, -10),
		Size = UDim2.fromOffset(130, 26),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = ORB,
	})
	liftText = label(gauge, {
		AnchorPoint = Vector2.new(0, 0),
		Position = UDim2.new(0, -8, 1, 10),
		Size = UDim2.fromOffset(170, 22),
		TextXAlignment = Enum.TextXAlignment.Left,
	})

	local function banner(props: { [string]: any }): TextLabel
		props.Font = BANNER_FONT
		props.AnchorPoint = Vector2.new(0.5, 0)
		props.Visible = false
		local t = label(gui, props)
		local s = t:FindFirstChildOfClass("UIStroke")
		if s then
			s.Color = ORB_DEEP
			s.Thickness = 4
		end
		return t
	end
	levelBanner = banner({ Position = UDim2.fromScale(0.5, 0.08), Size = UDim2.fromScale(0.4, 0.09), TextColor3 = ORB })
	levelSub = banner({ Position = UDim2.fromScale(0.5, 0.17), Size = UDim2.fromScale(0.3, 0.05), TextColor3 = Color3.new(1, 1, 1) })
	biomeLuck = banner({ Position = UDim2.fromScale(0.5, 0.03), Size = UDim2.fromScale(0.28, 0.075), TextColor3 = ORB })
	biomeName = banner({ Position = UDim2.fromScale(0.5, 0.11), Size = UDim2.fromScale(0.36, 0.055), TextColor3 = Color3.new(1, 1, 1) })

	gui.Parent = player:WaitForChild("PlayerGui")
end

function ProgressController.Init() end

function ProgressController.Start()
	build()
	player.CharacterAdded:Connect(watchSeat)
	if player.Character then
		task.spawn(watchSeat, player.Character)
	end
	Remotes.Event("TrainRep").OnClientEvent:Connect(onRep)
	Remotes.Event("HitResult").OnClientEvent:Connect(onHit)
	BallController.Launched:Connect(onLaunched)
	CameraController.RevealEnded:Connect(function()
		task.delay(0.4, showUpgrade)
	end)
	local data = StateController.WaitForData()
	newestSeen = data.highestBiome
	knownTier = Formulas.machineTier(data.highestBiome)
	refresh()
	StateController.Changed:Connect(function(key, value)
		if key == "highestBiome" and type(value) == "number" then
			onTier(value)
		end
		if key == "power" or key == "trainXp" or key == "trainLevel" or key == "highestBiome" then
			refresh()
		end
	end)
end

return ProgressController
