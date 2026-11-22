--!strict
-- SwingService: handles Swing(id): a Fungo toss id, or the id of the machine's pitch in play.
-- Every allowed tap is a hit (CLAUDE.md), one per cycle (PitchService):
-- +Power (x multiplier), the starter Cash (CashService.LobPaid), then distance from total Power, the on-land hook, and a HitResult.
-- The client has already drawn the hit; this confirms the numbers. Every other player gets
-- OtherHit (Nov 7), so they see the lob too: the toss, the crack and the flight down that lane.
-- The client sends only the id; every number is decided here, from stats only. Where the
-- player stands in the hitting zone never matters, only that they're on the launch pad.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Formulas = require(Shared.Formulas)
local HitZone = require(Shared.HitZone)
local Remotes = require(Shared.Remotes)
local Tuning = require(Shared.Config.Tuning)

local Services = script.Parent
local CashService = require(Services.CashService)
local DataService = require(Services.DataService)
local FunnelService = require(Services.FunnelService)
local LeaderboardService = require(Services.LeaderboardService)
local LandingService = require(Services.LandingService)
local PitchService = require(Services.PitchService)
local StatService = require(Services.StatService)

local SwingService = {}

local PAD_SLACK = 8 -- studs past the pad's forgiving border the server still accepts (latency)

local onSwing: (player: Player, id: unknown) -> ()
onSwing = function(player: Player, id: unknown)
	if type(id) ~= "number" then
		return
	end
	local data = DataService.Get(player)
	if data == nil then
		return -- never play on a save that isn't loaded
	end
	-- Lobs are only from the launch pad. The client already refuses a tap anywhere else; this
	-- stops a made-up one (with slack for a batter still walking when the tap left their device).
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root == nil or not root:IsA("BasePart") or (HitZone.clamp(root.Position) - root.Position).Magnitude > Tuning.World.PAD_MARGIN + PAD_SLACK then
		return
	end
	local hitId, holdFor = PitchService.ConsumePitch(player, id)
	if hitId == nil then
		if holdFor then
			-- A toss that came a moment before its cycle opened (network jitter): the player
			-- already saw it hit, so play it as soon as the cycle opens.
			task.delay(holdFor, onSwing, player, id)
		end
		return -- a repeat tap in the same cycle, a stale id, or no pitch in play
	end

	local _, tierIndex = Formulas.swingTier(data.power) -- the swing the batter's client plays (Power at the tap)
	local gain = Formulas.powerGain(StatService.GetMultiplier(player))
	local power = data.power + gain
	DataService.Update(player, "power", function()
		return power
	end)

	local landing = LandingService.Resolve(player, hitId, {
		from = 0,
		to = Formulas.distance(power, data),
		source = "hit",
	})
	local distance = landing.landedAt

	-- Hold the next ball until the ball-cam (flight, landing hold, return) is back. The client
	-- timed this cycle from its own tap, before this swing reached the server, so its camera is
	-- always back first. A skipped hold (Ready) can bring it forward, but never sooner than a
	-- hold of Reveal.MIN_SHOWN.
	local lead = PitchService.GetLead(player)
	PitchService.QueueNext(
		player,
		-- a catch adds its signal and the orb's return shot (Formulas.receiveTime)
		Formulas.ballCamTime(distance, Formulas.revealTime(landing.catch) + Formulas.receiveTime(landing.catch)) + lead,
		hitId,
		Formulas.ballCamTime(distance, Tuning.Reveal.MIN_SHOWN) + lead
	)
	local previousHighest = data.highestBiome

	DataService.Update(player, "lifetime", function(lifetime)
		lifetime.swings += 1
		lifetime.bestDistance = math.max(lifetime.bestDistance, distance)
		return lifetime
	end)
	LeaderboardService.ReportLob(player, distance)
	FunnelService.Step(player, "lob")
	if landing.catch then
		FunnelService.Step(player, "catch")
	end
	if landing.biomeIndex >= 2 then
		FunnelService.Step(player, "biome2")
	end
	local cashGained = CashService.LobPaid(player) -- the starter pay, until the home earns
	if landing.biomeIndex > previousHighest then
		DataService.Update(player, "highestBiome", function()
			return landing.biomeIndex
		end)
	end

	Remotes.Event("HitResult"):FireClient(player, {
		hitId = hitId,
		powerGained = gain,
		pitcherBonus = PitchService.GetPowerBonus(player), -- lets the client predict the next hit exactly
		segments = landing.segments,
		distance = distance,
		biomeIndex = landing.biomeIndex,
		catch = landing.catch, -- what was caught (HookTypes.Catch), nil when nothing was
		cashGained = cashGained, -- the starter Cash this lob paid (0 once your home earns)
	})
	local seen = {
		player = player.UserId,
		hitId = hitId,
		tier = tierIndex,
		segments = landing.segments,
		distance = distance,
	}
	for _, other in Players:GetPlayers() do
		if other ~= player then
			Remotes.Event("OtherHit"):FireClient(other, seen)
		end
	end
end

function SwingService.Start()
	Remotes.Event("Swing").OnServerEvent:Connect(onSwing)
end

return SwingService
