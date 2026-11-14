--!strict
-- HudController (Nov 10; the bold look, W16): the HUD (Design, UI rules).
--   * Bottom left: Lob Power, Stardust and Cash, each a big icon and a big outlined number in
--     its job's colour, no plate behind them (a coloured dot until the icon is uploaded).
--     Numbers count up when they change; a "+N" drifts off Stardust and Cash when they grow.
--   * Left side: Index and Shop. Right side: Creatures. Dark tiles with their picture and their
--     name under it (the name alone until the art is in).
--   * Settings is a small round gear in the top bar, beside Roblox's own menus.
--   * The buttons only say they were pressed (IndexPressed, ShopPressed, CreaturesPressed,
--     SettingsPressed); the menus listen.
--   * No Lob button, ever: tapping anywhere lobs.
-- It also tells Ui when the screen is busy (a lob's flight or a scene), so toasts wait.
-- Visual only: every number comes from the save.

local GuiService = game:GetService("GuiService")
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
local ROW = 40 -- a stat row's height
local TOP_BUTTON = 36 -- the Settings gear in the top bar (Roblox's own are 44)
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

-- A stat row: its icon (or a dot in the job's colour) and a big outlined number in that colour.
local function addStat(key: string, order: number, color: Color3, iconKey: string, prefix: string, popText: ((number) -> string)?)
	local y = (order - 1) * ROW
	if Assets.has(iconKey) then
		Ui.icon(pill, Assets.id(iconKey), {
			Name = key .. "Icon",
			Position = UDim2.fromOffset(0, y + 1),
			Size = UDim2.fromOffset(ROW + 2, ROW - 2),
		})
	else
		local dot = Instance.new("Frame")
		dot.Name = key .. "Dot"
		dot.AnchorPoint = Vector2.new(0.5, 0.5)
		dot.Position = UDim2.fromOffset((ROW + 2) / 2, y + ROW / 2)
		dot.Size = UDim2.fromOffset(20, 20)
		dot.BackgroundColor3 = color
		dot.BorderSizePixel = 0
		Ui.corner(dot, 10)
		Ui.stroke(dot, UiTheme.Color.Ink, 2.5)
		dot.Parent = pill
	end
	local label = Ui.text(pill, UiTheme.Font.Number, {
		Name = key,
		Position = UDim2.fromOffset(ROW + 10, y + 4),
		Size = UDim2.new(0, 170, 0, ROW - 8),
		Text = "",
		TextColor3 = color,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, true)
	local edge = label:FindFirstChildOfClass("UIStroke") :: UIStroke
	edge.Thickness = 3
	local function write(v: number): string
		return prefix .. UiTheme.format(v)
	end
	local shown = Instance.new("NumberValue")
	shown.Changed:Connect(function(v)
		label.Text = write(v)
	end)
	stats[key] = { label = label, shown = shown, write = write, pop = popText, color = color }
end

-- A HUD button: a dark tile holding its picture (its name alone until the art is in). It grows
-- a little under the pointer and presses in. `word` set: the name sits across its bottom edge.
local function hudButton(name: string, assetKey: string, word: string, wordColor: Color3?, size: number, pressed: any): TextButton
	local button = Instance.new("TextButton")
	button.Name = name
	button.Size = UDim2.fromOffset(size, size)
	button.BackgroundColor3 = UiTheme.Color.Navy
	button.AutoButtonColor = false
	button.Text = ""
	Ui.corner(button, if wordColor then 14 else size / 2)
	Ui.stroke(button, UiTheme.Color.Ink, 3).ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	local has = Assets.has(assetKey)
	-- a faint light ring inside the dark outline, and a shadow under the tile (as in the mock-up)
	local ring = Instance.new("Frame")
	ring.Name = "Ring"
	ring.BackgroundTransparency = 1
	ring.Position = UDim2.fromOffset(2, 2)
	ring.Size = UDim2.new(1, -4, 1, -4)
	Ui.corner(ring, if wordColor then 12 else size / 2)
	local ringLine = Instance.new("UIStroke")
	ringLine.Color = Color3.new(1, 1, 1)
	ringLine.Transparency = 0.8
	ringLine.Thickness = 1.5
	ringLine.Parent = ring
	ring.Parent = button
	local image: ImageLabel? = nil
	if has then
		image = Ui.icon(button, Assets.id(assetKey), {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, if wordColor then 0.43 else 0.5),
			Size = if wordColor then UDim2.fromScale(0.94, 0.94) else UDim2.fromScale(0.78, 0.78),
		})
	end
	if wordColor then
		-- the name: across the bottom edge under the picture, or in the middle while there is none
		Ui.text(button, UiTheme.Font.Title, {
			Name = "Word",
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, if has then 0.98 else 0.5),
			Size = UDim2.new(1.5, 0, 0, 17),
			Text = word,
			TextColor3 = wordColor,
		}, true)
	elseif not has then
		Ui.text(button, UiTheme.Font.Title, {
			Position = UDim2.fromScale(0.14, 0.14),
			Size = UDim2.fromScale(0.72, 0.72),
			Text = word,
		})
	end
	local scale = Instance.new("UIScale")
	scale.Parent = button
	-- under the pointer the tile springs up and its picture tips and grows; pressed, it dips
	local press = TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local spring = TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	local function lift(on: boolean)
		TweenService:Create(scale, if on then spring else press, { Scale = if on then 1 + math.min(0.1, 8 / size) else 1 }):Play()
		button.BackgroundColor3 = if on then UiTheme.Color.Row else UiTheme.Color.Navy
		if image then
			TweenService:Create(image, if on then spring else press, { Rotation = if on then -7 else 0 }):Play()
		end
	end
	button.MouseEnter:Connect(function()
		lift(true)
	end)
	button.MouseButton1Down:Connect(function()
		TweenService:Create(scale, press, { Scale = 0.92 }):Play()
	end)
	button.MouseButton1Up:Connect(function()
		lift(true)
	end)
	button.MouseLeave:Connect(function()
		lift(false)
	end)
	button.Activated:Connect(function()
		pressed:Fire()
	end)
	return button
end

local function sideButton(name: string, assetKey: string, word: string, wordColor: Color3, position: UDim2, anchor: Vector2, pressed: any)
	local button = hudButton(name, assetKey, word, wordColor, SIDE_BUTTON, pressed)
	button.AnchorPoint = anchor
	button.Position = position
	button.Parent = gui
	Ui.drop(button, 14, 4)
end

-- Settings lives in the top bar, right of Roblox's own buttons and the backpack button, a little
-- smaller than them.
local BACKPACK_ICON = 52 -- the backpack button's width and gap (TopbarPlus, Satchel; Nov 13)
local function topBarSettings()
	local top = Instance.new("ScreenGui")
	top.Name = "HudTopBar"
	top.ResetOnSpawn = false
	top.DisplayOrder = 20
	top.IgnoreGuiInset = true -- so it can sit in the top bar's own strip
	local button = hudButton("SettingsButton", "Ui.Button.Settings3", "\u{2699}", nil, TOP_BUTTON, HudController.SettingsPressed)
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Parent = top
	local function place()
		local inset = GuiService.TopbarInset -- the free strip between Roblox's left and right buttons
		local height = if inset.Height > 0 then inset.Height else 58
		-- one icon along (Nov 13): Satchel's backpack button (TopbarPlus) takes the first place
		button.Position = UDim2.fromOffset(inset.Min.X + 8 + BACKPACK_ICON, inset.Min.Y + height / 2)
	end
	place()
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(place)
	top.Parent = player:WaitForChild("PlayerGui")
end

function HudController.Init() end

function HudController.Start()
	gui = Instance.new("ScreenGui")
	gui.Name = "Hud"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	pill = Instance.new("Frame")
	pill.Name = "Stats"
	pill.BackgroundTransparency = 1
	pill.AnchorPoint = Vector2.new(0, 1)
	pill.Position = UDim2.new(0, 14, 1, -12)
	pill.Size = UDim2.fromOffset(230, ROW * 3)
	pill.Parent = gui
	addStat("power", 1, UiTheme.Color.Power, "Ui.Icon.Power2", "", nil)
	addStat("stardust", 2, UiTheme.Color.Stardust, "Ui.Icon.Stardust2", "", function(gain)
		return `+{UiTheme.format(gain)}`
	end)
	addStat("cash", 3, UiTheme.Color.Cash, "Ui.Icon.Cash2", "$", function(gain)
		return `+${UiTheme.format(gain)}`
	end)

	local gap = SIDE_BUTTON / 2 + 12
	sideButton("IndexButton", "Ui.Button.Index3", "Index", Color3.fromRGB(143, 224, 255), UDim2.new(0, 14, 0.42, -gap), Vector2.new(0, 0.5), HudController.IndexPressed)
	sideButton("ShopButton", "Ui.Button.Shop3", "Shop", Color3.fromRGB(255, 224, 99), UDim2.new(0, 14, 0.42, gap), Vector2.new(0, 0.5), HudController.ShopPressed)
	sideButton("CreaturesButton", "Ui.Button.Creatures3", "Creatures", UiTheme.Color.Text, UDim2.new(1, -18, 0.42, -gap), Vector2.new(1, 0.5), HudController.CreaturesPressed)
	topBarSettings()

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
