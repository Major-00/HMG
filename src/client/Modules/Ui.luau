--!strict
-- Ui: the few building blocks every screen is made of, so they all look like one game (the bold
-- look, Nov 10, W16; fonts and colours from shared/UiTheme). Everything is drawn from plain
-- shapes, so nothing here needs an upload. No stud texture.
--   Ui.text(parent, font, props, outline?) -> a TextLabel (a dark outline when asked)
--   Ui.tile(parent, props)              -> the near-black rounded tile with its dark outline
--   Ui.row(parent, props)               -> a row or card on a menu; lifts under the pointer
--   Ui.button(parent, label, color)     -> a bubbly button: gloss on top, a dark lip underneath;
--        it lightens under the pointer and presses in
--   Ui.toggle(parent, on, changed)      -> an on/off switch
--   Ui.stepper(parent, steps, level, changed) -> minus, a slider track with a knob (press or drag it), plus
--   Ui.pop(target, amount?)             -> the target grows a little under the pointer
--   Ui.scrollbar(list)                  -> a list's scroll bar: slim at rest, wider and bright under the pointer
--   Ui.panel(name, title, options?)     -> a menu ({ dock = true } docks it narrow at the right, world clear): dark panel, a coloured title bar (UiTheme.Bar,
--        by name), red Close, the world blurred behind it. Returns
--        { gui, body, Open(), Close(), IsOpen(), Closed (Signal) }. While it's open a tap
--        outside closes it, and no tap reaches the game (so nothing lobs behind a menu).
--   Ui.toast(text, button?, onPress?)   -> a toast at the top right. Toasts queue there, one at
--        a time, and wait while Ui.Quiet() says something else has the screen (a lob, a scene).
--   Ui.Quiet = function() -> boolean    -> set once by whoever knows (HudController)

local Lighting = game:GetService("Lighting")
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

-- Pass outline = true for the dark outline (titles, numbers, anything over the world or a colour).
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
		Ui.stroke(t, UiTheme.Color.Stroke, 2)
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
	Ui.corner(f, 14)
	local rim = Instance.new("UIStroke")
	rim.Color = UiTheme.Color.Ink
	rim.Thickness = 3
	rim.Parent = f
	f.Parent = parent
	return f
end

-- A row or card on a menu: a shade lighter than the well, and it lifts a little under the pointer.
function Ui.row(parent: Instance, props: { [string]: any }): Frame
	local f = Ui.tile(parent, props)
	f.BackgroundColor3 = UiTheme.Color.Row
	local rim = f:FindFirstChildOfClass("UIStroke") :: UIStroke
	rim.Thickness = 2
	f.MouseEnter:Connect(function()
		f.BackgroundColor3 = UiTheme.Color.RowHover
	end)
	f.MouseLeave:Connect(function()
		f.BackgroundColor3 = UiTheme.Color.Row
	end)
	return f
end

-- The bubbly finish on a rounded shape: ONE see-through layer the exact size and corners of the
-- shape, fading from a soft white shine at the top, through nothing, to a soft shadow at the
-- bottom. No inner bars and no hard lines, so the shape reads as a single rounded bubble, and
-- the colour underneath can change freely.
function Ui.bubble(target: GuiObject, radius: number)
	local shine = Instance.new("Frame")
	shine.Name = "Shine"
	shine.Size = UDim2.fromScale(1, 1)
	shine.BackgroundColor3 = Color3.new(1, 1, 1)
	shine.BorderSizePixel = 0
	shine.ZIndex = target.ZIndex
	Ui.corner(shine, radius)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)),
		ColorSequenceKeypoint.new(0.5, Color3.new(1, 1, 1)),
		ColorSequenceKeypoint.new(0.55, Color3.new(0, 0, 0)),
		ColorSequenceKeypoint.new(1, Color3.new(0, 0, 0)),
	})
	g.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.58),
		NumberSequenceKeypoint.new(0.5, 1),
		NumberSequenceKeypoint.new(0.55, 1),
		NumberSequenceKeypoint.new(1, 0.7),
	})
	g.Parent = shine
	shine.Parent = target
end

-- A small pop under the pointer: the shape grows a little while the mouse is on it.
function Ui.pop(target: GuiObject, amount: number?)
	local scale = Instance.new("UIScale")
	scale.Name = "Pop"
	scale.Parent = target
	local info = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	target.MouseEnter:Connect(function()
		TweenService:Create(scale, info, { Scale = amount or 1.04 }):Play()
	end)
	target.MouseLeave:Connect(function()
		TweenService:Create(scale, info, { Scale = 1 }):Play()
	end)
end

-- A list's scroll bar: slim and dim at rest, wider and bright while the pointer is on the list.
function Ui.scrollbar(list: ScrollingFrame)
	list.ScrollBarThickness = 6
	list.ScrollBarImageColor3 = UiTheme.Color.TextDim
	list.ScrollBarImageTransparency = 0.35
	local info = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	list.MouseEnter:Connect(function()
		TweenService:Create(list, info, { ScrollBarThickness = 9, ScrollBarImageTransparency = 0, ScrollBarImageColor3 = UiTheme.Color.Text }):Play()
	end)
	list.MouseLeave:Connect(function()
		TweenService:Create(list, info, { ScrollBarThickness = 6, ScrollBarImageTransparency = 0.35, ScrollBarImageColor3 = UiTheme.Color.TextDim }):Play()
	end)
end

-- A button. Its colour says its job: NavyLight for a quiet one, Accent (blue) for an everyday
-- action, Yes (green) for the one that spends or confirms, Close (red) for closing and "Sure?".
-- Bubbly: a dark outline, one soft shine over the whole shape, white outlined text. Under the
-- pointer it lightens, its outline turns white and it pops up; it dips when pressed.
-- Ui.paint(button, color) changes its colour later.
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
	Ui.corner(b, 12)
	local edge = Instance.new("UIStroke")
	edge.Name = "Edge"
	edge.Color = UiTheme.Color.Ink
	edge.Thickness = 2.5
	edge.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	edge.Parent = b
	local ink = Instance.new("UIStroke")
	ink.Name = "TextEdge"
	ink.Color = UiTheme.Color.Ink
	ink.Thickness = 2
	ink.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	ink.Parent = b
	Ui.bubble(b, 12)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0.1, 0), UDim.new(0.2, 0)
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 5), UDim.new(0, 5)
	pad.Parent = b
	local scale = Instance.new("UIScale")
	scale.Parent = b
	-- under the pointer it lightens and pops up a little; pressed, it dips; released, it's back
	local press = TweenInfo.new(0.09, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local over = false
	local function rest()
		TweenService:Create(scale, press, { Scale = if over and b.Active then 1.06 else 1 }):Play()
	end
	b.MouseEnter:Connect(function()
		over = true
		if b.Active then
			b.BackgroundColor3 = (b:GetAttribute("Base") :: Color3):Lerp(Color3.new(1, 1, 1), 0.18)
			edge.Color = Color3.new(1, 1, 1)
		end
		rest()
	end)
	b.MouseButton1Down:Connect(function()
		if b.Active then
			TweenService:Create(scale, press, { Scale = 0.94 }):Play()
		end
	end)
	b.MouseButton1Up:Connect(rest)
	b.MouseLeave:Connect(function()
		over = false
		rest()
		b.BackgroundColor3 = b:GetAttribute("Base") :: Color3
		edge.Color = b:GetAttribute("EdgeColor") or UiTheme.Color.Ink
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

-- A glossy white ball: the knob of a switch or a slider.
local function knobBall(parent: Instance, size: number): Frame
	local knob = Instance.new("Frame")
	knob.Name = "Knob"
	knob.AnchorPoint = Vector2.new(0.5, 0.5)
	knob.Size = UDim2.fromOffset(size, size)
	knob.BackgroundColor3 = Color3.new(1, 1, 1)
	knob.BorderSizePixel = 0
	Ui.corner(knob, size / 2)
	local edge = Instance.new("UIStroke")
	edge.Color = UiTheme.Color.Ink
	edge.Thickness = 2.5
	edge.Parent = knob
	local shade = Instance.new("UIGradient")
	shade.Rotation = 90
	shade.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(184, 194, 220))
	shade.Parent = knob
	knob.Parent = parent
	return knob
end

-- An on/off switch: a pill track with a glossy knob that slides, green when on. `set(on)` moves
-- it; `changed(on)` fires when the player flips it.
function Ui.toggle(parent: Instance, on: boolean, changed: (boolean) -> ()): (TextButton, (boolean) -> ())
	local track = Instance.new("TextButton")
	track.Name = "Toggle"
	track.AutoButtonColor = false
	track.Text = ""
	track.Size = UDim2.fromOffset(62, 30)
	track.BorderSizePixel = 0
	Ui.corner(track, 15)
	local edge = Instance.new("UIStroke")
	edge.Color = UiTheme.Color.Ink
	edge.Thickness = 2.5
	edge.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	edge.Parent = track
	local knob = knobBall(track, 30)
	local state = on
	local function show(animate: boolean)
		local color = if state then UiTheme.Color.Yes else UiTheme.Color.NavyLight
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
	Ui.bubble(track, 15)
	knob.ZIndex = track.ZIndex + 1
	Ui.pop(track, 1.07)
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

-- A stepper for a level from 0 to `steps`: a round minus, a slider track whose gold fill and
-- knob show the level, a round plus. `changed(level)` fires when the player steps it; the
-- returned function sets it.
function Ui.stepper(parent: Instance, steps: number, level: number, changed: (number) -> ()): (Frame, (number) -> ())
	local BUTTON, TRACK = 36, 120
	local holder = Instance.new("Frame")
	holder.Name = "Stepper"
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(BUTTON + 22 + TRACK + 22 + BUTTON, BUTTON)
	local value = math.clamp(level, 0, steps)
	local track = Instance.new("Frame")
	track.Name = "Track"
	track.AnchorPoint = Vector2.new(0, 0.5)
	track.Position = UDim2.new(0, BUTTON + 22, 0.5, 0)
	track.Size = UDim2.fromOffset(TRACK, 16)
	track.BackgroundColor3 = UiTheme.Color.Well
	track.BorderSizePixel = 0
	Ui.corner(track, 8)
	local edge = Instance.new("UIStroke")
	edge.Color = UiTheme.Color.Ink
	edge.Thickness = 2.5
	edge.Parent = track
	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.BackgroundColor3 = UiTheme.Color.Gold
	fill.BorderSizePixel = 0
	Ui.corner(fill, 8)
	fill.Parent = track
	Ui.bubble(fill, 8)
	track.Parent = holder
	local knob = knobBall(track, 28)
	local knobScale = Instance.new("UIScale")
	knobScale.Parent = knob
	local function show(animate: boolean)
		local t = value / steps
		local info = TweenInfo.new(if animate then 0.12 else 0, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(fill, info, { Size = UDim2.fromScale(t, 1) }):Play()
		TweenService:Create(knob, info, { Position = UDim2.fromScale(t, 0.5) }):Play()
	end
	local function step(by: number)
		local nextValue = math.clamp(value + by, 0, steps)
		if nextValue ~= value then
			value = nextValue
			show(true)
			changed(value)
		end
	end
	local minus = Ui.button(holder, "-", UiTheme.Color.Accent)
	minus.Size = UDim2.fromOffset(BUTTON, BUTTON)
	minus.Activated:Connect(function()
		step(-1)
	end)
	local plus = Ui.button(holder, "+", UiTheme.Color.Accent)
	plus.AnchorPoint = Vector2.new(1, 0)
	plus.Position = UDim2.fromScale(1, 0)
	plus.Size = UDim2.fromOffset(BUTTON, BUTTON)
	plus.Activated:Connect(function()
		step(1)
	end)
	-- the track itself: the knob swells under the pointer, and pressing or dragging along the
	-- track sets the level to the nearest step
	track.Active = true
	local swell = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local dragging = false
	local function to(x: number)
		local t = math.clamp((x - track.AbsolutePosition.X) / math.max(track.AbsoluteSize.X, 1), 0, 1)
		local nextValue = math.floor(t * steps + 0.5)
		if nextValue ~= value then
			value = nextValue
			show(true)
			changed(value)
		end
	end
	track.MouseEnter:Connect(function()
		TweenService:Create(knobScale, swell, { Scale = 1.18 }):Play()
	end)
	track.MouseLeave:Connect(function()
		if not dragging then
			TweenService:Create(knobScale, swell, { Scale = 1 }):Play()
		end
	end)
	track.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = true
			to(input.Position.X)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if dragging and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			to(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if dragging and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch) then
			dragging = false
			TweenService:Create(knobScale, swell, { Scale = 1 }):Play()
		end
	end)
	show(false)
	holder.Parent = parent
	return holder, function(v: number)
		value = math.clamp(v, 0, steps)
		show(true)
	end
end

local openPanel: any = nil -- the menu that's open, if one is

-- The world goes soft behind an open menu (this client only).
local blur: BlurEffect? = nil
local function menuBlur(): BlurEffect
	if blur == nil then
		local b = Instance.new("BlurEffect")
		b.Name = "MenuBlur"
		b.Size = 12
		b.Enabled = false
		b.Parent = Lighting
		blur = b
	end
	return blur :: BlurEffect
end

export type Panel = {
	gui: ScreenGui,
	body: Frame,
	Open: () -> (),
	Close: () -> (),
	IsOpen: () -> boolean,
	Closed: any,
}

export type PanelOptions = {
	dock: boolean?, -- sit at the right edge, narrow, with the world left clear (no dim, no blur)
}

function Ui.panel(name: string, title: string, options: PanelOptions?): Panel
	local docked = options ~= nil and options.dock == true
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
	backdrop.BackgroundTransparency = if docked then 1 else 0.72
	backdrop.AutoButtonColor = false
	backdrop.Text = ""
	backdrop.Parent = gui

	local bar = UiTheme.Bar[name] or UiTheme.Bar.Default
	local BAR = 52
	-- the whole panel is painted in the title bar's colours; the dark pane covers all but the bar
	local frame = Ui.tile(gui, {
		Name = "Panel",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.62, 0.8),
		BackgroundColor3 = Color3.new(1, 1, 1),
		Active = true, -- a tap on the menu itself doesn't close it
	})
	local barColor = Instance.new("UIGradient")
	barColor.Color = ColorSequence.new(bar[1], bar[2])
	barColor.Parent = frame
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(760, 560)
	limit.Parent = frame
	if docked then
		frame.AnchorPoint = Vector2.new(1, 0.5)
		frame.Position = UDim2.new(1, -14, 0.5, 0)
		frame.Size = UDim2.fromScale(0.36, 0.86)
		limit.MaxSize = Vector2.new(440, 620)
		limit.MinSize = Vector2.new(330, 0)
	end
	local scale = Instance.new("UIScale")
	scale.Parent = frame

	-- a light strip along the bar's top edge, and three slanted sheen stripes on its right half
	local sheenBox = Instance.new("Frame")
	sheenBox.Name = "Sheen"
	sheenBox.BackgroundTransparency = 1
	sheenBox.ClipsDescendants = true
	sheenBox.Position = UDim2.fromScale(0.5, 0)
	sheenBox.Size = UDim2.new(0.3, 0, 0, BAR)
	sheenBox.Parent = frame
	for i = 0, 2 do
		local stripe = Instance.new("Frame")
		stripe.AnchorPoint = Vector2.new(0.5, 0.5)
		stripe.Position = UDim2.fromScale(0.2 + i * 0.3, 0.5)
		stripe.Size = UDim2.fromScale(0.17 + i * 0.02, 2.2)
		stripe.Rotation = 24
		stripe.BackgroundColor3 = Color3.new(1, 1, 1)
		stripe.BackgroundTransparency = 0.8
		stripe.BorderSizePixel = 0
		stripe.Parent = sheenBox
	end

	local pane = Instance.new("Frame")
	pane.Name = "Pane"
	pane.Position = UDim2.fromOffset(0, BAR)
	pane.Size = UDim2.new(1, 0, 1, -BAR)
	pane.BackgroundColor3 = UiTheme.Color.Navy
	pane.BorderSizePixel = 0
	Ui.corner(pane, 14)
	pane.Parent = frame
	local square = Instance.new("Frame") -- squares the pane's top corners under the bar
	square.Name = "PaneTop"
	square.Position = UDim2.fromOffset(0, BAR)
	square.Size = UDim2.new(1, 0, 0, 16)
	square.BackgroundColor3 = UiTheme.Color.Navy
	square.BorderSizePixel = 0
	square.Parent = frame
	local line = Instance.new("Frame")
	line.Name = "BarLine"
	line.Position = UDim2.fromOffset(0, BAR - 3)
	line.Size = UDim2.new(1, 0, 0, 3)
	line.BackgroundColor3 = UiTheme.Color.Ink
	line.BorderSizePixel = 0
	line.Parent = frame

	Ui.text(frame, UiTheme.Font.Title, {
		Name = "Title",
		Position = UDim2.fromOffset(18, 8),
		Size = UDim2.new(1, -90, 0, 33),
		Text = title,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, true)
	local close = Ui.button(frame, "X", UiTheme.Color.Close)
	close.Name = "Close"
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.new(1, -10, 0, 7)
	close.Size = UDim2.fromOffset(36, 36)

	-- the darker well the content sits in
	local well = Instance.new("Frame")
	well.Name = "Well"
	well.Position = UDim2.fromOffset(10, BAR + 9)
	well.Size = UDim2.new(1, -20, 1, -(BAR + 19))
	well.BackgroundColor3 = UiTheme.Color.Well
	well.BorderSizePixel = 0
	Ui.corner(well, 12)
	local wellEdge = Instance.new("UIStroke")
	wellEdge.Color = UiTheme.Color.Ink
	wellEdge.Thickness = 2
	wellEdge.Parent = well
	well.Parent = frame

	local body = Instance.new("Frame")
	body.Name = "Body"
	body.BackgroundTransparency = 1
	body.Position = UDim2.fromOffset(18, BAR + 17)
	body.Size = UDim2.new(1, -36, 1, -(BAR + 35))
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
			menuBlur().Enabled = not docked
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
				menuBlur().Enabled = false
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
		Size = UDim2.new(0.28, 0, 0, 48),
		Active = true,
	})
	local limit = Instance.new("UISizeConstraint")
	limit.MinSize = Vector2.new(260, 48)
	limit.Parent = tile
	local hasButton = item.button ~= nil
	Ui.text(tile, UiTheme.Font.Title, {
		Position = UDim2.fromOffset(14, 12),
		Size = UDim2.new(1, if hasButton then -112 else -28, 1, -24),
		Text = item.text,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, true)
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
		b.Size = UDim2.fromOffset(80, 34)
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
