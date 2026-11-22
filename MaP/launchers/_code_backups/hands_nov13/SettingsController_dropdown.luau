--!strict
-- SettingsController (Nov 10; native, Nov 13): Settings is a gear in Roblox's top bar, right after
-- the backpack button, made with the same kit (TopbarPlus, ReplicatedStorage.Packages) so the two
-- look and line up like Roblox's own buttons. Its image is Roblox's own settings gear. A click opens
-- a dropdown under it, one row each, in Roblox's style:
--   Sound level         a click steps it 1, 2, 3, 4, 5, then back to 1
--   Sound effects       on / off
--   Music               on / off (there is no music yet; the switch is kept for when there is)
--   Fewer effects       on / off: halves particles and drops the screen shake, for slower phones
--   Hide others   on / off: only your own home's creatures are drawn ("Hide others' creatures")
-- A switch row is lit while on. Each change is sent to the server (SetSetting), which saves it; the
-- rows show the saved values each time the gear opens. (The old panel, Nov 10, is in
-- MaP/launchers/_code_backups/hands_nov13/SettingsController.luau.)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared:WaitForChild("Remotes"))

local Icon = require(ReplicatedStorage:WaitForChild("Packages"):WaitForChild("topbarplus")) :: any

local StateController = require(script.Parent.StateController)

local SettingsController = {}

local GEAR = "rbxasset://textures/ui/Settings/MenuBarIcons/GameSettingsTab.png" -- Roblox's own gear
local LEVELS = 5

local SWITCHES = {
	{ key = "sfx", name = "Sound effects" },
	{ key = "music", name = "Music" },
	{ key = "lowGraphics", name = "Fewer effects" },
	{ key = "hideOthers", name = "Hide others" }, -- (on: only your own home's creatures are drawn)
}

local syncing = false -- true while the rows are set from the save, so nothing is sent back
local level = 4
local volumeIcon: any
local switchIcons: { [string]: any } = {}

local function send(key: string, value: any)
	Remotes.Event("SetSetting"):FireServer(key, value)
end

local function showLevel()
	volumeIcon:setLabel(`Sound level  {string.rep("●", level)}{string.rep("○", LEVELS - level)}`)
end

-- The rows from the save (each time the gear opens).
local function refresh()
	local data = StateController.Get()
	local settings: any = if data and data.settings then data.settings else {}
	syncing = true
	if type(settings.volume) == "number" then
		level = math.clamp(math.floor(settings.volume), 1, LEVELS)
	end
	showLevel()
	for key, icon in switchIcons do
		local on = settings[key] == true
		if on ~= icon.isSelected then
			if on then
				icon:select()
			else
				icon:deselect()
			end
		end
	end
	syncing = false
end

local function build()
	volumeIcon = Icon.new():setName("SoundLevel"):oneClick(true)
	volumeIcon.selected:Connect(function()
		if syncing then
			return
		end
		level = level % LEVELS + 1
		showLevel()
		send("volume", level)
	end)

	local rows = { volumeIcon }
	for _, info in SWITCHES do
		local icon = Icon.new()
			:setName(info.key)
			:autoDeselect(false)
			:setLabel(`{info.name}: On`, "Selected")
			:setLabel(`{info.name}: Off`, "Deselected")
		icon.toggled:Connect(function(on: boolean)
			if not syncing then
				send(info.key, on)
			end
		end)
		switchIcons[info.key] = icon
		table.insert(rows, icon)
	end

	local gear = Icon.new()
		:setName("Settings")
		:setImage(GEAR)
		:setImageScale(0.6)
		:setCaption("Settings")
		:setOrder(2) -- after the backpack button (Satchel's is -1)
		:modifyTheme({ "Dropdown", "MaxIcons", #rows })
		:setDropdown(rows)
	gear.toggled:Connect(function(open: boolean)
		if open then
			refresh()
		end
	end)
	refresh()
end

function SettingsController.Init() end

function SettingsController.Start()
	build() -- at once: the gear belongs in the top bar from the first frame, like Roblox's own
	StateController.WaitForData()
	refresh()
end

return SettingsController
