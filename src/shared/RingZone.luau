--!strict
-- RingZone: where each home's Lob Rings are (Tuning.RingTraining): the spot you stand on, in front
-- of your fence, and the ring you hit through, RING_AHEAD farther along +X.
--   RingZone.stand(lane)           -> the stand's spot on the floor
--   RingZone.centre(lane)          -> the middle of the ring
--   RingZone.hang(lane)            -> where the served orb hangs, in front of the batter
--   RingZone.onStand(lane, pos)    -> true while `pos` is on that home's stand
--   RingZone.onAnyStand(pos)       -> true on any home's stand (the bat is in the hand there)

local Tuning = require(script.Parent:WaitForChild("Config"):WaitForChild("Tuning"))

local RingZone = {}

function RingZone.stand(lane: number): Vector3
	local t, h = Tuning.RingTraining, Tuning.Homes
	return Vector3.new(h.FIRST_X + (lane - 1) * h.STEP + t.STAND_X, 0, t.STAND_Z)
end

function RingZone.centre(lane: number): Vector3
	local t = Tuning.RingTraining
	local stand = RingZone.stand(lane)
	return Vector3.new(stand.X + t.RING_AHEAD, t.CENTRE_Y, t.RING_Z)
end

-- In front of a batter who faces +X, a little to their right, at the height the bat meets it.
function RingZone.hang(lane: number): Vector3
	local f = Tuning.Fungo
	local stand = RingZone.stand(lane)
	return Vector3.new(stand.X + f.STRIKE_FORWARD, Tuning.World.STRIKE_HEIGHT + 0.5, stand.Z + f.STRIKE_SIDE)
end

function RingZone.onStand(lane: number, pos: Vector3): boolean
	local stand = RingZone.stand(lane)
	local dx, dz = pos.X - stand.X, pos.Z - stand.Z
	return dx * dx + dz * dz <= Tuning.RingTraining.ZONE ^ 2
end

function RingZone.onAnyStand(pos: Vector3): boolean
	for lane = 1, Tuning.World.LANE_COUNT do
		if RingZone.onStand(lane, pos) then
			return true
		end
	end
	return false
end

return RingZone
