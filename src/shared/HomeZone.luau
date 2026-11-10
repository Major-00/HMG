--!strict
-- HomeZone: where each home is (Tuning.Homes). Home n is lane n's: five in a row across the back
-- of the hub. The server uses it to check a placement; the client to know when you're home.
--   HomeZone.floor(lane)             -> x0, x1, z0, z1: the floor inside the fence, where creatures stand
--   HomeZone.inside(lane, position)  -> true while `position` is within the home's fence (a little slack)
--   HomeZone.clamp(lane, position)   -> the nearest spot on the home's floor

local Tuning = require(script.Parent.Config.Tuning)

local HomeZone = {}

local SLACK = 2 -- studs outside the fence that still count as standing in the home

function HomeZone.floor(lane: number): (number, number, number, number)
	local h = Tuning.Homes
	local x0 = h.FIRST_X + (lane - 1) * h.STEP
	return x0 + h.MARGIN, x0 + h.WIDTH - h.MARGIN, h.FRONT_Z - h.DEPTH + h.MARGIN, h.FRONT_Z - h.MARGIN
end

function HomeZone.inside(lane: number, position: Vector3): boolean
	local h = Tuning.Homes
	local x0 = h.FIRST_X + (lane - 1) * h.STEP
	return position.X >= x0 - SLACK
		and position.X <= x0 + h.WIDTH + SLACK
		and position.Z >= h.FRONT_Z - h.DEPTH - SLACK
		and position.Z <= h.FRONT_Z + SLACK
end

function HomeZone.clamp(lane: number, position: Vector3): Vector3
	local x0, x1, z0, z1 = HomeZone.floor(lane)
	return Vector3.new(math.clamp(position.X, x0, x1), 0, math.clamp(position.Z, z0, z1))
end

return HomeZone
