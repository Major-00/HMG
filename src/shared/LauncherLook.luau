--!strict
-- LauncherLook (Nov 12): the launcher a player holds. Launchers are looks: they carry no power.
-- The models live in the place, not the repo: ReplicatedStorage.LauncherModels, one Model per
-- launcher (from MaP/launchers/, exported by launchers.export). Each has a MeshPart "Body" (its
-- colours on the vertices), an optional Neon "Glow" welded to it, and an Attachment "Grip" in
-- the Body: at the bottom of the grip, its +X pointing up the launcher to the tip.
-- The bat the game already builds (WorldService: a handle and a barrel, with the grip Motor6D
-- and the swing trail's attachments) stays as the skeleton and turns invisible; the launcher's
-- model is welded onto the handle. If a launcher has no model yet, the plain bat shows.
--   LauncherLook.apply(handle, barrel, key) -> true if the model was put on
--   LauncherLook.keyFor(tier)               -> the model's name for a launcher tier

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LauncherLook = {}

-- By launcher tier. The roster is eight (Nov 13, the developer and his co-founders; Voidspike and
-- Timebat cut, Orbitbat and Sugarbat kept back as event items for later biomes). This order is
-- provisional (Nov 13): it follows the old placeholder names (Oak -> the wooden Bloombat, Frost ->
-- Icespire, Coral -> Tidepike, Ember -> Emberclub, Sky -> the storm and the star). Tuning.Launchers
-- has eight tiers since Nov 13 (launchers became looks), Starcore the eighth.
LauncherLook.KEYS = { "Spikeheart", "Bloombat", "Curseblade", "Icespire", "Tidepike", "Emberclub", "Stormclub", "Starcore" }

-- The handle part runs along its X, the hand 0.3 from its bottom end (BatPose.grip). The
-- launcher's grip starts this far below the handle's middle, so the hand closes around the
-- wrap a little above its bottom.
LauncherLook.GRIP_BACK = 1.0

function LauncherLook.keyFor(tier: number?): string
	return LauncherLook.KEYS[tier or 1] or LauncherLook.KEYS[1]
end

function LauncherLook.apply(handle: BasePart, barrel: BasePart?, key: string): boolean
	local folder = ReplicatedStorage:FindFirstChild("LauncherModels")
	local template = folder and folder:FindFirstChild(key)
	local body = template and template:FindFirstChild("Body")
	local grip = body and body:FindFirstChild("Grip")
	if template == nil or body == nil or not body:IsA("BasePart") or grip == nil or not grip:IsA("Attachment") then
		return false
	end
	local old = handle:FindFirstChild("Look")
	if old then
		old:Destroy()
	end
	local look = template:Clone()
	look.Name = "Look"
	local main = look:FindFirstChild("Body") :: BasePart
	for _, d in look:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.Massless = true
		end
	end
	local weld = Instance.new("Weld")
	weld.Name = "LookWeld"
	weld.Part0 = handle
	weld.Part1 = main
	weld.C0 = CFrame.new(-LauncherLook.GRIP_BACK, 0, 0)
	weld.C1 = (main:FindFirstChild("Grip") :: Attachment).CFrame
	weld.Parent = main
	look.Parent = handle
	handle.Transparency = 1
	if barrel then
		barrel.Transparency = 1
	end
	return true
end

return LauncherLook
