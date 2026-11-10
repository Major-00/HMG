--!strict
-- UiTheme: the UI's two voices of type, its colours by job, and the one number format
-- (Design, UI rules, Nov 9). Every screen reads these; none picks its own font or colour.
--   Kanit italic         anything that moves or counts: banners, Cash, Lob Power, Stardust,
--                        every number that pops up
--   M PLUS Rounded 1c    everything you read or press: names, titles, buttons, labels, tips
-- No stud texture on the UI. Cash is green, Lob Power sky blue, Stardust soft gold, strong gold
-- only for the orb and the big moments, red for Close and the new-item dot.

local UiTheme = {}

-- Both families are in Roblox's font library (checked in Studio, Nov 10: every weight below exists).
local KANIT = "rbxassetid://12187373592" -- Kanit
local ROUNDED = "rbxassetid://12188570269" -- M PLUS Rounded 1c

UiTheme.Font = {
	Banner = Font.new(KANIT, Enum.FontWeight.Heavy, Enum.FontStyle.Italic), -- Black Italic
	Number = Font.new(KANIT, Enum.FontWeight.ExtraBold, Enum.FontStyle.Italic),
	Title = Font.new(ROUNDED, Enum.FontWeight.Heavy), -- names, titles, buttons, labels
	Tip = Font.new(ROUNDED, Enum.FontWeight.ExtraBold), -- tips over the world
	Body = Font.new(ROUNDED, Enum.FontWeight.Bold), -- menu text
}

-- The quiet palette (Nov 10, after the first pass read as too bright and too mixed): the UI sits
-- back so the game leads. One deep navy family for every surface, off-white for everything read,
-- ONE accent (soft sky blue) for what's selected or switched on, and the job colours kept small:
-- on an icon, a dot or a price, never as a block of colour or a whole line of text.
UiTheme.Color = {
	-- surfaces
	Navy = Color3.fromRGB(17, 22, 40), -- menus, toasts, tips
	NavyLight = Color3.fromRGB(38, 47, 76), -- neutral buttons, tracks
	Row = Color3.fromRGB(26, 33, 56), -- a row or card on a menu
	RowHover = Color3.fromRGB(34, 43, 72),
	Rim = Color3.fromRGB(58, 70, 106), -- the thin edge of every tile
	-- type
	Text = Color3.fromRGB(234, 238, 247),
	TextDim = Color3.fromRGB(146, 158, 188),
	Stroke = Color3.fromRGB(10, 13, 26),
	-- the one accent
	Accent = Color3.fromRGB(104, 172, 236),
	-- colours by job, all softened
	Cash = Color3.fromRGB(118, 212, 152), -- mint
	CashMenu = Color3.fromRGB(118, 212, 152),
	Yes = Color3.fromRGB(62, 158, 96), -- buttons that say yes
	Power = Color3.fromRGB(104, 172, 236), -- the accent is Lob Power's colour
	Stardust = Color3.fromRGB(228, 204, 142),
	Gold = Color3.fromRGB(238, 190, 84), -- the orb and the big moments only
	Close = Color3.fromRGB(204, 84, 84), -- Close and the new-item dot
}

local SUFFIXES = { "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No" }

-- One number format everywhere: 950, 1.2K, 34.5K, 120K, 3.7M, 16M, 1.5B ... Three significant
-- figures at most, rounded down so a price is never shown as affordable when it isn't.
function UiTheme.format(value: number): string
	local n = math.floor(math.max(value, 0))
	if n < 1000 then
		return tostring(n)
	end
	local tier = math.min(math.floor(math.log10(n) / 3), #SUFFIXES)
	local scaled = n / 10 ^ (tier * 3)
	local text
	if scaled >= 100 then
		text = string.format("%d", math.floor(scaled))
	elseif scaled >= 10 then
		text = string.format("%.1f", math.floor(scaled * 10) / 10)
	else
		text = string.format("%.2f", math.floor(scaled * 100) / 100)
	end
	if text:find("%.") then
		text = text:gsub("0+$", ""):gsub("%.$", "")
	end
	return text .. SUFFIXES[tier]
end

return UiTheme
