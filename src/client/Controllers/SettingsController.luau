--!strict
-- SettingsController (Nov 10): the Settings menu (the fourth HUD button). A short list of rows,
-- each a name, one line of what it does, and its control:
--   Sound level         minus, a bar of five pips, plus
--   Sound effects       on / off
--   Music               on / off (there is no music yet; the switch is kept for when there is)
--   Fewer effects       on / off: halves particles and drops the screen shake, for slower phones
--   Hide others' creatures   on / off: only your own home's creatures are drawn
-- Each change is sent to the server (SetSetting), which saves it; the menu shows the saved value.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared:WaitForChild("Assets"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Ui = require(Modules:WaitForChild("Ui"))

local HudController = require(script.Parent.HudController)
local StateController = require(script.Parent.StateController)

local SettingsController = {}

local ROWS = {
	{ key = "volume", name = "Sound level", line = "How loud the game is", icon = "Ui.Icon.Volume" },
	{ key = "sfx", name = "Sound effects", line = "Lobs, catches, reveals and menus" },
	{ key = "music", name = "Music", line = "Coming with a later update", icon = "Ui.Icon.Music" },
	{ key = "lowGraphics", name = "Fewer effects", line = "Lighter on slower phones" },
	{ key = "hideOthers", name = "Hide others' creatures", line = "Only draw the ones in your home" },
}

local panel: Ui.Panel
local setters: { [string]: (any) -> () } = {}

local function send(key: string, value: any)
	Remotes.Event("SetSetting"):FireServer(key, value)
end

local function refresh()
	local data = StateController.Get()
	if data == nil or data.settings == nil then
		return
	end
	for key, set in setters do
		local value = (data.settings :: any)[key]
		if value ~= nil then
			set(value)
		end
	end
end

local function build()
	panel = Ui.panel("SettingsMenu", "Settings")
	local list = Instance.new("Frame")
	list.BackgroundTransparency = 1
	list.Size = UDim2.fromScale(1, 1)
	list.Parent = panel.body
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 8)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	local data = StateController.Get()
	local settings: any = if data and data.settings then data.settings else {}
	for order, info in ROWS do
		local row = Ui.row(list, { LayoutOrder = order, Size = UDim2.new(1, 0, 0, 56) })
		local left = 16
		local iconKey: string? = (info :: any).icon
		if iconKey and Assets.has(iconKey) then
			local art = Instance.new("ImageLabel")
			art.BackgroundTransparency = 1
			art.Image = Assets.id(iconKey)
			art.ScaleType = Enum.ScaleType.Fit
			art.Position = UDim2.fromOffset(10, 9)
			art.Size = UDim2.fromOffset(38, 38)
			art.Parent = row
			left = 58
		end
		Ui.text(row, UiTheme.Font.Title, {
			Position = UDim2.new(0, left, 0, 8),
			Size = UDim2.new(0.6, -left, 0, 22),
			Text = info.name,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		Ui.text(row, UiTheme.Font.Body, {
			Position = UDim2.new(0, left, 0, 31),
			Size = UDim2.new(0.6, -left, 0, 16),
			Text = info.line,
			TextColor3 = UiTheme.Color.TextDim,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		if info.key == "volume" then
			local stepper, set = Ui.stepper(row, 5, if type(settings.volume) == "number" then settings.volume else 4, function(level)
				send("volume", level)
			end)
			stepper.AnchorPoint = Vector2.new(1, 0.5)
			stepper.Position = UDim2.new(1, -14, 0.5, 0)
			setters.volume = set
		else
			local toggle, set = Ui.toggle(row, settings[info.key] == true, function(on)
				send(info.key, on)
			end)
			toggle.AnchorPoint = Vector2.new(1, 0.5)
			toggle.Position = UDim2.new(1, -16, 0.5, 0)
			setters[info.key] = set
		end
	end
end

function SettingsController.Init() end

function SettingsController.Start()
	StateController.WaitForData()
	build()
	HudController.SettingsPressed:Connect(function()
		refresh()
		panel.Open()
	end)
end

return SettingsController
