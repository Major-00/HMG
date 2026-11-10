--!strict
-- Ui: the few building blocks every screen is made of, so they all look like one game (Design,
-- UI rules, Nov 9; fonts and colours from shared/UiTheme). Plain faces: no stud texture.
--   Ui.text(parent, font, props, outline?) -> a TextLabel (a thin dark edge only over the world)
--   Ui.tile(parent, props)              -> the deep-navy rounded tile with its thin rim
--   Ui.row(parent, props)               -> a row or card on a menu; lifts under the pointer
--   Ui.button(parent, label, color)     -> a rounded button; lightens under the pointer, presses in
--   Ui.toggle(parent, on, changed)      -> an on/off switch
--   Ui.stepper(parent, steps, level, changed) -> minus, a bar of pips, plus (volume)
--   Ui.panel(name, title)               -> a menu: navy panel, title strip, red Close. Returns
--        { gui, body, Open(), Close(), IsOpen(), Closed (Signal) }. While it's open a tap
--        outside closes it, and no tap reaches the game (so nothing lobs behind a menu).
--   Ui.toast(text, button?, onPress?)   -> a toast at the top right. Toasts queue there, one at
--        a time, and wait while Ui.Quiet() says something else has the screen (a lob, a scene).
--   Ui.Quiet = function() -> boolean    -> set once by whoever knows (HudController)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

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

-- Text has no outline on a menu (it sits on navy and reads by contrast). Over the world, where
-- anything can be behind it, pass outline = true for a thin dark edge.
function Ui.text(parent: Instance, font: Font, props: { [string]: any }, outline: boolean?): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextScaled = true
	t.TextColor3 = UiTheme.Color.Text
	for k, v in props do
		(t :: any)[k] = v
	end
	if outline then
		Ui.stroke(t, UiTheme.Color.Stroke, 1.5).Transparency = 0.15
	end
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
	rim.Color = UiTheme.Color.Rim
	rim.Thickness = 1.5
	rim.Parent = f
	f.Parent = parent
	return f
end

-- A row or card on a menu: a shade lighter than the menu, and it lifts a little under the pointer.
function Ui.row(parent: Instance, props: { [string]: any }): Frame
	local f = Ui.tile(parent, props)
	f.BackgroundColor3 = UiTheme.Color.Row
	local rim = f:FindFirstChildOfClass("UIStroke") :: UIStroke
	rim.Transparency = 0.5
	f.MouseEnter:Connect(function()
		f.BackgroundColor3 = UiTheme.Color.RowHover
	end)
	f.MouseLeave:Connect(function()
		f.BackgroundColor3 = UiTheme.Color.Row
	end)
	return f
end

-- A button. Its colour says its job: NavyLight for an everyday one, Yes for the one that spends
-- or confirms, Close for closing. It lightens under the pointer and presses in when tapped.
-- Ui.paint(button, color) changes its colour later (hover follows it).
function Ui.button(parent: Instance, label: string, color: Color3): TextButton
	local b = Instance.new("TextButton")
	b.BackgroundColor3 = color
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.FontFace = UiTheme.Font.Title
	b.Text = label
	b.TextScaled = true
	b.TextColor3 = UiTheme.Color.Text
	b:SetAttribute("Base", color)
	Ui.corner(b, 10)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0.2, 0), UDim.new(0.2, 0)
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 8), UDim.new(0, 8)
	pad.Parent = b
	local scale = Instance.new("UIScale")
	scale.Parent = b
	local press = TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	b.MouseEnter:Connect(function()
		if b.Active then
			b.BackgroundColor3 = (b:GetAttribute("Base") :: Color3):Lerp(Color3.new(1, 1, 1), 0.12)
		end
	end)
	b.MouseButton1Down:Connect(function()
		if b.Active then
			TweenService:Create(scale, press, { Scale = 0.94 }):Play()
		end
	end)
	local function up()
		TweenService:Create(scale, press, { Scale = 1 }):Play()
	end
	b.MouseButton1Up:Connect(up)
	b.MouseLeave:Connect(function()
		up()
		b.BackgroundColor3 = b:GetAttribute("Base") :: Color3
	end)
	b.Activated:Connect(function()
		Sfx.play("click", 0.5)
	end)
	b.Parent = parent
	return b
end

function Ui.paint(button: GuiButton, color: Color3)
	button:SetAttribute("Base", color)
	button.BackgroundColor3 = color
end

-- An on/off switch: a pill track with a knob that slides, sky blue when on. `set(on)` moves it;
-- `changed(on)` fires when the player flips it.
function Ui.toggle(parent: Instance, on: boolean, changed: (boolean) -> ()): (TextButton, (boolean) -> ())
	local track = Instance.new("TextButton")
	track.Name = "Toggle"
	track.AutoButtonColor = false
	track.Text = ""
	track.Size = UDim2.fromOffset(58, 30)
	track.BorderSizePixel = 0
	Ui.corner(track, 15)
	local knob = Instance.new("Frame")
	knob.Name = "Knob"
	knob.AnchorPoint = Vector2.new(0.5, 0.5)
	knob.Size = UDim2.fromOffset(22, 22)
	knob.BackgroundColor3 = UiTheme.Color.Text
	knob.BorderSizePixel = 0
	Ui.corner(knob, 11)
	knob.Parent = track
	local state = on
	local function show(animate: boolean)
		local color = if state then UiTheme.Color.Accent else UiTheme.Color.NavyLight
		local at = UDim2.new(if state then 1 else 0, if state then -15 else 15, 0.5, 0)
		if animate then
			local info = TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			TweenService:Create(track, info, { BackgroundColor3 = color }):Play()
			TweenService:Create(knob, info, { Position = at }):Play()
		else
			track.BackgroundColor3 = color
			knob.Position = at
		end
	end
	show(false)
	track.Activated:Connect(function()
		state = not state
		show(true)
		Sfx.play("click", 0.5)
		changed(state)
	end)
	track.Parent = parent
	return track, function(value: boolean)
		state = value
		show(true)
	end
end

-- A stepper for a level from 0 to `steps`: a minus button, a bar of pips, a plus button.
-- `changed(level)` fires when the player steps it; the returned function sets it.
function Ui.stepper(parent: Instance, steps: number, level: number, changed: (number) -> ()): (Frame, (number) -> ())
	local holder = Instance.new("Frame")
	holder.Name = "Stepper"
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(34 + 8 + steps * 14 + 8 + 34, 34)
	local pips: { Frame } = {}
	local value = math.clamp(level, 0, steps)
	local function show()
		for i, pip in pips do
			pip.BackgroundColor3 = if i <= value then UiTheme.Color.Accent else UiTheme.Color.NavyLight
		end
	end
	local function step(by: number)
		local nextValue = math.clamp(value + by, 0, steps)
		if nextValue ~= value then
			value = nextValue
			show()
			changed(value)
		end
	end
	local minus = Ui.button(holder, "-", UiTheme.Color.NavyLight)
	minus.Size = UDim2.fromOffset(34, 34)
	minus.Activated:Connect(function()
		step(-1)
	end)
	for i = 1, steps do
		local pip = Instance.new("Frame")
		pip.AnchorPoint = Vector2.new(0, 0.5)
		pip.Position = UDim2.new(0, 34 + 8 + (i - 1) * 14, 0.5, 0)
		pip.Size = UDim2.fromOffset(10, 8 + i * 1.6) -- the bar climbs, like a volume meter
		pip.BorderSizePixel = 0
		Ui.corner(pip, 3)
		pip.Parent = holder
		pips[i] = pip
	end
	local plus = Ui.button(holder, "+", UiTheme.Color.NavyLight)
	plus.AnchorPoint = Vector2.new(1, 0)
	plus.Position = UDim2.fromScale(1, 0)
	plus.Size = UDim2.fromOffset(34, 34)
	plus.Activated:Connect(function()
		step(1)
	end)
	show()
	holder.Parent = parent
	return holder, function(v: number)
		value = math.clamp(v, 0, steps)
		show()
	end
end

local openPanel: any = nil -- the menu that's open, if one is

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
	backdrop.BackgroundTransparency = 0.6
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
		Position = UDim2.new(0, 20, 0, 14),
		Size = UDim2.new(1, -90, 0, 30),
		Text = title,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	-- Close is a quiet round button; red only when the pointer is on it
	local close = Ui.button(frame, "X", UiTheme.Color.NavyLight)
	close.Name = "Close"
	close.TextColor3 = UiTheme.Color.TextDim
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.new(1, -14, 0, 12)
	close.Size = UDim2.fromOffset(34, 34)
	Ui.corner(close, 17)
	close.MouseEnter:Connect(function()
		close.BackgroundColor3 = UiTheme.Color.Close
		close.TextColor3 = UiTheme.Color.Text
	end)
	close.MouseLeave:Connect(function()
		close.TextColor3 = UiTheme.Color.TextDim
	end)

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
			if openPanel then
				openPanel.Close() -- one menu at a time
			end
			openPanel = panel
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
			if openPanel == panel then
				openPanel = nil
			end
			Sfx.play("close", 0.45)
			closed:Fire()
		end,
	}
	close.Activated:Connect(panel.Close)
	backdrop.Activated:Connect(panel.Close)
	return panel
end

-- Escape (or B on a controller) closes the open menu.
UserInputService.InputBegan:Connect(function(input)
	if openPanel and (input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB) then
		openPanel.Close()
	end
end)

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
		Size = UDim2.new(0.28, 0, 0, 44),
		Active = true,
	})
	local limit = Instance.new("UISizeConstraint")
	limit.MinSize = Vector2.new(240, 44)
	limit.Parent = tile
	local hasButton = item.button ~= nil
	Ui.text(tile, UiTheme.Font.Title, {
		Position = UDim2.new(0, 14, 0, 11),
		Size = UDim2.new(1, if hasButton then -112 else -28, 1, -22),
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
		b.Size = UDim2.fromOffset(80, 30)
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
