--!strict
-- UiTheme: the UI's two voices of type, its colours by job, and the one number format
-- (Design, UI rules, Nov 9). Every screen reads these; none picks its own font or colour.
--   Kanit italic         anything that moves or counts: banners, Cash, Lob Power, Stardust,
--                        every number that pops up
--   M PLUS Rounded 1c    everything you read or press: names, titles, buttons, labels, tips
-- No stud texture on the UI. Cash is green (mint over the world, deep green in menus), Lob Power
-- sky blue, Stardust soft gold, strong gold only for the orb and the big moments, red for Close
-- and the new-item dot.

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

UiTheme.Color = {
	Cash = Color3.fromRGB(110, 240, 160), -- mint, over the world
	CashMenu = Color3.fromRGB(24, 150, 84), -- deep green, inside menus
	Yes = Color3.fromRGB(76, 196, 72), -- buttons that say yes
	Power = Color3.fromRGB(80, 170, 255),
	Stardust = Color3.fromRGB(255, 226, 150),
	Gold = Color3.fromRGB(255, 196, 40), -- the orb and the big moments only
	Close = Color3.fromRGB(232, 64, 64), -- Close and the new-item dot
	Navy = Color3.fromRGB(22, 30, 60), -- the tile behind every icon, and menus
	NavyLight = Color3.fromRGB(40, 52, 96),
	Text = Color3.fromRGB(255, 255, 255),
	TextDim = Color3.fromRGB(190, 200, 224),
	Stroke = Color3.fromRGB(14, 18, 38),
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
