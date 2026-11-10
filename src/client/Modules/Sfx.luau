--!strict
-- Sfx (Nov 7): every sound the catch and reveal scenes play, in one place, so they're easy to swap.
-- The ids are in shared/Assets; until the sound pass they are Pro Sound Effects clips from the
-- Creator Store (licensed for Roblox use by anyone). Respects the save's sfx setting.
--   Sfx.play(name, volume?, speed?) -> Sound?   plays once, cleans itself up
--   Sfx.loop(name, volume?) -> Sound?           keeps playing until you :Destroy() it

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Assets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Assets"))

local Sfx = {}

-- name -> its key in shared/Assets (where the ids live). An id of 0 there plays nothing.
Sfx.KEYS = {
	chime = "Sfx.Chime", -- the catch signal
	zoom = "Sfx.Zoom", -- the beam rising, the orb leaving the hand
	streak = "Sfx.Streak", -- the orb dropping into the hand
	smack = "Sfx.Smack", -- the orb landing in the glove
	charge = "Sfx.Charge", -- the charge, sped up as it builds
	crack = "Sfx.Crack", -- the crack
	whoosh = "Sfx.Whoosh", -- the shockwave
}

-- The asset id for a sound name ("" when it has none yet), for a Sound made elsewhere.
function Sfx.id(name: string): string
	local key = Sfx.KEYS[name]
	return if key then Assets.id(key) else ""
end

local state: any = nil
local function muted(): boolean
	if state == nil then
		local ok, m = pcall(require, script.Parent.Parent.Controllers.StateController :: any)
		state = if ok then m else false
	end
	local data = state and state.Get()
	return data ~= nil and data.settings ~= nil and data.settings.sfx == false
end

local function make(name: string, volume: number?, speed: number?): Sound?
	local key = Sfx.KEYS[name]
	local id = if key then Assets.id(key) else ""
	if id == "" or muted() then
		return nil
	end
	local s = Instance.new("Sound")
	s.Name = "Sfx_" .. name
	s.SoundId = id
	s.Volume = volume or 0.6
	s.PlaybackSpeed = speed or 1
	s.Parent = SoundService
	return s
end

function Sfx.play(name: string, volume: number?, speed: number?): Sound?
	local s = make(name, volume, speed)
	if s then
		s:Play()
		s.Ended:Once(function()
			s:Destroy()
		end)
		task.delay(10, function()
			if s.Parent then
				s:Destroy()
			end
		end)
	end
	return s
end

function Sfx.loop(name: string, volume: number?): Sound?
	local s = make(name, volume, 1)
	if s then
		s.Looped = true
		s:Play()
	end
	return s
end

return Sfx
