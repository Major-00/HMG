--!strict
-- SettingsService: a player's own preferences (save `settings`). SetSetting(key, value) from the
-- Settings menu; only known keys with the right kind of value are kept. Nothing here affects
-- anyone else or any stat.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local DataService = require(script.Parent.DataService)

local SettingsService = {}

local SWITCHES = { music = true, sfx = true, lowGraphics = true, hideOthers = true }
local VOLUME_MAX = 5

function SettingsService.Start()
	Remotes.Event("SetSetting").OnServerEvent:Connect(function(player: Player, key: unknown, value: unknown)
		if type(key) ~= "string" then
			return
		end
		local data = DataService.Get(player)
		if data == nil then
			return
		end
		local kept: any
		if SWITCHES[key] and type(value) == "boolean" then
			kept = value
		elseif key == "volume" and type(value) == "number" and value == value then
			kept = math.clamp(math.floor(value + 0.5), 0, VOLUME_MAX)
		else
			return
		end
		if (data.settings :: any)[key] == kept then
			return
		end
		DataService.Update(player, "settings", function(settings)
			settings[key] = kept
			return settings
		end)
	end)
end

return SettingsService
