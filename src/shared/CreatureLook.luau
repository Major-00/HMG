--!strict
-- CreatureLook: the stand-in for a creature until its real model is in the game (Config/Creatures,
-- modelReady). One simple blocky body per rig, in the creature's own two colours, at its own
-- size on the Nov 10 ladder, so homes, hands and the reveal can all be built and judged now.
-- A Golden is the same body in gold. Used by the reveal (RevealController), the hand slots
-- (HandController) and the homes (CreatureService), so a creature looks the same everywhere.
-- Once a creature's real model is in the place (a Model named after it in
-- ReplicatedStorage.CreatureModels, imported from MaP/creatures/export/<Name>.fbx), build()
-- returns that instead: scaled to its size, pivot at its feet, facing -Z, with the attribute
-- Skinned so the client animates its bones (CreatureAnimator) in place of flapping blocks.
-- Visual only.
--   CreatureLook.build(species, golden?) -> a Model (anchored, no collisions), its pivot at its
--       feet (or the bottom of a legless body), facing -Z. Parts named "Wing" flap.
--   CreatureLook.LENGTH: the stand-in's length at scale 1, in studs

local Creatures = require(script.Parent:WaitForChild("Config"):WaitForChild("Creatures"))

local CreatureLook = {}

CreatureLook.LENGTH = 4.4 -- beak tip to tail tip at scale 1

local BEAK = Color3.fromRGB(255, 170, 60)
local EYE = Color3.fromRGB(30, 32, 44)
local GOLD = Color3.fromRGB(255, 205, 70)
local GOLD_DEEP = Color3.fromRGB(214, 150, 30)

-- The creature's real model, if it has been imported: a copy, sized and set on its feet.
local function real(creature: Creatures.Creature, golden: boolean?): Model?
	local folder = game:GetService("ReplicatedStorage"):FindFirstChild("CreatureModels")
	local template = folder and folder:FindFirstChild(creature.key)
	if template == nil or not template:IsA("Model") then
		return nil
	end
	local model = template:Clone()
	model.Name = creature.key -- its animation data goes by the same name
	local at, size = model:GetBoundingBox()
	if size.Z <= 0 or size.Y <= 0 then
		return nil
	end
	-- its pivot under its middle, on the floor it stands on, then to its size on the ladder
	model.WorldPivot = CFrame.new(at.Position - Vector3.new(0, size.Y / 2, 0))
	-- ScaleTo sets the model's scale outright, so start from the scale the template already has
	model:ScaleTo(model:GetScale() * creature.size / (if creature.tall then size.Y else size.Z))
	model:PivotTo(CFrame.identity)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			if golden then
				-- a Golden is the same model in gold
				d.Color = GOLD
				d.Material = Enum.Material.Metal
				if d:IsA("MeshPart") then
					d.TextureID = ""
				end
				local surface = d:FindFirstChildOfClass("SurfaceAppearance")
				if surface then
					surface:Destroy()
				end
			end
		end
	end
	model:SetAttribute("Skinned", true)
	creature.modelReady = true
	return model
end

function CreatureLook.build(species: any, golden: boolean?): Model
	local creature = Creatures.get(species) or Creatures.list[1]
	local made = real(creature, golden)
	if made then
		return made
	end
	local s = creature.size / CreatureLook.LENGTH
	-- lower than it is long, so a big creature reads as long, not as a tower
	local squash = Vector3.new(s, s * 0.72, s)
	local color = if golden then GOLD else creature.color
	local tip = if golden then GOLD_DEEP else creature.tip
	local model = Instance.new("Model")
	model.Name = creature.name
	local function block(name: string, size: Vector3, at: Vector3, c: Color3, turn: CFrame?): Part
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size * squash
		p.CFrame = CFrame.new(at * squash) * (turn or CFrame.identity)
		p.Color = c
		p.Material = if golden then Enum.Material.Metal else Enum.Material.SmoothPlastic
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
	local legless = creature.rig == "drifter"
	local lift = if legless then -0.6 else 0 -- a legless body sits on its own bottom
	local body = block("Body", Vector3.new(2, 1.8, 2.2), Vector3.new(0, 1.5 + lift, 0.2), color)
	local light = color:Lerp(Color3.new(1, 1, 1), 0.35)
	block("Head", Vector3.new(1.5, 1.4, 1.5), Vector3.new(0, 3.0 + lift, -0.9), light)
	block("Beak", Vector3.new(0.5, 0.4, 0.75), Vector3.new(0, 2.85 + lift, -1.98), if golden then GOLD_DEEP else BEAK)
	for _, x in { -0.42, 0.42 } do
		block("Eye", Vector3.new(0.22, 0.26, 0.1), Vector3.new(x, 3.2 + lift, -1.66), EYE) -- small and sharp
	end
	if creature.rig == "bird" then
		for _, x in { -0.5, 0.5 } do
			block("Foot", Vector3.new(0.4, 0.6, 0.55), Vector3.new(x, 0.3, 0.1), if golden then GOLD_DEEP else BEAK)
		end
	elseif creature.rig == "beast" then
		for _, x in { -0.6, 0.6 } do
			for _, z in { -0.5, 0.9 } do
				block("Foot", Vector3.new(0.45, 0.7, 0.5), Vector3.new(x, 0.35, z), tip)
			end
		end
	end
	local span = if creature.moves == "walker" then 1.5 else 2.6 -- the ones that fly carry bigger wings
	for _, side in { -1, 1 } do
		block("Wing", Vector3.new(0.3, span, 1.9), Vector3.new(side * (1.05 + span * 0.18), 1.9 + lift, 0.3), tip, CFrame.Angles(0, 0, math.rad(side * -(if creature.moves == "walker" then 25 else 55))))
	end
	block("Tail", Vector3.new(1.2, 0.3, 1.1), Vector3.new(0, 1.6 + lift, 1.75), tip, CFrame.Angles(math.rad(25), 0, 0))
	if creature.rank >= 5 then
		block("Crest", Vector3.new(0.4, 0.8, 1.0), Vector3.new(0, 4.05 + lift, -0.7), GOLD)
	end
	model.PrimaryPart = body
	model.WorldPivot = CFrame.new(0, 0, 0)
	return model
end

return CreatureLook
