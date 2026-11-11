--!strict
-- RobuxShopController (Nov 10, first pass): the Shop the HUD's Shop button opens. Robux only;
-- the Cash shop (launchers and orbs) is at the blue stall (ShopController). One scroll of
-- headed shelves (Config/Products): Passes, Cash, Stardust. Each item is a card in its shelf's
-- colour with its picture, its name and its buy button.
-- Nothing can be bought yet: every product id is 0, so every button reads "Soon" and does
-- nothing. No price is shown until prices are set (gate G5). Buying itself (the prompt, the
-- server's receipt and what it grants) comes with M4; until the server can grant a purchase,
-- this menu must never open a purchase prompt.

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
}
local CARD_H = 132

local panel: Ui.Panel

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
	c.Parent = parent
	if Assets.has(item.art) then
		local art = Instance.new("ImageLabel")
		art.BackgroundTransparency = 1
		art.Image = Assets.id(item.art)
		art.ScaleType = Enum.ScaleType.Fit
		art.AnchorPoint = Vector2.new(0.5, 0)
		art.Position = UDim2.new(0.5, 0, 0, 12)
		art.Size = UDim2.new(0.8, 0, 0, 56)
		art.Parent = c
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
	-- no product yet: the button says so and does nothing (see the note at the top)
	local buy = Ui.button(c, "Soon", UiTheme.Color.NavyLight)
	buy.Name = "Buy"
	buy.AnchorPoint = Vector2.new(0.5, 1)
	buy.Position = UDim2.new(0.5, 0, 1, -8)
	buy.Size = UDim2.new(1, -16, 0, 30)
	buy.TextColor3 = UiTheme.Color.TextDim
	buy.Active = false
end

local function build()
	panel = Ui.panel("RobuxShop", "Shop")
	local list = Instance.new("ScrollingFrame")
	list.Name = "Shelves"
	list.Size = UDim2.fromScale(1, 1)
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.ScrollBarThickness = 6
	list.ScrollBarImageColor3 = UiTheme.Color.TextDim
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Parent = panel.body
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 10)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 3), UDim.new(0, 3), UDim.new(0, 3)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = list
	for s, shelf in Products do
		header(list, s * 2 - 1, shelf.title)
		local row = Instance.new("Frame")
		row.Name = shelf.title .. "Cards"
		row.LayoutOrder = s * 2
		row.BackgroundTransparency = 1
		row.Size = UDim2.new(1, 8, 0, CARD_H)
		row.Parent = list
		for i, item in shelf.items do
			card(row, shelf, item, i, #shelf.items)
		end
	end
end

function RobuxShopController.Init() end

function RobuxShopController.Start()
	build()
	HudController.ShopPressed:Connect(function()
		panel.Open()
	end)
end

return RobuxShopController
