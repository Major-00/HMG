--!strict
-- ShopController (Nov 10): the shop, and the upgrades bought where they stand (Upgrades, Nov 9).
--   * The Shop Stall menu (Cash only): the Launchers shelf (looks) and the Orbs shelf (Luck),
--     each a scrolling list of tiers with its gain and its price in Cash. Any tier you can
--     afford can be bought, skipping the ones between (BuyUpgrade; the server checks
--     everything). It opens from the prompt at the blue stall; the HUD's Shop button is the
--     Robux shop (RobuxShopController).
--   * A "New launcher" toast with a Shop button the moment your Cash covers a better launcher:
--     the one nudge toward the stall (LOOP.md section 8). Its button opens this menu.
--   * At your own home: an "Upgrade home" prompt that buys the next size you can afford.
-- (The Lob Rings' own upgrade prompt is LobRingController's.) Trails, packs and passes join the
-- menu as tabs when they exist. Visual only: the client asks, the server decides.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Assets = require(Shared:WaitForChild("Assets"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tuning = require(Config:WaitForChild("Tuning"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Sfx = require(Modules:WaitForChild("Sfx"))
local Ui = require(Modules:WaitForChild("Ui"))

local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer

local STALL = Vector3.new(100, 4, 0) -- the blue stall (map label Label_SHOP)
local ROW = 58

local ShopController = {}

type Shelf = { kind: string, key: string, title: string, ladder: { any }, gain: (any) -> string, art: string? }

local SHELVES: { Shelf } = {
	{
		kind = "launcher",
		key = "launcher",
		title = "Launchers  ·  new looks",
		ladder = Tuning.Launchers,
		gain = function(row)
			return "New look" -- looks only (Nov 12): the lob goes no farther
		end,
	},
	{
		kind = "orb",
		key = "orb",
		art = "Ui.Orb.", -- its tiers' pictures: Ui.Orb.1 to Ui.Orb.6
		title = "Orbs  ·  luckier catches",
		ladder = Tuning.Orbs,
		gain = function(row)
			return `x{row.luck} Luck`
		end,
	},
}

local panel: Ui.Panel
local buttons: { { shelf: Shelf, tier: number, button: TextButton, mark: Frame } } = {}
local homePrompt: ProximityPrompt? = nil
local toastedLauncher = 1 -- the best launcher a toast has already announced

local function refresh()
	local data = StateController.Get()
	if data == nil then
		return
	end
	for _, entry in buttons do
		local owned = (data :: any)[entry.shelf.key] >= entry.tier
		local row = entry.shelf.ladder[entry.tier]
		local can = data.cash >= row.cost
		local b = entry.button
		b.Active = not owned
				if owned then
			b.Text = "Owned"
			Ui.paint(b, UiTheme.Color.NavyLight)
			b.TextColor3 = UiTheme.Color.TextDim
		else
			-- a green price you can buy now, a red one you can't yet
			b.Text = `${UiTheme.format(row.cost)}`
			Ui.paint(b, if can then UiTheme.Color.Yes else UiTheme.Color.Close)
			b.TextColor3 = UiTheme.Color.Text
		end
		-- the tier you use now is marked with the accent, the only other colour on the shelf
		local mark = entry.mark
		mark.Visible = (data :: any)[entry.shelf.key] == entry.tier
	end
	local prompt = homePrompt
	if prompt then
		local nextRow = Tuning.HomeTiers[data.homeTier + 1]
		prompt.Enabled = nextRow ~= nil
		if nextRow then
			prompt.ObjectText = `{nextRow.slots} creature slots · {UiTheme.format(nextRow.cost)} Cash`
		end
	end
end

local function buy(kind: string, tier: number, name: string)
	local ok, res = pcall(function()
		return Remotes.Function("BuyUpgrade"):InvokeServer(kind, tier)
	end)
	if ok and type(res) == "table" and res.ok then
		Sfx.play("buy", 0.6, 1)
		Ui.toast(`{name}!`)
	elseif ok and type(res) == "table" and res.err == "not enough Cash" then
		Ui.toast("Not enough Cash yet")
	end
	refresh()
end

local function build()
	panel = Ui.panel("Shop", "Shop Stall")
	local list = Instance.new("ScrollingFrame")
	list.Name = "Shelves"
	list.Size = UDim2.fromScale(1, 1)
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	Ui.scrollbar(list)
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Parent = panel.body
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 8)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	local pad = Instance.new("UIPadding")
	pad.PaddingRight = UDim.new(0, 10)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 3), UDim.new(0, 3)
	pad.PaddingLeft = UDim.new(0, 8)
	pad.Parent = list

	local order = 0
	for _, shelf in SHELVES do
		order += 1
		Ui.text(list, UiTheme.Font.Title, {
			LayoutOrder = order,
			Size = UDim2.new(1, 0, 0, 20),
			Text = shelf.title,
			TextColor3 = UiTheme.Color.TextDim,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		for tier, row in shelf.ladder do
			order += 1
			local tile = Ui.row(list, {
				LayoutOrder = order,
				Size = UDim2.new(1, 0, 0, ROW),
			})
			-- a slim accent bar down the left edge of the tier you're using
			local mark = Instance.new("Frame")
			mark.Name = "Using"
			mark.AnchorPoint = Vector2.new(0, 0.5)
			mark.Position = UDim2.new(0, 5, 0.5, 0)
			mark.Size = UDim2.new(0, 4, 0.56, 0)
			mark.BackgroundColor3 = UiTheme.Color.Gold
			mark.BorderSizePixel = 0
			mark.Visible = false
			Ui.corner(mark, 2)
			mark.Parent = tile
			-- the tier's picture, when it has one (the orbs), between the mark and its name
			local left = 18
			local artKey = if shelf.art then shelf.art .. tier else nil
			if artKey and Assets.has(artKey) then
				Ui.icon(tile, Assets.id(artKey), {
					Position = UDim2.fromOffset(16, 7),
					Size = UDim2.fromOffset(ROW - 16, ROW - 16),
				})
				left = ROW + 8
			end
			Ui.text(tile, UiTheme.Font.Title, {
				Position = UDim2.new(0, left, 0, 9),
				Size = UDim2.new(0.6, -left, 0, 22),
				Text = row.name,
				TextXAlignment = Enum.TextXAlignment.Left,
			})
			Ui.text(tile, UiTheme.Font.Body, {
				Position = UDim2.new(0, left, 0, 33),
				Size = UDim2.new(0.6, -left, 0, 16),
				Text = shelf.gain(row),
				TextColor3 = UiTheme.Color.TextDim,
				TextXAlignment = Enum.TextXAlignment.Left,
			})
			local b = Ui.button(tile, "", UiTheme.Color.Yes)
			b.FontFace = UiTheme.Font.Number
			b.AnchorPoint = Vector2.new(1, 0.5)
			b.Position = UDim2.new(1, -10, 0.5, 0)
			b.Size = UDim2.fromOffset(108, 36)
			b.Activated:Connect(function()
				task.spawn(buy, shelf.kind, tier, row.name)
			end)
			table.insert(buttons, { shelf = shelf, tier = tier, button = b, mark = mark })
		end
	end
end

local function prompt(name: string, at: Vector3, action: string, distance: number, onPress: () -> ()): ProximityPrompt
	local anchor = Instance.new("Part")
	anchor.Name = name
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.Position = at
	anchor.Parent = workspace
	local p = Instance.new("ProximityPrompt")
	p.ActionText = action
	p.KeyboardKeyCode = Enum.KeyCode.E
	-- held until its ring fills (Nov 13): a menu opens quickly, an upgrade asks a little longer
	p.HoldDuration = if action == "Shop" then Tuning.Prompts.STALL else Tuning.Prompts.UPGRADE
	p.MaxActivationDistance = distance
	p.RequiresLineOfSight = false
	p.Parent = anchor
	p.Triggered:Connect(function()
		task.spawn(onPress)
	end)
	return p
end

local function upgradeHome()
	local data = StateController.Get()
	if data == nil then
		return
	end
	local best: number? = nil
	for tier = data.homeTier + 1, #Tuning.HomeTiers do
		if Tuning.HomeTiers[tier].cost <= data.cash then
			best = tier
		end
	end
	if best == nil then
		local nextRow = Tuning.HomeTiers[data.homeTier + 1]
		if nextRow then
			Ui.toast(`A bigger home costs {UiTheme.format(nextRow.cost)} Cash`)
		end
		return
	end
	buy("home", best, `Your home holds {Tuning.HomeTiers[best].slots} creatures`)
end

-- "New launcher!" the moment Cash covers a better one than any toast has named.
local function checkLauncher()
	local data = StateController.Get()
	if data == nil then
		return
	end
	local best = math.max(data.launcher, toastedLauncher)
	for tier = best + 1, #Tuning.Launchers do
		if Tuning.Launchers[tier].cost <= data.cash then
			best = tier
		end
	end
	if best > math.max(data.launcher, toastedLauncher) then
		toastedLauncher = best
		Ui.toast(`New launcher: {Tuning.Launchers[best].name}!`, "Shop", function()
			refresh()
			panel.Open()
		end)
	end
end

function ShopController.Init() end

function ShopController.Start()
	build()
	local function open()
		refresh()
		panel.Open()
	end
	local stall = prompt("ShopPrompt", STALL, "Shop", 16, open)
	stall.ObjectText = "Launchers and orbs"

	local data = StateController.WaitForData()
	toastedLauncher = data.launcher
	-- anything already affordable when you join isn't news
	for tier = data.launcher + 1, #Tuning.Launchers do
		if Tuning.Launchers[tier].cost <= data.cash then
			toastedLauncher = tier
		end
	end
	task.spawn(function()
		local lane = player:GetAttribute("Lane")
		while type(lane) ~= "number" do
			player:GetAttributeChangedSignal("Lane"):Wait()
			lane = player:GetAttribute("Lane")
		end
		local h = Tuning.Homes
		local at = Vector3.new(h.FIRST_X + (lane - 1) * h.STEP + 9, 4, h.FRONT_Z - 7)
		homePrompt = prompt("HomeUpgradePrompt", at, "Upgrade home", 9, upgradeHome)
		refresh()
	end)
	StateController.Changed:Connect(function(key)
		if key == "cash" or key == "launcher" or key == "orb" or key == "homeTier" then
			if panel.IsOpen() or key == "homeTier" or key == "cash" then
				refresh()
			end
			if key == "cash" then
				checkLauncher()
			end
		end
	end)
end

return ShopController
