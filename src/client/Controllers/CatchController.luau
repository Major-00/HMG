--!strict
-- CatchController: the POV catch. When a landing catches something (HitResult.catch), the
-- landing hold becomes a short scripted shot seen through the creature's own eyes, live in the
-- real scene (no video): it flies down from above and lands near the orb, looks around the
-- biome for a while, spots the orb, moves in, and is pulled inside in a flash of light. The creature's body is never shown; the
-- vignette takes its rarity colour (the first hint) and the orb lights up in it.
--   Timed by Formulas.catchBeats (Tuning.Reveal.LOOK): the rarer, the longer it looks around
--   and the more steps it takes toward the orb. The full POV (Rare and up, a first catch) has a
--   longer flight down and a blink. Capture: the orb flashes with each step closer, then bangs its
--   light into its eyes (a white-out, eyes shut) and comes back glowing in the rarity's colour.
--   A tap skips at any point (CameraController.SkipReveal).
--   One template for every catch: the spot near the landing, the eye height and the look-around
--   are random each time. Visual only: the server has already decided the catch.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = Shared:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local Tuning = require(Config:WaitForChild("Tuning"))
local Formulas = require(Shared:WaitForChild("Formulas"))
local Sfx = require(script.Parent.Parent:WaitForChild("Modules"):WaitForChild("Sfx"))

local BallController = require(script.Parent.BallController)
local CameraController = require(script.Parent.CameraController)

local player = Players.LocalPlayer

local LANE_HALF = 37 -- the spot stays this far from the lane's centre (walls at 42.5)
local FULL_DROP = 16 -- studs above its landing spot the creature starts (full POV)
local SHORT_DROP = 9 -- and in the short one
local BASE_FOV = 70

type Shot = {
	hitId: number,
	full: boolean,
	scale: number, -- timeline seconds per real second
	orb: Vector3,
	eye: Vector3,
	sky: Vector3, -- where it starts, up in the air, before it flies down to `eye`
	stop: Vector3, -- where the creature ends up, just short of the orb
	away: Vector3, -- where it first looks (away from the orb)
	sweep: Vector3, -- where the look-around ends, before it spots the orb
	color: Color3,
	mythic: boolean,
	beats: Formulas.CatchBeats,
	banged: boolean, -- the bang's sound has played
	savedFov: number,
}

local CatchController = {}

local shot: Shot? = nil
local rng = Random.new()

local gui: ScreenGui
local lidTop: Frame
local lidBottom: Frame
local flash: Frame
local vignette: { Frame } = {}

local ambience: Sound? = nil -- the catch POV's hush, while it plays

local function smooth(a: number): number
	a = math.clamp(a, 0, 1)
	return a * a * (3 - 2 * a)
end

-- 0 before `a`, 1 after `b`, eased between.
local function span(t: number, a: number, b: number): number
	return smooth((t - a) / (b - a))
end

local function rotateY(v: Vector3, radians: number): Vector3
	return CFrame.Angles(0, radians, 0):VectorToWorldSpace(v)
end

local function flat(v: Vector3): Vector3
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 1e-3 then f.Unit else Vector3.zAxis
end

local function rayParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character :: Instance }
	return params
end

-- A spot near the orb where a creature could be: on the floor or a ledge, inside the lane, with
-- a clear view of the orb.
local function pickEye(orb: Vector3, radius: number): Vector3
	local params = rayParams()
	for _ = 1, 16 do
		local angle = rng:NextNumber(0, math.pi * 2)
		local r = radius * rng:NextNumber(0.8, 1.15)
		local p = orb + Vector3.new(math.cos(angle) * r, 0, math.sin(angle) * r)
		if math.abs(p.X) <= LANE_HALF then
			local down = workspace:Raycast(p + Vector3.new(0, 30, 0), Vector3.new(0, -60, 0), params)
			if down and down.Position.Y < orb.Y + 6 then
				local eye = down.Position + Vector3.new(0, rng:NextNumber(2.2, 4.5), 0)
				local toOrb = orb - eye
				local blocked = workspace:Raycast(eye, toOrb.Unit * (toOrb.Magnitude - 1), params)
				local roof = workspace:Raycast(eye, Vector3.new(0, 3, 0), params)
				if blocked == nil and roof == nil then
					return eye
				end
			end
		end
	end
	return orb + Vector3.new(0, 4, -radius) -- nothing better: behind the orb, looking down the lane
end

local function setLids(closed: number)
	local h = 0.5 * math.clamp(closed, 0, 1)
	lidTop.Size = UDim2.fromScale(1, h)
	lidBottom.Size = UDim2.fromScale(1, h)
	lidTop.Visible = h > 0
	lidBottom.Visible = h > 0
end

local function setVignette(color: Color3, strength: number)
	for _, edge in vignette do
		edge.BackgroundColor3 = color
		edge.BackgroundTransparency = 1 - 0.75 * math.clamp(strength, 0, 1)
		edge.Visible = strength > 0
	end
end

local function clearOverlay()
	setLids(0)
	setVignette(Color3.new(), 0)
	flash.BackgroundTransparency = 1
	gui.Enabled = false
end

-- The flight down: from the sky to the landing spot, easing in, wings beating (a bob that
-- fades as it lands) and a little dip on touchdown. Returns the position.
local function descent(s: Shot, t: number, landAt: number): Vector3
	local a = span(t, 0, landAt)
	local ease = 1 - (1 - a) ^ 2.2 -- fast at first, gentle at the end
	local pos = s.sky:Lerp(s.eye, ease)
	pos += Vector3.new(0, math.sin(t * 13) * 0.3 * (1 - a), 0)
	local dip = span(t, landAt, landAt + 0.12) - span(t, landAt + 0.12, landAt + 0.35)
	return pos - Vector3.new(0, 0.45 * dip, 0)
end

-- One choreography for every catch, timed by Formulas.catchBeats (the server times the next ball
-- by the same numbers): it flies down and lands, looks one way, a still pause, looks the other
-- (longer the rarer), snaps onto the orb and sizes it up, then steps in toward it, one step at a
-- time, the orb flashing brighter with each step. At `grab` the orb bangs its light into its
-- eyes: a white-out, the eyes shut (blinded, caught), and as the white clears the orb is glowing
-- in the rarity's colour.
type Beats = Formulas.CatchBeats

local WHITE = Color3.new(1, 1, 1)
local BANG = 0.07 -- the bang: the white slams in this fast ...
local WHITE_HOLD = 0.3 -- ... holds this long (blinded) ...
local WHITE_FADE = 0.55 -- ... and clears this slowly, onto the lit orb

local function scene(s: Shot, t: number, b: Beats): (CFrame, number)
	local settle = b.settle
	local grab = b.grab
	local blind = grab + BANG + WHITE_HOLD -- the white starts to clear
	-- Eyes: open from the start (it's flying in), maybe one blink after it lands; shut tight
	-- behind the white-out, opening again as it clears.
	local lids = 1 - span(t, 0, 0.15)
	if b.blink and t > b.blink - 0.1 and t < b.blink + 0.1 then
		lids = math.max(lids, 1 - math.abs(t - b.blink) / 0.09)
	end
	lids = math.max(lids, span(t, grab + 0.02, grab + 0.12) - span(t, blind - 0.05, blind + 0.35))
	setLids(lids)

	-- Where it looks: down at the ground it's coming to, one way, a pause, the other way, the orb.
	local toOrb = flat(s.orb - s.eye)
	local look: Vector3
	if t < b.spot then
		local first = span(t, settle, b.look1)
		local second = span(t, b.hold, b.look2)
		look = s.away:Lerp(s.sweep, first * 0.55 + second * 0.45).Unit
	else
		local a = math.clamp((t - b.spot) / 0.2, 0, 1)
		a = 1 - (1 - a) ^ 3 -- the head snaps round
		look = s.sweep:Lerp(toOrb, a).Unit
	end
	local pitch = -0.7 * (1 - span(t, 0.2, settle)) -- looking down on the way in
	-- A small nod as each head turn stops: the "sharp" beat of a bird's look.
	local nod = 0.06 * (span(t, b.look1 - 0.12, b.look1) - span(t, b.look1, b.look1 + 0.15))
	nod += 0.06 * (span(t, b.look2 - 0.12, b.look2) - span(t, b.look2, b.look2 + 0.15))
	pitch -= nod

	-- Where it is: the flight down, still while it looks, then it steps in on the orb: each step
	-- a little hop forward that lands with a dip, a beat of stillness between.
	local pos = descent(s, t, b.land)
	local walked = 0 -- 0..1 of the way to the orb
	local stepPulse = 0 -- 1 the moment a step lands, fading: the orb flashes with it
	if t > b.go then
		local into = math.min((t - b.go) / ((grab - b.go) / b.steps), b.steps)
		local k = math.floor(into)
		local f = into - k
		local hop = smooth(math.clamp(f / 0.7, 0, 1)) -- most of a step is the hop; the rest a pause
		walked = (k + (if k < b.steps then hop else 0)) / b.steps
		if k < b.steps then
			pos += Vector3.new(0, math.sin(math.clamp(f / 0.7, 0, 1) * math.pi) * 0.35, 0)
			local sinceLand = (f - 0.7) * (grab - b.go) / b.steps
			if sinceLand >= 0 then
				stepPulse = math.max(0, 1 - sinceLand / 0.18)
				pos -= Vector3.new(0, 0.12 * stepPulse, 0) -- the little dip as it lands
			end
		end
	end
	pos = pos:Lerp(s.stop, walked)
	if t > settle then
		pos += Vector3.new(0, math.sin(t * 5) * 0.04, 0) -- breathing
	end
	-- A little shake on touchdown.
	local thud = span(t, b.land, b.land + 0.05) - span(t, b.land + 0.05, b.land + 0.3)
	pos += Vector3.new(math.sin(t * 90) * 0.06, 0, math.cos(t * 80) * 0.06) * thud

	local lock = b.lock
	local target: Vector3
	if t >= lock then
		target = s.orb -- locked on
	else
		target = pos + look * 10 + Vector3.new(0, pitch * 10, 0)
	end
	-- A slight bank on the way down, and a curious head tilt while it sizes the orb up.
	local bank = 0.12 * math.sin(t * 2.2) * (1 - span(t, b.land * 0.45, b.land))
	local tilt = bank + 0.14 * (span(t, b.spot + 0.05, lock) - span(t, b.go, b.go + 0.3))

	-- The bang: the view recoils (thrown back and shaken) as the light hits; as the white clears
	-- it has backed off and looks at the lit orb.
	local recoil = span(t, grab, grab + 0.12) - span(t, grab + 0.12, blind)
	local shake = (1 - span(t, grab, blind + 0.2)) * (if t >= grab then 1 else 0)
	pos += (s.stop - s.orb).Unit * 0.8 * recoil
	pos += Vector3.new(math.sin(t * 70), math.cos(t * 83), math.sin(t * 61)) * 0.12 * shake
	if t > blind then
		local back = span(t, blind, b.total)
		pos += (s.stop - s.orb).Unit * 2.5 * back + Vector3.new(0, 0.8 * back, 0)
		target = s.orb
	end

	-- Field of view: wide in the air, a punch-in on spotting it, closing in as it steps, a hard
	-- punch on the bang, easing back as it looks at the lit orb.
	local fov = BASE_FOV + 8 * (1 - span(t, b.land * 0.3, b.land))
	fov -= 12 * (span(t, b.spot, lock - 0.05) - span(t, lock, b.go) * 0.5)
	fov -= 10 * walked * (1 - span(t, grab, blind))
	fov += 14 * recoil
	fov -= 8 * (span(t, blind, blind + 0.3) - span(t, blind + 0.3, b.total))

	-- The vignette (rarity hint) all along; the orb stays white until the bang, flashing
	-- brighter with each step closer, and comes back in the rarity's colour once the white clears.
	setVignette(s.color, span(t, 0.05, 0.5) * (1 - span(t, blind, b.total) * 0.5))
	if t < grab then
		local build = walked
		local glow = 0.2 * span(t, b.spot, lock) + 0.35 * build + 0.6 * stepPulse
		BallController.SetGlow(s.hitId, WHITE, math.clamp(glow, 0, 1))
		-- each step's flash spills onto the view a little
		flash.BackgroundTransparency = 1 - 0.35 * stepPulse * build
	else
		BallController.SetGlow(s.hitId, s.color, 1)
		local white = span(t, grab, grab + BANG) - span(t, blind, blind + WHITE_FADE)
		flash.BackgroundTransparency = 1 - white
	end
	if t >= grab and not s.banged then
		s.banged = true
		if ambience then
			ambience:Destroy()
			ambience = nil
		end
		if Sfx.play("catchFlash", 0.8) == nil then -- (stock clips until the game's own is uploaded)
			Sfx.play("smack", 0.9, 0.7)
			Sfx.play("zoom", 0.6, 1.3)
		end
	end

	return CFrame.lookAt(pos, target) * CFrame.Angles(0, 0, tilt), fov
end

local function revealCamera(hitId: number, elapsed: number): CFrame?
	local s = shot
	if s == nil or s.hitId ~= hitId then
		return nil
	end
	if s.mythic then
		s.color = Color3.fromHSV((os.clock() * 0.35) % 1, 0.65, 1) -- Mythic's rainbow
	end
	local t = elapsed * s.scale
	local cf, fov = scene(s, t, s.beats)
	workspace.CurrentCamera.FieldOfView = fov
	return cf
end

local function onRevealStarted(hitId: number, landing: Vector3, seconds: number, catch: any)
	if type(catch) ~= "table" or type(catch.rarity) ~= "string" then
		return
	end
	local rarity = Rarities[1]
	for _, r in Rarities do
		if r.id == catch.rarity then
			rarity = r
		end
	end
	local full = catch.full == true
	local beats = Formulas.catchBeats(catch)
	local eye = pickEye(landing, if full then 16 else 9)
	local toOrb = flat(landing - eye)
	local side = if rng:NextNumber() < 0.5 then 1 else -1
	-- It flies in from above and a little behind, under anything overhead.
	local drop = if full then FULL_DROP else SHORT_DROP
	local up = workspace:Raycast(eye, Vector3.new(0, drop, 0), rayParams())
	local rise = if up then math.max(up.Distance - 1.5, 2) else drop
	local sky = eye + Vector3.new(0, rise, 0) - toOrb * (rise * 0.4)
	local previous = shot
	shot = {
		hitId = hitId,
		full = full,
		scale = beats.total / math.max(seconds, 0.1), -- 1: the hold is timed by the same beats
		beats = beats,
		banged = false,
		orb = landing,
		eye = eye,
		sky = sky,
		stop = landing - toOrb * 1.8 + Vector3.new(0, 0.5, 0),
		away = rotateY(toOrb, side * rng:NextNumber(1.9, 2.6)),
		sweep = rotateY(toOrb, side * rng:NextNumber(0.6, 0.9)),
		color = rarity.color,
		mythic = rarity.id == "mythic",
		savedFov = if previous then previous.savedFov else workspace.CurrentCamera.FieldOfView,
	}
	gui.Enabled = true
	setLids(0) -- eyes open: it's flying in
	-- the hush while it looks around, until the bang
	if ambience then
		ambience:Destroy()
	end
	ambience = Sfx.loop("catchAmbience", 0.5)
end

local function onRevealEnded(hitId: number, _skipped: boolean)
	local s = shot
	if s == nil or s.hitId ~= hitId then
		return
	end
	shot = nil
	if ambience then
		ambience:Destroy()
		ambience = nil
	end
	workspace.CurrentCamera.FieldOfView = s.savedFov
	BallController.SetGlow(hitId, s.color, 1) -- the catch stays glowing inside the orb
	clearOverlay()
end

function CatchController.Init() end

local function edge(name: string, size: UDim2, position: UDim2, rotation: number): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.BorderSizePixel = 0
	f.Size = size
	f.Position = position
	f.Visible = false
	local g = Instance.new("UIGradient")
	g.Rotation = rotation -- opaque at the screen's edge, clear toward the middle
	g.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	g.Parent = f
	f.Parent = gui
	return f
end

function CatchController.Start()
	gui = Instance.new("ScreenGui")
	gui.Name = "CatchPOV"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 40 -- under the ball-cam's fade
	gui.Enabled = false

	local thick = 0.24
	table.insert(vignette, edge("Top", UDim2.fromScale(1, thick), UDim2.fromScale(0, 0), 90))
	table.insert(vignette, edge("Bottom", UDim2.fromScale(1, thick), UDim2.fromScale(0, 1 - thick), -90))
	table.insert(vignette, edge("Left", UDim2.fromScale(thick * 0.6, 1), UDim2.fromScale(0, 0), 0))
	table.insert(
		vignette,
		edge("Right", UDim2.fromScale(thick * 0.6, 1), UDim2.fromScale(1 - thick * 0.6, 0), 180)
	)

	local function lid(name: string, anchorY: number): Frame
		local f = Instance.new("Frame")
		f.Name = name
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.AnchorPoint = Vector2.new(0, anchorY)
		f.Position = UDim2.fromScale(0, anchorY)
		f.Size = UDim2.fromScale(1, 0)
		f.Visible = false
		-- A soft edge, so the lid reads as an eyelid and not a letterbox.
		local soft = Instance.new("Frame")
		soft.BackgroundColor3 = Color3.new(0, 0, 0)
		soft.BorderSizePixel = 0
		soft.Size = UDim2.fromScale(1, 0.25)
		soft.Position = if anchorY == 0 then UDim2.fromScale(0, 1) else UDim2.fromScale(0, -0.25)
		local g = Instance.new("UIGradient")
		g.Rotation = if anchorY == 0 then 90 else -90
		g.Transparency = NumberSequence.new(0, 1)
		g.Parent = soft
		soft.Parent = f
		f.Parent = gui
		return f
	end
	lidTop = lid("LidTop", 0)
	lidBottom = lid("LidBottom", 1)

	flash = Instance.new("Frame")
	flash.Name = "Flash"
	flash.BackgroundColor3 = Color3.new(1, 1, 1)
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.Size = UDim2.fromScale(1, 1)
	flash.Parent = gui

	gui.Parent = player:WaitForChild("PlayerGui")

	CameraController.SetRevealCamera(revealCamera)
	CameraController.RevealStarted:Connect(onRevealStarted)
	CameraController.RevealEnded:Connect(onRevealEnded)
	assert(Tuning.Reveal.LOOK.STEP_TIME > 0, "Reveal.LOOK times must be positive")
end

return CatchController
