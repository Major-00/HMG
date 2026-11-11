--!strict
-- CollectionController (Nov 10): the two menus about what you own.
--   * Creatures (the feather): every creature you have, at home or in your hands, best earner
--     first: its name, rarity, Cash a second and where it is, with Lock and Sell. Selling asks
--     once ("Sure?"); a locked creature can't be sold; Mythics are never sold. With a full
--     home, your lowest earners at home are marked, so the choice is obvious. Nothing is ever
--     sold for you.
--   * The Index (the book): a page per biome and a page of hidden creatures. A creature you've
--     revealed shows its name, in its own colours, with how many you've revealed; one you
--     haven't is "???" on its rarity's colour. Each card says whether its Golden is found. Each
--     page shows its count and the book its total. The Index never shrinks: selling keeps it.
--   * Ranks (a button on the Creatures menu): Most Creatures and Top Cash, the top five of each
--     and where you stand (GetRanks).
-- The first two open from the HUD's buttons. Visual only: the server sells, locks and ranks.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Biomes = require(Config:WaitForChild("Biomes"))
local Creatures = require(Config:WaitForChild("Creatures"))
local Formulas = require(Shared:WaitForChild("Formulas"))
local Rarities = require(Config:WaitForChild("Rarities"))
local Assets = require(Shared:WaitForChild("Assets"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Sfx = require(Modules:WaitForChild("Sfx"))
local Ui = require(Modules:WaitForChild("Ui"))

local HudController = require(script.Parent.HudController)
local StateController = require(script.Parent.StateController)
local TipsController = require(script.Parent.TipsController)

local _player = Players.LocalPlayer

local CollectionController = {}

local creaturesPanel: Ui.Panel
local creaturesList: ScrollingFrame
local creaturesCount: TextLabel
local indexPanel: Ui.Panel
local indexGrid: Frame
local indexCount: TextLabel
local indexTabs: { TextButton } = {}
local indexPage = 1 -- 1 to 6: a biome; 7: the hidden page
local armed: number? = nil -- the creature whose Sell asked "Sure?"
local ranksPanel: Ui.Panel
local ranksColumns: { [string]: { rows: { TextLabel }, mine: TextLabel } } = {}
local refreshRanks: () -> ()

local function rarityOf(rank: number): any
	return Rarities[math.clamp(rank, 1, #Rarities)]
end

local function scroller(parent: Instance): ScrollingFrame
	local list = Instance.new("ScrollingFrame")
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.ScrollBarThickness = 6
	list.ScrollBarImageColor3 = UiTheme.Color.TextDim
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Parent = parent
	return list
end

-- ---------------------------------------------------------------- Creatures

local refreshCreatures: () -> ()

local function sell(id: number)
	if armed ~= id then
		armed = id -- two taps: the first asks
		refreshCreatures()
		task.delay(3, function()
			if armed == id then
				armed = nil
				refreshCreatures()
			end
		end)
		return
	end
	armed = nil
	local ok, res = pcall(function()
		return Remotes.Function("SellCreature"):InvokeServer(id)
	end)
	if ok and type(res) == "table" and res.ok then
		Sfx.play("chime", 0.5, 1.2)
	end
end

local function pickUp(id: number)
	local ok, res = pcall(function()
		return Remotes.Function("PickUpCreature"):InvokeServer(id)
	end)
	if ok and type(res) == "table" and res.ok then
		Sfx.play("click", 0.5)
		Ui.toast("It's in your hand. Tap its slot to hold it")
	elseif ok and type(res) == "table" and res.err == "hands full" then
		Ui.toast("Your hands are full")
	end
end

local function lock(id: number, locked: boolean)
	pcall(function()
		return Remotes.Function("LockCreature"):InvokeServer(id, locked)
	end)
end

refreshCreatures = function()
	local data = StateController.Get()
	if data == nil or not creaturesPanel.IsOpen() then
		return
	end
	for _, child in creaturesList:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local list = table.clone(data.creatures)
	table.sort(list, function(a, b)
		local ca, cb = Formulas.creatureCash(a), Formulas.creatureCash(b)
		if ca ~= cb then
			return ca > cb
		end
		return a.id < b.id
	end)
	local atHome = 0
	for _, c in list do
		if c.x ~= nil then
			atHome += 1
		end
	end
	local slots = Formulas.homeSlots(data)
	creaturesCount.Text = `{atHome} / {slots} at home`
	-- with a full home, the lowest earners at home are the ones to think about
	local lowest: { [number]: boolean } = {}
	if atHome >= slots then
		local marked = 0
		for i = #list, 1, -1 do
			if list[i].x ~= nil and marked < 3 then
				lowest[list[i].id] = true
				marked += 1
			end
		end
	end
	for order, c in list do
		local r = rarityOf(c.rank)
		local tile = Ui.row(creaturesList, {
			LayoutOrder = order,
			Size = UDim2.new(1, 0, 0, 56),
		})
		local chip = Instance.new("Frame")
		-- the rarity (or gold) as one small mark, not a block
		chip.Position = UDim2.new(0, 16, 0.5, -7)
		chip.Size = UDim2.fromOffset(14, 14)
		chip.BackgroundColor3 = if c.golden then UiTheme.Color.Gold else r.color
		chip.BorderSizePixel = 0
		Ui.corner(chip, 7)
		chip.Parent = tile
		Ui.text(tile, UiTheme.Font.Title, {
			Position = UDim2.new(0, 42, 0, 9),
			Size = UDim2.new(1, -350, 0, 22),
			Text = Creatures.name(c.species, c.golden),
			TextTruncate = Enum.TextTruncate.AtEnd,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		local where = if c.x ~= nil then "at home" else "in your hands"
		local line = `{r.displayName}  ·  +${UiTheme.format(Formulas.creatureCash(c))} a second  ·  {where}`
		Ui.text(tile, UiTheme.Font.Body, {
			Position = UDim2.new(0, 42, 0, 33),
			Size = UDim2.new(1, -350, 0, 16),
			TextTruncate = Enum.TextTruncate.AtEnd,
			Text = if lowest[c.id] then line .. "  ·  lowest earner" else line,
			TextColor3 = if lowest[c.id] then UiTheme.Color.Text else UiTheme.Color.TextDim,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		local price = if c.locked then 0 else Formulas.sellPrice(c)
		local sellButton = Ui.button(tile, "", UiTheme.Color.NavyLight)
		sellButton.AnchorPoint = Vector2.new(1, 0.5)
		sellButton.Position = UDim2.new(1, -10, 0.5, 0)
		sellButton.Size = UDim2.fromOffset(108, 36)
		if price <= 0 then
			sellButton.Text = if c.locked then "Locked" else "Can't sell"
			sellButton.TextColor3 = UiTheme.Color.TextDim
			sellButton.Active = false
		elseif armed == c.id then
			sellButton.Text = "Sure?"
			Ui.paint(sellButton, UiTheme.Color.Close)
		else
			sellButton.Text = `Sell ${UiTheme.format(price)}`
			sellButton.TextColor3 = UiTheme.Color.Text
			Ui.paint(sellButton, UiTheme.Color.Yes)
		end
		if price > 0 then
			sellButton.Activated:Connect(function()
				sell(c.id)
			end)
		end
		-- the lock: a padlock on its own small button (gold and shut when locked, grey and open
		-- when not); the word until the pictures are uploaded
		local lockKey = if c.locked then "Ui.Icon.Lock" else "Ui.Icon.Unlock"
		local lockArt = Assets.has(lockKey)
		local lockWord = if c.locked then "Unlock" else "Lock"
		local lockButton = Ui.button(tile, if lockArt then "" else lockWord, if c.locked then UiTheme.Color.Gold else UiTheme.Color.NavyLight)
		lockButton.AnchorPoint = Vector2.new(1, 0.5)
		lockButton.Position = UDim2.new(1, -126, 0.5, 0)
		lockButton.Size = UDim2.fromOffset(if lockArt then 40 else 78, 36)
		if lockArt then
			local art = Instance.new("ImageLabel")
			art.BackgroundTransparency = 1
			art.Image = Assets.id(lockKey)
			art.ScaleType = Enum.ScaleType.Fit
			art.AnchorPoint = Vector2.new(0.5, 0.5)
			art.Position = UDim2.fromScale(0.5, 0.45)
			art.Size = UDim2.fromOffset(24, 24)
			art.Parent = lockButton
		end
		lockButton.Activated:Connect(function()
			task.spawn(lock, c.id, not c.locked)
		end)
		-- a creature at home can be picked up into a free hand (to move it, or to make room)
		if c.x ~= nil then
			local pickButton = Ui.button(tile, "Pick up", UiTheme.Color.Accent)
			pickButton.AnchorPoint = Vector2.new(1, 0.5)
			pickButton.Position = UDim2.new(1, if lockArt then -174 else -212, 0.5, 0)
			pickButton.Size = UDim2.fromOffset(88, 36)
			pickButton.Activated:Connect(function()
				task.spawn(pickUp, c.id)
			end)
		end
	end
end

local function buildCreatures()
	creaturesPanel = Ui.panel("CreaturesMenu", "Creatures")
	creaturesCount = Ui.text(creaturesPanel.body.Parent :: Instance, UiTheme.Font.Body, {
		Name = "Count",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -66, 0, 16),
		Size = UDim2.fromOffset(190, 26),
		TextColor3 = UiTheme.Color.TextDim,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	local ranksButton = Ui.button(creaturesPanel.body.Parent :: Instance, "Ranks", UiTheme.Color.NavyLight)
	ranksButton.AnchorPoint = Vector2.new(1, 0)
	ranksButton.Position = UDim2.new(1, -262, 0, 12)
	ranksButton.Size = UDim2.fromOffset(92, 34)
	ranksButton.Activated:Connect(function()
		creaturesPanel.Close()
		ranksPanel.Open()
		task.spawn(refreshRanks)
	end)
	creaturesList = scroller(creaturesPanel.body)
	creaturesList.Size = UDim2.fromScale(1, 1)
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 8)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = creaturesList
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 3), UDim.new(0, 3), UDim.new(0, 3)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = creaturesList
	creaturesPanel.Closed:Connect(function()
		armed = nil
	end)
end

-- ---------------------------------------------------------------- Ranks

refreshRanks = function()
	local ok, res = pcall(function()
		return Remotes.Function("GetRanks"):InvokeServer()
	end)
	if not ok or type(res) ~= "table" then
		return
	end
	for board, column in ranksColumns do
		local info = res[board]
		if type(info) ~= "table" then
			continue
		end
		for i, label in column.rows do
			local row = info.top[i]
			local value = if row then (if board == "cash" then `${UiTheme.format(row.value)}` else UiTheme.format(row.value)) else ""
			label.Text = if row then `{i}.  {row.name}   {value}` else (if i == 1 then "Be the first!" else "")
		end
		local own = if board == "cash" then `${UiTheme.format(info.value)}` else UiTheme.format(info.value)
		column.mine.Text = if info.rank then `You: #{info.rank}  ·  {own}` else `You: {own}  ·  not in the top {info.beyond} yet`
	end
end

local function buildRanks()
	ranksPanel = Ui.panel("RanksMenu", "Ranks")
	local titles = { { "creatures", "Most Creatures", UiTheme.Color.Text }, { "cash", "Top Cash", UiTheme.Color.Text } }
	for i, info in titles do
		local column = Ui.tile(ranksPanel.body, {
			Position = UDim2.new((i - 1) * 0.5, if i == 1 then 0 else 6, 0, 0),
			Size = UDim2.new(0.5, -6, 1, 0),
			BackgroundColor3 = UiTheme.Color.Row,
		})
		Ui.text(column, UiTheme.Font.Title, { Position = UDim2.fromScale(0.05, 0.05), Size = UDim2.fromScale(0.9, 0.1), Text = info[2], TextColor3 = info[3] })
		local rows = {}
		for r = 1, 5 do
			rows[r] = Ui.text(column, UiTheme.Font.Title, {
				Position = UDim2.fromScale(0.06, 0.2 + (r - 1) * 0.115),
				Size = UDim2.fromScale(0.88, 0.1),
				Text = "",
				TextXAlignment = Enum.TextXAlignment.Left,
			})
		end
		local mine = Ui.text(column, UiTheme.Font.Body, {
			Position = UDim2.fromScale(0.06, 0.82),
			Size = UDim2.fromScale(0.88, 0.12),
			Text = "",
			TextColor3 = UiTheme.Color.Accent,
		})
		ranksColumns[info[1]] = { rows = rows, mine = mine }
	end
end

-- ---------------------------------------------------------------- Index

local function pageCreatures(page: number): { Creatures.Creature }
	local list = {}
	for _, c in Creatures.list do
		if (page <= #Biomes[1] and c.biome == page) or (page > #Biomes[1] and c.hidden) then
			table.insert(list, c)
		end
	end
	return list
end

local function found(index: any, list: { Creatures.Creature }): number
	local n = 0
	for _, c in list do
		if (index[c.id] or 0) > 0 then
			n += 1
		end
	end
	return n
end

local function refreshIndex()
	local data = StateController.Get()
	if data == nil or not indexPanel.IsOpen() then
		return
	end
	local index = data.index or {}
	for i, tab in indexTabs do
		local on = i == indexPage
		Ui.paint(tab, if on then UiTheme.Color.Accent else UiTheme.Color.Row)
		tab.TextColor3 = if on then UiTheme.Color.Text else UiTheme.Color.TextDim
	end
	for _, child in indexGrid:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local list = pageCreatures(indexPage)
	local total = found(index, Creatures.list)
	indexCount.Text = `This page {found(index, list)} / {#list}   ·   Book {total} / {#Creatures.list}`
	for order, c in list do
		local r = rarityOf(c.rank)
		local seen = index[c.id] or 0
		-- A quiet card: the same dark tile for every creature. Its rarity is the thin rim and one
		-- word; a revealed creature adds two small swatches of its own colours. No colour blocks.
		local card = Ui.row(indexGrid, { LayoutOrder = order })
		local rim = card:FindFirstChildOfClass("UIStroke")
		if rim then
			rim.Color = r.color
			rim.Thickness = 2
			rim.Transparency = if seen > 0 then 0 else 0.55
		end
		if seen > 0 then
			for k, color in { c.color, c.tip } do
				local swatch = Instance.new("Frame")
				swatch.AnchorPoint = Vector2.new(1, 0)
				swatch.Position = UDim2.new(1, -10 - (k - 1) * 16, 0, 10)
				swatch.Size = UDim2.fromOffset(12, 12)
				swatch.BackgroundColor3 = color
				swatch.BorderSizePixel = 0
				Ui.corner(swatch, 6)
				swatch.Parent = card
			end
		end
		Ui.text(card, UiTheme.Font.Title, {
			Position = UDim2.fromScale(0.08, 0.2),
			Size = UDim2.fromScale(0.84, 0.26),
			Text = if seen > 0 then c.name else "???",
			TextColor3 = if seen > 0 then UiTheme.Color.Text else UiTheme.Color.TextDim,
		})
		Ui.text(card, UiTheme.Font.Body, {
			Position = UDim2.fromScale(0.08, 0.5),
			Size = UDim2.fromScale(0.84, 0.15),
			Text = if seen > 0 then `{r.displayName}  ·  x{seen}` else r.displayName,
			TextColor3 = r.color:Lerp(UiTheme.Color.TextDim, 0.35),
		})
		local hasGolden = (index[c.id .. ":golden"] or 0) > 0
		if c.rank < 6 and not c.hidden then -- Mythics and hidden creatures have no Golden
			Ui.text(card, UiTheme.Font.Body, {
				Position = UDim2.fromScale(0.08, 0.72),
				Size = UDim2.fromScale(0.84, 0.14),
				Text = if hasGolden then "Golden found" else "Golden: ???",
				TextColor3 = if hasGolden then UiTheme.Color.Gold else UiTheme.Color.TextDim,
			})
		end
	end
end

local function buildIndex()
	indexPanel = Ui.panel("IndexMenu", "Index")
	indexCount = Ui.text(indexPanel.body.Parent :: Instance, UiTheme.Font.Body, {
		Name = "Count",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -66, 0, 16),
		Size = UDim2.fromOffset(330, 26),
		TextColor3 = UiTheme.Color.TextDim,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	local tabs = Instance.new("Frame")
	tabs.Name = "Tabs"
	tabs.BackgroundTransparency = 1
	tabs.Size = UDim2.new(1, 0, 0, 34)
	tabs.Parent = indexPanel.body
	local row = Instance.new("UIListLayout")
	row.FillDirection = Enum.FillDirection.Horizontal
	row.Padding = UDim.new(0, 6)
	row.SortOrder = Enum.SortOrder.LayoutOrder
	row.Parent = tabs
	local names = {}
	for _, b in Biomes[1] do
		table.insert(names, b.displayName)
	end
	table.insert(names, "Hidden")
	for i, name in names do
		local tab = Ui.button(tabs, name, UiTheme.Color.Row)
		tab.LayoutOrder = i
		tab.Size = UDim2.new(1 / #names, -6, 1, 0)
		tab.Activated:Connect(function()
			indexPage = i
			refreshIndex()
		end)
		indexTabs[i] = tab
	end
	indexGrid = Instance.new("Frame")
	indexGrid.Name = "Cards"
	indexGrid.BackgroundTransparency = 1
	indexGrid.Position = UDim2.new(0, 0, 0, 44)
	indexGrid.Size = UDim2.new(1, 0, 1, -44)
	indexGrid.Parent = indexPanel.body
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.new(1 / 3, -8, 0.5, -8)
	grid.CellPadding = UDim2.fromOffset(10, 10)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = indexGrid
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingTop = UDim.new(0, 4), UDim.new(0, 4)
	pad.Parent = indexGrid
end

function CollectionController.Init() end

function CollectionController.Start()
	buildCreatures()
	buildIndex()
	buildRanks()
	HudController.CreaturesPressed:Connect(function()
		creaturesPanel.Open()
		refreshCreatures()
	end)
	HudController.IndexPressed:Connect(function()
		indexPanel.Open()
		refreshIndex()
		TipsController.Show("index")
	end)
	StateController.Changed:Connect(function(key)
		if key == "creatures" or key == "homeTier" then
			refreshCreatures()
		elseif key == "index" then
			refreshIndex()
		end
	end)
end

return CollectionController
