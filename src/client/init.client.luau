--!strict
-- client entry point: loads every module in Controllers, calls Init() on all, then Start() on all.
-- Init sets up state with no cross-module calls; Start may use other modules.

-- The hotbar and backpack (Nov 13): Satchel, a copy of Roblox's backpack with a backpack button in the
-- top bar (Roblox's own has none on PC). Requiring it starts it and turns Roblox's own off.
local Satchel = (require :: any)(game:GetService("ReplicatedStorage"):WaitForChild("Packages"):WaitForChild("satchel"))
Satchel:SetBackpackEnabled(true)
-- under our menus (Ui.panel, 40), over the HUD (20): Satchel puts itself at 120, over everything
local backpackGui = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("BackpackGui", 10)
if backpackGui and backpackGui:IsA("ScreenGui") then
	backpackGui.DisplayOrder = 30
end

local modules = {}
for _, child in script.Controllers:GetChildren() do
	if child:IsA("ModuleScript") then
		table.insert(modules, (require :: any)(child))
	end
end

for _, m in modules do
	if m.Init then
		m.Init()
	end
end

for _, m in modules do
	if m.Start then
		task.spawn(m.Start)
	end
end
