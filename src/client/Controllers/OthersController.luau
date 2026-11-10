--!strict
-- OthersController (Nov 7): other players' lobs, so the launch pad never feels empty. The server
-- sends OtherHit to everyone but the batter (SwingService). Their swing animation already
-- reaches us (animations on a character replicate); this adds what only the batter's client drew:
--   * the toss: the ball leaves their glove hand at the swing's release and drops onto the
--     bat at contact (SwingData timing, counted from when the message arrives: it travels the
--     same way as their animation, batter -> server -> us, so the two stay together);
--   * at contact, the crack (from where they stand, quieter than our own) and the sparks;
--   * at Fungo.CONTACT_AT, the ball's flight down their lane (BallController.LaunchOther).
-- Never the ball-cam, the catch reveal or a banner: those are the batter's own. One toss per
-- player at a time; a single RenderStepped moves every toss in the air and does nothing when
-- none is. Visual and audio only.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HitZone = require(Shared:WaitForChild("HitZone"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Tuning = require(Shared:WaitForChild("Config"):WaitForChild("Tuning"))

local Controllers = script.Parent
local BallController = require(Controllers.BallController)
local StateController = require(Controllers.StateController)
local SwingData = require(Controllers.Parent:WaitForChild("Modules"):WaitForChild("SwingData"))

local CRACK_SOUND = "rbxasset://sounds/snap.wav"
local BALL_SIZE = 0.9
local FIELD = Vector3.zAxis
local VOLUME = 0.6 -- of the batter's own crack
local player = Players.LocalPlayer

local OthersController = {}

type Toss = {
	ball: Part,
	root: BasePart,
	hand: BasePart?,
	from: Vector3?, -- the hand at release
	point: Vector3, -- where the bat meets the ball, in the root's frame facing the field
	height: number,
	releaseAt: number,
	contactAt: number,
	launchAt: number,
	tier: any,
	contacted: boolean,
	hit: any,
}

local folder: Folder
local tosses: { [number]: Toss } = {} -- by UserId
local balls: { [number]: Part } = {}
local fx: Part
local sparks: ParticleEmitter
local stepping: RBXScriptConnection? = nil

local function settings(): any
	local data = StateController.Get()
	return data and data.settings or {}
end

local function ballFor(userId: number): Part
	local b = balls[userId]
	if b == nil then
		local p = Instance.new("Part")
		p.Name = "OtherToss"
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.new(BALL_SIZE, BALL_SIZE, BALL_SIZE)
		p.Color = Color3.fromRGB(250, 250, 245)
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Transparency = 1
		p.Parent = folder
		balls[userId] = p
		b = p
	end
	return b :: Part
end

local function strikeOf(t: Toss): Vector3
	local at = t.root.Position
	return CFrame.lookAt(at, at + FIELD):PointToWorldSpace(t.point)
end

local function crack(at: Vector3, tier: any)
	if settings().sfx == false then
		return
	end
	local holder = Instance.new("Attachment")
	holder.WorldPosition = at
	holder.Parent = workspace.Terrain
	local s = Instance.new("Sound")
	s.SoundId = CRACK_SOUND
	s.Volume = tier.crackVolume * VOLUME
	s.PlaybackSpeed = tier.crackPitch
	s.RollOffMaxDistance = 160
	s.Parent = holder
	s:Play()
	task.delay(2, function()
		holder:Destroy()
	end)
end

local function step()
	local now = os.clock()
	local any = false
	for userId, t in tosses do
		any = true
		if t.root.Parent == nil then
			t.ball.Transparency = 1
			tosses[userId] = nil
		elseif now >= t.launchAt then
			t.ball.Transparency = 1
			tosses[userId] = nil
			local strike = HitZone.clamp(strikeOf(t))
			local hit = t.hit
			BallController.LaunchOther(userId, strike, HitZone.lineOrigin(strike.X), hit.segments, hit.distance, t.tier.trailWidth)
		elseif now >= t.releaseAt then
			local strike = strikeOf(t)
			if t.from == nil then
				t.from = if t.hand then t.hand.Position else t.root.Position
				t.ball.Transparency = 0
			end
			if now < t.contactAt then
				local a = (now - t.releaseAt) / math.max(t.contactAt - t.releaseAt, 0.05)
				t.ball.Position = (t.from :: Vector3):Lerp(strike, a) + Vector3.new(0, 4 * t.height * a * (1 - a), 0)
			else
				t.ball.Position = strike -- the hit-stop: on the bat
				if not t.contacted then
					t.contacted = true
					crack(strike, t.tier)
					if t.tier.sparks > 0 then
						fx.Position = strike
						local budget = if settings().lowGraphics then 0.25 else 0.5
						sparks:Emit(math.max(1, math.floor(t.tier.sparks * budget)))
					end
				end
			end
		end
	end
	if not any and stepping then
		stepping:Disconnect()
		stepping = nil
	end
end

local function onOtherHit(hit: any)
	if type(hit) ~= "table" or type(hit.player) ~= "number" or type(hit.segments) ~= "table"
		or #hit.segments == 0 or type(hit.distance) ~= "number" then
		return
	end
	local batter = Players:GetPlayerByUserId(hit.player)
	local character = batter and batter.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if batter == nil or batter == player or root == nil or not root:IsA("BasePart") then
		return
	end
	local index = if type(hit.tier) == "number" then math.clamp(hit.tier, 1, #Tuning.Fungo.TIERS) else 1
	local tier = Tuning.Fungo.TIERS[index]
	local timing = SwingData.TIERS[index]
	local hand = (character :: Model):FindFirstChild("LeftHand") or (character :: Model):FindFirstChild("Left Arm")
	local now = os.clock()
	local old = tosses[hit.player]
	if old then
		old.ball.Transparency = 1
	end
	tosses[hit.player] = {
		ball = ballFor(hit.player),
		root = root,
		hand = if hand and hand:IsA("BasePart") then hand else nil,
		from = nil,
		point = timing.point,
		height = tier.tossHeight,
		releaseAt = now + timing.release,
		contactAt = now + timing.contact,
		launchAt = now + Tuning.Fungo.CONTACT_AT,
		tier = tier,
		contacted = false,
		hit = hit,
	}
	if stepping == nil then
		stepping = RunService.RenderStepped:Connect(step)
	end
end

function OthersController.Init()
	folder = Instance.new("Folder")
	folder.Name = "OtherBatters"
	folder.Parent = workspace
	fx = Instance.new("Part")
	fx.Name = "OtherSparks"
	fx.Anchored = true
	fx.CanCollide = false
	fx.CanQuery = false
	fx.CanTouch = false
	fx.Transparency = 1
	fx.Size = Vector3.new(0.2, 0.2, 0.2)
	fx.Parent = folder
	sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Rate = 0
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 245, 200), Color3.fromRGB(255, 170, 60))
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.35, 0)
	sparks.Lifetime = NumberRange.new(0.2, 0.4)
	sparks.Speed = NumberRange.new(14, 26)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Drag = 4
	sparks.Parent = fx
end

function OthersController.Start()
	Remotes.Event("OtherHit").OnClientEvent:Connect(onOtherHit)
	Players.PlayerRemoving:Connect(function(p)
		local b = balls[p.UserId]
		if b then
			b:Destroy()
			balls[p.UserId] = nil
		end
		tosses[p.UserId] = nil
	end)
end

return OthersController
