--!strict
-- CollectionController (Nov 10; new layouts the same day, W16): the two menus about what you own.
--   * My Creatures (the wing): a narrow panel docked at the right, so the lane stays in view.
--     Every creature you have, at home or in your hands, best earner first: a tile in its
--     rarity's colour, its name, its Cash a second, a padlock button, and Pick up over Sell.
--     Selling asks once ("Sure?"); a locked creature can't be sold; Mythics are never sold.
--     With a full home, your lowest earners at home are marked. Nothing is ever sold for you.
--   * The Index (the book): one scroll, biome by biome, then the hidden creatures. Each biome is
--     its name tile and all its creatures, five to a row, on tiles in their rarity's colour. The
--     whole roster shows from the start (Nov 12): one you haven't revealed is its own model
--     blacked out under a "?"; a revealed one is the model in colour with its name and how many
--     you've revealed, a gold star once you've owned its Golden, an ice-blue diamond for its
--     Diamond. Both menus show the real model (a ViewportFrame each, built once and kept). A bar under each biome counts it and ends in the reward for
--     finishing it (+5% Cash a second). The title bar counts the book. Selling keeps the Index.
--   * Ranks (a button under the creatures list): Most Creatures and Top Cash, the top five of
--     each and where you stand (GetRanks).
-- The first two open from the HUD's buttons. Visual only: the server sells, locks and ranks.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Biomes = require(Config:WaitForChild("Biomes"))
local Creatures = require(Config:WaitForChild("Creatures"))
local Formulas = require(Shared:WaitForChild("Formulas"))
local Fusing = require(Shared:WaitForChild("Fusing"))
local Rarities = require(Config:WaitForChild("Rarities"))
local Tuning = require(Config:WaitForChild("Tuning"))
local Assets = require(Shared:WaitForChild("Assets"))
local CreatureLook = require(Shared:WaitForChild("CreatureLook"))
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
local indexList: ScrollingFrame
local indexCount: TextLabel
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
	Ui.scrollbar(list)
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Parent = parent
	return list
end

-- A tile in a rarity's colour (light at the top, deep at the bottom, dark outline): what a
-- creature sits on in both menus.
local function rarityTile(parent: Instance, color: Color3): Frame
	local t = Instance.new("Frame")
	t.BackgroundColor3 = color
	t.BorderSizePixel = 0
	Ui.corner(t, 10)
	Ui.stroke(t, UiTheme.Color.Ink, 2.5)
	local shade = Instance.new("UIGradient")
	shade.Rotation = 90
	shade.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 150, 165))
	shade.Parent = t
	Ui.rim(t, 10)
	t.Parent = parent
	return t
end

-- A creature's picture: its real model in a ViewportFrame, seen from a little to its side and
-- above, framed to fit whatever its shape. Building one clones a model, so each is built once
-- and kept (the Index keeps one per creature, the Creatures menu one per creature you own) and
-- moved from tile to tile when a menu is redrawn.
local VIEW_FROM = Vector3.new(0.75, 0.5, -0.6).Unit -- the model faces -Z
local VIEW_FOV = 20
local VIEW_FILL = 0.74 -- under 1: no creature fills the corners of its box, so this fills the tile better

local function picture(c: Creatures.Creature, golden: boolean?, diamond: boolean?): ViewportFrame
	local view = Instance.new("ViewportFrame")
	view.Name = "Picture"
	view.BackgroundTransparency = 1
	view.Ambient = Color3.fromRGB(200, 200, 210)
	view.LightColor = Color3.new(1, 1, 1)
	view.LightDirection = Vector3.new(-0.4, -1, 0.6)
	local model = CreatureLook.build(c.id, golden, diamond)
	model.Parent = view
	local at, size = model:GetBoundingBox()
	local look = CFrame.lookAt(at.Position + VIEW_FROM, at.Position)
	-- how far its box reaches across, up and towards the camera, so every shape fills the tile
	local across, up, deep = 0, 0, 0
	for _, axis in { at.XVector * size.X, at.YVector * size.Y, at.ZVector * size.Z } do
		across += math.abs(axis:Dot(look.RightVector)) / 2
		up += math.abs(axis:Dot(look.UpVector)) / 2
		deep += math.abs(axis:Dot(look.LookVector)) / 2
	end
	local camera = Instance.new("Camera")
	camera.FieldOfView = VIEW_FOV
	local back = math.max(across, up) * VIEW_FILL / math.tan(math.rad(VIEW_FOV / 2)) + deep
	camera.CFrame = CFrame.lookAt(at.Position + VIEW_FROM * back, at.Position)
	camera.Parent = view
	view.CurrentCamera = camera
	return view
end

-- Blacked out (a creature not revealed yet: its shape and nothing else) or in colour.
local function blackOut(view: ViewportFrame, on: boolean)
	view.ImageColor3 = if on then Color3.new(0, 0, 0) else Color3.new(1, 1, 1)
	view.ImageTransparency = if on then 0.2 else 0
end

local function place(view: ViewportFrame, parent: Instance, at: UDim2, size: UDim2)
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.Position = at
	view.Size = size
	view.Parent = parent
end

local ownedPictures: { [string]: ViewportFrame } = {} -- Creatures menu: by creature id and layer
local indexPictures: { [string]: ViewportFrame } = {} -- Index: by species
local indexDraw = 0 -- counts Index redraws, so a redraw drops the pictures still waiting from the last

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
	for _, view in ownedPictures do
		view.Parent = nil -- the pictures outlive their tiles
	end
	for _, child in creaturesList:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local used: { [string]: boolean } = {}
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
	creaturesCount.Text = `{atHome} / {slots}`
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
	-- "3/3" on any creature you have three of that would fuse (same species and layer, unlocked)
	local three: { [string]: { any } } = {}
	for _, c in list do
		local k = c.species .. (if c.diamond then ":d" elseif c.golden then ":g" else "")
		three[k] = three[k] or {}
		if not c.locked then
			table.insert(three[k], c)
		end
	end
	for order, c in list do
		local r = rarityOf(c.rank)
		local species = Creatures.byId[c.species]
		local k = c.species .. (if c.diamond then ":d" elseif c.golden then ":g" else "")
		local group = three[k]
		local tile = Ui.row(creaturesList, {
			LayoutOrder = order,
			Size = UDim2.new(1, 0, 0, 68),
		})
		local face = rarityTile(tile, if c.diamond then Color3.fromRGB(150, 220, 255) elseif c.golden then UiTheme.Color.Gold else r.color)
		face.Position = UDim2.fromOffset(8, 8)
		face.Size = UDim2.fromOffset(52, 52)
		if species then
			local key = `{c.id}{if c.diamond then ":d" elseif c.golden then ":g" else ""}`
			local view = ownedPictures[key]
			if view == nil then
				view = picture(species, c.golden, c.diamond)
				ownedPictures[key] = view
			end
			used[key] = true
			place(view, face, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.96, 0.96))
		end
		if group and #group >= 3 and not c.locked and Fusing.plan({ group[1], group[2], group[3] }) then
			Ui.text(face, UiTheme.Font.Number, {
				AnchorPoint = Vector2.new(1, 1),
				Position = UDim2.new(1, -2, 1, -1),
				Size = UDim2.fromOffset(30, 14),
				Text = "3/3",
				TextColor3 = UiTheme.Color.Gold,
				TextXAlignment = Enum.TextXAlignment.Right,
			}, true)
		end
		Ui.text(tile, UiTheme.Font.Title, {
			Position = UDim2.new(0, 68, 0, 12),
			Size = UDim2.new(1, -68 - 158, 0, 22),
			Text = Creatures.name(c.species, c.golden, c.diamond),
			TextTruncate = Enum.TextTruncate.AtEnd,
			TextXAlignment = Enum.TextXAlignment.Left,
		}, true)
		local line = `${UiTheme.format(Formulas.creatureCash(c))} a second`
		Ui.text(tile, UiTheme.Font.Body, {
			Position = UDim2.new(0, 68, 0, 38),
			Size = UDim2.new(1, -68 - 158, 0, 17),
			TextTruncate = Enum.TextTruncate.AtEnd,
			Text = if lowest[c.id] then line .. " · lowest" else line,
			TextColor3 = UiTheme.Color.Cash,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		-- Pick up over Sell, at the right
		local price = if c.locked then 0 else Formulas.sellPrice(c)
		local sellButton = Ui.button(tile, "", UiTheme.Color.NavyLight)
		sellButton.AnchorPoint = Vector2.new(1, 0)
		sellButton.Position = UDim2.new(1, -8, 0, 36)
		sellButton.Size = UDim2.fromOffset(100, 26)
		if price <= 0 then
			sellButton.Text = if c.locked then "Locked" else "Can't sell"
			sellButton.TextColor3 = UiTheme.Color.TextDim
			sellButton.Active = false
		elseif armed == c.id then
			sellButton.Text = "Sure?"
			Ui.paint(sellButton, UiTheme.Color.Close)
		else
			sellButton.Text = `Sell ${UiTheme.format(price)}`
			Ui.paint(sellButton, UiTheme.Color.Yes)
		end
		if price > 0 then
			sellButton.Activated:Connect(function()
				sell(c.id)
			end)
		end
		if c.x ~= nil then
			-- a creature at home can be picked up into a free hand (to move it, or to make room)
			local pickButton = Ui.button(tile, "Pick up", UiTheme.Color.Accent)
			pickButton.AnchorPoint = Vector2.new(1, 0)
			pickButton.Position = UDim2.new(1, -8, 0, 6)
			pickButton.Size = UDim2.fromOffset(100, 26)
			pickButton.Activated:Connect(function()
				task.spawn(pickUp, c.id)
			end)
		else
			Ui.text(tile, UiTheme.Font.Body, {
				AnchorPoint = Vector2.new(1, 0),
				Position = UDim2.new(1, -8, 0, 10),
				Size = UDim2.fromOffset(100, 18),
				Text = "In your hand",
				TextColor3 = UiTheme.Color.TextDim,
			})
		end
		-- the lock: a padlock on its own small button (gold and shut when locked, grey and open
		-- when not); the word until the pictures are uploaded
		local lockKey = if c.locked then "Ui.Icon.Lock" else "Ui.Icon.Unlock"
		local lockArt = Assets.has(lockKey)
		local lockButton = Ui.button(tile, if lockArt then "" else (if c.locked then "Unlock" else "Lock"), UiTheme.Color.NavyLight)
		lockButton.AnchorPoint = Vector2.new(1, 0.5)
		lockButton.Position = UDim2.new(1, -116, 0.5, 0)
		lockButton.Size = UDim2.fromOffset(38, 40)
		if c.locked then
			(lockButton:FindFirstChild("Edge") :: UIStroke).Color = UiTheme.Color.Gold
		end
		if lockArt then
			-- the padlock is the picture here, so the key under it stays plain: no shine across it
			local face = lockButton:FindFirstChild("Face")
			local streak = face and face:FindFirstChild("Streak")
			if streak and streak:IsA("GuiObject") then
				streak.Visible = false
			end
			Ui.icon(face or lockButton, Assets.id(lockKey), {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5),
				Size = UDim2.fromOffset(25, 27),
			})
		end
		lockButton.Activated:Connect(function()
			task.spawn(lock, c.id, not c.locked)
		end)
	end
	-- pictures of creatures that are gone (sold, fused) go too
	for key, view in ownedPictures do
		if not used[key] then
			ownedPictures[key] = nil
			view:Destroy()
		end
	end
end

local function buildCreatures()
	creaturesPanel = Ui.panel("CreaturesMenu", "My Creatures", { dock = true })
	-- how many are at home, on a dark chip in the title bar
	local chip = Ui.tile(creaturesPanel.body.Parent :: Instance, {
		Name = "CountChip",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -54, 0, 11),
		Size = UDim2.fromOffset(78, 28),
	})
	local chipEdge = chip:FindFirstChildOfClass("UIStroke") :: UIStroke
	chipEdge.Thickness = 2
	creaturesCount = Ui.text(chip, UiTheme.Font.Number, {
		Name = "Count",
		Position = UDim2.fromOffset(4, 4),
		Size = UDim2.new(1, -8, 1, -8),
	})
	creaturesList = scroller(creaturesPanel.body)
	creaturesList.Size = UDim2.new(1, 0, 1, -46)
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 7)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = creaturesList
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 8), UDim.new(0, 6), UDim.new(0, 6) -- room for what pops under the pointer
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = creaturesList
	local ranksButton = Ui.button(creaturesPanel.body, "Ranks", UiTheme.Color.Accent)
	ranksButton.AnchorPoint = Vector2.new(0, 1)
	ranksButton.Position = UDim2.fromScale(0, 1)
	ranksButton.Size = UDim2.new(1, 0, 0, 38)
	ranksButton.Activated:Connect(function()
		creaturesPanel.Close()
		ranksPanel.Open()
		task.spawn(refreshRanks)
	end)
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
		if (page <= #Biomes[1] and c.biome == page and not c.hidden) or (page > #Biomes[1] and c.hidden) then
			table.insert(list, c)
		end
	end
	table.sort(list, function(a, b)
		return a.rank < b.rank
	end)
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

-- Each biome's name tile, light to deep (after the map's own colours); the last is the hidden page.
local PLACE = {
	{ Color3.fromRGB(156, 245, 120), Color3.fromRGB(47, 174, 58) }, -- Meadow
	{ Color3.fromRGB(212, 240, 255), Color3.fromRGB(106, 174, 230) }, -- Windy Highlands
	{ Color3.fromRGB(244, 252, 255), Color3.fromRGB(140, 196, 232) }, -- Tundra
	{ Color3.fromRGB(120, 220, 150), Color3.fromRGB(28, 120, 84) }, -- Jungle Ruins
	{ Color3.fromRGB(255, 170, 150), Color3.fromRGB(230, 84, 110) }, -- Coral Reef
	{ Color3.fromRGB(255, 214, 140), Color3.fromRGB(214, 120, 48) }, -- Geyser Flats
	{ Color3.fromRGB(150, 130, 220), Color3.fromRGB(64, 48, 130) }, -- hidden
}
local TILE_H, BAR_H, PLACE_W = 92, 24, 104
local PER_ROW = 5 -- tiles across: a biome's ten creatures take two rows, big enough to read on a phone
local PICTURE_AT, PICTURE_SIZE = UDim2.new(0.5, 0, 0.5, 9), UDim2.new(1, -6, 1, -24)
local PICTURES_A_FRAME = 2 -- models built per frame the first time the Index opens, so it never stalls

local function refreshIndex()
	local data = StateController.Get()
	if data == nil or not indexPanel.IsOpen() then
		return
	end
	local index = data.index or {}
	indexDraw += 1
	local draw = indexDraw
	local waiting: { { c: Creatures.Creature, tile: Frame, seen: boolean } } = {}
	for _, view in indexPictures do
		view.Parent = nil -- the pictures outlive their tiles
	end
	for _, child in indexList:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	local total = found(index, Creatures.list)
	local done = Formulas.pagesDone(data)
	local bonus = math.floor(Tuning.Index.PAGE_BONUS * 100 + 0.5)
	indexCount.Text = if done > 0 then `Found {total} / {#Creatures.list}  ·  +{bonus * done}% Cash` else `Found {total} / {#Creatures.list}`
	local biomes = #Biomes[1]
	for page = 1, biomes + 1 do
		local list = pageCreatures(page)
		if #list == 0 then
			continue
		end
		local hidden = page > biomes
		local have = found(index, list)
		local block = Instance.new("Frame")
		block.Name = if hidden then "Hidden" else Biomes[1][page].id
		block.LayoutOrder = page
		block.BackgroundTransparency = 1
		local rows = math.ceil(#list / PER_ROW)
		local tilesH = rows * TILE_H + (rows - 1) * 6
		block.Size = UDim2.new(1, 0, 0, tilesH + 6 + BAR_H)
		block.Parent = indexList

		-- the biome's own tile: its emoji and its name
		local colors = PLACE[math.min(page, #PLACE)]
		local place = rarityTile(block, Color3.new(1, 1, 1))
		place.Size = UDim2.new(0, PLACE_W, 1, 0)
		local grad = place:FindFirstChildOfClass("UIGradient") :: UIGradient
		grad.Color = ColorSequence.new(colors[1], colors[2])
		-- its little island picture (its emoji until that's uploaded; "?" for the hidden page)
		local artKey = "Ui.Biome." .. (if hidden then "hidden" else Biomes[1][page].id)
		if Assets.has(artKey) then
			Ui.icon(place, Assets.id(artKey), {
				AnchorPoint = Vector2.new(0.5, 0),
				Position = UDim2.new(0.5, 0, 0, 4),
				Size = UDim2.new(0.92, 0, 0.6, 0),
			})
		else
			Ui.text(place, UiTheme.Font.Title, {
				Position = UDim2.fromScale(0.1, 0.1),
				Size = UDim2.fromScale(0.8, 0.44),
				Text = if hidden then "?" else Biomes[1][page].emoji,
			}, hidden)
		end
		Ui.text(place, UiTheme.Font.Title, {
			Position = UDim2.fromScale(0.06, 0.62),
			Size = UDim2.fromScale(0.88, 0.32),
			Text = if hidden then "Hidden" else Biomes[1][page].displayName,
			TextWrapped = true,
		}, true)

		-- its creatures, lowest rarity first
		local tiles = Instance.new("Frame")
		tiles.BackgroundTransparency = 1
		tiles.Position = UDim2.fromOffset(PLACE_W + 8, 0)
		tiles.Size = UDim2.new(1, -(PLACE_W + 8), 0, tilesH)
		tiles.Parent = block
		for i, c in list do
			local r = rarityOf(c.rank)
			local seen = index[c.id] or 0
			local tile = rarityTile(tiles, r.color)
			tile.Position = UDim2.new(((i - 1) % PER_ROW) / PER_ROW, 0, 0, math.floor((i - 1) / PER_ROW) * (TILE_H + 6))
			tile.Size = UDim2.new(1 / PER_ROW, -6, 0, TILE_H)
			Ui.pop(tile, 1.05)
			Ui.text(tile, UiTheme.Font.Title, {
				Position = UDim2.new(0, 3, 0, 5),
				Size = UDim2.new(1, -6, 0, 17),
				Text = if seen > 0 then c.name else "?",
			}, true)
			-- its own model: in colour once revealed, blacked out until then
			local view = indexPictures[c.id]
			if view then
				blackOut(view, seen == 0)
				place(view, tile, PICTURE_AT, PICTURE_SIZE)
			else
				table.insert(waiting, { c = c, tile = tile, seen = seen > 0 })
			end
			if seen > 0 then
				Ui.text(tile, UiTheme.Font.Number, {
					AnchorPoint = Vector2.new(1, 1),
					Position = UDim2.new(1, -5, 1, -4),
					Size = UDim2.fromOffset(34, 15),
					Text = `x{seen}`,
					TextXAlignment = Enum.TextXAlignment.Right,
				}, true)
				if (index[c.id .. ":golden"] or 0) > 0 then
					Ui.text(tile, UiTheme.Font.Title, {
						AnchorPoint = Vector2.new(0, 1),
						Position = UDim2.new(0, 5, 1, -3),
						Size = UDim2.fromOffset(18, 18),
						Text = "★",
						TextColor3 = UiTheme.Color.Gold,
					}, true)
				end
				-- a Diamond owned: an ice-blue diamond beside the star
				if (index[c.id .. ":diamond"] or 0) > 0 then
					Ui.text(tile, UiTheme.Font.Title, {
						AnchorPoint = Vector2.new(0, 1),
						Position = UDim2.new(0, 23, 1, -3),
						Size = UDim2.fromOffset(18, 18),
						Text = "◆",
						TextColor3 = Color3.fromRGB(150, 220, 255),
					}, true)
				end
			end
		end

		-- the biome's bar: how many found, ending in the reward for finishing it
		local bar = Instance.new("Frame")
		bar.Name = "Bar"
		bar.Position = UDim2.new(0, PLACE_W + 8, 0, tilesH + 6)
		bar.Size = UDim2.new(1, -(PLACE_W + 14), 0, BAR_H)
		bar.BackgroundColor3 = UiTheme.Color.Ink
		bar.BorderSizePixel = 0
		Ui.corner(bar, 8)
		Ui.stroke(bar, UiTheme.Color.Ink, 2)
		bar.Parent = block
		if have > 0 then
			local fill = Instance.new("Frame")
			fill.Size = UDim2.fromScale(have / #list, 1)
			fill.BackgroundColor3 = UiTheme.Color.Yes
			fill.BorderSizePixel = 0
			Ui.corner(fill, 8)
			fill.Parent = bar
			Ui.bubble(fill, 8)
		end
		Ui.text(bar, UiTheme.Font.Number, {
			Position = UDim2.fromOffset(0, 3),
			Size = UDim2.new(1, 0, 1, -6),
			Text = `{have} / {#list}`,
		}, true)
		if not hidden then
			Ui.text(bar, UiTheme.Font.Title, {
				AnchorPoint = Vector2.new(1, 0),
				Position = UDim2.new(1, -8, 0, 4),
				Size = UDim2.new(0, 110, 1, -8),
				Text = if have >= #list then `+{bonus}% Cash ✓` else `+{bonus}% Cash`,
				TextColor3 = if have >= #list then UiTheme.Color.Gold else UiTheme.Color.Cash,
				TextXAlignment = Enum.TextXAlignment.Right,
			}, true)
		end
	end
	-- the pictures not built yet: a few a frame, top of the book first; a newer redraw takes over
	if #waiting > 0 then
		task.spawn(function()
			for i, job in waiting do
				if draw ~= indexDraw then
					return
				end
				local view = indexPictures[job.c.id]
				if view == nil then
					view = picture(job.c)
					indexPictures[job.c.id] = view
				end
				blackOut(view, not job.seen)
				if job.tile.Parent then
					place(view, job.tile, PICTURE_AT, PICTURE_SIZE)
				end
				if i % PICTURES_A_FRAME == 0 then
					task.wait()
				end
			end
		end)
	end
end

local function buildIndex()
	indexPanel = Ui.panel("IndexMenu", "Index")
	indexCount = Ui.text(indexPanel.body.Parent :: Instance, UiTheme.Font.Number, {
		Name = "Count",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -58, 0, 14),
		Size = UDim2.fromOffset(330, 24),
		TextXAlignment = Enum.TextXAlignment.Right,
	}, true)
	indexList = scroller(indexPanel.body)
	indexList.Size = UDim2.fromScale(1, 1)
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 12)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = indexList
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 8), UDim.new(0, 6), UDim.new(0, 6) -- room for what pops under the pointer
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = indexList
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
