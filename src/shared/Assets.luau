--!strict
-- Assets: every uploaded asset the game uses, by key, in one place. The developer uploads each
-- file to the team's Roblox group and writes its id here (loop/IMPORT_QUEUE.md lists them).
-- An id of 0 means "not uploaded yet", and the game must run with every id at 0: a sound stays
-- silent, an image stays empty, a sky stays the default. Nothing ever waits on an upload.
--   Assets.id("Sfx.Chime")   -> "rbxassetid://9116394545", or "" while the id is 0
--   Assets.has("Sfx.Chime")  -> false while the id is 0

local Assets = {}

local IDS: { [string]: number } = {
	-- Sound (client/Modules/Sfx). Stock Roblox sounds until the sound pass replaces them.
	["Sfx.Chime"] = 9116394545, -- a bright two-note sparkle
	["Sfx.Zoom"] = 9125648149, -- a shimmer
	["Sfx.Streak"] = 9120704978, -- the orb streaking home
	["Sfx.Smack"] = 9113574998, -- a soft catch
	["Sfx.Charge"] = 9116395424, -- a rising shimmer, looped
	["Sfx.Crack"] = 9116395089, -- a short bright hit
	["Sfx.Whoosh"] = 9126228631, -- a magical release

	-- HUD art
	["Ui.Button.Index"] = 135272662806870, -- the book
	["Ui.Button.Creatures"] = 120374136506592, -- the feather
	["Ui.Button.Shop"] = 0, -- the red basket
	["Ui.Icon.Power"] = 0,
	["Ui.Icon.Stardust"] = 0, -- one soft gold star with two small ones
	["Ui.Icon.Cash"] = 0,
}

function Assets.has(key: string): boolean
	local id = IDS[key]
	if id == nil then
		warn(`[Assets] unknown key "{key}"`)
		return false
	end
	return id ~= 0
end

function Assets.id(key: string): string
	return if Assets.has(key) then `rbxassetid://{IDS[key]}` else ""
end

return Assets
