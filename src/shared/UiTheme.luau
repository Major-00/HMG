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

-- The bold palette (Nov 10, W16, after the two reference games): near-black frames so the content
-- is the loud part, one coloured title bar per menu, saturated bubbly buttons, big white type with
-- a dark outline. Colour always means something: green buys, blue is an everyday action, red is
-- Close (and "Sure?"), a tile's colour is its rarity.
UiTheme.Color = {
	-- surfaces
	Navy = Color3.fromRGB(23, 27, 48), -- menus, toasts, tips, HUD tiles
	Well = Color3.fromRGB(14, 17, 34), -- the darker inset a menu's content sits in
	Ink = Color3.fromRGB(5, 7, 15), -- every outline
	NavyLight = Color3.fromRGB(64, 74, 118), -- neutral buttons, tracks
	Row = Color3.fromRGB(30, 36, 66), -- a row or card on a menu
	RowHover = Color3.fromRGB(39, 50, 94),
	Rim = Color3.fromRGB(58, 70, 106),
	-- type
	Text = Color3.fromRGB(255, 255, 255),
	TextDim = Color3.fromRGB(170, 182, 214),
	Stroke = Color3.fromRGB(5, 7, 15),
	-- everyday action (blue button) and what's selected
	Accent = Color3.fromRGB(46, 128, 244),
	-- colours by job
	Cash = Color3.fromRGB(109, 255, 106),
	CashMenu = Color3.fromRGB(109, 255, 106),
	Yes = Color3.fromRGB(58, 206, 38), -- buttons that say yes
	Power = Color3.fromRGB(111, 210, 255),
	Stardust = Color3.fromRGB(255, 217, 90),
	Gold = Color3.fromRGB(255, 196, 36), -- the orb and the big moments only
	Close = Color3.fromRGB(232, 48, 60), -- Close and the new-item dot
}

-- Each menu's title bar, left colour to right colour (by the name given to Ui.panel).
UiTheme.Bar = {
	Shop = { Color3.fromRGB(79, 227, 106), Color3.fromRGB(18, 165, 90) }, -- the Cash stall: green
	RobuxShop = { Color3.fromRGB(255, 182, 41), Color3.fromRGB(255, 122, 26) }, -- gold
	IndexMenu = { Color3.fromRGB(63, 208, 255), Color3.fromRGB(42, 108, 240) }, -- blue
	CreaturesMenu = { Color3.fromRGB(214, 92, 255), Color3.fromRGB(122, 59, 255) }, -- violet
	RanksMenu = { Color3.fromRGB(214, 92, 255), Color3.fromRGB(122, 59, 255) },
	Default = { Color3.fromRGB(143, 163, 200), Color3.fromRGB(85, 104, 143) }, -- slate (Settings)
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
