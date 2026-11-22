--!strict
-- TipService: remembers which first-session tips a save has seen (shared/Tips), so each shows
-- once. TipSeen(name) from the client; only a known tip name is kept.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Tips = require(ReplicatedStorage.Shared.Tips)

local DataService = require(script.Parent.DataService)

local TipService = {}

function TipService.Start()
	Remotes.Event("TipSeen").OnServerEvent:Connect(function(player: Player, name: unknown)
		if type(name) ~= "string" or (Tips :: any)[name] == nil then
			return
		end
		local data = DataService.Get(player)
		if data == nil or data.tips[name] then
			return
		end
		DataService.Update(player, "tips", function(tips)
			tips[name] = true
			return tips
		end)
	end)
end

return TipService
