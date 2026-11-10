--!strict
-- CreaturesController (Nov 7): the Creatures button (the feather), in the middle of the right
-- side (alone there since the Orbag button was retired, Nov 9), like the reference games' "my
-- animals" button. It will
-- open your home's creatures (the ones placed there, what each earns, pick up and sell); that
-- list isn't built yet, so for now the button is only placed (a tap does nothing yet).

local Players = game:GetService("Players")

local player = Players.LocalPlayer

local BUTTON_IMAGE = "rbxassetid://120374136506592" -- assets/ui/CreaturesButton.png (studded, Nov 7)
local SIDE_BUTTON = 64 -- matches IndexController

local CreaturesController = {}

function CreaturesController.Init() end

function CreaturesController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Creatures"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20

	local button = Instance.new("ImageButton")
	button.Name = "CreaturesButton"
	button.AnchorPoint = Vector2.new(1, 0.5)
	button.Position = UDim2.new(1, -16, 0.5, 0)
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

return CreaturesController
