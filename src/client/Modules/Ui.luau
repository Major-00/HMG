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

-- The mock-up's finishing touches, as shapes (Roblox has no shadows of its own):
--   Ui.drop(target, radius, depth?)  a soft dark shadow just under a rounded shape, so it sits
--                                    on the screen instead of being pasted on it
--   Ui.rim(target, radius)           a thin light line just inside a coloured tile's outline
--   Ui.icon(parent, image, props)    a picture with its own soft shadow under it
function Ui.drop(target: GuiObject, radius: number | UDim, depth: number?): Frame
	-- a sibling just behind the target (a child would be drawn over the target's own face), so
	-- the target must already have its parent, its place and its size
	local d = Instance.new("Frame")
	d.Name = target.Name .. "Drop"
	d.AnchorPoint = target.AnchorPoint
	d.Position = target.Position + UDim2.fromOffset(0, depth or 4)
	d.Size = target.Size
	d.BackgroundColor3 = Color3.new(0, 0, 0)
	d.BackgroundTransparency = 0.62
	d.BorderSizePixel = 0
	d.ZIndex = target.ZIndex - 1
	local c = Instance.new("UICorner")
	c.CornerRadius = if typeof(radius) == "UDim" then radius else UDim.new(0, radius)
	c.Parent = d
	for _, child in target:GetChildren() do
		if child:IsA("UISizeConstraint") then
			child:Clone().Parent = d
		end
	end
	d.Parent = target.Parent
	return d
end

function Ui.rim(target: GuiObject, radius: number)
	local inner = Instance.new("Frame")
	inner.Name = "Rim"
	inner.BackgroundTransparency = 1
	inner.Position = UDim2.fromOffset(3, 3)
	inner.Size = UDim2.new(1, -6, 1, -6)
	inner.ZIndex = target.ZIndex
	Ui.corner(inner, math.max(radius - 3, 2))
	local line = Instance.new("UIStroke")
	line.Color = Color3.new(1, 1, 1)
	line.Transparency = 0.55
	line.Thickness = 1.5
	line.Parent = inner
	inner.Parent = target
end

function Ui.icon(parent: Instance, image: string, props: { [string]: any }): ImageLabel
	local icon = Instance.new("ImageLabel")
	icon.BackgroundTransparency = 1
	icon.Image = image
	icon.ScaleType = Enum.ScaleType.Fit
	for k, v in props do
		(icon :: any)[k] = v
	end
	-- its shadow: the same picture in black, a little lower, behind it
	local shadow = Instance.new("ImageLabel")
	shadow.Name = "Shadow"
	shadow.BackgroundTransparency = 1
	shadow.Image = image
	shadow.ImageColor3 = Color3.new(0, 0, 0)
	shadow.ImageTransparency = 0.68
	shadow.ScaleType = Enum.ScaleType.Fit
	shadow.AnchorPoint = icon.AnchorPoint
	shadow.Position = icon.Position + UDim2.fromOffset(0, 4)
	shadow.Size = icon.Size
	shadow.ZIndex = icon.ZIndex
	shadow.Parent = parent
	icon.Parent = parent
	return icon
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

-- The bubbly finish on a plain rounded bar or track (a slider's fill, a progress bar, a switch):
-- the bar's own colour runs light at the top to deep at the bottom, and a round-ended streak of
-- shine sits inside its top edge, following its curve. (The bar must not carry text: the shading
-- is a gradient on the bar itself.)
function Ui.bubble(target: GuiObject, _radius: number?)
	local shade = Instance.new("UIGradient")
	shade.Name = "Shade"
	shade.Rotation = 90
	shade.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(176, 176, 186))
	shade.Parent = target
	local streak = Instance.new("Frame")
	streak.Name = "Streak"
	streak.AnchorPoint = Vector2.new(0.5, 0)
	streak.Position = UDim2.new(0.5, 0, 0.14, 0)
	streak.Size = UDim2.new(1, -10, 0.2, 0)
	streak.BackgroundColor3 = Color3.new(1, 1, 1)
	streak.BackgroundTransparency = 0.45
	streak.BorderSizePixel = 0
	streak.ZIndex = target.ZIndex
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = streak
	streak.Parent = target
end

-- How much a shape may grow under the pointer: `amount` (1.09 = 9%) for a small one, but never
-- more than GROW pixels on its longer side, so a long bar swells by the same few pixels as a
-- small key instead of pushing out of its frame.
local GROW = 8
function Ui.lift(target: GuiObject, amount: number): number
	local size = target.AbsoluteSize
	local long = math.max(size.X, size.Y, 1)
	return 1 + math.min(amount - 1, GROW / long)
end

-- A small pop under the pointer: the shape grows a little while the mouse is on it.
function Ui.pop(target: GuiObject, amount: number?)
	local scale = Instance.new("UIScale")
	scale.Name = "Pop"
	scale.Parent = target
	local info = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	target.MouseEnter:Connect(function()
		scale.Scale = 1 -- measure it at rest
		TweenService:Create(scale, info, { Scale = Ui.lift(target, amount or 1.04) }):Play()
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

-- A button, built like the mock-up's: a real raised key, not a flat tile.
--   Edge    the dark outline, pill-rounded
--   Lip     the key's side: a deeper shade of its colour, showing as a band along the bottom
--   Face    the key's top: its colour running light to deep, sitting above the lip
--   Streak  a round-ended streak of shine inside the face's top edge, following its curve
--   Label   the text: white with a dark outline, centred on the face
-- Under the pointer the key springs up (bigger, brighter, a deeper shadow under it); pressed,
-- the face sinks onto its lip. Its colour says its job: NavyLight a quiet one, Accent (blue) an
-- everyday action, Yes (green) the one that spends or confirms, Close (red) closing and "Sure?".
-- The button's own Text, TextColor3 and FontFace are still what callers set; the label follows.
-- Ui.paint(button, color) changes its colour later.
local LIP = 0.13 -- the lip's share of the button's height

local function shades(button: GuiButton, lighten: number)
	local base = button:GetAttribute("Base") :: Color3
	local face = button:FindFirstChild("Face") :: Frame?
	local lip = button:FindFirstChild("Lip") :: Frame?
	if face == nil or lip == nil then
		button.BackgroundColor3 = base
		return
	end
	local white, black = Color3.new(1, 1, 1), Color3.new(0, 0, 0)
	local top = base:Lerp(white, 0.28 + lighten)
	local bottom = base:Lerp(white, lighten)
	local grad = face:FindFirstChildOfClass("UIGradient") :: UIGradient
	grad.Color = ColorSequence.new(top, bottom)
	lip.BackgroundColor3 = base:Lerp(black, 0.42)
end

function Ui.button(parent: Instance, label: string, color: Color3): TextButton
	local b = Instance.new("TextButton")
	b.BackgroundTransparency = 1
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.FontFace = UiTheme.Font.Title
	b.Text = label
	b.TextTransparency = 1 -- the Label child draws it, above the face
	b.TextColor3 = UiTheme.Color.Text
	b:SetAttribute("Base", color)
	local function pill(target: Instance)
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0.38, 0)
		c.Parent = target
	end
	pill(b)
	local edge = Instance.new("UIStroke")
	edge.Name = "Edge"
	edge.Color = UiTheme.Color.Ink
	edge.Thickness = 2.5
	edge.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	edge.Parent = b

	-- its shadow on whatever it sits on (deeper while the key is lifted under the pointer)
	-- (the button itself is see-through, so this shadow can be its first child)
	local drop = Instance.new("Frame")
	drop.Name = "Drop"
	drop.Position = UDim2.fromOffset(0, 3)
	drop.Size = UDim2.fromScale(1, 1)
	drop.BackgroundColor3 = Color3.new(0, 0, 0)
	drop.BackgroundTransparency = 0.62
	drop.BorderSizePixel = 0
	pill(drop)
	drop.Parent = b

	local lip = Instance.new("Frame")
	lip.Name = "Lip"
	lip.Size = UDim2.fromScale(1, 1)
	lip.BorderSizePixel = 0
	pill(lip)
	lip.Parent = b

	local face = Instance.new("Frame")
	face.Name = "Face"
	face.Size = UDim2.fromScale(1, 1 - LIP)
	face.BackgroundColor3 = Color3.new(1, 1, 1)
	face.BorderSizePixel = 0
	pill(face)
	local grad = Instance.new("UIGradient")
	grad.Rotation = 90
	grad.Parent = face
	face.Parent = b

	local streak = Instance.new("Frame")
	streak.Name = "Streak"
	streak.AnchorPoint = Vector2.new(0.5, 0)
	streak.Position = UDim2.fromScale(0.5, 0.09)
	streak.Size = UDim2.fromScale(0.9, 0.34)
	streak.BackgroundColor3 = Color3.new(1, 1, 1)
	streak.BorderSizePixel = 0
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = streak
	local fade = Instance.new("UIGradient") -- bright at its top edge, gone by its bottom: no hard line
	fade.Rotation = 90
	fade.Transparency = NumberSequence.new(0.42, 1)
	fade.Parent = streak
	streak.Parent = face

	local text = Instance.new("TextLabel")
	text.Name = "Label"
	text.BackgroundTransparency = 1
	text.AnchorPoint = Vector2.new(0.5, 0.5)
	text.Position = UDim2.fromScale(0.5, 0.5)
	text.Size = UDim2.new(1, -10, 0.76, 0)
	text.TextScaled = true
	text.FontFace = b.FontFace
	text.Text = label
	text.TextColor3 = b.TextColor3
	local ink = Instance.new("UIStroke")
	ink.Color = UiTheme.Color.Ink
	ink.Thickness = 2
	ink.Parent = text
	text.Parent = face
	b:GetPropertyChangedSignal("Text"):Connect(function()
		text.Text = b.Text
	end)
	b:GetPropertyChangedSignal("TextColor3"):Connect(function()
		text.TextColor3 = b.TextColor3
	end)
	b:GetPropertyChangedSignal("FontFace"):Connect(function()
		text.FontFace = b.FontFace
	end)
	shades(b, 0)

	local scale = Instance.new("UIScale")
	scale.Parent = b
	local quick = TweenInfo.new(0.09, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local spring = TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	local over, down = false, false
	local grown = 1.09 -- measured each time the pointer arrives (Ui.lift): long keys grow less
	local function show()
		local live = b.Active
		local lifted = over and live and not down
		-- under the pointer the key springs up off the screen: bigger, brighter, a deeper shadow
		TweenService:Create(scale, if lifted then spring else quick, { Scale = if lifted then grown elseif down and live then 2 - grown else 1 }):Play()
		TweenService:Create(drop, quick, {
			Position = UDim2.fromOffset(0, if lifted then 6 elseif down and live then 1 else 3),
			BackgroundTransparency = if lifted then 0.5 else 0.62,
		}):Play()
		-- pressed: the face sinks most of the way onto its lip
		TweenService:Create(face, quick, { Position = UDim2.fromScale(0, if down and live then LIP * 0.8 else 0) }):Play()
		shades(b, if lifted then 0.2 elseif over and live then 0.08 else 0)
	end
	b.MouseEnter:Connect(function()
		if not over then
			local was = scale.Scale
			scale.Scale = 1 -- measure it at rest
			grown = Ui.lift(b, 1.09)
			scale.Scale = was
		end
		over = true
		show()
	end)
	b.MouseLeave:Connect(function()
		over, down = false, false
		show()
	end)
	b.MouseButton1Down:Connect(function()
		down = true
		show()
	end)
	b.MouseButton1Up:Connect(function()
		down = false
		show()
	end)
	b.Activated:Connect(function()
		Sfx.play("click", 0.5)
	end)
	b.Parent = parent
	return b
end

function Ui.paint(button: GuiButton, color: Color3)
	button:SetAttribute("Base", color)
	shades(button, 0)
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
	Ui.bubble(track)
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
	backdrop.ZIndex = -1 -- under the menu's shadow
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
	Ui.drop(frame, 14, 9)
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
