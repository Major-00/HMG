--!strict
-- OrbLook (Nov 7): how a caught orb looks, wherever it shows: flying home to your hand, shaking
-- there, held out at the Reveal Cloud and floating over its imprint. One look, so the orb you
-- caught is plainly the orb you open: its rarity's colour (white-hot in the middle), its glow,
-- and a shake that's harder the rarer.
--   OrbLook.make(rank, size?) -> Part   a glowing orb (anchored, no collisions), not parented
--   OrbLook.color(rank) -> Color3       the rarity's colour (Config/Rarities)
--   OrbLook.shake(rank, t, strength?) -> Vector3   the shake offset at time t (seconds)
--   OrbLook.HAND_SIZE, OrbLook.SHOW_SIZE  the orb in a hand, and over the Reveal Cloud

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rarities = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"):WaitForChild("Rarities"))

local OrbLook = {}

OrbLook.HAND_SIZE = 1.4
OrbLook.SHOW_SIZE = 2.6

local WHITE = Color3.new(1, 1, 1)

function OrbLook.color(rank: number): Color3
	return Rarities[math.clamp(rank, 1, #Rarities)].color
end

function OrbLook.make(rank: number, size: number?): Part
	local color = OrbLook.color(rank)
	local s = size or OrbLook.HAND_SIZE
	local orb = Instance.new("Part")
	orb.Name = "CaughtOrb"
	orb.Shape = Enum.PartType.Ball
	orb.Size = Vector3.new(s, s, s)
	orb.Material = Enum.Material.Neon
	orb.Color = WHITE:Lerp(color, 0.85) -- Neon brightens a lot: keep it close to the rarity colour
	orb.Anchored = true
	orb.CanCollide = false
	orb.CanQuery = false
	orb.CanTouch = false
	orb.CastShadow = false
	local light = Instance.new("PointLight")
	light.Name = "Glow"
	light.Color = color
	light.Range = 6 + rank
	light.Brightness = 1.5
	light.Parent = orb
	return orb
end

-- strength 1 is the orb's normal shake in a hand; more while it's about to crack.
function OrbLook.shake(rank: number, t: number, strength: number?): Vector3
	local amp = (0.05 + 0.05 * rank) * (strength or 1)
	local k = t * 40
	return Vector3.new(math.sin(k) * amp, math.sin(k * 1.3) * amp * 0.6, math.cos(k * 0.9) * amp)
end

return OrbLook
