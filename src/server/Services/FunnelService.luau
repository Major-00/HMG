--!strict
-- FunnelService (Nov 10): the first-session funnel, sent to Roblox's analytics as onboarding
-- funnel steps (Creator Hub, Analytics, Funnels), so the bounce targets can be read from real
-- players: first lob under 10 seconds, first catch and first reveal under 60, first creature
-- placed under 3 minutes.
--   FunnelService.Step(player, name)   name: one of STEPS below
-- Each step is sent at most once per save (save `funnel`), in any order. Logging never throws
-- and never waits: a failed call is dropped.

local AnalyticsService = game:GetService("AnalyticsService")

local DataService = require(script.Parent.DataService)

local FunnelService = {}

local STEPS = {
	joined = { 1, "Joined" },
	lob = { 2, "First lob" },
	catch = { 3, "First catch" },
	reveal = { 4, "First reveal" },
	placed = { 5, "First creature placed" },
	upgrade = { 6, "First upgrade bought" },
	biome2 = { 7, "Reached the Windy Highlands" },
}

function FunnelService.Step(player: Player, name: string)
	local step = STEPS[name]
	local data = DataService.Get(player)
	if step == nil or data == nil or data.funnel[name] then
		return
	end
	DataService.Update(player, "funnel", function(funnel)
		funnel[name] = true
		return funnel
	end)
	task.spawn(function()
		pcall(function()
			AnalyticsService:LogOnboardingFunnelStepEvent(player, step[1], step[2])
		end)
	end)
end

function FunnelService.Start()
	DataService.Loaded:Connect(function(player)
		FunnelService.Step(player, "joined")
	end)
end

return FunnelService
