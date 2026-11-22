--!strict
-- LeaderboardService (Nov 10): the leaderboard wall at the front of the hub (map part
-- Board_Leaderboard): Longest Launch (this week), Luckiest Catch (all time) and the countdown to
-- the next update. Server-side stats only: nothing here can be bought. Two more boards live in
-- the UI (the Ranks menu, CollectionController): Most Creatures and Top Cash, each with your own
-- rank (GetRanks).
--   LeaderboardService.ReportLob(player, distance)  -> a lob landed (SwingService)
--   LeaderboardService.ReportCatch(player, odds)    -> a catch's "1 in X" (CatchService)
-- Each player's own best is in their save (`week`, `lifetime.luckiest`); the boards are two
-- OrderedDataStores (Studio has its own). Writes are throttled per player and flushed when they
-- leave; the top of each is read every REFRESH seconds. Every DataStore call is wrapped: a
-- failed call just leaves the board as it was.

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage.Shared
local Remotes = require(Shared.Remotes)
local UiTheme = require(Shared.UiTheme)

local DataService = require(script.Parent.DataService)

local LeaderboardService = {}

local REFRESH = 90 -- seconds between reads of each board
local WRITE_GAP = 60 -- seconds between a player's writes to one board
local TOP = 3 -- three big rows read from across the hub; more would be too small
local WEEK = 7 * 24 * 60 * 60
-- Updates land on Saturdays (the plan): the countdown runs to the next Saturday, 16:00 UTC.
local UPDATE_WEEKDAY, UPDATE_HOUR = 7, 16 -- os.date's wday: 1 is Sunday

local PREFIX = if RunService:IsStudio() then "Studio_" else ""

type Row = { name: string, value: number, userId: number }

local RANKED = 50 -- how deep the UI boards look for your rank
local tops: { [string]: { Row } } = {} -- the last read of each board

local columns: { [string]: { rows: { TextLabel }, values: { TextLabel } } } = {}
local countdown: TextLabel? = nil
local dirty: { [Player]: { [string]: boolean } } = {}
local lastWrite: { [Player]: { [string]: number } } = {}
local names: { [number]: string } = {}

-- The week's key: weeks start on Saturday's update, so the weekly board resets with it.
local function weekKey(): string
	return tostring(math.floor((os.time() - (2 * 24 + UPDATE_HOUR) * 3600) / WEEK))
end

local STORES = { catch = "LuckiestCatch_v1", creatures = "MostCreatures_v1", cash = "TopCash_v1" }

local function store(board: string): OrderedDataStore?
	local name = if board == "launch" then `{PREFIX}LongestLaunch_{weekKey()}` else PREFIX .. STORES[board]
	local ok, s = pcall(function()
		return DataStoreService:GetOrderedDataStore(name)
	end)
	return if ok then s else nil
end

local function valueOf(player: Player, board: string): number
	local data = DataService.Get(player)
	if data == nil then
		return 0
	end
	if board == "launch" then
		return if data.week.key == weekKey() then data.week.best else 0
	elseif board == "creatures" then
		return #data.creatures
	elseif board == "cash" then
		return data.cash
	end
	return data.lifetime.luckiest
end

local function write(player: Player, board: string, force: boolean?)
	local now = os.clock()
	local last = lastWrite[player] and lastWrite[player][board] or 0
	if not force and now - last < WRITE_GAP then
		return
	end
	local value = math.floor(valueOf(player, board))
	local s = store(board)
	if s == nil or value <= 0 then
		return
	end
	lastWrite[player] = lastWrite[player] or {}
	lastWrite[player][board] = now
	if dirty[player] then
		dirty[player][board] = nil
	end
	local userId = player.UserId
	task.spawn(function()
		pcall(function()
			s:SetAsync(tostring(userId), value)
		end)
	end)
end

local function mark(player: Player, board: string)
	dirty[player] = dirty[player] or {}
	dirty[player][board] = true
end

function LeaderboardService.ReportLob(player: Player, distance: number)
	local data = DataService.Get(player)
	if data == nil then
		return
	end
	local key = weekKey()
	if data.week.key ~= key or distance > data.week.best then
		DataService.Update(player, "week", function(week)
			if week.key ~= key then
				week.key = key
				week.best = 0
			end
			week.best = math.max(week.best, distance)
			return week
		end)
		mark(player, "launch")
	end
end

function LeaderboardService.ReportCatch(player: Player, odds: number)
	local data = DataService.Get(player)
	if data == nil or odds <= data.lifetime.luckiest then
		return
	end
	DataService.Update(player, "lifetime", function(lifetime)
		lifetime.luckiest = odds
		return lifetime
	end)
	mark(player, "catch")
end

local function nameOf(userId: number): string
	if names[userId] == nil then
		local ok, name = pcall(function()
			return Players:GetNameFromUserIdAsync(userId)
		end)
		names[userId] = if ok then name else "Player"
	end
	return names[userId]
end

local function read(board: string, count: number): { Row }?
	local s = store(board)
	if s == nil then
		return nil
	end
	local ok, page = pcall(function()
		return s:GetSortedAsync(false, count):GetCurrentPage()
	end)
	if not ok then
		return nil
	end
	local rows = {}
	for _, entry in page do
		local userId = tonumber(entry.key) or 0
		-- names only for the rows that are shown (each lookup is a web call)
		table.insert(rows, { name = if #rows < 5 then nameOf(userId) else "", value = entry.value, userId = userId })
	end
	tops[board] = rows
	return rows
end

local function show(board: string, rows: { Row })
	local column = columns[board]
	if column == nil then
		return
	end
	for i, label in column.rows do
		local row = rows[i]
		if row then
			label.Text = `{i}. {row.name}`
			column.values[i].Text = if board == "launch" then UiTheme.format(row.value) else `1 in {UiTheme.format(row.value)}`
		else
			label.Text = if i == 1 then "Be the first!" else ""
			column.values[i].Text = ""
		end
	end
end

local function nextUpdate(): number
	local now = os.time()
	local t = os.date("!*t", now)
	local days = (UPDATE_WEEKDAY - t.wday) % 7
	local target = now - (t.hour * 3600 + t.min * 60 + t.sec) + days * 86400 + UPDATE_HOUR * 3600
	if target <= now then
		target += WEEK
	end
	return target
end

local function label(parent: Instance, font: Font, props: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextScaled = true
	t.TextColor3 = UiTheme.Color.Text
	for k, v in props do
		(t :: any)[k] = v
	end
	t.Parent = parent
	return t
end

local function build(): boolean
	local map = workspace:FindFirstChild("Map")
	local board = map and map:FindFirstChild("Board_Leaderboard", true)
	if board == nil or not board:IsA("BasePart") then
		warn("[LeaderboardService] The map has no Board_Leaderboard part; the boards aren't shown")
		return false
	end
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Leaderboards"
	gui.Face = Enum.NormalId.Front -- the side that faces the hub
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0
	local back = Instance.new("Frame")
	back.Size = UDim2.fromScale(1, 1)
	back.BackgroundColor3 = UiTheme.Color.Navy
	back.BorderSizePixel = 0
	back.Parent = gui
	local titles = { { "launch", "Longest Launch", "this week, in studs" }, { "catch", "Luckiest Catch", "all time" }, { "update", "Next Update", "" } }
	for i, info in titles do
		local column = Instance.new("Frame")
		column.BackgroundTransparency = 1
		-- inside the board's raised rim, and under the gold strip along its top
		column.Position = UDim2.fromScale((i - 1) * 0.31 + 0.045, 0.2)
		column.Size = UDim2.fromScale(0.29, 0.74)
		column.Parent = back
		label(column, UiTheme.Font.Banner, { Size = UDim2.fromScale(1, 0.26), Text = info[2], TextColor3 = if i == 1 then UiTheme.Color.Power elseif i == 2 then UiTheme.Color.Gold else UiTheme.Color.Text })
		label(column, UiTheme.Font.Body, { Position = UDim2.fromScale(0, 0.26), Size = UDim2.fromScale(1, 0.11), Text = info[3], TextColor3 = UiTheme.Color.TextDim })
		if info[1] == "update" then
			countdown = label(column, UiTheme.Font.Number, { Position = UDim2.fromScale(0, 0.42), Size = UDim2.fromScale(1, 0.32), Text = "" })
			label(column, UiTheme.Font.Body, { Position = UDim2.fromScale(0, 0.78), Size = UDim2.fromScale(1, 0.13), Text = "New creatures every Saturday", TextColor3 = UiTheme.Color.TextDim })
		else
			-- each row: the name on the left, the number on the right (each sized on its own)
			local rows, values = {}, {}
			for r = 1, TOP do
				local y = 0.4 + (r - 1) * 0.2
				rows[r] = label(column, UiTheme.Font.Title, {
					Position = UDim2.fromScale(0.02, y),
					Size = UDim2.fromScale(0.62, 0.18),
					Text = "",
					TextXAlignment = Enum.TextXAlignment.Left,
				})
				values[r] = label(column, UiTheme.Font.Number, {
					Position = UDim2.fromScale(0.66, y),
					Size = UDim2.fromScale(0.32, 0.18),
					Text = "",
					TextXAlignment = Enum.TextXAlignment.Right,
					TextColor3 = if info[1] == "launch" then UiTheme.Color.Power else UiTheme.Color.Gold,
				})
			end
			columns[info[1]] = { rows = rows, values = values }
		end
	end
	gui.Parent = board
	return true
end

local function tick()
	local at = nextUpdate() - os.time()
	if countdown then
		local d, h, m = at // 86400, at % 86400 // 3600, at % 3600 // 60
		countdown.Text = if d > 0 then `{d}d {h}h {m}m` else `{h}h {m}m {at % 60}s`
	end
end

-- The UI boards: the top five of each and where the caller stands (their own number is always
-- their live one, even before it's written).
local function ranks(player: Player): any
	local out = {}
	for _, board in { "creatures", "cash" } do
		local rows = tops[board] or {}
		local top = {}
		local rank: number? = nil
		for i, row in rows do
			if i <= 5 then
				table.insert(top, { name = row.name, value = row.value })
			end
			if row.userId == player.UserId then
				rank = i
			end
		end
		out[board] = { top = top, rank = rank, value = valueOf(player, board), beyond = RANKED }
	end
	return out
end

function LeaderboardService.Start()
	Remotes.Function("GetRanks").OnServerInvoke = ranks
	DataService.Changed:Connect(function(player, key)
		if key == "creatures" then
			mark(player, "creatures")
		elseif key == "cash" then
			mark(player, "cash")
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		for board in dirty[player] or {} do
			write(player, board, true)
		end
		dirty[player], lastWrite[player] = nil, nil
	end)
	-- without the wall in the map the scores are still written and read (the Ranks menu needs them)
	if build() then
		task.spawn(function() -- the countdown
			while true do
				tick()
				task.wait(1)
			end
		end)
	end
	task.spawn(function() -- the boards: write what changed, then read the top
		while true do
			for player, boards in dirty do
				for board in boards do
					write(player, board)
				end
			end
			for _, board in { "launch", "catch" } do
				local rows = read(board, TOP)
				if rows then
					show(board, rows)
				end
				task.wait(2)
			end
			for _, board in { "creatures", "cash" } do
				read(board, RANKED)
				task.wait(2)
			end
			task.wait(REFRESH)
		end
	end)
end

return LeaderboardService
