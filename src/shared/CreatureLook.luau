--!strict
-- CreatureLook (Nov 7): the stand-in creatures until the winged rosters exist. One per rarity: a
-- name and a blocky big-head bird in the rarity's colour, bigger the rarer, with a gold crest from
-- Legendary up. Used by the reveal (RevealController) and the homes (CreatureService), so a
-- creature looks the same in both. Visual only.
--   CreatureLook.name(rank)  -> the stand-in's name
--   CreatureLook.build(rank) -> a Model (anchored, no collisions), its pivot at its feet, facing -Z

local Rarities = require(script.Parent:WaitForChild("Config"):WaitForChild("Rarities"))

local CreatureLook = {}

local NAMES = { "Puffwing", "Breeze Finch", "Cloud Owl", "Storm Hawk", "Sun Griffin", "Star Phoenix" }
local BEAK = Color3.fromRGB(255, 170, 60)
local EYE = Color3.fromRGB(30, 32, 44)
local GOLD = Color3.fromRGB(255, 205, 70)

function CreatureLook.name(rank: number): string
	return NAMES[math.clamp(rank, 1, #NAMES)]
end

function CreatureLook.build(rank: number): Model
	rank = math.clamp(rank, 1, #Rarities)
	local color = Rarities[rank].color
	local s = 1 + 0.12 * (rank - 1)
	local model = Instance.new("Model")
	model.Name = CreatureLook.name(rank)
	local function block(name: string, size: Vector3, at: Vector3, c: Color3, turn: CFrame?): Part
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size * s
		p.CFrame = CFrame.new(at * s) * (turn or CFrame.identity)
		p.Color = c
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = size.Magnitude * s > 2
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = model
		return p
	end
	local body = block("Body", Vector3.new(2, 1.8, 2.2), Vector3.new(0, 1.5, 0.2), color)
	local light = color:Lerp(Color3.new(1, 1, 1), 0.35)
	local dark = color:Lerp(Color3.new(0, 0, 0), 0.2)
	block("Head", Vector3.new(2.2, 2.1, 2.1), Vector3.new(0, 3.25, -0.5), light)
	block("Beak", Vector3.new(0.7, 0.5, 0.8), Vector3.new(0, 3.0, -1.95), BEAK)
	for _, x in { -0.5, 0.5 } do
		block("Eye", Vector3.new(0.35, 0.45, 0.1), Vector3.new(x, 3.5, -1.58), EYE)
		block("Foot", Vector3.new(0.45, 0.6, 0.6), Vector3.new(x, 0.3, 0), BEAK)
	end
	for _, side in { -1, 1 } do
		block("Wing", Vector3.new(0.3, 1.5, 1.9), Vector3.new(side * 1.2, 1.8, 0.3), dark, CFrame.Angles(0, 0, math.rad(side * -25)))
	end
	block("Tail", Vector3.new(1.2, 0.3, 0.9), Vector3.new(0, 1.6, 1.6), dark, CFrame.Angles(math.rad(25), 0, 0))
	if rank >= 5 then
		block("Crest", Vector3.new(0.5, 0.9, 1.2), Vector3.new(0, 4.6, -0.4), GOLD)
	end
	model.PrimaryPart = body
	model.WorldPivot = CFrame.new(0, 0, 0)
	return model
end

return CreatureLook
