--!strict
-- ProgressController: what a lob says while it flies. (Lob Power is on the HUD, HudController.)
--   * While the orb flies: a readout of how far it is and the Luck there, climbing with it.
--   * When it lands: the distance, big, for a moment; "NEW RECORD!" in gold when it beats your
--     best (a celebration given for a milestone, never for tap accuracy).
--   * During a lob: as the orb crosses into each biome, a banner with its emoji, name and the
--     Luck there (Formulas.luck), so you see the reward climb with the distance. The first time a
--     player's lob reaches a biome, it's marked NEW!.
-- Visual only: every number comes from the save, Tuning and the server's results. Fonts and
-- colours are UiTheme's (Kanit italic for what moves or counts).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Biomes = require(Config:WaitForChild("Biomes"))
local Formulas = require(Shared:WaitForChild("Formulas"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tuning = require(Config:WaitForChild("Tuning"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Sfx = require(script.Parent.Parent:WaitForChild("Modules"):WaitForChild("Sfx"))

local BallController = require(script.Parent.BallController)
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer
-- Banners sit over the world: off-white with a thin dark edge, and the one accent for what's new.
local ORB = UiTheme.Color.Text
local ORB_DEEP = UiTheme.Color.Stroke
local NEW = UiTheme.Color.Accent -- a biome reached for the first time

local ProgressController = {}

local biomeName: TextLabel
local biomeLuck: TextLabel
local biomeToken = 0
local flightLabel: TextLabel -- "312 studs  ·  x1.96 Luck", while the orb is in the air
local landLabel: TextLabel -- the landing's distance
local landSub: TextLabel -- "NEW RECORD!"
local landToken = 0
local flying: number? = nil -- the hit whose flight the readout follows
local best = 0 -- your longest lob, as of the last landing

local function label(parent: Instance, font: Font, props: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextScaled = true
	t.TextColor3 = UiTheme.Color.Text
	for k, v in props do
		(t :: any)[k] = v
	end
	local s = Instance.new("UIStroke")
	s.Thickness = 2
	s.Color = UiTheme.Color.Stroke
	s.Parent = t
	t.Parent = parent
	return t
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

-- Each lob: a banner as the orb crosses into each biome it reaches. The result can come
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
				Sfx.play("biome", 0.7)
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

-- The readout follows the orb ten times a second while it flies; nothing runs between lobs.
local flightSound: Sound? = nil -- the orb in the air

local function follow(hitId: number)
	flying = hitId
	flightLabel.Visible = true
	if flightSound then
		flightSound:Destroy()
	end
	flightSound = Sfx.loop("flight", 0.35)
	task.spawn(function()
		while flying == hitId do
			-- how far the orb is right now: its place along the lane, up to where it will land
			local final = BallController.GetDistance(hitId)
			local at = BallController.GetBallPosition(hitId)
			if final == nil or at == nil then
				break
			end
			local d = math.clamp(at.Z - Tuning.World.HIT_ZONE.front, 0, final)
			flightLabel.Text = string.format("%s studs  ·  x%.2f Luck", UiTheme.format(d), Formulas.luck(d, StateController.Get()))
			task.wait(0.1)
		end
		if flying == hitId then
			flying = nil
			flightLabel.Visible = false
		end
	end)
end

local function onTouchdown(hitId: number, _segment: number, _position: Vector3, distance: number, isFinal: boolean)
	if not isFinal then
		return
	end
	if flightSound then
		flightSound:Destroy()
		flightSound = nil
	end
	Sfx.play("land", 0.5)
	if flying == hitId then
		flying = nil
		flightLabel.Visible = false
	end
	landToken += 1
	local record = best > 0 and distance > best
	best = math.max(best, distance)
	landLabel.Text = `{UiTheme.format(distance)} studs`
	landSub.Text = if record then "NEW RECORD!" else ""
	if record then
		Sfx.play("biome", 0.6, 1.15)
	end
	flash(landLabel, landSub, landToken, function()
		return landToken
	end)
end

local function onLaunched(hitId: number)
	follow(hitId)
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

	local function banner(props: { [string]: any }): TextLabel
		props.AnchorPoint = Vector2.new(0.5, 0)
		props.Visible = false
		local t = label(gui, UiTheme.Font.Banner, props)
		local s = t:FindFirstChildOfClass("UIStroke")
		if s then
			s.Color = ORB_DEEP
			s.Thickness = 2.5
		end
		return t
	end
	flightLabel = label(gui, UiTheme.Font.Number, {
		Name = "Flight",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.2),
		Size = UDim2.fromScale(0.3, 0.04),
		TextColor3 = UiTheme.Color.TextDim,
		Visible = false,
	})
	landLabel = banner({ Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromScale(0.34, 0.08), TextColor3 = UiTheme.Color.Text })
	landSub = banner({ Position = UDim2.fromScale(0.5, 0.41), Size = UDim2.fromScale(0.3, 0.06), TextColor3 = UiTheme.Color.Gold })
	biomeLuck = banner({ Position = UDim2.fromScale(0.5, 0.04), Size = UDim2.fromScale(0.24, 0.06), TextColor3 = UiTheme.Color.Accent })
	biomeName = banner({ Position = UDim2.fromScale(0.5, 0.11), Size = UDim2.fromScale(0.36, 0.055), TextColor3 = Color3.new(1, 1, 1) })

	gui.Parent = player:WaitForChild("PlayerGui")
end

function ProgressController.Init() end

function ProgressController.Start()
	build()
	Remotes.Event("HitResult").OnClientEvent:Connect(onHit)
	BallController.Launched:Connect(onLaunched)
	BallController.Touchdown:Connect(onTouchdown)
	local data = StateController.WaitForData()
	newestSeen = data.highestBiome
	best = data.lifetime.bestDistance
end

return ProgressController
