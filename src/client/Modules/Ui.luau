--!strict
-- Ui: the few building blocks every screen is made of, so they all look like one game (Design,
-- UI rules, Nov 9; fonts and colours from shared/UiTheme). Plain faces: no stud texture.
--   Ui.text(parent, font, props)        -> a TextLabel with the dark outline
--   Ui.tile(parent, props)              -> the deep-navy rounded tile
--   Ui.button(parent, label, color)     -> a rounded button that presses in when tapped
--   Ui.panel(name, title)               -> a menu: navy panel, title strip, red Close. Returns
--        { gui, body, Open(), Close(), IsOpen(), Closed (Signal) }. While it's open a tap
--        outside closes it, and no tap reaches the game (so nothing lobs behind a menu).
--   Ui.toast(text, button?, onPress?)   -> a toast at the top right. Toasts queue there, one at
--        a time, and wait while Ui.Quiet() says something else has the screen (a lob, a scene).
--   Ui.Quiet = function() -> boolean    -> set once by whoever knows (HudController)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Signal = require(Shared:WaitForChild("Signal"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local player = Players.LocalPlayer

local Ui = {}

Ui.Quiet = function(): boolean
	return false
end

function Ui.corner(target: Instance, pixels: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, pixels)
	c.Parent = target
end

function Ui.stroke(target: Instance, color: Color3, thickness: number): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness
	s.ApplyStrokeMode = if target:IsA("TextLabel") or target:IsA("TextButton")
		then Enum.ApplyStrokeMode.Contextual
		else Enum.ApplyStrokeMode.Border
	s.Parent = target
	return s
end

function Ui.text(parent: Instance, font: Font, props: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextScaled = true
	t.TextColor3 = UiTheme.Color.Text
	for k, v in props do
		(t :: any)[k] = v
	end
	Ui.stroke(t, UiTheme.Color.Stroke, 2)
	t.Parent = parent
	return t
end

function Ui.tile(parent: Instance, props: { [string]: any }): Frame
	local f = Instance.new("Frame")
	f.BackgroundColor3 = UiTheme.Color.Navy
	f.BorderSizePixel = 0
	for k, v in props do
		(f :: any)[k] = v
	end
	Ui.corner(f, 12)
	local rim = Instance.new("UIStroke")
	rim.Color = UiTheme.Color.NavyLight
	rim.Thickness = 3
	rim.Parent = f
	f.Parent = parent
	return f
end

function Ui.button(parent: Instance, label: string, color: Color3): TextButton
	local b = Instance.new("TextButton")
	b.BackgroundColor3 = color
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.FontFace = UiTheme.Font.Title
	b.Text = label
	b.TextScaled = true
	b.TextColor3 = UiTheme.Color.Text
	Ui.corner(b, 10)
	local rim = Instance.new("UIStroke")
	rim.Color = color:Lerp(Color3.new(0, 0, 0), 0.35)
	rim.Thickness = 3
	rim.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	rim.Parent = b
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0.16, 0), UDim.new(0.16, 0)
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 8), UDim.new(0, 8)
	pad.Parent = b
	local scale = Instance.new("UIScale")
	scale.Parent = b
	b.MouseButton1Down:Connect(function()
		scale.Scale = 0.94
	end)
	local function up()
		scale.Scale = 1
	end
	b.MouseButton1Up:Connect(up)
	b.MouseLeave:Connect(up)
	b.Activated:Connect(function()
		Sfx.play("click", 0.5)
	end)
	b.Parent = parent
	return b
end

export type Panel = {
	gui: ScreenGui,
	body: Frame,
	Open: () -> (),
	Close: () -> (),
	IsOpen: () -> boolean,
	Closed: any,
}

function Ui.panel(name: string, title: string): Panel
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 40
	gui.IgnoreGuiInset = true -- the dim covers the whole screen, top bar included
	gui.Enabled = false

	-- everything behind the menu: a tap there closes it and goes no further
	local backdrop = Instance.new("TextButton")
	backdrop.Name = "Backdrop"
	backdrop.Size = UDim2.fromScale(1, 1)
	backdrop.BackgroundColor3 = Color3.new(0, 0, 0)
	backdrop.BackgroundTransparency = 0.55
	backdrop.AutoButtonColor = false
	backdrop.Text = ""
	backdrop.Parent = gui

	local frame = Ui.tile(gui, {
		Name = "Panel",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.62, 0.8),
		Active = true, -- a tap on the menu itself doesn't close it
	})
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(760, 560)
	limit.Parent = frame
	local scale = Instance.new("UIScale")
	scale.Parent = frame

	Ui.text(frame, UiTheme.Font.Title, {
		Name = "Title",
		Position = UDim2.new(0, 18, 0, 10),
		Size = UDim2.new(1, -90, 0, 38),
		Text = title,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	local close = Ui.button(frame, "X", UiTheme.Color.Close)
	close.Name = "Close"
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.new(1, -12, 0, 10)
	close.Size = UDim2.fromOffset(42, 38)

	local body = Instance.new("Frame")
	body.Name = "Body"
	body.BackgroundTransparency = 1
	body.Position = UDim2.new(0, 14, 0, 58)
	body.Size = UDim2.new(1, -28, 1, -72)
	body.Parent = frame

	gui.Parent = player:WaitForChild("PlayerGui")

	local closed = Signal.new()
	local panel: Panel
	panel = {
		gui = gui,
		body = body,
		Closed = closed,
		IsOpen = function()
			return gui.Enabled
		end,
		Open = function()
			if gui.Enabled then
				return
			end
			gui.Enabled = true
			Sfx.play("open", 0.45)
			scale.Scale = 0.85
			TweenService:Create(scale, TweenInfo.new(0.18, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		end,
		Close = function()
			if not gui.Enabled then
				return
			end
			gui.Enabled = false
			Sfx.play("close", 0.45)
			closed:Fire()
		end,
	}
	close.Activated:Connect(panel.Close)
	backdrop.Activated:Connect(panel.Close)
	return panel
end

-- Toasts: a queue in the top-right corner, one at a time, never over a lob or a scene.
local TOAST_TIME = 4
local toastGui: ScreenGui? = nil
local queue: { { text: string, button: string?, onPress: (() -> ())? } } = {}
local showing = false

local function nextToast()
	if showing or #queue == 0 then
		return
	end
	if Ui.Quiet() then
		task.delay(0.5, nextToast)
		return
	end
	showing = true
	Sfx.play("toast", 0.5)
	local item = table.remove(queue, 1) :: any
	if toastGui == nil then
		local g = Instance.new("ScreenGui")
		g.Name = "Toasts"
		g.ResetOnSpawn = false
		g.DisplayOrder = 45 -- over an open menu too
		g.Parent = player:WaitForChild("PlayerGui")
		toastGui = g
	end
	local tile = Ui.tile(toastGui :: ScreenGui, {
		Name = "Toast",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1.4, 0, 0, 12),
		Size = UDim2.new(0.3, 0, 0, 52),
		Active = true,
	})
	local limit = Instance.new("UISizeConstraint")
	limit.MinSize = Vector2.new(250, 52)
	limit.Parent = tile
	local hasButton = item.button ~= nil
	Ui.text(tile, UiTheme.Font.Title, {
		Position = UDim2.new(0, 12, 0, 8),
		Size = UDim2.new(1, if hasButton then -112 else -24, 1, -16),
		Text = item.text,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	local done = false
	local function dismiss()
		if done then
			return
		end
		done = true
		local out = TweenService:Create(tile, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			Position = UDim2.new(1.4, 0, 0, 12),
		})
		out:Play()
		task.delay(0.25, function()
			tile:Destroy()
			showing = false
			nextToast()
		end)
	end
	if hasButton then
		local b = Ui.button(tile, item.button, UiTheme.Color.Yes)
		b.AnchorPoint = Vector2.new(1, 0.5)
		b.Position = UDim2.new(1, -10, 0.5, 0)
		b.Size = UDim2.fromOffset(86, 36)
		b.Activated:Connect(function()
			if item.onPress then
				item.onPress()
			end
			dismiss()
		end)
	end
	TweenService:Create(tile, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Position = UDim2.new(1, -12, 0, 12) }):Play()
	task.delay(TOAST_TIME, dismiss)
end

function Ui.toast(text: string, button: string?, onPress: (() -> ())?)
	table.insert(queue, { text = text, button = button, onPress = onPress })
	nextToast()
end

return Ui
