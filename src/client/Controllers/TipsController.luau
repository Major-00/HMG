--!strict
-- TipsController (Nov 10): the first-session tips (shared/Tips). Each arrives with its moment,
-- once per save, one at a time, near the top of the screen. A tap anywhere moves it on (the tap
-- still does what it does: a tip never blocks a lob), and it waits while a lob's flight or a
-- scene has the screen.
--   TipsController.Show(name)  -> shows that tip if this save hasn't seen it
-- The moments it watches itself: the first catch, the first creature in your hands, hands full
-- for the first time. Others call Show when their moment comes (the cloud, the Index, the rings).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Formulas = require(Shared:WaitForChild("Formulas"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tips = require(Shared:WaitForChild("Tips"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local Ui = require(Modules:WaitForChild("Ui"))

local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer

local SHOW_TIME = 6
local MIN_TIME = 0.8 -- a tap can't skip a tip sooner than this (so it's seen at all)

local TipsController = {}

local tile: Frame
local label: TextLabel
local queue: { string } = {}
local queued: { [string]: boolean } = {}
local showing: string? = nil
local shownAt = 0

local function seen(name: string): boolean
	local data = StateController.Get()
	return data == nil or (data.tips ~= nil and data.tips[name] == true)
end

local nextTip: () -> ()

local function dismiss()
	if showing == nil then
		return
	end
	showing = nil
	tile.Visible = false
	task.delay(0.4, nextTip)
end

nextTip = function()
	if showing or #queue == 0 then
		return
	end
	if Ui.Quiet() then
		task.delay(0.5, nextTip)
		return
	end
	local name = table.remove(queue, 1) :: string
	queued[name] = nil
	if seen(name) then
		nextTip()
		return
	end
	showing = name
	shownAt = os.clock()
	label.Text = (Tips :: any)[name]
	tile.Visible = true
	local scale = tile:FindFirstChildOfClass("UIScale") :: UIScale
	scale.Scale = 0.8
	TweenService:Create(scale, TweenInfo.new(0.2, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	Remotes.Event("TipSeen"):FireServer(name)
	task.delay(SHOW_TIME, function()
		if showing == name then
			dismiss()
		end
	end)
end

function TipsController.Show(name: string)
	if (Tips :: any)[name] == nil or queued[name] or showing == name or seen(name) then
		return
	end
	queued[name] = true
	table.insert(queue, name)
	nextTip()
end

function TipsController.Init() end

function TipsController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Tips"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 30
	tile = Ui.tile(gui, {
		Name = "Tip",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.13),
		Size = UDim2.fromScale(0.42, 0.066),
		BackgroundTransparency = 0.12,
		Visible = false,
	})
	Instance.new("UIScale").Parent = tile
	label = Ui.text(tile, UiTheme.Font.Tip, {
		Position = UDim2.fromScale(0.04, 0.22),
		Size = UDim2.fromScale(0.92, 0.56),
		Text = "",
	})
	gui.Parent = player:WaitForChild("PlayerGui")

	-- a tap anywhere moves the tip on; the tap still does what it does
	UserInputService.InputBegan:Connect(function(input)
		if showing == nil or os.clock() - shownAt < MIN_TIME then
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dismiss()
		end
	end)

	local data = StateController.WaitForData()
	local hadOrbs = #data.orbag
	StateController.Changed:Connect(function(key, value)
		local now = StateController.Get()
		if now == nil then
			return
		end
		if key == "orbag" and type(value) == "table" then
			if #value > hadOrbs then
				TipsController.Show("catch")
			end
			hadOrbs = #value
		end
		if key == "creatures" and type(value) == "table" then
			for _, c in value do
				if c.x == nil then
					TipsController.Show("place") -- a creature in your hands
					break
				end
			end
		end
		if (key == "orbag" or key == "creatures") and Formulas.handCount(now) >= Formulas.handCap(now) then
			TipsController.Show("full")
		end
	end)
end

return TipsController
