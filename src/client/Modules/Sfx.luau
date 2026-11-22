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

-- name -> { its key in shared/Assets, a stock key to fall back on while that one isn't uploaded
-- (or nil: silent until then), how much louder to play it (the generated files differ in level) }
local SOUNDS: { [string]: { any } } = {
	-- stock clips, used as they are
	chime = { "Sfx.Chime", nil, 1 }, -- the catch signal
	zoom = { "Sfx.Zoom", nil, 1 }, -- the beam rising, the orb leaving the hand
	whoosh = { "Sfx.Whoosh", nil, 1 }, -- the shockwave
	-- made for the game, over a stock clip until uploaded
	streak = { "Sfx.Return.Zip", "Sfx.Streak", 1 }, -- the orb dropping into the hand
	smack = { "Sfx.Return.Catch", "Sfx.Smack", 4.5 }, -- the orb landing in the glove
	charge = { "Sfx.Reveal.Charge", "Sfx.Charge", 1.9 }, -- the charge, sped up as it builds
	crack = { "Sfx.Reveal.Crack", "Sfx.Crack", 1.35 }, -- the crack
	ringPop = { "Sfx.Ring.Pop", "Sfx.Chime", 1 },
	buy = { "Sfx.Shop.Buy", "Sfx.Chime", 1 },
	-- made for the game, silent until uploaded
	contact = { "Sfx.Lob.Contact", nil, 6 },
	swing = { "Sfx.Lob.Whoosh", nil, 1 },
	boom = { "Sfx.Lob.Boom", nil, 1.7 },
	flight = { "Sfx.Orb.Flight", nil, 6 },
	land = { "Sfx.Orb.Land", nil, 1.2 },
	biome = { "Sfx.Biome.Cross", nil, 1 },
	catchAmbience = { "Sfx.Catch.Ambience", nil, 6 },
	catchFlash = { "Sfx.Catch.Flash", nil, 1 },
	revealPop = { "Sfx.Reveal.Pop", nil, 2.5 },
	revealSting = { "Sfx.Reveal.Sting", nil, 1 },
	place = { "Sfx.Home.Place", nil, 6 },
	cash = { "Sfx.Cash.Collect", nil, 1 },
	toast = { "Sfx.Ui.Toast", nil, 1 },
	open = { "Sfx.Ui.Open", nil, 1 },
	close = { "Sfx.Ui.Close", nil, 1 },
	click = { "Sfx.Ui.Click", nil, 1 },
	handsFull = { "Sfx.Hands.Full", nil, 6 },
}

-- The asset id a name plays right now, and its gain: its own sound once uploaded, else its
-- stock fallback, else "".
local function resolve(name: string): (string, number)
	local sound = SOUNDS[name]
	if sound == nil then
		return "", 1
	end
	if Assets.has(sound[1]) then
		return Assets.id(sound[1]), sound[3]
	end
	return if sound[2] then Assets.id(sound[2]) else "", 1
end

-- The asset id for a sound name ("" when it has none yet), for a Sound made elsewhere.
function Sfx.id(name: string): string
	return (resolve(name))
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

-- The player's sound level (Settings): 0 to 5 in the save, 4 by default; 1 here is that default.
local function level(): number
	local data = state and state.Get()
	local v = data and data.settings and data.settings.volume
	return if type(v) == "number" then math.clamp(v, 0, 5) / 4 else 1
end

local function make(name: string, volume: number?, speed: number?): Sound?
	local id, gain = resolve(name)
	if id == "" or muted() then
		return nil
	end
	local s = Instance.new("Sound")
	s.Name = "Sfx_" .. name
	s.SoundId = id
	s.Volume = math.min((volume or 0.6) * gain * level(), 10)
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
