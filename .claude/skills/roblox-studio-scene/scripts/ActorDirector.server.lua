-- ActorDirector.server.lua
-- Put this in ServerScriptService as a Script (not LocalScript).
-- When you press Play, the two actors walk toward each other, stop, face each other and wave.
--
-- It sets a "Beat" number on SceneSet as the scene moves on, so the camera script can follow the acting:
--   1 = actors start walking, 2 = they have met, 3 = they wave, 4 = done

local Players = game:GetService("Players")

local set = workspace:WaitForChild("SceneSet")
local actorA = set:WaitForChild("ActorA")
local actorB = set:WaitForChild("ActorB")

local WAVE_ANIM = "rbxassetid://507770239" -- Roblox's default R15 wave

local function beat(n)
	set:SetAttribute("Beat", n)
end

local function humanoid(model)
	return model:WaitForChild("Humanoid")
end

local function walkTo(model, pos)
	local h = humanoid(model)
	h.WalkSpeed = 8 -- slow, cinematic walk
	h:MoveTo(pos) -- Roblox stops a MoveTo after 8 seconds, so keep each walk under ~60 studs at this speed
	h.MoveToFinished:Wait()
end

local function face(model, targetPos)
	local root = model:WaitForChild("HumanoidRootPart")
	local flat = Vector3.new(targetPos.X, root.Position.Y, targetPos.Z)
	root.CFrame = CFrame.lookAt(root.Position, flat)
end

local function playAnim(model, id)
	local animator = humanoid(model):WaitForChild("Animator")
	local anim = Instance.new("Animation")
	anim.AnimationId = id
	local track = animator:LoadAnimation(anim)
	track:Play()
	return track
end

beat(0)

-- Start the clock when the player (the camera) has joined, not when the server starts.
if #Players:GetPlayers() == 0 then
	Players.PlayerAdded:Wait()
end
task.wait(4) -- hold on the establishing shot

local meetA = Vector3.new(-11, 3, -3)
local meetB = Vector3.new(-11, 3, 3)

beat(1)
local doneA, doneB = false, false
task.spawn(function() walkTo(actorA, meetA); doneA = true end)
task.spawn(function() walkTo(actorB, meetB); doneB = true end)
repeat task.wait() until doneA and doneB

face(actorA, actorB.HumanoidRootPart.Position)
face(actorB, actorA.HumanoidRootPart.Position)
beat(2)
task.wait(1.5) -- give the camera time to reach the side shot

beat(3)
playAnim(actorA, WAVE_ANIM)
task.wait(0.6)
playAnim(actorB, WAVE_ANIM)
task.wait(3)
beat(4)
