--!strict
-- HeadLook (Nov 7): your own character's head turns to follow something (the orb dropping into
-- your hand, the orb floating to the Reveal Cloud). It bends the Neck joint on top of whatever
-- animation plays, eased in and out, and never past a natural limit. Local only (what you see).
--   local stop = HeadLook.Track(function(): Vector3? return target end)
--   stop()   -- eases the head back and puts the joint back exactly as it was

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local HeadLook = {}

local MAX_YAW = math.rad(70)
local MAX_PITCH = math.rad(55)
local EASE = 10 -- how fast the head turns toward its target (higher is snappier)

local active: { stop: () -> (), kill: () -> () }? = nil

function HeadLook.Track(target: () -> Vector3?): () -> ()
	if active then
		active.kill() -- puts the joint back first, so this one starts from the real pose
	end
	local character = Players.LocalPlayer.Character
	local head = character and character:FindFirstChild("Head")
	-- The neck is a Motor6D on older rigs and an AnimationConstraint on Roblox's newer ones; on
	-- those the turn goes on the torso-side attachment (NeckRigAttachment), the same pivot.
	local neck = head and head:FindFirstChild("Neck")
	local torso: BasePart?
	local get: () -> CFrame
	local set: (CFrame) -> ()
	if neck and neck:IsA("Motor6D") and neck.Part0 then
		local motor = neck :: Motor6D
		torso = motor.Part0
		get = function()
			return motor.C0
		end
		set = function(cf)
			motor.C0 = cf
		end
	elseif neck and neck:IsA("AnimationConstraint") and neck.Attachment0 and neck.Attachment0.Parent:IsA("BasePart") then
		local attachment = neck.Attachment0 :: Attachment
		torso = attachment.Parent :: BasePart
		get = function()
			return attachment.CFrame
		end
		set = function(cf)
			attachment.CFrame = cf
		end
	else
		return function() end
	end
	local base = get()
	local yaw, pitch = 0, 0
	local releasing = false
	local done = false
	local connection: RBXScriptConnection
	local stopper: () -> ()
	local function finish()
		if done then
			return
		end
		done = true
		connection:Disconnect()
		if neck.Parent then
			set(base)
		end
		if active and active.stop == stopper then
			active = nil
		end
	end
	stopper = function()
		releasing = true
	end
	connection = RunService.RenderStepped:Connect(function(dt)
		if neck.Parent == nil or torso == nil or torso.Parent == nil then
			finish()
			return
		end
		local wantYaw, wantPitch = 0, 0
		local at = if releasing then nil else target()
		if at then
			-- the target in the torso's frame, from the neck joint
			local joint = (torso :: BasePart).CFrame * base
			local rel = joint:PointToObjectSpace(at)
			if rel.Magnitude > 0.1 then
				wantYaw = math.clamp(math.atan2(-rel.X, -rel.Z), -MAX_YAW, MAX_YAW)
				wantPitch = math.clamp(math.atan2(rel.Y, Vector2.new(rel.X, rel.Z).Magnitude), -math.rad(30), MAX_PITCH)
			end
		end
		local k = 1 - math.exp(-EASE * dt)
		yaw += (wantYaw - yaw) * k
		pitch += (wantPitch - pitch) * k
		set(base * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0))
		if releasing and math.abs(yaw) < 0.01 and math.abs(pitch) < 0.01 then
			finish()
		end
	end)
	active = { stop = stopper, kill = finish }
	return stopper
end

return HeadLook
