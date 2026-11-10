--!strict
-- CashController (Nov 7): Cash at your home. (Your Cash total is on the HUD, HudController.)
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
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Cutscene = require(script.Parent.Parent:WaitForChild("Modules"):WaitForChild("Cutscene"))
local Sfx = require(script.Parent.Parent:WaitForChild("Modules"):WaitForChild("Sfx"))
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer
-- Cash is green (Nov 9): mint over the world.
local GOLD = UiTheme.Color.Cash
local GOLD_DEEP = Color3.fromRGB(12, 70, 44)
local INK = UiTheme.Color.Stroke

local CashController = {}

local gui: ScreenGui
local anchor: Part
local sign: BillboardGui
local signAmount: TextLabel
local signRate: TextLabel
local lastHome: number? = nil

local function commas(n: number): string
	return UiTheme.format(n)
end

local function label(parent: Instance, props: { [string]: any }, stroke: Color3?): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = UiTheme.Font.Number
	t.TextScaled = true
	t.TextColor3 = GOLD
	for k, v in props do
		(t :: any)[k] = v
	end
	local s = Instance.new("UIStroke")
	s.Thickness = 2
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

-- A "+$N" that rises and fades up from the Collect pad.
local function popPad(amount: number)
	Sfx.play("cash", 0.6)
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
	if lastHome and data.homeCash < lastHome then -- only a collect lowers it
		popPad(lastHome - data.homeCash)
	end
	lastHome = data.homeCash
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

function CashController.Init() end

function CashController.Start()
	build()
	placeAnchor()
	player:GetAttributeChangedSignal("Lane"):Connect(function()
		placeAnchor()
		refresh()
	end)
	StateController.WaitForData()
	refresh()
	StateController.Changed:Connect(function(key)
		if key == "homeCash" or key == "creatures" then
			refresh()
		end
	end)
end

return CashController
