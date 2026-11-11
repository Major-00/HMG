--!strict
-- RobuxShopController (Nov 10; tabs Nov 11, LOOP.md section 8): the Shop menu the HUD's Shop
-- button opens. Robux and (later) Stardust; the Cash shop (launchers and orbs) is at the blue
-- stall (ShopController). Five tabs, left to right: Featured, Limited Pets, Trails, Packs,
-- Passes (Config/Products). A tab is a scroll of headed shelves; each item is a card in its
-- shelf's colour with its picture, its name, its buy button and a Gift button.
-- Nothing can be bought or gifted yet: every product id is 0, so every card reads "Coming
-- soon" and its buttons do nothing. No price is shown: prices will be read from Roblox once the
-- products exist. Buying itself (the prompt, the server's receipt and what it grants) comes
-- with M4; until the server can grant a purchase, this menu must never open a purchase prompt.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Assets = require(Shared:WaitForChild("Assets"))
local Products = require(Config:WaitForChild("Products"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Ui = require(Modules:WaitForChild("Ui"))

local HudController = require(script.Parent.HudController)

local RobuxShopController = {}

-- a shelf's card colour, light to deep
local CARD = {
	pass = { Color3.fromRGB(108, 196, 255), Color3.fromRGB(42, 90, 230) },
	cash = { Color3.fromRGB(125, 255, 122), Color3.fromRGB(31, 174, 60) },
	stardust = { Color3.fromRGB(255, 232, 115), Color3.fromRGB(240, 138, 18) },
	boost = { Color3.fromRGB(201, 139, 255), Color3.fromRGB(106, 43, 224) },
	featured = { Color3.fromRGB(255, 150, 220), Color3.fromRGB(190, 60, 200) },
}
local CARD_H = 136
local TAB_H = 36

local panel: Ui.Panel
local list: ScrollingFrame
local tabButtons: { TextButton } = {}
local current = 1

local function header(parent: Instance, order: number, title: string)
	local row = Instance.new("Frame")
	row.Name = title
	row.LayoutOrder = order
	row.BackgroundTransparency = 1
	row.Size = UDim2.new(1, 0, 0, 28)
	row.Parent = parent
	local line = Instance.new("Frame")
	line.AnchorPoint = Vector2.new(0, 0.5)
	line.Position = UDim2.fromScale(0, 0.5)
	line.Size = UDim2.new(1, 0, 0, 2)
	line.BackgroundColor3 = UiTheme.Color.Rim
	line.BorderSizePixel = 0
	line.Parent = row
	local chip = Ui.tile(row, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(150, 26),
		BackgroundColor3 = UiTheme.Color.Row,
	})
	local edge = chip:FindFirstChildOfClass("UIStroke") :: UIStroke
	edge.Thickness = 2
	Ui.text(chip, UiTheme.Font.Title, {
		Position = UDim2.fromOffset(6, 4),
		Size = UDim2.new(1, -12, 1, -8),
		Text = title,
	}, true)
end

local function card(parent: Instance, shelf: Products.Shelf, item: Products.Product, i: number, n: number)
	local colors = CARD[shelf.kind]
	local c = Instance.new("Frame")
	c.Name = item.key
	c.Position = UDim2.new((i - 1) / n, 0, 0, 0)
	c.Size = UDim2.new(1 / n, -8, 1, 0)
	c.BackgroundColor3 = Color3.new(1, 1, 1)
	c.BorderSizePixel = 0
	Ui.corner(c, 12)
	Ui.stroke(c, UiTheme.Color.Ink, 2.5)
	local shade = Instance.new("UIGradient")
	shade.Rotation = 90
	shade.Color = ColorSequence.new(colors[1], colors[2])
	shade.Parent = c
	Ui.rim(c, 12)
	c.Parent = parent
	Ui.pop(c, 1.03)
	if item.art and Assets.has(item.art) then
		Ui.icon(c, Assets.id(item.art), {
			AnchorPoint = Vector2.new(0.5, 0),
			-- under the value tag when the card has one
			Position = UDim2.new(0.5, 0, 0, if item.tag then 25 else 12),
			Size = UDim2.new(0.8, 0, 0, if item.tag then 44 else 56),
		})
	end
	if item.tag then
		local tag = Ui.tile(c, {
			AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.new(0.5, 0, 0, 4),
			Size = UDim2.new(0.8, 0, 0, 18),
			BackgroundColor3 = Color3.fromRGB(255, 110, 70),
		})
		local edge = tag:FindFirstChildOfClass("UIStroke") :: UIStroke
		edge.Thickness = 2
		Ui.text(tag, UiTheme.Font.Title, {
			Position = UDim2.fromOffset(4, 2),
			Size = UDim2.new(1, -8, 1, -4),
			Text = item.tag,
		}, true)
	end
	Ui.text(c, UiTheme.Font.Title, {
		Position = UDim2.new(0, 6, 0, 70),
		Size = UDim2.new(1, -12, 0, 20),
		Text = item.name,
	}, true)
	-- no product yet: the buttons say so and do nothing (see the note at the top)
	local buy = Ui.button(c, "Coming soon", UiTheme.Color.NavyLight)
	buy.Name = "Buy"
	buy.AnchorPoint = Vector2.new(0, 1)
	buy.Position = UDim2.new(0, 8, 1, -8)
	buy.Size = UDim2.new(1, -16 - 54, 0, 30) -- a gap before Gift
	buy.TextColor3 = UiTheme.Color.TextDim
	buy.Active = false
	local gift = Ui.button(c, "Gift", UiTheme.Color.NavyLight)
	gift.Name = "Gift"
	gift.AnchorPoint = Vector2.new(1, 1)
	gift.Position = UDim2.new(1, -8, 1, -8)
	gift.Size = UDim2.fromOffset(46, 30)
	gift.TextColor3 = UiTheme.Color.TextDim
	gift.Active = false
end

-- Fills the list with one tab's shelves (or its note while it has nothing to list).
local function show(index: number)
	current = index
	for i, tab in tabButtons do
		Ui.paint(tab, if i == index then UiTheme.Color.Gold else UiTheme.Color.NavyLight)
	end
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
	list.CanvasPosition = Vector2.zero
	local tab = Products[index]
	for s, shelf in tab.shelves do
		header(list, s * 2 - 1, shelf.title)
		local row = Instance.new("Frame")
		row.Name = shelf.title .. "Cards"
		row.LayoutOrder = s * 2
		row.BackgroundTransparency = 1
		row.Size = UDim2.new(1, 8, 0, CARD_H)
		row.Parent = list
		-- a short shelf keeps its cards card-sized instead of stretching them across the menu
		local columns = math.max(#shelf.items, 3)
		for i, item in shelf.items do
			card(row, shelf, item, i, columns)
		end
	end
	if tab.note then
		Ui.text(list, UiTheme.Font.Title, {
			Name = "Note",
			LayoutOrder = 99,
			Size = UDim2.new(1, 0, 0, 60),
			Text = tab.note,
			TextColor3 = UiTheme.Color.TextDim,
			TextScaled = false,
			TextSize = 20,
			TextWrapped = true,
		})
	end
end

local function build()
	panel = Ui.panel("RobuxShop", "Shop")
	-- the tabs, left to right
	local tabs = Instance.new("Frame")
	tabs.Name = "Tabs"
	tabs.BackgroundTransparency = 1
	tabs.Position = UDim2.fromOffset(6, 2)
	tabs.Size = UDim2.new(1, -12, 0, TAB_H)
	tabs.Parent = panel.body
	for i, tab in Products do
		local b = Ui.button(tabs, tab.title, UiTheme.Color.NavyLight)
		b.Name = tab.title
		b.Position = UDim2.fromScale((i - 1) / #Products, 0)
		b.Size = UDim2.new(1 / #Products, -6, 1, -4)
		b.Activated:Connect(function()
			show(i)
		end)
		tabButtons[i] = b
	end
	list = Instance.new("ScrollingFrame")
	list.Name = "Shelves"
	list.Position = UDim2.fromOffset(0, TAB_H + 8)
	list.Size = UDim2.new(1, 0, 1, -(TAB_H + 8))
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	Ui.scrollbar(list)
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Parent = panel.body
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 10)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 8), UDim.new(0, 6), UDim.new(0, 6) -- room for what pops under the pointer
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = list
	show(current)
end

function RobuxShopController.Init() end

function RobuxShopController.Start()
	build()
	HudController.ShopPressed:Connect(function()
		panel.Open()
	end)
end

return RobuxShopController
