--!strict
-- IndexController (Nov 7): the Index button (the book), on the left side, a little above the
-- middle, where the reference games keep their collection book (the Shop button will go under
-- it). The Index itself (every creature ever revealed, no cap) comes with the creature rosters;
-- until then the button is only placed (a tap does nothing yet).

local Players = game:GetService("Players")

local player = Players.LocalPlayer

local BUTTON_IMAGE = "rbxassetid://135272662806870" -- assets/ui/IndexButton.png (source: assets/ui/source/IndexButton.svg)
local SIDE_BUTTON = 64 -- the side buttons' size (CreaturesController matches)

local IndexController = {}

function IndexController.Init() end

function IndexController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Index"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	local button = Instance.new("ImageButton")
	button.Name = "IndexButton"
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Position = UDim2.new(0, 16, 0.5, 0)
	button.Size = UDim2.fromOffset(SIDE_BUTTON, SIDE_BUTTON)
	button.BackgroundTransparency = 1
	button.Image = BUTTON_IMAGE
	button.ScaleType = Enum.ScaleType.Fit
	button.Parent = gui

	local scale = Instance.new("UIScale")
	scale.Parent = button
	button.MouseButton1Down:Connect(function()
		scale.Scale = 0.92
	end)
	button.MouseButton1Up:Connect(function()
		scale.Scale = 1
	end)
	button.MouseLeave:Connect(function()
		scale.Scale = 1
	end)

	gui.Parent = player:WaitForChild("PlayerGui")
end

return IndexController
