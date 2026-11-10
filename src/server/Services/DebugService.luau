--!strict
-- DebugService: a test hook that exists in Studio only. It never loads in a live server.
-- Play tests driven from outside the game (the build loop's Studio tools) can't reach the
-- services' state by `require` (they'd get their own copy of each module), so this puts one
-- BindableFunction in ServerStorage that answers from the real ones:
--   ServerStorage.LoopDebug:Invoke("data", player)            -> a copy of the save
--   ServerStorage.LoopDebug:Invoke("set", player, key, value) -> sets one top-level save key,
--        only on a throwaway test save (DataService.TestSave), never on a real one
-- "set" goes through DataService.Update, so the client sees the change like any other. Cheat
-- tests (wrong arguments, spam) fire the real remotes from the test client instead.

local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local DataService = require(script.Parent.DataService)

local DebugService = {}

local function deepCopy(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local copy = {}
	for k, v in value do
		copy[k] = deepCopy(v)
	end
	return copy
end

function DebugService.Start()
	if not RunService:IsStudio() then
		return
	end
	local hook = Instance.new("BindableFunction")
	hook.Name = "LoopDebug"
	hook.OnInvoke = function(action: string, player: Player, ...: any): any
		if action == "data" then
			return deepCopy(DataService.Get(player))
		elseif action == "set" then
			if DataService.TestSave() == nil then
				return "refused: only a test save can be set (Workspace.LoopTestSave)"
			end
			local key, value = ...
			return DataService.Update(player, key, function()
				return value
			end)
		end
		return nil
	end
	hook.Parent = ServerStorage
end

return DebugService
