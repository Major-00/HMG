--!strict
-- Cutscene (Nov 7): the "this is a scene" frame. Begin() slides black bars in from the top and
-- bottom (letterbox), fades out the HUD, and hides the world's floating signs (home names, the
-- Collect sign, labels) and Roblox's own player list, chat and backpack; End() puts all of it
-- back exactly as it was. Local only. Nested calls are counted, so two scenes can't fight.
--   Cutscene.Begin()  Cutscene.End()  Cutscene.Active() -> boolean
--   Cutscene.BARS: the bars' height, as a share of the screen (each)

local Players = game:GetService("Players")
local StarterGui = game:GetService("StarterGui")
local TweenService = game:GetService("TweenService")

local Cutscene = {}

Cutscene.BARS = 0.11
local SLIDE = 0.3 -- seconds for the bars to slide in or out
-- Our HUD, by ScreenGui name. The reveal's own card (Reveal) stays.
local HUD = { "Hud", "Progress", "Cash", "Hands", "LobRings", "Toasts", "Shop", "RobuxShop", "CreaturesMenu", "IndexMenu", "RanksMenu", "SettingsMenu", "Tips",
	"BackpackGui", "TopbarStandard", "TopbarCentered" } -- the last three: the hotbar and its backpack button (Satchel, Nov 13)
local CORE = { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat, Enum.CoreGuiType.EmotesMenu }

local player = Players.LocalPlayer
local depth = 0
local gui: ScreenGui? = nil
local top: Frame
local bottom: Frame
local hidden: { Instance } = {}
local coreWas: { [Enum.CoreGuiType]: boolean } = {}

local function build()
	local g = Instance.new("ScreenGui")
	g.Name = "Cutscene"
	g.IgnoreGuiInset = true
	g.ResetOnSpawn = false
	g.DisplayOrder = 45 -- over the HUD and the reveal card, under the ball-cam's fade (50)
	local function bar(name: string, anchorY: number, y: number): Frame
		local f = Instance.new("Frame")
		f.Name = name
		f.AnchorPoint = Vector2.new(0, anchorY)
		f.Position = UDim2.fromScale(0, y)
		f.Size = UDim2.fromScale(1, 0)
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.Parent = g
		return f
	end
	top = bar("Top", 0, 0)
	bottom = bar("Bottom", 1, 1)
	g.Parent = player:WaitForChild("PlayerGui")
	gui = g
end

local function slide(share: number)
	local info = TweenInfo.new(SLIDE, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(top, info, { Size = UDim2.fromScale(1, share) }):Play()
	TweenService:Create(bottom, info, { Size = UDim2.fromScale(1, share) }):Play()
end

function Cutscene.Active(): boolean
	return depth > 0
end

function Cutscene.Begin()
	depth += 1
	if depth > 1 then
		return
	end
	if gui == nil then
		build()
	end
	slide(Cutscene.BARS)
	table.clear(hidden)
	local playerGui = player:FindFirstChild("PlayerGui")
	for _, name in HUD do
		local g = playerGui and playerGui:FindFirstChild(name)
		if g and g:IsA("ScreenGui") and g.Enabled then
			g.Enabled = false
			table.insert(hidden, g)
		end
	end
	-- floating signs: in the world, and the ones kept in our PlayerGui ("OPEN YOUR ORBS", the
	-- Collect sign: a BillboardGui still draws when the ScreenGui around it is disabled)
	if playerGui then
		for _, d in playerGui:GetDescendants() do
			if d:IsA("BillboardGui") and d.Enabled then
				d.Enabled = false
				table.insert(hidden, d)
			end
		end
	end
	for _, d in workspace:GetDescendants() do
		if d:IsA("BillboardGui") and d.Enabled then
			d.Enabled = false
			table.insert(hidden, d)
		end
	end
	for _, other in Players:GetPlayers() do
		local h = other.Character and other.Character:FindFirstChildOfClass("Humanoid")
		if h and h.DisplayDistanceType ~= Enum.HumanoidDisplayDistanceType.None then
			h:SetAttribute("CutsceneDisplay", h.DisplayDistanceType.Name)
			h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			table.insert(hidden, h)
		end
	end
	for _, t in CORE do
		local ok, on = pcall(StarterGui.GetCoreGuiEnabled, StarterGui, t)
		coreWas[t] = ok and on
		if ok and on then
			pcall(StarterGui.SetCoreGuiEnabled, StarterGui, t, false)
		end
	end
end

function Cutscene.End()
	if depth == 0 then
		return
	end
	depth -= 1
	if depth > 0 then
		return
	end
	slide(0)
	for _, item in hidden do
		if item.Parent == nil then
			continue
		end
		if item:IsA("ScreenGui") or item:IsA("BillboardGui") then
			item.Enabled = true
		elseif item:IsA("Humanoid") then
			local was = item:GetAttribute("CutsceneDisplay")
			item:SetAttribute("CutsceneDisplay", nil)
			if type(was) == "string" then
				item.DisplayDistanceType = (Enum.HumanoidDisplayDistanceType :: any)[was]
			end
		end
	end
	table.clear(hidden)
	for t, on in coreWas do
		if on then
			pcall(StarterGui.SetCoreGuiEnabled, StarterGui, t, true)
		end
	end
	table.clear(coreWas)
end

return Cutscene
