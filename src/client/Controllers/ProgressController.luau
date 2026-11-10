--!strict
-- ProgressController: the progress pieces on screen.
--   * Lob Power, always, bottom-left (the word is always "Lob", never "throw").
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

local BallController = require(script.Parent.BallController)
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer
local ORB = Color3.fromRGB(150, 240, 255) -- the orb's glow
local ORB_DEEP = Color3.fromRGB(40, 70, 160) -- its outline
local NEW = Color3.fromRGB(120, 255, 170) -- a biome reached for the first time

local ProgressController = {}

local powerLabel: TextLabel
local biomeName: TextLabel
local biomeLuck: TextLabel
local biomeToken = 0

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
	s.Thickness = 3
	s.Color = UiTheme.Color.Stroke
	s.Parent = t
	t.Parent = parent
	return t
end

local function refresh()
	local data = StateController.Get()
	if data == nil then
		return
	end
	powerLabel.Text = `Lob Power {UiTheme.format(data.power)}`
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

	powerLabel = label(gui, UiTheme.Font.Number, {
		Name = "Power", -- CashController sits Cash just after its text
		Text = "Lob Power", -- until the save arrives (never Roblox's default "Label")
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 16, 1, -16),
		Size = UDim2.fromScale(0.3, 0.07),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = UiTheme.Color.Power,
	})

	local function banner(props: { [string]: any }): TextLabel
		props.AnchorPoint = Vector2.new(0.5, 0)
		props.Visible = false
		local t = label(gui, UiTheme.Font.Banner, props)
		local s = t:FindFirstChildOfClass("UIStroke")
		if s then
			s.Color = ORB_DEEP
			s.Thickness = 4
		end
		return t
	end
	biomeLuck = banner({ Position = UDim2.fromScale(0.5, 0.03), Size = UDim2.fromScale(0.28, 0.075), TextColor3 = ORB })
	biomeName = banner({ Position = UDim2.fromScale(0.5, 0.11), Size = UDim2.fromScale(0.36, 0.055), TextColor3 = Color3.new(1, 1, 1) })

	gui.Parent = player:WaitForChild("PlayerGui")
end

function ProgressController.Init() end

function ProgressController.Start()
	build()
	Remotes.Event("HitResult").OnClientEvent:Connect(onHit)
	BallController.Launched:Connect(onLaunched)
	local data = StateController.WaitForData()
	newestSeen = data.highestBiome
	refresh()
	StateController.Changed:Connect(function(key)
		if key == "power" then
			refresh()
		end
	end)
end

return ProgressController
