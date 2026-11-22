--!strict
-- BatService (Nov 7): where each batter's bat is. It rides on the back, diagonal over the right
-- shoulder (shared/BatBack.C0), and is in the right hand while the launcher is held: slot 1 of
-- Roblox's hotbar (Nov 13, ToolService; the client equips it by itself on the launch pad and a
-- Lob Ring stand, HandController). The server owns the bat's Motor6D (BatGrip, made by WorldService), so every
-- player sees the same thing:
--   * stepping onto the pad: after BatBack.DRAW_GRAB (the hand reaches the handle in the
--     FungoDraw animation the batter's client plays) the bat moves to the hand;
--   * stepping off: after BatBack.STOW_RELEASE the bat goes back on the back;
--   * on a home's Lob Ring stand (shared/RingZone): in the hand too, for the training swings.
-- The batter's own client makes the same move at the animation's marker without waiting for
-- this, so it never lags for them (FungoController). Checked ZONE_CHECK times a second; no
-- per-frame work. The attribute BatOut on the character says where the server has put it.
--   BatService.Stow(character) / BatService.Draw(character): put the bat there now.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage.Shared
local BatBack = require(Shared.BatBack)
local BatPose = require(Shared.BatPose)

local BatService = {}

local ZONE_CHECK = 0.1

type State = { out: boolean, want: boolean, at: number }
local states: { [Model]: State } = {}

local function grip(character: Model): Motor6D?
	local bat = character:FindFirstChild("Bat")
	local m = bat and bat:FindFirstChild("BatGrip")
	return if m and m:IsA("Motor6D") then m else nil
end

local function put(character: Model, out: boolean)
	local m = grip(character)
	if m == nil then
		return
	end
	if out then
		local hand = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
		if hand and hand:IsA("BasePart") then
			m.Part0 = hand
			m.C0 = BatPose.grip(BatPose.READY, hand.Name == "Right Arm")
		end
	else
		local torso = character:FindFirstChild("UpperTorso") or character:FindFirstChild("Torso")
		if torso and torso:IsA("BasePart") then
			m.Part0 = torso
			m.C0 = BatBack.C0
		end
	end
	character:SetAttribute("BatOut", out)
	local s = states[character]
	if s then
		s.out = out
	end
end

function BatService.Draw(character: Model)
	put(character, true)
end

function BatService.Stow(character: Model)
	put(character, false)
end

-- WorldService calls this once the bat is made.
function BatService.Track(character: Model)
	states[character] = { out = false, want = false, at = 0 }
	put(character, false)
	character.AncestryChanged:Connect(function(_, parent)
		if parent == nil then
			states[character] = nil
		end
	end)
end

local nextCheck = 0
local function step()
	local now = os.clock()
	if now < nextCheck then
		return
	end
	nextCheck = now + ZONE_CHECK
	for character, s in states do
		local root = character:FindFirstChild("HumanoidRootPart")
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		if root and root:IsA("BasePart") and humanoid then
			local tool = character:FindFirstChildOfClass("Tool")
			local want = humanoid.SeatPart == nil
				and humanoid.Health > 0
				and tool ~= nil
				and tool:GetAttribute("Kind") == "launcher"
			if want ~= s.want then
				s.want = want
				-- the moment the hand meets the handle in the draw or stow
				s.at = now + (if want then BatBack.DRAW_GRAB else BatBack.STOW_RELEASE)
			end
			if s.want ~= s.out and now >= s.at then
				put(character, s.want)
			end
		end
	end
end

function BatService.Init() end

function BatService.Start()
	RunService.Heartbeat:Connect(step)
	Players.PlayerRemoving:Connect(function(player)
		if player.Character then
			states[player.Character] = nil
		end
	end)
end

return BatService
