--!strict
-- CashController (Nov 7): Cash on screen.
--   * Your Cash, bottom-left beside Power, in gold. Every time it grows, a "+$N" floats up off it
--     (a collect, or a lob's starter pay).
--   * Over your own home's Collect pad: what's waiting there, and what the home earns a second.
--     Hidden while nothing waits. Only you see your pad's sign.
--   * Stepping on the pad (the server collects) bursts a "+$N" up from it.
-- Visual only: every number comes from the save and Tuning (CashService decides them).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Formulas = require(Shared:WaitForChild("Formulas"))
local Tuning = require(Shared:WaitForChild("Config"):WaitForChild("Tuning"))

local Cutscene = require(script.Parent.Parent:WaitForChild("Modules"):WaitForChild("Cutscene"))
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer
-- Our own gold, not the reference game's green.
local GOLD = Color3.fromRGB(255, 206, 64)
local GOLD_DEEP = Color3.fromRGB(120, 72, 10)
local INK = Color3.fromRGB(38, 44, 66)

local CashController = {}

local gui: ScreenGui
local cashLabel: TextLabel
local anchor: Part
local sign: BillboardGui
local signAmount: TextLabel
local signRate: TextLabel
local lastCash: number? = nil
local lastHome: number? = nil

-- 12500 -> "12,500"
local function commas(n: number): string
	local s = tostring(math.floor(n))
	while true do
		local k
		s, k = string.gsub(s, "^(%d+)(%d%d%d)", "%1,%2")
		if k == 0 then
			return s
		end
	end
end

local function label(parent: Instance, props: { [string]: any }, stroke: Color3?): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.TextColor3 = GOLD
	for k, v in props do
		(t :: any)[k] = v
	end
	local s = Instance.new("UIStroke")
	s.Thickness = 3
	s.Color = stroke or INK
	s.Parent = t
	t.Parent = parent
	return t
end

local function rate(data: any): number
	local r = 0
	for _, c in data.creatures do
		if c.x ~= nil then
			r += Formulas.creatureCash(c)
		end
	end
	return r
end

-- A "+$N" that rises and fades, on screen (over the Cash label) ...
local function popScreen(amount: number)
	local t = label(gui, {
		AnchorPoint = Vector2.new(0, 1),
		Position = cashLabel.Position - UDim2.fromOffset(0, 30),
		Size = UDim2.fromScale(0.12, 0.045),
		TextXAlignment = Enum.TextXAlignment.Left,
		Text = `+${commas(amount)}`,
	})
	local s = t:FindFirstChildOfClass("UIStroke") :: UIStroke
	local info = TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(t, info, { Position = t.Position - UDim2.fromOffset(0, 40), TextTransparency = 1 }):Play()
	TweenService:Create(s, info, { Transparency = 1 }):Play()
	task.delay(0.95, t.Destroy, t)
end

-- ... and in the world, up from the Collect pad.
local function popPad(amount: number)
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromOffset(220, 60)
	b.StudsOffsetWorldSpace = Vector3.new(0, 3, 0)
	b.AlwaysOnTop = true
	b.Adornee = anchor
	local t = label(b, { Size = UDim2.fromScale(1, 1), Text = `+${commas(amount)}` }, GOLD_DEEP)
	local s = t:FindFirstChildOfClass("UIStroke") :: UIStroke
	b.Parent = gui
	local info = TweenInfo.new(1.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(b, info, { StudsOffsetWorldSpace = Vector3.new(0, 11, 0) }):Play()
	TweenService:Create(t, info, { TextTransparency = 1 }):Play()
	TweenService:Create(s, info, { Transparency = 1 }):Play()
	task.delay(1.25, b.Destroy, b)
end

local function placeAnchor()
	local lane = player:GetAttribute("Lane")
	if type(lane) ~= "number" then
		sign.Enabled = false
		return
	end
	local h = Tuning.Homes
	anchor.Position = Vector3.new(h.FIRST_X + (lane - 1) * h.STEP + h.WIDTH / 2, 1, h.FRONT_Z - Tuning.Cash.PAD_BACK)
end

local function refresh()
	local data = StateController.Get()
	if data == nil then
		return
	end
	cashLabel.Text = `${commas(data.cash)}`
	if lastCash and data.cash > lastCash then
		popScreen(data.cash - lastCash)
	end
	if lastHome and data.homeCash < lastHome then -- only a collect lowers it
		popPad(lastHome - data.homeCash)
	end
	lastCash, lastHome = data.cash, data.homeCash
	local r = rate(data)
	signAmount.Text = `${commas(data.homeCash)}`
	signRate.Text = `+${commas(r)} a second  ·  step here to collect`
	-- (never during a cutscene: Cutscene hid it and puts it back after)
	sign.Enabled = data.homeCash > 0 and type(player:GetAttribute("Lane")) == "number" and not Cutscene.Active()
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Cash"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	-- Just after Power's text (ProgressController: 16px in, 16px up, 0.07 tall); follows it as
	-- Power grows (followPower).
	cashLabel = label(gui, {
		Name = "Cash",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 200, 1, -16),
		Size = UDim2.fromScale(0.18, 0.07),
		TextXAlignment = Enum.TextXAlignment.Left,
		Text = "", -- until the save arrives
	})

	anchor = Instance.new("Part")
	anchor.Name = "CollectPadSign"
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.Parent = workspace

	sign = Instance.new("BillboardGui")
	sign.Name = "CollectSign"
	sign.Size = UDim2.fromOffset(260, 80)
	sign.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	sign.MaxDistance = 160
	sign.Adornee = anchor
	sign.Enabled = false
	signAmount = label(sign, { Size = UDim2.fromScale(1, 0.66) }, GOLD_DEEP)
	signRate = label(sign, {
		Position = UDim2.fromScale(0, 0.66),
		Size = UDim2.fromScale(1, 0.34),
		TextColor3 = Color3.new(1, 1, 1),
	})
	sign.Parent = gui

	gui.Parent = player:WaitForChild("PlayerGui")
end

-- Keep Cash a gap after Power's text, however long Power gets.
local function followPower()
	local progress = player:WaitForChild("PlayerGui"):WaitForChild("Progress", 10)
	local power = progress and progress:WaitForChild("Power", 10)
	if power == nil or not power:IsA("TextLabel") then
		return
	end
	local function place()
		cashLabel.Position = UDim2.new(0, 16 + power.TextBounds.X + 28, 1, -16)
	end
	power:GetPropertyChangedSignal("TextBounds"):Connect(place)
	place()
end

function CashController.Init() end

function CashController.Start()
	build()
	task.spawn(followPower)
	placeAnchor()
	player:GetAttributeChangedSignal("Lane"):Connect(function()
		placeAnchor()
		refresh()
	end)
	StateController.WaitForData()
	refresh()
	StateController.Changed:Connect(function(key)
		if key == "cash" or key == "homeCash" or key == "creatures" then
			refresh()
		end
	end)
end

return CashController
