-- CameraDirector.client.lua
-- Put this in StarterPlayer > StarterPlayerScripts as a LocalScript.
-- It takes over the camera and flies through the CameraShots markers,
-- following the "Beat" number that ActorDirector sets on SceneSet.

local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")

local camera = workspace.CurrentCamera
local set = workspace:WaitForChild("SceneSet")
local shots = set:WaitForChild("CameraShots")

-- Hide your own avatar so it doesn't wander into the shot
local player = Players.LocalPlayer
local function hide(char)
	for _, d in char:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then d.Transparency = 1 end
	end
	char:WaitForChild("HumanoidRootPart").Anchored = true
end
player.CharacterAdded:Connect(hide)
if player.Character then hide(player.Character) end -- it may have spawned before this script ran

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

local function waitForBeat(n)
	while (set:GetAttribute("Beat") or 0) < n do
		set:GetAttributeChangedSignal("Beat"):Wait()
	end
end

-- Roblox resets the camera when your character spawns, so wait a moment before taking over.
task.wait(0.5)
camera.CameraType = Enum.CameraType.Scriptable
camera.FieldOfView = 50

-- The shot list. Edit to taste.
cut(1)            -- wide establishing shot
waitForBeat(1)    -- actors start walking
glide(2, 3)       -- push in toward the sidewalk as they walk
waitForBeat(2)    -- they have met
glide(3, 1.2)     -- swing round to the side for the wave
waitForBeat(4)    -- hold until the acting is done
