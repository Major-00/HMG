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
-- The fused layers (Nov 11, Common and Uncommon only) are their own models, <Key>_Golden and
-- <Key>_Diamond, re-coloured in Blender, with their shine added here (a metal surface, glints and
-- a soft light: see shine); they share the plain one's clips.
--   CreatureLook.build(species, golden?, diamond?) -> a Model (anchored, no collisions), its pivot at its
--       feet (or the bottom of a legless body), facing -Z. Parts named "Wing" flap.
--   CreatureLook.LENGTH: the stand-in's length at scale 1, in studs

local Creatures = require(script.Parent:WaitForChild("Config"):WaitForChild("Creatures"))

local CreatureLook = {}

CreatureLook.LENGTH = 4.4 -- beak tip to tail tip at scale 1

local BEAK = Color3.fromRGB(255, 170, 60)
local EYE = Color3.fromRGB(30, 32, 44)
local GOLD = Color3.fromRGB(255, 205, 70)
local GOLD_DEEP = Color3.fromRGB(214, 150, 30)

-- A fused layer's shine (Nov 12). Vertex-coloured meshes ignore Color, Material and Reflectance,
-- so the body gets a metal surface of its own: ReplicatedStorage.CreatureSurfaces.Golden / Diamond
-- (a SurfaceAppearance: the stud tile, full metalness, low roughness, tinted). It paints the whole
-- body one colour, a solid gold or diamond statue of the creature; the eyes and orb core (the
-- _Glow mesh) stay. The <Key>_Layer model splits the body in four (toy_export "Layer"): _Body, _Dark
-- (features: brows, eye sockets, beaks, feet, in a strong dark), _Shade (bigger darker markings, a
-- mild step down so a dark-bodied creature doesn't turn brown) and _Light. Each takes its own shade
-- of the metal (CreatureSurfaces.Golden_Dark, Golden_Shade, Golden_Light, and the same for Diamond). On top: star glints and a soft light in the layer's colour on the floor.
local LAYER = {
	golden = {
		glint = ColorSequence.new(Color3.fromRGB(255, 250, 200), Color3.fromRGB(255, 190, 40)),
		light = Color3.fromRGB(255, 200, 80),
		rate = 7,
		brightness = 0.7,
	},
	diamond = {
		glint = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(140, 225, 255)),
		light = Color3.fromRGB(170, 230, 255),
		rate = 12,
		brightness = 1,
	},
}

local function shine(model: Model, diamond: boolean, size: number)
	local look = if diamond then LAYER.diamond else LAYER.golden
	local surfaces = game:GetService("ReplicatedStorage"):FindFirstChild("CreatureSurfaces")
	local layer = if diamond then "Diamond" else "Golden"
	local body: BasePart? = nil
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") and not d.Name:find("_Glow") then
			-- the <Key>_Layer model carries its markings on four meshes: each gets its shade of the metal
			local tone = if d.Name:find("_Dark$") then "_Dark" elseif d.Name:find("_Light$") then "_Light" elseif d.Name:find("_Shade$") then "_Shade" else ""
			if tone == "" then
				body = body or d
			end
			local surface = surfaces and (surfaces:FindFirstChild(layer .. tone) or surfaces:FindFirstChild(layer))
			if surface and surface:IsA("SurfaceAppearance") then
				surface:Clone().Parent = d
			end
		end
	end
	if body == nil then
		return
	end
	local k = size ^ 0.5
	local e = Instance.new("ParticleEmitter")
	e.Name = "LayerSparkle"
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.Color = look.glint
	e.LightEmission = 1
	e.Brightness = if diamond then 3 else 2
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.25, 0.22 * k),
		NumberSequenceKeypoint.new(0.5, 0.08 * k),
		NumberSequenceKeypoint.new(0.75, 0.2 * k),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Lifetime = NumberRange.new(0.7, 1.3)
	e.Rate = look.rate
	e.Speed = NumberRange.new(0.1, 0.5)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-60, 60)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	e.ZOffset = 0.5
	e.Parent = body
	local light = Instance.new("PointLight")
	light.Name = "LayerLight"
	light.Color = look.light
	light.Brightness = look.brightness
	light.Range = math.clamp(size * 1.1, 6, 14)
	light.Shadows = false
	light.Parent = body
end

local function real(creature: Creatures.Creature, golden: boolean?, diamond: boolean?): Model?
	local folder = game:GetService("ReplicatedStorage"):FindFirstChild("CreatureModels")
	local layer = if diamond then "_Diamond" elseif golden then "_Golden" else ""
	-- <Key>_Layer (Nov 12) serves both layers: the body, its features, its darker and its lighter markings as four meshes
	local template = folder
		and ((layer ~= "" and folder:FindFirstChild(creature.key .. "_Layer")) or folder:FindFirstChild(creature.key .. layer) or folder:FindFirstChild(creature.key))
	local ownLayer = layer ~= "" and template ~= nil and template.Name ~= creature.key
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
			if golden and not ownLayer then
				-- no model of its own for this layer (none above Uncommon): the old gold recolour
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
	if ownLayer then
		shine(model, diamond == true, creature.size)
	end
	creature.modelReady = true
	return model
end

function CreatureLook.build(species: any, golden: boolean?, diamond: boolean?): Model
	local creature = Creatures.get(species) or Creatures.list[1]
	local made = real(creature, golden, diamond)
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
