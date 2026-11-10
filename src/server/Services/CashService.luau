--!strict
-- CashService (Nov 7): Cash from the creatures in your home.
--   * Every second, each creature placed in your home earns Cash.PER_SECOND[its rarity] (a Golden Cash.GOLDEN times that). It goes
--     to `homeCash`, which waits at your home until you collect it.
--   * Step on your home's Collect pad (Cash.PAD_BACK behind the front fence, Cash.PAD_RADIUS
--     across) and everything waiting moves to `cash`.
--   * While you're away the home keeps earning, for up to Cash.OFFLINE_CAP: on load, the time
--     since the save was last current (`lastOnline`) is paid into `homeCash`.
--   * Until your home has earned its first Cash (lifetime.homeCashEarned), each lob pays
--     Cash.STARTER_PER_LOB straight into `cash` (SwingService calls LobPaid).
-- The server decides every amount; the client only shows them (CashController).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Formulas = require(ReplicatedStorage.Shared.Formulas)
local Tuning = require(ReplicatedStorage.Shared.Config.Tuning)

local Services = script.Parent
local DataService = require(Services.DataService)
local WorldService = require(Services.WorldService)

local CashService = {}

local TICK = 1 -- seconds between earnings
local PAD_CHECK = 0.2 -- seconds between Collect pad checks

-- Cash a second from this save's home.
function CashService.Rate(data: any): number
	local rate = 0
	for _, c in data.creatures do
		if c.x ~= nil then
			rate += Formulas.creatureCash(c)
		end
	end
	return rate
end

-- The middle of lane n's Collect pad, on the floor.
function CashService.PadCenter(lane: number): Vector3
	local h = Tuning.Homes
	return Vector3.new(h.FIRST_X + (lane - 1) * h.STEP + h.WIDTH / 2, 0, h.FRONT_Z - Tuning.Cash.PAD_BACK)
end

local function earn(player: Player, amount: number)
	if amount <= 0 then
		return
	end
	DataService.Update(player, "homeCash", function(v)
		return v + amount
	end)
	DataService.Update(player, "lifetime", function(lifetime)
		lifetime.homeCashEarned += amount
		return lifetime
	end)
end

local function addCash(player: Player, amount: number)
	DataService.Update(player, "cash", function(v)
		return v + amount
	end)
	DataService.Update(player, "lifetime", function(lifetime)
		lifetime.cashEarned += amount
		return lifetime
	end)
end

local function collect(player: Player)
	local data = DataService.Get(player)
	if data == nil or data.homeCash <= 0 then
		return
	end
	local amount = data.homeCash
	DataService.Update(player, "homeCash", function()
		return 0
	end)
	addCash(player, amount)
end

local function onPad(player: Player): boolean
	local lane = WorldService.GetLane(player)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if lane == nil or root == nil or not root:IsA("BasePart") then
		return false
	end
	local c = CashService.PadCenter(lane)
	local p = root.Position
	return p.Y < c.Y + 12 and Vector2.new(p.X - c.X, p.Z - c.Z).Magnitude <= Tuning.Cash.PAD_RADIUS
end

-- What the time away earned, once per load.
local function payAway(player: Player, data: any)
	if data.lastOnline <= 0 then
		return
	end
	local away = math.clamp(os.time() - data.lastOnline, 0, Tuning.Cash.OFFLINE_CAP)
	earn(player, math.floor(CashService.Rate(data) * away))
end

-- SwingService, after each lob: the starter pay, while the home hasn't earned anything yet.
-- Returns what it paid.
function CashService.LobPaid(player: Player): number
	local data = DataService.Get(player)
	if data == nil or data.lifetime.homeCashEarned > 0 then
		return 0
	end
	addCash(player, Tuning.Cash.STARTER_PER_LOB)
	return Tuning.Cash.STARTER_PER_LOB
end

function CashService.Start()
	DataService.Loaded:Connect(payAway)
	for _, player in Players:GetPlayers() do
		local data = DataService.Get(player)
		if data then
			payAway(player, data)
		end
	end
	task.spawn(function()
		while true do
			task.wait(TICK)
			for _, player in Players:GetPlayers() do
				local data = DataService.Get(player)
				if data then
					earn(player, CashService.Rate(data))
				end
			end
		end
	end)
	task.spawn(function()
		while true do
			task.wait(PAD_CHECK)
			for _, player in Players:GetPlayers() do
				if onPad(player) then
					collect(player)
				end
			end
		end
	end)
end

return CashService
