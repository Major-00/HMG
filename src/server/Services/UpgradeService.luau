--!strict
-- UpgradeService (Nov 10): the four upgrade ladders, bought with Cash (Tuning.Launchers, Orbs,
-- Rings, HomeTiers; one job each: the launcher's look, Luck, Lob Power a hit, creature slots).
--   BuyUpgrade(kind, tier) -> { ok, err? }   kind: "launcher" | "orb" | "ring" | "home"
-- Any tier above your own can be bought if you can afford it, skipping the ones between; the
-- price is that tier's own. The server checks the kind, the tier and the Cash, takes the Cash
-- and sets the tier; the client only asks. Where you stand doesn't matter to the server: the
-- stall, the rings and the home each open their own menu (client), and buying from elsewhere
-- would gain nothing.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Remotes = require(Shared.Remotes)
local Tuning = require(Shared.Config.Tuning)
local LauncherLook = require(Shared.LauncherLook)

local DataService = require(script.Parent.DataService)
local FunnelService = require(script.Parent.FunnelService)

local UpgradeService = {}

local MIN_GAP = 0.2 -- seconds between purchases, per player

-- kind -> its ladder and the save key that holds the tier
local LADDERS: { [string]: { ladder: { any }, key: string } } = {
	launcher = { ladder = Tuning.Launchers, key = "launcher" },
	orb = { ladder = Tuning.Orbs, key = "orb" },
	ring = { ladder = Tuning.Rings, key = "ring" },
	home = { ladder = Tuning.HomeTiers, key = "homeTier" },
}

local lastBuy: { [Player]: number } = {}

local function buy(player: Player, kind: unknown, tier: unknown): any
	if type(kind) ~= "string" or type(tier) ~= "number" or tier ~= tier or tier % 1 ~= 0 then
		return { ok = false, err = "bad" }
	end
	local entry = LADDERS[kind]
	if entry == nil then
		return { ok = false, err = "bad" }
	end
	local data = DataService.Get(player)
	if data == nil then
		return { ok = false, err = "not ready" }
	end
	local now = os.clock()
	if now - (lastBuy[player] or 0) < MIN_GAP then
		return { ok = false, err = "too soon" }
	end
	local current = (data :: any)[entry.key]
	if tier <= current then
		return { ok = false, err = "owned" }
	end
	local row = entry.ladder[tier]
	if row == nil then
		return { ok = false, err = "no such tier" }
	end
	if data.cash < row.cost then
		return { ok = false, err = "not enough Cash" }
	end
	lastBuy[player] = now
	DataService.Update(player, "cash", function(v)
		return v - row.cost
	end)
	DataService.Update(player, entry.key, function()
		return tier
	end)
	FunnelService.Step(player, "upgrade")
	if kind == "launcher" then
		-- the new launcher goes into the hand at once, not on the next respawn (Nov 13)
		local character = player.Character
		local handle = character and character:FindFirstChild("Bat")
		if handle and handle:IsA("BasePart") then
			local barrel = character:FindFirstChild("BatBarrel")
			LauncherLook.apply(handle, if barrel and barrel:IsA("BasePart") then barrel else nil, LauncherLook.keyFor(tier))
		end
	end
	return { ok = true, tier = tier }
end

function UpgradeService.Start()
	Remotes.Function("BuyUpgrade").OnServerInvoke = buy
	Players.PlayerRemoving:Connect(function(player)
		lastBuy[player] = nil
	end)
end

return UpgradeService
