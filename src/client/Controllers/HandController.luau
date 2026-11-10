--!strict
-- HandController (Nov 10; it replaces OrbagController: the Orbag is retired): the caught orb's
-- way home, and your hand slots on screen.
--   * The catch signal (CameraController.Caught): a pillar of light in the rarity's colour goes
--     up from the landing, a chime, "CAUGHT!".
--   * The return shot (CameraController.Receive): the glove arm goes up (SwingAnimator.OrbHold),
--     the orb streaks home down the lane into the hand (Orbag.STREAK_TIME), lands with a flash,
--     shakes there (Orbag.HOLD_TIME, harder the rarer) and flies into its hand slot. The orb
--     looks the same here as at the Reveal Cloud (Modules/OrbLook). A skip lands it at once.
--   * Hand slots: a row of small tiles at the bottom centre, one for each thing you carry, shown
--     only while you carry something and hidden during a lob. A slot's rim is its rarity's
--     colour. It holds the orb, then (same slot) the creature once the orb is opened at the
--     Reveal Cloud, and goes when the creature is placed at home or sold. No button, no count.
--     A slot counts once its orb arrives, not while it's still in the air. Every few seconds the
--     rarest orb's slot gives a shake.
--   * A tap on a slot shows what's in it: an orb says where to open it; a creature has Place
--     (your next tap in your home puts that one there, RevealController) and Sell (two taps;
--     SellCreature). A tap anywhere else closes it.
--   * Full (Formulas.handCap): a line says what to do, and "OPEN YOUR ORBS" bobs over the Reveal
--     Cloud while an orb is among them. While full the server catches nothing; the lob is never
--     blocked.
-- Visual only: the server owns what you carry (CatchService, CreatureService). No per-frame work
-- unless an orb is in flight or in the hand.
--   HandController.PlaceId()     -> the creature picked with Place (an id), or nil
--   HandController.Conceal(id)   -> that slot keeps showing its orb while it opens at the Reveal
--                                   Cloud, so the slot never gives the creature away early
--   HandController.Arrive(id)    -> the creature has come to your hand: the slot turns into it
--   HandController.PlaceChanged  -> Signal () when that pick changes

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local CreatureLook = require(Shared:WaitForChild("CreatureLook"))
local Creatures = require(Config:WaitForChild("Creatures"))
local Formulas = require(Shared:WaitForChild("Formulas"))
local Rarities = require(Config:WaitForChild("Rarities"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Signal = require(Shared:WaitForChild("Signal"))
local Tuning = require(Config:WaitForChild("Tuning"))
local UiTheme = require(Shared:WaitForChild("UiTheme"))

local Modules = script.Parent.Parent:WaitForChild("Modules")
local HomeZone = require(Shared:WaitForChild("HomeZone"))
local HeadLook = require(Modules:WaitForChild("HeadLook"))
local OrbLook = require(Modules:WaitForChild("OrbLook"))
local Sfx = require(Modules:WaitForChild("Sfx"))
local SwingAnimator = require(Modules:WaitForChild("SwingAnimator"))

local CameraController = require(script.Parent.CameraController)
local StateController = require(script.Parent.StateController)

local player = Players.LocalPlayer

local ORB = Color3.fromRGB(150, 240, 255)
local ORB_DEEP = Color3.fromRGB(40, 70, 160)
local INK = Color3.fromRGB(38, 44, 66)
-- the navy tile every icon sits on (design board, Buttons and controls)
local TILE_RIM = UiTheme.Color.Navy
local TILE_FACE = UiTheme.Color.Row
local CASH = UiTheme.Color.Text -- (a price is a number: off-white; green is kept for "yes")
local GREEN = UiTheme.Color.Yes
local SLOT = 56 -- a slot's side, pixels ...
local GAP = 8 -- ... the gap between slots ...
local BOTTOM = 18 -- ... and the row's distance from the bottom of the screen
local CARD_W = 250
local SHAKE_EVERY = 3 -- seconds between an orb slot's shakes
local RAINBOW = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 143, 163)),
	ColorSequenceKeypoint.new(0.25, Color3.fromRGB(255, 209, 102)),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(140, 233, 154)),
	ColorSequenceKeypoint.new(0.75, Color3.fromRGB(116, 192, 252)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(208, 169, 245)),
})

local HandController = {}
HandController.PlaceChanged = Signal.new()

type Coming = { orbId: number, rank: number, color: Color3 }
type Item = { id: number, kind: string, rank: number, rarity: string, species: string?, golden: boolean?, locked: boolean? } -- kind: "orb" or "creature"
type Slot = { button: TextButton, face: Frame, scale: UIScale, kind: string, rank: number }

local pendingByHit: { [number]: Coming } = {} -- caught orbs waiting for the camera to come back
local inFlight: { [number]: boolean } = {} -- orbIds on their way to the hand (no slot yet)
local rarityByRank: { [number]: any } = {}
for _, r in Rarities do
	rarityByRank[r.rank] = r
end

local gui: ScreenGui
local row: Frame
local slots: { [number]: Slot } = {} -- by orb / creature id (a creature keeps its orb's id)
local card: Frame
local cardStroke: UIStroke
local cardTitle: TextLabel
local cardLine: TextLabel
local placeButton: TextButton
local sellButton: TextButton
local openId: number? = nil -- the slot whose card is up
local placeId: number? = nil -- the creature picked with Place
local concealed: { [number]: boolean } = {} -- slots whose orb is opening right now (Conceal)
local sellArmed = false
local selling = false
local lobbing = false -- from your hit until the camera is back: the row is hidden
local lobToken = 0
local tip: TextLabel
local marker: BillboardGui? = nil
local caughtLabel: TextLabel
local caughtStroke: UIStroke
local caughtScale: UIScale
local sparks: ParticleEmitter
local sparkAt: Attachment
local wasFull = false

function HandController.PlaceId(): number?
	return placeId
end

-- What you carry, oldest catch first: orbs that have arrived, and creatures not placed yet. A
-- creature has its orb's id, so it sorts into the slot its orb had.
local function held(): { Item }
	local data = StateController.Get()
	local list: { Item } = {}
	if data then
		for _, orb in data.orbag or {} do
			if not inFlight[orb.id] then
				table.insert(list, { id = orb.id, kind = "orb", rank = orb.rank, rarity = orb.rarity })
			end
		end
		for _, c in data.creatures or {} do
			if c.x == nil and concealed[c.id] then
				-- still an orb on screen: it's opening over the cloud right now
				table.insert(list, { id = c.id, kind = "orb", rank = c.rank, rarity = c.rarity })
			elseif c.x == nil then
				table.insert(list, { id = c.id, kind = "creature", rank = c.rank, rarity = c.rarity, species = c.species, golden = c.golden, locked = c.locked })
			end
		end
	end
	table.sort(list, function(a, b)
		return a.id < b.id
	end)
	return list
end

local function cap(): number
	local data = StateController.Get()
	return if data then Formulas.handCap(data) else Tuning.Hands.START
end

local function money(n: number): string
	local s = tostring(math.floor(n + 0.5))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return "$" .. (if out:sub(1, 1) == "," then out:sub(2) else out)
end

-- "OPEN YOUR ORBS" bobbing over the Reveal Cloud, while your hands are full with an orb among them. Local only.
local function setMarker(on: boolean)
	if on and marker == nil then
		local markers = workspace:FindFirstChild("Map") and workspace.Map:FindFirstChild("Markers")
		local labels = markers and markers:FindFirstChild("Label")
		local anchor = labels and labels:FindFirstChild("Label_RevealCloud")
		if anchor == nil or not anchor:IsA("BasePart") then
			return
		end
		local b = Instance.new("BillboardGui")
		b.Name = "OpenOrbsMarker"
		b.Adornee = anchor
		b.Size = UDim2.fromOffset(260, 60)
		b.StudsOffsetWorldSpace = Vector3.new(0, 5, 0)
		b.AlwaysOnTop = true
		b.MaxDistance = 400
		local t = Instance.new("TextLabel")
		t.Size = UDim2.fromScale(1, 1)
		t.BackgroundTransparency = 1
		t.FontFace = UiTheme.Font.Banner
		t.TextScaled = true
		t.TextColor3 = ORB
		t.Text = "OPEN YOUR ORBS"
		local s = Instance.new("UIStroke")
		s.Thickness = 3
		s.Color = ORB_DEEP
		s.Parent = t
		t.Parent = b
		b.Parent = player:WaitForChild("PlayerGui")
		TweenService:Create(b, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), {
			StudsOffsetWorldSpace = Vector3.new(0, 7, 0),
		}):Play()
		marker = b
	elseif not on and marker then
		marker:Destroy()
		marker = nil
	end
end

local function showTip(text: string)
	local stroke = tip:FindFirstChildOfClass("UIStroke") :: UIStroke
	tip.Text = text
	tip.Visible = true
	tip.TextTransparency = 0
	stroke.Transparency = 0
	local id = (tip:GetAttribute("Shown") or 0) + 1
	tip:SetAttribute("Shown", id)
	task.delay(2.5, function()
		if tip:GetAttribute("Shown") ~= id then
			return
		end
		-- text and outline fade together (a UIStroke doesn't follow the text by itself)
		local fade = TweenInfo.new(0.3)
		TweenService:Create(tip, fade, { TextTransparency = 1 }):Play()
		TweenService:Create(stroke, fade, { Transparency = 1 }):Play()
		task.delay(0.3, function()
			if tip:GetAttribute("Shown") == id then
				tip.Visible = false
			end
		end)
	end)
end

local function corner(parent: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
end

-- A rim in the rarity's colour; Mythic's is its rainbow.
local function rim(parent: Instance, rank: number, thickness: number): UIStroke
	local s = Instance.new("UIStroke")
	s.Thickness = thickness
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = parent
	local g = Instance.new("UIGradient")
	g.Name = "Rainbow"
	g.Color = RAINBOW
	g.Rotation = 45
	g.Parent = s
	local function set(r: number)
		local top = r >= #Rarities
		s.Color = if top then Color3.new(1, 1, 1) else (rarityByRank[r] or Rarities[1]).color
		g.Enabled = top
	end
	set(rank)
	s:SetAttribute("Rank", rank)
	s:GetAttributeChangedSignal("Rank"):Connect(function()
		set(s:GetAttribute("Rank") :: number)
	end)
	return s
end

-- What a slot shows: the orb as a glowing ball in its colour, or the creature itself.
local function fill(slot: Slot, item: Item)
	for _, child in slot.face:GetChildren() do
		if not child:IsA("UICorner") then
			child:Destroy()
		end
	end
	slot.kind = item.kind
	slot.rank = item.rank
	if item.kind == "orb" then
		local color = OrbLook.color(item.rank)
		local orb = Instance.new("Frame")
		orb.Name = "Orb"
		orb.AnchorPoint = Vector2.new(0.5, 0.5)
		orb.Position = UDim2.fromScale(0.5, 0.5)
		orb.Size = UDim2.fromScale(0.7, 0.7)
		orb.BackgroundColor3 = Color3.new(1, 1, 1)
		orb.BorderSizePixel = 0
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(1, 0)
		round.Parent = orb
		local shade = Instance.new("UIGradient")
		shade.Color = ColorSequence.new(Color3.new(1, 1, 1):Lerp(color, 0.25), color:Lerp(Color3.new(0, 0, 0), 0.12))
		shade.Rotation = 55
		shade.Parent = orb
		local edge = Instance.new("UIStroke")
		edge.Thickness = 2
		edge.Color = color:Lerp(Color3.new(0, 0, 0), 0.4)
		edge.Parent = orb
		orb.Parent = slot.face
	else
		local view = Instance.new("ViewportFrame")
		view.Name = "Creature"
		view.Size = UDim2.fromScale(1, 1)
		view.BackgroundTransparency = 1
		view.Ambient = Color3.fromRGB(200, 200, 210)
		view.LightColor = Color3.new(1, 1, 1)
		view.LightDirection = Vector3.new(-0.4, -1, 0.6)
		local model = CreatureLook.build(item.species, item.golden)
		model.Parent = view
		local at, size = model:GetBoundingBox()
		local camera = Instance.new("Camera")
		camera.FieldOfView = 30
		-- a little to its left and above, looking at its face (it faces -Z)
		local away = Vector3.new(0.55, 0.3, -1).Unit * (size.Magnitude / 2) / math.sin(math.rad(15)) * 0.92
		camera.CFrame = CFrame.lookAt(at.Position + away, at.Position)
		camera.Parent = view
		view.CurrentCamera = camera
		view.Parent = slot.face
	end
end

local function pop(slot: Slot, strength: number)
	slot.scale.Scale = 1 + strength
	TweenService:Create(slot.scale, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Scale = 1 }):Play()
end

local function shake(slot: Slot, rank: number)
	local amp = 4 + rank * 3
	local info = TweenInfo.new(0.06, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3 + rank, true)
	slot.button.Rotation = -amp / 2
	local t = TweenService:Create(slot.button, info, { Rotation = amp / 2 })
	t:Play()
	t.Completed:Once(function()
		slot.button.Rotation = 0
	end)
end

local function closeCard()
	openId = nil
	sellArmed = false
	card.Visible = false
end

local function showCard(item: Item)
	local r = rarityByRank[item.rank] or Rarities[1]
	openId = item.id
	sellArmed = false
	cardStroke:SetAttribute("Rank", item.rank)
	local creature = item.kind == "creature"
	if creature then
		local price = if item.locked then 0 else Formulas.sellPrice(item)
		cardTitle.Text = Creatures.name(item.species, item.golden)
		cardLine.Text = `{r.displayName}  +{money(Formulas.creatureCash(item))} a second`
		sellButton.Visible = price > 0
		sellButton.Text = `Sell {money(price)}`
		placeButton.Size = if price > 0 then UDim2.new(0.5, -15, 0, 36) else UDim2.new(1, -20, 0, 36)
	else
		cardTitle.Text = `{r.displayName} Orb`
		cardLine.Text = "Open it at the Reveal Cloud"
	end
	cardLine.TextColor3 = if item.rank >= #Rarities then Color3.new(1, 1, 1) else r.color:Lerp(Color3.new(1, 1, 1), 0.35)
	placeButton.Visible = creature
	if not creature then
		sellButton.Visible = false
	end
	card.Size = UDim2.fromOffset(CARD_W, if creature then 112 else 66)
	-- over its slot, kept on screen
	local slot = slots[item.id]
	local x = if slot then slot.button.AbsolutePosition.X + SLOT / 2 - gui.AbsolutePosition.X else gui.AbsoluteSize.X / 2
	x = math.clamp(x, CARD_W / 2 + 8, math.max(CARD_W / 2 + 8, gui.AbsoluteSize.X - CARD_W / 2 - 8))
	card.Position = UDim2.new(0, x, 1, -(BOTTOM + SLOT + 12))
	card.Visible = true
	local scale = card:FindFirstChildOfClass("UIScale") :: UIScale
	scale.Scale = 0.8
	TweenService:Create(scale, TweenInfo.new(0.18, Enum.EasingStyle.Back), { Scale = 1 }):Play()
end

local function find(id: number): Item?
	for _, item in held() do
		if item.id == id then
			return item
		end
	end
	return nil
end

local function makeSlot(item: Item): Slot
	local button = Instance.new("TextButton")
	button.Name = `Slot_{item.id}`
	button.Size = UDim2.fromOffset(SLOT, SLOT)
	button.BackgroundColor3 = TILE_RIM
	button.AutoButtonColor = false
	button.Text = ""
	button.LayoutOrder = item.id
	corner(button, 12)
	local stroke = rim(button, item.rank, 3)
	stroke.Name = "Rim"
	local face = Instance.new("Frame")
	face.Name = "Face"
	face.AnchorPoint = Vector2.new(0.5, 0.5)
	face.Position = UDim2.fromScale(0.5, 0.5)
	face.Size = UDim2.new(1, -8, 1, -8)
	face.BackgroundColor3 = TILE_FACE
	face.BorderSizePixel = 0
	corner(face, 9)
	face.Parent = button
	local scale = Instance.new("UIScale")
	scale.Parent = button
	local slot: Slot = { button = button, face = face, scale = scale, kind = item.kind, rank = item.rank }
	fill(slot, item)
	button.Activated:Connect(function()
		if openId == item.id then
			closeCard()
			return
		end
		local now = find(item.id)
		if now then
			showCard(now)
		end
	end)
	button.Parent = row
	return slot
end

local function fullText(list: { Item }): string
	for _, item in list do
		if item.kind == "orb" then
			return "Hands full! Open your orbs at the Reveal Cloud"
		end
	end
	return "Hands full! Place a creature at home, or tap a slot to sell"
end

local function refresh()
	local list = held()
	local seen: { [number]: boolean } = {}
	local hasOrb = false
	for i, item in list do
		if i > Tuning.Hands.MAX then
			break -- (an old save may hold more than fits: the oldest show)
		end
		seen[item.id] = true
		hasOrb = hasOrb or item.kind == "orb"
		local slot = slots[item.id]
		if slot == nil then
			slots[item.id] = makeSlot(item)
		elseif slot.kind ~= item.kind then
			-- the orb was opened: its creature takes the same slot
			fill(slot, item)
			pop(slot, 0.3)
			if openId == item.id then
				closeCard()
			end
		end
	end
	for id, slot in slots do
		if not seen[id] then
			slot.button:Destroy()
			slots[id] = nil
		end
	end
	if openId and not seen[openId] then
		closeCard()
	end
	if placeId and (not seen[placeId] or (slots[placeId] :: Slot).kind ~= "creature") then
		placeId = nil
		HandController.PlaceChanged:Fire()
	end
	row.Visible = #list > 0 and not lobbing
	if not row.Visible and openId then
		closeCard()
	end
	local full = #list >= cap()
	setMarker(full and hasOrb)
	if full ~= wasFull then
		wasFull = full
		if full then
			showTip(fullText(list))
			Sfx.play("handsFull", 0.5)
		end
	end
end

function HandController.Conceal(id: number)
	concealed[id] = true
end

function HandController.Arrive(id: number)
	if concealed[id] then
		concealed[id] = nil
		refresh()
	end
end

local function hand(): BasePart?
	local character = player.Character
	local h = character and (character:FindFirstChild("LeftHand") or character:FindFirstChild("Left Arm"))
	return if h and h:IsA("BasePart") then h else nil
end

-- Where the orb sits in the raised glove hand: just past the fingertips.
local function palm(h: BasePart): Vector3
	return h.Position + h.CFrame.UpVector * (h.Size.Y / 2 + OrbLook.HAND_SIZE * 0.45)
end

-- The catch signal (Nov 7): a beam of light in the rarity's colour shoots up from the landing,
-- a chime (higher the rarer) and "CAUGHT!" on screen.
local function onCaught(hitId: number, landing: Vector3?)
	local c = pendingByHit[hitId]
	if c == nil or landing == nil then
		return
	end
	-- The beam waits for the camera to finish pulling back (CameraController, SIGNAL_PULL), then
	-- rises in one tween and fades in a second one that starts only after the first has ended
	-- (two tweens on the same property cancel each other).
	local o = Tuning.Orbag
	local height = 80
	local width = 2.5 + 0.4 * c.rank
	local up = CFrame.Angles(0, 0, math.pi / 2) -- a cylinder's axis is X: stand it up
	local pillar = Instance.new("Part")
	pillar.Name = "CatchPillar"
	pillar.Shape = Enum.PartType.Cylinder
	pillar.Material = Enum.Material.Neon
	pillar.Color = c.color -- the rarity's own colour, so it stands out against the sky
	pillar.Anchored = true
	pillar.CanCollide = false
	pillar.CanQuery = false
	pillar.CanTouch = false
	pillar.CastShadow = false
	pillar.Transparency = 0.1
	pillar.Size = Vector3.new(0.5, width, width)
	pillar.CFrame = CFrame.new(landing) * up
	local core = pillar:Clone() -- a white-hot core inside the coloured beam
	core.Name = "Core"
	core.Color = Color3.new(1, 1, 1)
	core.Size = Vector3.new(0.5, width * 0.45, width * 0.45)
	core.Parent = pillar
	task.delay(o.SIGNAL_PULL, function()
		pillar.Parent = workspace
		local rise = TweenInfo.new(o.BEAM_RISE, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(pillar, rise, {
			Size = Vector3.new(height, width, width),
			CFrame = CFrame.new(landing + Vector3.new(0, height / 2, 0)) * up,
		}):Play()
		TweenService:Create(core, rise, {
			Size = Vector3.new(height, width * 0.45, width * 0.45),
			CFrame = CFrame.new(landing + Vector3.new(0, height / 2, 0)) * up,
		}):Play()
		Sfx.play("zoom", 0.5, 0.9)
		Sfx.play("chime", 0.8, 0.85 + 0.08 * c.rank)
		task.delay(o.BEAM_RISE + o.BEAM_HOLD, function()
			local fade = TweenInfo.new(o.BEAM_FADE, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			TweenService:Create(pillar, fade, { Transparency = 1, Size = Vector3.new(height, width * 0.2, width * 0.2) }):Play()
			TweenService:Create(core, fade, { Transparency = 1, Size = Vector3.new(height, width * 0.1, width * 0.1) }):Play()
			task.delay(o.BEAM_FADE + 0.05, pillar.Destroy, pillar)
		end)
	end)

	-- "CAUGHT!" in white with a rarity-coloured outline: the plain rarity colour read like a
	-- greyed-out button for the low ones.
	caughtLabel.TextColor3 = Color3.new(1, 1, 1)
	caughtStroke.Color = c.color:Lerp(Color3.new(0, 0, 0), 0.35)
	caughtLabel.Visible = true
	caughtLabel.TextTransparency = 0
	caughtStroke.Transparency = 0
	caughtScale.Scale = 0.5
	TweenService:Create(caughtScale, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	local fadeOut = TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.5)
	TweenService:Create(caughtLabel, fadeOut, { TextTransparency = 1 }):Play()
	TweenService:Create(caughtStroke, fadeOut, { Transparency = 1 }):Play()
	task.delay(0.8, function()
		if caughtLabel.TextTransparency >= 1 then
			caughtLabel.Visible = false
		end
	end)
end

type Scene = { orbId: number, finish: () -> () }
local flyToHand: (hitId: number, c: Coming, orb: BasePart) -> ()
local scenes: { [number]: Scene } = {}

-- Ends the return (on time, skipped, or the camera never came): the orb is in its slot.
local function arrive(c: Coming)
	inFlight[c.orbId] = nil
	refresh()
	local slot = slots[c.orbId]
	if slot then
		pop(slot, 0.3)
	end
end

local function landInHand(hitId: number, c: Coming)
	pendingByHit[hitId] = nil
	lobbing = false
	arrive(c)
end

-- From the raised hand into its slot: the orb leaves the world as a glowing dot that flies down
-- the screen to where its slot is about to appear (the row comes back for it), so you see where
-- caught orbs go. Off screen, it just lands.
flyToHand = function(hitId: number, c: Coming, orb: BasePart)
	pendingByHit[hitId] = nil -- (still inFlight: it has no slot until it arrives)
	local camera = workspace.CurrentCamera
	local sp = camera:WorldToViewportPoint(orb.Position)
	local edge = camera:WorldToViewportPoint(orb.Position + camera.CFrame.RightVector * orb.Size.X / 2)
	orb:Destroy()
	lobbing = false
	refresh()
	if sp.Z <= 0 or not gui.Enabled then
		arrive(c)
		return
	end
	local inset = GuiService:GetGuiInset()
	local size = math.clamp(math.abs(edge.X - sp.X) * 2, 18, 90)
	local dot = Instance.new("Frame")
	dot.Name = "OrbToHand"
	dot.AnchorPoint = Vector2.new(0.5, 0.5)
	dot.Position = UDim2.fromOffset(sp.X - inset.X, sp.Y - inset.Y)
	dot.Size = UDim2.fromOffset(size, size)
	dot.BackgroundColor3 = Color3.new(1, 1, 1):Lerp(c.color, 0.6)
	dot.ZIndex = 10
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = dot
	local glow = Instance.new("UIStroke")
	glow.Thickness = 4
	glow.Color = c.color
	glow.Transparency = 0.2
	glow.Parent = dot
	dot.Parent = gui
	-- its slot is the next one on the right (the newest catch); the row is centred
	local n = math.min(#held(), Tuning.Hands.MAX - 1)
	local target = Vector2.new(gui.AbsoluteSize.X / 2 + n / 2 * (SLOT + GAP), gui.AbsoluteSize.Y - BOTTOM - SLOT / 2)
	local info = TweenInfo.new(0.42, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	local goal = { Position = UDim2.fromOffset(target.X, target.Y), Size = UDim2.fromOffset(SLOT * 0.6, SLOT * 0.6) }
	TweenService:Create(dot, info, goal):Play()
	task.delay(0.42, function()
		dot:Destroy()
		arrive(c)
	end)
end

-- The return shot (Nov 7): the glove hand is up; the orb drops out of the sky (it went up the
-- beam at the landing, so it comes down here: the same orb across the cut), slowing into the hand
-- the way a catch does, lands with a flash, shakes there (harder the rarer) and flies into its hand slot.
local function onReceive(hitId: number, seconds: number)
	local c = pendingByHit[hitId]
	local h = hand()
	if c == nil or h == nil then
		return
	end
	SwingAnimator.OrbHold(true)
	local o = Tuning.Orbag
	local orb = OrbLook.make(c.rank)
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(0, 0.5, 0)
	a0.Parent = orb
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, -0.5, 0)
	a1.Parent = orb
	local trail = Instance.new("Trail")
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Color = ColorSequence.new(c.color)
	trail.Transparency = NumberSequence.new(0, 1)
	trail.LightEmission = 1
	trail.Lifetime = 0.35
	trail.FaceCamera = true
	trail.WidthScale = NumberSequence.new(1.6, 0.2)
	trail.Parent = orb
	local from = palm(h) + Vector3.new(0, 20, 10) -- up in the sky, a little down the lane: it enters from the top of the shot
	orb.Position = from
	orb.Parent = workspace
	local stopLook = HeadLook.Track(function() -- your head follows it down
		return if orb.Parent then orb.Position else nil
	end)
	local light = orb:FindFirstChild("Glow") :: PointLight
	local delay = 0.15 -- the hand is up before the orb shows
	local t0 = os.clock()
	local landed = false
	local dipAt = -100 -- when it landed, if the orb gives by itself (no OrbCatch)
	local streaked = false
	local done = false
	local connection: RBXScriptConnection

	local function finish()
		if done then
			return
		end
		done = true
		connection:Disconnect()
		scenes[hitId] = nil
		SwingAnimator.OrbHold(false)
		stopLook()
		flyToHand(hitId, c, orb)
	end
	scenes[hitId] = { orbId = c.orbId, finish = finish }

	connection = RunService.RenderStepped:Connect(function()
		local now = os.clock() - t0
		local hh = hand()
		if hh == nil then
			finish()
			return
		end
		local target = palm(hh)
		if now < delay then
			orb.Position = from
		elseif now < delay + o.STREAK_TIME then
			if not streaked then
				streaked = true
				Sfx.play("streak", 0.5, 1)
			end
			local a = (now - delay) / o.STREAK_TIME
			local e = 1 - (1 - a) * (1 - a) -- fast out of the sky, slowing into the hand
			orb.Position = from:Lerp(target, e)
		elseif now < delay + o.STREAK_TIME + o.HOLD_TIME then
			if not landed then
				landed = true
				trail.Enabled = false
				Sfx.play("smack", 0.7, 1.15)
				-- the hand gives under it (OrbCatch); without the animation the orb sinks and
				-- springs back on its own
				if not SwingAnimator.OrbCatch() then
					dipAt = now
				end
				sparks.Color = ColorSequence.new(Color3.new(1, 1, 1), c.color)
				sparkAt.WorldPosition = target
				sparks:Emit(10 + 3 * c.rank)
				light.Brightness = 6
				TweenService:Create(light, TweenInfo.new(0.3), { Brightness = 1.5 }):Play()
			end
			local since = now - dipAt
			local give = if since < 0.3 then -0.55 * math.sin(since / 0.3 * math.pi) * (1 - since / 0.3) else 0
			orb.Position = target + Vector3.new(0, give, 0) + OrbLook.shake(c.rank, now)
		else
			finish()
		end
	end)
	-- the camera hands back after `seconds`; the scene ends with it at the latest
	task.delay(seconds + 0.5, finish)
end

local function onHit(result: any)
	if type(result) ~= "table" or type(result.hitId) ~= "number" then
		return
	end
	-- the row is out of the way for the whole lob (and comes back with the camera, or for the orb)
	lobbing = true
	lobToken += 1
	local token = lobToken
	refresh()
	-- A result that came after the camera was already back (a slow connection) would hide the
	-- row with nothing left to bring it back: once the ball-cam should be away, if it isn't,
	-- the row returns.
	task.delay(Tuning.Fungo.CONTACT_AT + Tuning.Fungo.CAMERA_BEAT + 0.6, function()
		if lobbing and lobToken == token and not CameraController.IsActive() then
			lobbing = false
			refresh()
		end
	end)
	task.delay(30, function() -- backup: a camera that never came back
		if lobbing and lobToken == token then
			lobbing = false
			refresh()
		end
	end)
	local catch = result.catch
	if type(catch) == "table" and type(catch.orbId) == "number" then
		local r = rarityByRank[catch.rank] or Rarities[1]
		inFlight[catch.orbId] = true -- no slot until it arrives
		pendingByHit[result.hitId] = { orbId = catch.orbId, rank = catch.rank, color = r.color }
		-- Backup: a camera that never came back (a respawn mid-flight) still lands it.
		task.delay(30, function()
			if pendingByHit[result.hitId] then
				pendingByHit[result.hitId] = nil
				inFlight[catch.orbId] = nil
				refresh()
			end
		end)
	elseif wasFull then
		showTip(fullText(held()))
	end
end

-- The camera is back on the batter. A return still playing (a tap skipped it) or one that never
-- started (the reveal was skipped, or the return shot couldn't find the hand) lands now.
local function onBack(hitId: number)
	lobbing = false
	local scene = scenes[hitId]
	if scene then
		scene.finish()
		return
	end
	local c = pendingByHit[hitId]
	if c then
		landInHand(hitId, c)
	else
		refresh()
	end
end

local function textButton(parent: Instance, name: string, color: Color3, textColor: Color3): TextButton
	local b = Instance.new("TextButton")
	b.Name = name
	b.BackgroundColor3 = color
	b.AutoButtonColor = true
	b.FontFace = UiTheme.Font.Title
	b.TextSize = 18
	b.TextColor3 = textColor
	corner(b, 10)
	local s = Instance.new("UIStroke")
	s.Thickness = 2
	s.Color = TILE_RIM
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = b
	b.Parent = parent
	return b
end

local function sell()
	local id = openId
	if id == nil or selling then
		return
	end
	if not sellArmed then
		-- two taps: the first asks
		sellArmed = true
		sellButton.Text = "Sure?"
		task.delay(3, function()
			if sellArmed and openId == id then
				local item = find(id)
				sellArmed = false
				if item then
					sellButton.Text = `Sell {money(Formulas.sellPrice(item))}`
				end
			end
		end)
		return
	end
	selling = true
	task.spawn(function()
		local ok, res = pcall(function()
			return Remotes.Function("SellCreature"):InvokeServer(id)
		end)
		selling = false
		if ok and type(res) == "table" and res.ok then
			Sfx.play("chime", 0.5, 1.3)
			if openId == id then
				closeCard()
			end
		else
			sellArmed = false
			showTip("That one can't be sold")
		end
	end)
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Hands"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	-- The hand slots: a centred row along the bottom. Only what you carry shows; empty slots
	-- aren't drawn.
	row = Instance.new("Frame")
	row.Name = "Slots"
	row.AnchorPoint = Vector2.new(0.5, 1)
	row.Position = UDim2.new(0.5, 0, 1, -BOTTOM)
	row.Size = UDim2.new(1, 0, 0, SLOT)
	row.BackgroundTransparency = 1
	row.Visible = false
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0, GAP)
	layout.Parent = row
	row.Parent = gui

	-- The card over a tapped slot.
	card = Instance.new("Frame")
	card.Name = "Card"
	card.AnchorPoint = Vector2.new(0.5, 1)
	card.Size = UDim2.fromOffset(CARD_W, 112)
	card.BackgroundColor3 = TILE_FACE
	card.Active = true -- a tap on it isn't a lob
	card.Visible = false
	card.ZIndex = 5
	corner(card, 14)
	Instance.new("UIScale").Parent = card
	cardStroke = rim(card, 1, 3)
	cardTitle = Instance.new("TextLabel")
	cardTitle.Name = "Title"
	cardTitle.Position = UDim2.fromOffset(10, 8)
	cardTitle.Size = UDim2.new(1, -20, 0, 24)
	cardTitle.BackgroundTransparency = 1
	cardTitle.FontFace = UiTheme.Font.Title
	cardTitle.TextSize = 22
	cardTitle.TextColor3 = Color3.new(1, 1, 1)
	cardTitle.ZIndex = 5
	cardTitle.Parent = card
	cardLine = Instance.new("TextLabel")
	cardLine.Name = "Line"
	cardLine.Position = UDim2.fromOffset(10, 34)
	cardLine.Size = UDim2.new(1, -20, 0, 20)
	cardLine.BackgroundTransparency = 1
	cardLine.FontFace = UiTheme.Font.Body
	cardLine.TextSize = 16
	cardLine.ZIndex = 5
	cardLine.Parent = card
	placeButton = textButton(card, "Place", GREEN, Color3.new(1, 1, 1))
	placeButton.Text = "Place"
	placeButton.Position = UDim2.new(0, 10, 1, -46)
	placeButton.Size = UDim2.new(0.5, -15, 0, 36)
	placeButton.ZIndex = 5
	sellButton = textButton(card, "Sell", TILE_RIM, CASH)
	sellButton.AnchorPoint = Vector2.new(1, 0)
	sellButton.Position = UDim2.new(1, -10, 1, -46)
	sellButton.Size = UDim2.new(0.5, -15, 0, 36)
	sellButton.ZIndex = 5
	local sellRim = sellButton:FindFirstChildOfClass("UIStroke") :: UIStroke
	sellRim.Color = UiTheme.Color.Rim
	card.Parent = gui
	placeButton.Activated:Connect(function()
		-- your next tap inside your home puts this one there (RevealController)
		placeId = openId
		closeCard()
		HandController.PlaceChanged:Fire()
		local lane = player:GetAttribute("Lane")
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if type(lane) == "number" and root and root:IsA("BasePart") then
			showTip(if HomeZone.inside(lane, root.Position) then "Tap your home's floor to place it" else "Walk into your home to place it")
		end
	end)
	sellButton.Activated:Connect(sell)
	-- a tap anywhere else closes the card (the tap still does what it does)
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed or openId == nil then
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			closeCard()
		end
	end)

	tip = Instance.new("TextLabel")
	tip.Name = "Tip"
	tip.AnchorPoint = Vector2.new(0.5, 1)
	tip.Position = UDim2.fromScale(0.5, 0.78) -- clear of the slots
	tip.Size = UDim2.fromScale(0.6, 0.065)
	tip.BackgroundTransparency = 1
	tip.FontFace = UiTheme.Font.Tip
	tip.TextScaled = true
	tip.TextColor3 = Color3.new(1, 1, 1)
	tip.Visible = false
	local ts = Instance.new("UIStroke")
	ts.Thickness = 2
	ts.Color = INK
	ts.Parent = tip
	tip.Parent = gui

	-- "CAUGHT!" for the catch signal
	caughtLabel = Instance.new("TextLabel")
	caughtLabel.Name = "Caught"
	caughtLabel.AnchorPoint = Vector2.new(0.5, 0.5)
	caughtLabel.Position = UDim2.fromScale(0.5, 0.3)
	caughtLabel.Size = UDim2.fromScale(0.4, 0.12)
	caughtLabel.BackgroundTransparency = 1
	caughtLabel.FontFace = UiTheme.Font.Banner
	caughtLabel.TextScaled = true
	caughtLabel.Text = "CAUGHT!"
	caughtLabel.Visible = false
	caughtStroke = Instance.new("UIStroke")
	caughtStroke.Thickness = 2.5
	caughtStroke.Color = INK
	caughtStroke.Parent = caughtLabel
	caughtScale = Instance.new("UIScale")
	caughtScale.Parent = caughtLabel
	caughtLabel.Parent = gui

	gui.Parent = player:WaitForChild("PlayerGui")

	-- sparks where the orb lands in the hand
	sparkAt = Instance.new("Attachment")
	sparkAt.Name = "OrbSparks"
	sparkAt.Parent = workspace.Terrain
	sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Rate = 0
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.35, 0)
	sparks.Lifetime = NumberRange.new(0.25, 0.5)
	sparks.Speed = NumberRange.new(8, 16)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Drag = 4
	sparks.Parent = sparkAt
end

function HandController.Init() end

function HandController.Start()
	build()
	Remotes.Event("HitResult").OnClientEvent:Connect(onHit)
	CameraController.Back:Connect(onBack)
	CameraController.Caught:Connect(onCaught)
	CameraController.Receive:Connect(onReceive)
	StateController.Changed:Connect(function(key)
		if key == "orbag" or key == "creatures" then
			refresh()
		end
	end)
	StateController.WaitForData()
	refresh()
	-- Now and then the rarest orb's slot shakes (harder the rarer), and full hands pulse. A
	-- timer, not per frame.
	task.spawn(function()
		while true do
			task.wait(SHAKE_EVERY)
			if row.Visible then
				local best: Slot? = nil
				for _, slot in slots do
					if slot.kind == "orb" and (best == nil or slot.rank > best.rank) then
						best = slot
					end
				end
				if best then
					shake(best, best.rank)
				end
				if wasFull then
					for _, slot in slots do
						pop(slot, 0.08)
					end
				end
			end
		end
	end)
end

return HandController
