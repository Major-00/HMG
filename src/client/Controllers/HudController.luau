--!strict
-- HudController (Nov 10): the light HUD (Design, UI rules).
--   * Bottom left, stacked: Lob Power (sky blue), Stardust (soft gold) and Cash (mint), each
--     counting up when it changes, with a "+N" that rises off Stardust and Cash when they grow.
--     One number format everywhere (UiTheme.format).
--   * Left side: the Index (the book), and the Shop under it. Right side: Creatures (the feather).
--     They only say they were pressed (IndexPressed, ShopPressed, CreaturesPressed); the menus
--     listen.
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

local SIDE_BUTTON = 64
local COUNT_TIME = 0.4

local HudController = {}

HudController.IndexPressed = Signal.new()
HudController.ShopPressed = Signal.new()
HudController.CreaturesPressed = Signal.new()

type Stat = {
	label: TextLabel,
	shown: NumberValue, -- what the label shows right now (it counts up to the real value)
	last: number?,
	write: (number) -> string,
	pop: ((number) -> string)?,
}

local gui: ScreenGui
local stats: { [string]: Stat } = {}

local function pop(stat: Stat, text: string)
	local label = stat.label
	-- just after the number, as a child of its label, so it sits right on any screen
	local t = Ui.text(label, UiTheme.Font.Number, {
		Position = UDim2.new(0, label.TextBounds.X + 12, 0.1, 0),
		Size = UDim2.new(0, 160, 0.8, 0),
		Text = text,
		TextColor3 = label.TextColor3,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	local stroke = t:FindFirstChildOfClass("UIStroke") :: UIStroke
	local info = TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(t, info, { Position = t.Position + UDim2.fromOffset(46, 0), TextTransparency = 1 }):Play()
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

-- A stat row: its icon and its number once the icon's art is uploaded (shared/Assets), else its
-- name in words and its number.
local function addStat(key: string, order: number, color: Color3, iconKey: string, word: string, popText: ((number) -> string)?)
	local hasIcon = Assets.has(iconKey)
	local function write(v: number): string
		if hasIcon then
			return UiTheme.format(v)
		end
		return if word == "$" then `${UiTheme.format(v)}` else `{word} {UiTheme.format(v)}`
	end
	local label = Ui.text(gui, UiTheme.Font.Number, {
		Name = key,
		AnchorPoint = Vector2.new(0, 1),
		-- three rows up from the bottom-left corner
		Position = UDim2.new(0, 16, 1 - 0.07 * (3 - order), -12),
		Size = UDim2.fromScale(0.34, 0.068),
		Text = "",
		TextColor3 = color,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	local stroke = label:FindFirstChildOfClass("UIStroke") :: UIStroke
	stroke.Thickness = 3
	if hasIcon then
		-- the icon sits where the row starts; the number moves right to make room
		local icon = Instance.new("ImageLabel")
		icon.Name = "Icon"
		icon.BackgroundTransparency = 1
		icon.Image = Assets.id(iconKey)
		icon.ScaleType = Enum.ScaleType.Fit
		icon.AnchorPoint = Vector2.new(0, 0.5)
		icon.Position = UDim2.new(0, 16, label.Position.Y.Scale - label.Size.Y.Scale / 2, label.Position.Y.Offset)
		icon.Size = UDim2.fromScale(label.Size.Y.Scale, label.Size.Y.Scale)
		icon.SizeConstraint = Enum.SizeConstraint.RelativeYY
		icon.Parent = gui
		label.Position += UDim2.fromScale(0, 0) + UDim2.new(label.Size.Y.Scale * 0.62, 6, 0, 0)
	end
	local shown = Instance.new("NumberValue")
	shown.Changed:Connect(function(v)
		label.Text = write(v)
	end)
	stats[key] = { label = label, shown = shown, write = write, pop = popText }
end

local function sideButton(name: string, assetKey: string, word: string, position: UDim2, anchor: Vector2, pressed: any)
	local button: GuiButton
	if Assets.has(assetKey) then
		local image = Instance.new("ImageButton")
		image.BackgroundTransparency = 1
		image.Image = Assets.id(assetKey)
		image.ScaleType = Enum.ScaleType.Fit
		button = image
	else
		-- no art yet: the navy tile with its name
		local plain = Instance.new("TextButton")
		plain.BackgroundColor3 = UiTheme.Color.Navy
		plain.AutoButtonColor = false
		plain.FontFace = UiTheme.Font.Title
		plain.Text = word
		plain.TextScaled = true
		plain.TextColor3 = UiTheme.Color.Text
		Ui.corner(plain, 14)
		Ui.stroke(plain, UiTheme.Color.NavyLight, 3).ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 6), UDim.new(0, 6)
		pad.Parent = plain
		button = plain
	end
	button.Name = name
	button.AnchorPoint = anchor
	button.Position = position
	button.Size = UDim2.fromOffset(SIDE_BUTTON, SIDE_BUTTON)
	local scale = Instance.new("UIScale")
	scale.Parent = button
	button.MouseButton1Down:Connect(function()
		scale.Scale = 0.92
	end)
	local function up()
		scale.Scale = 1
	end
	button.MouseButton1Up:Connect(up)
	button.MouseLeave:Connect(up)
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

	addStat("power", 1, UiTheme.Color.Power, "Ui.Icon.Power", "Lob Power", nil)
	addStat("stardust", 2, UiTheme.Color.Stardust, "Ui.Icon.Stardust", "Stardust", function(gain)
		return `+{UiTheme.format(gain)}`
	end)
	addStat("cash", 3, UiTheme.Color.Cash, "Ui.Icon.Cash", "$", function(gain)
		return `+${UiTheme.format(gain)}`
	end)

	local gap = SIDE_BUTTON / 2 + 6
	sideButton("IndexButton", "Ui.Button.Index", "Index", UDim2.new(0, 16, 0.5, -gap), Vector2.new(0, 0.5), HudController.IndexPressed)
	sideButton("ShopButton", "Ui.Button.Shop", "Shop", UDim2.new(0, 16, 0.5, gap), Vector2.new(0, 0.5), HudController.ShopPressed)
	sideButton("CreaturesButton", "Ui.Button.Creatures", "Creatures", UDim2.new(1, -16, 0.5, 0), Vector2.new(1, 0.5), HudController.CreaturesPressed)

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
