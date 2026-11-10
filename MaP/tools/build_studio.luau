-- Builds map groups in Studio (edit mode) from src/server/_MapBuild (MaP/tools/prepare_build.py,
-- synced by rojo serve). Run with Studio's command bar or an MCP execute call, after setting
-- GROUPS and BACKUP below. MaP/EXPORT_SPEC.md, "Rebuilding", step 3.
--   * A lane biome replaces Workspace.Map.Lane.<biome>; the hub replaces the parts of
--     Workspace.Map.Hub and keeps its other children (Training). What it replaces goes to
--     ServerStorage.<BACKUP>; nothing is ever deleted.
--   * Each row: [x, y, z, sx, sy, sz, mat, rot (9 numbers) | 0 | "ball", inset (0/1)].
--   * Stud class and collision per material from classes.json (lane_classes.json): raised
--     (Plastic), sunk (Plastic + LobStudsSunk), rock (sunk below 15 studs long), smooth, neon. A
--     part thinner than 1.25 in its middle size is smooth. Parts under 3 studs cast no shadow.
--     Colliding parts get the PlaytestWalk attribute; nothing is touchable.
--   * The hub's specials: Hb_Pale -> Board_Leaderboard (tag BoardFace), Hb_Orb -> RevealOrb with
--     a PointLight (Range 18, Brightness 1.2, the orb's colour).
local GROUPS = { "Hub_B9", "Biome01_Meadow", "Biome02_WindyHighlands", "Biome03_Tundra", "Biome04_JungleRuins", "Biome05_CoralReef", "Biome06_GeyserFlats" }
local BACKUP = "MapBackup_Nov9_premerge"

local CS = game:GetService("CollectionService")
local SS = game:GetService("ServerStorage")
local src = game.ServerScriptService.Server._MapBuild
local mats = require(src.materials)
local classes = require(src.classes)

local backup = SS:FindFirstChild(BACKUP) or Instance.new("Folder")
backup.Name = BACKUP
backup.Parent = SS

local function rowsFor(group)
	local all = {}
	local n = 0
	while src:FindFirstChild(group .. "_" .. n) do
		for _, r in require(src[group .. "_" .. n]).rows do
			table.insert(all, r)
		end
		n += 1
	end
	return all
end

local unknown = {}
local function makePart(r)
	local m = mats[r[7] + 1]
	local name = m.name
	local cls = classes[name]
	if cls == nil then
		unknown[name] = true
		cls = { "raised", 1 }
	end
	local kind, collides = cls[1], cls[2] == 1
	local size = Vector3.new(r[4], r[5], r[6])
	local s = { r[4], r[5], r[6] }
	table.sort(s)
	if kind == "rock" then
		kind = if s[3] < 15 then "sunk" else "raised"
	end
	if s[2] < 1.25 and kind ~= "neon" then
		kind = "smooth"
	end
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	local rot = r[8]
	if type(rot) == "table" then
		p.CFrame = CFrame.new(r[1], r[2], r[3], table.unpack(rot))
	else
		p.CFrame = CFrame.new(r[1], r[2], r[3])
		if rot == "ball" then
			p.Shape = Enum.PartType.Ball
		end
	end
	p.Color = Color3.fromRGB(m.rgb[1], m.rgb[2], m.rgb[3])
	if kind == "smooth" then
		p.Material = Enum.Material.SmoothPlastic
	elseif kind == "neon" then
		p.Material = Enum.Material.Neon
	else
		p.Material = Enum.Material.Plastic
		if kind == "sunk" then
			p.MaterialVariant = "LobStudsSunk"
		end
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanCollide = collides
	p.CanQuery = collides
	p.CanTouch = false
	p.CastShadow = s[3] >= 3
	if collides then
		p:SetAttribute("PlaytestWalk", true)
	end
	if r[9] == 1 then
		p:SetAttribute("FaceInset", 0.06)
	end
	return p
end

local report = {}
for _, group in GROUPS do
	local rows = rowsFor(group)
	local model
	if group == "Hub_B9" then
		model = workspace.Map.Hub
		local old = Instance.new("Model")
		old.Name = "Hub_parts"
		old.Parent = backup
		for _, c in model:GetChildren() do
			if c:IsA("BasePart") then
				c.Parent = old
			end
		end
	else
		local lane = workspace.Map.Lane
		local prev = lane:FindFirstChild(group)
		if prev then
			prev.Parent = backup
		end
		model = Instance.new("Model")
		model.Name = group
		model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		model.LevelOfDetail = Enum.ModelLevelOfDetail.Disabled
		model.Parent = lane
	end
	for i, r in rows do
		local p = makePart(r)
		if group == "Hub_B9" then
			if p.Name == "Hb_Pale" then
				p.Name = "Board_Leaderboard"
				CS:AddTag(p, "BoardFace")
			elseif p.Name == "Hb_Orb" and r[8] == "ball" then -- (the Reveal Cloud's imprint, Nov 7, stays Hb_Orb)
				p.Name = "RevealOrb"
				local light = Instance.new("PointLight")
				light.Range = 18
				light.Brightness = 1.2
				light.Color = p.Color
				light.Parent = p
			end
		end
		p.Parent = model
		if i % 300 == 0 then
			task.wait()
		end
	end
	table.insert(report, group .. "=" .. #rows)
end
local u = {}
for k in unknown do
	table.insert(u, k)
end
return table.concat(report, ", ") .. (if #u > 0 then " | unknown classes: " .. table.concat(u, ",") else "")
