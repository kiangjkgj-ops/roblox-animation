-- CameraDirector.client.lua
-- Put this in StarterPlayer > StarterPlayerScripts as a LocalScript.
-- It takes over the camera and flies through the CameraShots markers.

local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")

local camera = workspace.CurrentCamera
local shots = workspace:WaitForChild("SceneSet"):WaitForChild("CameraShots")

-- Hide your own avatar so it doesn't wander into the shot
local player = Players.LocalPlayer
player.CharacterAdded:Connect(function(char)
	for _, d in char:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then d.Transparency = 1 end
	end
	char:WaitForChild("HumanoidRootPart").Anchored = true
end)

task.wait(1)
camera.CameraType = Enum.CameraType.Scriptable
camera.FieldOfView = 50

local function cut(n)
	camera.CFrame = shots:WaitForChild("Shot" .. n).CFrame
end

local function glide(n, seconds)
	local tween = TweenService:Create(camera,
		TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
		{ CFrame = shots:WaitForChild("Shot" .. n).CFrame })
	tween:Play()
	tween.Completed:Wait()
end

-- The shot list (times in seconds). Edit to taste.
cut(1)          -- wide establishing shot
task.wait(3)
glide(2, 4)     -- push in toward the sidewalk as they walk
task.wait(2)
glide(3, 3)     -- swing round for the meeting and wave
task.wait(5)
