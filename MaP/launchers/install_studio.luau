-- install_studio.luau: puts an uploaded launcher into the place (run in Studio, Edit mode; set NAME, ASSET, LENGTH).
-- Makes ReplicatedStorage.LauncherModels.<NAME>: a Model with the MeshPart "Body" (colours on its vertices),
-- the Neon "Glow" welded to it, and the Attachment "Grip" that shared/LauncherLook welds to the hand: at the
-- bottom of the grip, +X up the launcher. LENGTH and GRIP_UP come from launchers.export(): the launcher's
-- whole length in studs, and how far the bottom of the grip sits above its lowest point (the tassel's tip).
local NAME, ASSET, LENGTH, GRIP_UP = "Spikeheart", 74380014742467, 5.64, 0.9

local RS = game:GetService("ReplicatedStorage")
local got = game:GetService("InsertService"):LoadAsset(ASSET)
local body, glow
for _, d in got:GetDescendants() do
	if d:IsA("MeshPart") then
		if d.Name:find("Glow") then glow = d else body = d end
	end
end
local folder = RS:FindFirstChild("LauncherModels") or Instance.new("Folder")
folder.Name = "LauncherModels"
folder.Parent = RS
local old = folder:FindFirstChild(NAME)
if old then old:Destroy() end
local m = Instance.new("Model")
m.Name = NAME
body.Name = "Body"
body.Parent = m
if glow then
	glow.Name = "Glow"
	glow.Parent = m
end
m.PrimaryPart = body
m.Parent = workspace
local _, size = m:GetBoundingBox()
m:ScaleTo(LENGTH / math.max(size.X, size.Y, size.Z)) -- the import comes in 100 times too big
for _, p in { body, glow } do
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.Massless, p.CastShadow = false, false, false, true, false
	p.TextureID = ""
	p.Color = Color3.new(1, 1, 1)
	p.Material = Enum.Material.SmoothPlastic
end
-- SmoothPlastic shines: a dark flat facing the sky goes silver, so launchers with big near-black flats get a
-- matte body (Spikeheart, Curseblade). On bright ones Fabric's weave shows (Stormclub's gold bolt): leave those smooth.
local MATTE = { Spikeheart = true, Curseblade = true }
if MATTE[NAME] then
	body.Material = Enum.Material.Fabric
end
if glow then
	glow.Material = Enum.Material.Neon
	local TINT = { Stormclub = Color3.fromRGB(255, 200, 60), Emberclub = Color3.fromRGB(255, 125, 35), Icespire = Color3.fromRGB(90, 220, 255), Tidepike = Color3.fromRGB(70, 255, 190), Starcore = Color3.fromRGB(90, 200, 255), Bloombat = Color3.fromRGB(255, 110, 190) }
	glow.Color = TINT[NAME] or Color3.fromRGB(150, 150, 255) -- Neon pushes violet toward pink: the default keeps violet glows violet
end
-- the body's long axis, pointing at the tip (+Y as exported)
local s = body.Size
local axis = if s.X >= s.Y and s.X >= s.Z then Vector3.xAxis elseif s.Y >= s.Z then Vector3.yAxis else Vector3.zAxis
local up = if math.abs(axis.Y) > 0.9 then Vector3.zAxis else Vector3.yAxis
local right = axis:Cross(up).Unit
local grip = Instance.new("Attachment")
grip.Name = "Grip"
grip.CFrame = CFrame.fromMatrix(axis * (-math.max(s.X, s.Y, s.Z) / 2 + GRIP_UP), axis, right:Cross(axis).Unit, right)
-- a flat head (Stormclub's bolt) is turned a quarter round the grip so its face, not its edge, shows from the play camera
local TURN = { Stormclub = 90, Starcore = 90 }
if TURN[NAME] then
	grip.CFrame = grip.CFrame * CFrame.Angles(math.rad(TURN[NAME]), 0, 0)
	m:SetAttribute("GripTurn", TURN[NAME])
end
grip.Parent = body
if glow then
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = body, glow
	w.Parent = glow
	glow.Anchored = false
end
body.Anchored = false
m:SetAttribute("AssetId", ASSET)
m.Parent = folder
got:Destroy()
return `{NAME}: body {body.Size}, grip at {grip.Position}`
