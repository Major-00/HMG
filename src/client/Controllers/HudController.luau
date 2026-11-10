--!strict
-- HudController (Nov 10; restyled the same day to sit back): the light HUD (Design, UI rules).
--   * Bottom left: one small dark pill holding Lob Power, Stardust and Cash. Each row is a small
--     mark in its job's colour (its icon once uploaded), its number in off-white and its name
--     in dim type. Only the mark carries colour, so the corner reads as one quiet block. Numbers
--     count up when they change; a "+N" drifts off Stardust and Cash when they grow.
--   * Left side: Index and Shop. Right side: Creatures and Settings. Four identical navy tiles
--     (their icon once uploaded, else their name). They only say they were pressed
--     (IndexPressed, ShopPressed, CreaturesPressed, SettingsPressed); the menus listen.
--   * No Lob button, ever: tapping anywhere lobs.
-- It also tells Ui when the screen is busy (a lob's flight or a scene), so toasts wait.
-- Visual only: every number comes from the save.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared:WaitForChild("Assets"))
local Signal = require(Shared:WaitForChild("Signal"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Cutscene = require(Modules:WaitForChild("Cutscene"))
local Ui = require(Modules:WaitForChild("Ui"))

local CameraController = require(script.Parent.CameraController)
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer

local SIDE_BUTTON = 54
local ROW = 26 -- a stat row's height
local COUNT_TIME = 0.4

local HudController = {}

HudController.IndexPressed = Signal.new()
HudController.ShopPressed = Signal.new()
HudController.CreaturesPressed = Signal.new()
HudController.SettingsPressed = Signal.new()

type Stat = {
	label: TextLabel,
	shown: NumberValue, -- what the label shows right now (it counts up to the real value)
	last: number?,
	write: (number) -> string,
	pop: ((number) -> string)?,
	color: Color3,
}

local gui: ScreenGui
local pill: Frame
local stats: { [string]: Stat } = {}

local function pop(stat: Stat, text: string)
	local label = stat.label
	-- just after the number, as a child of its label, so it sits right on any screen
	local t = Ui.text(label, UiTheme.Font.Number, {
		Position = UDim2.new(0, label.TextBounds.X + 10, 0, 0),
		Size = UDim2.new(0, 120, 1, 0),
		Text = text,
		TextColor3 = stat.color,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, true)
	local stroke = t:FindFirstChildOfClass("UIStroke") :: UIStroke
	local info = TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(t, info, { Position = t.Position + UDim2.fromOffset(40, 0), TextTransparency = 1 }):Play()
	TweenService:Create(stroke, info, { Transparency = 1 }):Play()
	task.delay(0.95, t.Destroy, t)
end

local function set(key: string, value: number)
	local stat = stats[key]
	if stat.last ~= nil and value > stat.last and stat.pop then
		pop(stat, stat.pop(value - stat.last))
	end
	if stat.last == nil then
		stat.shown.Value = value -- the first value just appears
		stat.label.Text = stat.write(value) -- (a 0 changes nothing, so write it here)
	else
		TweenService:Create(stat.shown, TweenInfo.new(COUNT_TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = value }):Play()
	end
	stat.last = value
end

-- A stat row in the pill: a small mark in the job's colour (or its icon), the number, the name.
local function addStat(key: string, order: number, color: Color3, iconKey: string, name: string, prefix: string, popText: ((number) -> string)?)
	local y = 8 + (order - 1) * ROW
	if Assets.has(iconKey) then
		local icon = Instance.new("ImageLabel")
		icon.Name = key .. "Icon"
		icon.BackgroundTransparency = 1
		icon.Image = Assets.id(iconKey)
		icon.ScaleType = Enum.ScaleType.Fit
		icon.Position = UDim2.fromOffset(10, y + 2)
		icon.Size = UDim2.fromOffset(ROW - 4, ROW - 4)
		icon.Parent = pill
	else
		local dot = Instance.new("Frame")
		dot.Name = key .. "Dot"
		dot.AnchorPoint = Vector2.new(0.5, 0.5)
		dot.Position = UDim2.fromOffset(10 + (ROW - 4) / 2, y + ROW / 2)
		dot.Size = UDim2.fromOffset(10, 10)
		dot.BackgroundColor3 = color
		dot.BorderSizePixel = 0
		Ui.corner(dot, 5)
		dot.Parent = pill
	end
	local label = Ui.text(pill, UiTheme.Font.Number, {
		Name = key,
		Position = UDim2.fromOffset(10 + ROW + 2, y + 2),
		Size = UDim2.new(0, 84, 0, ROW - 4),
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	Ui.text(pill, UiTheme.Font.Body, {
		Name = key .. "Name",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -12, 0, y + 6),
		Size = UDim2.new(0, 72, 0, ROW - 12),
		Text = name,
		TextColor3 = UiTheme.Color.TextDim,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	local function write(v: number): string
		return prefix .. UiTheme.format(v)
	end
	local shown = Instance.new("NumberValue")
	shown.Changed:Connect(function(v)
		label.Text = write(v)
	end)
	stats[key] = { label = label, shown = shown, write = write, pop = popText, color = color }
end

-- The four side buttons are one design: a navy tile with its icon, or its name until the art is in.
local function sideButton(name: string, assetKey: string, word: string, position: UDim2, anchor: Vector2, pressed: any)
	local button = Instance.new("TextButton")
	button.Name = name
	button.AnchorPoint = anchor
	button.Position = position
	button.Size = UDim2.fromOffset(SIDE_BUTTON, SIDE_BUTTON)
	button.BackgroundColor3 = UiTheme.Color.Navy
	button.BackgroundTransparency = 0.12
	button.AutoButtonColor = false
	button.Text = ""
	Ui.corner(button, 14)
	Ui.stroke(button, UiTheme.Color.Rim, 1.5).ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	if Assets.has(assetKey) then
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Image = Assets.id(assetKey)
		image.ScaleType = Enum.ScaleType.Fit
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Position = UDim2.fromScale(0.5, 0.5)
		image.Size = UDim2.fromScale(0.72, 0.72)
		image.Parent = button
	else
		Ui.text(button, UiTheme.Font.Title, {
			Position = UDim2.fromScale(0.1, 0.3),
			Size = UDim2.fromScale(0.8, 0.4),
			Text = word,
		})
	end
	local scale = Instance.new("UIScale")
	scale.Parent = button
	local press = TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	button.MouseEnter:Connect(function()
		button.BackgroundColor3 = UiTheme.Color.RowHover
	end)
	button.MouseButton1Down:Connect(function()
		TweenService:Create(scale, press, { Scale = 0.92 }):Play()
	end)
	local function up()
		TweenService:Create(scale, press, { Scale = 1 }):Play()
	end
	button.MouseButton1Up:Connect(up)
	button.MouseLeave:Connect(function()
		up()
		button.BackgroundColor3 = UiTheme.Color.Navy
	end)
	button.Activated:Connect(function()
		pressed:Fire()
	end)
	button.Parent = gui
end

function HudController.Init() end

function HudController.Start()
	gui = Instance.new("ScreenGui")
	gui.Name = "Hud"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	pill = Ui.tile(gui, {
		Name = "Stats",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 14, 1, -14),
		Size = UDim2.fromOffset(196, 16 + ROW * 3),
		BackgroundTransparency = 0.18,
	})
	addStat("power", 1, UiTheme.Color.Power, "Ui.Icon.Power", "Lob Power", "", nil)
	addStat("stardust", 2, UiTheme.Color.Stardust, "Ui.Icon.Stardust", "Stardust", "", function(gain)
		return `+{UiTheme.format(gain)}`
	end)
	addStat("cash", 3, UiTheme.Color.Cash, "Ui.Icon.Cash", "Cash", "$", function(gain)
		return `+${UiTheme.format(gain)}`
	end)

	local gap = SIDE_BUTTON / 2 + 5
	sideButton("IndexButton", "Ui.Button.Index2", "Index", UDim2.new(0, 14, 0.5, -gap), Vector2.new(0, 0.5), HudController.IndexPressed)
	sideButton("ShopButton", "Ui.Button.Shop2", "Shop", UDim2.new(0, 14, 0.5, gap), Vector2.new(0, 0.5), HudController.ShopPressed)
	sideButton("CreaturesButton", "Ui.Button.Creatures2", "Creatures", UDim2.new(1, -14, 0.5, -gap), Vector2.new(1, 0.5), HudController.CreaturesPressed)
	sideButton("SettingsButton", "Ui.Button.Settings2", "Settings", UDim2.new(1, -14, 0.5, gap), Vector2.new(1, 0.5), HudController.SettingsPressed)

	gui.Parent = player:WaitForChild("PlayerGui")

	Ui.Quiet = function()
		return CameraController.IsActive() or Cutscene.Active()
	end

	local data = StateController.WaitForData()
	for key in stats do
		set(key, (data :: any)[key])
	end
	StateController.Changed:Connect(function(key, value)
		if stats[key] and type(value) == "number" then
			set(key, value)
		end
	end)
end

return HudController
