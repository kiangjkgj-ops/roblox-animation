-- build_set.lua
-- Builds a small street set with two actors and three camera markers.
-- Safe to run more than once: it deletes the old "SceneSet" folder first.
-- Run it in edit mode (Studio MCP "run code" tool, or the Command Bar).

local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")

local old = workspace:FindFirstChild("SceneSet")
if old then old:Destroy() end

local set = Instance.new("Folder")
set.Name = "SceneSet"
set.Parent = workspace

local function part(name, size, cframe, color, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cframe
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = set
	return p
end

-- Ground and road
-- (the grass top sits 0.05 above the Baseplate so the two surfaces don't flicker)
part("Grass", Vector3.new(200, 1, 200), CFrame.new(0, -0.45, 0), Color3.fromRGB(96, 168, 82), Enum.Material.Grass)
part("Road", Vector3.new(16, 0.2, 200), CFrame.new(0, 0.1, 0), Color3.fromRGB(60, 60, 66), Enum.Material.Asphalt)
part("Sidewalk", Vector3.new(6, 0.6, 200), CFrame.new(-11, 0.3, 0), Color3.fromRGB(190, 190, 185), Enum.Material.Concrete)

-- Two simple buildings
local function building(name, pos, size, color)
	part(name, size, CFrame.new(pos + Vector3.new(0, size.Y / 2, 0)), color, Enum.Material.Brick)
	-- door
	part(name .. "Door", Vector3.new(4, 7, 0.4),
		CFrame.new(pos + Vector3.new(size.X / 2 + 0.2, 3.5, 0)) * CFrame.Angles(0, math.rad(90), 0),
		Color3.fromRGB(110, 70, 40), Enum.Material.Wood)
end
building("Shop", Vector3.new(-24, 0, -10), Vector3.new(16, 14, 20), Color3.fromRGB(200, 90, 70))
building("House", Vector3.new(-24, 0, 18), Vector3.new(14, 11, 16), Color3.fromRGB(230, 200, 120))

-- Lamp post
part("LampPole", Vector3.new(0.6, 10, 0.6), CFrame.new(-9, 5, 4), Color3.fromRGB(40, 40, 40), Enum.Material.Metal)
local bulb = part("LampBulb", Vector3.new(1.4, 1.4, 1.4), CFrame.new(-9, 10.5, 4), Color3.fromRGB(255, 240, 200), Enum.Material.Neon)
local light = Instance.new("PointLight")
light.Range = 18
light.Brightness = 2
light.Parent = bulb

-- Late-afternoon light
Lighting.ClockTime = 16.5
Lighting.Brightness = 2.5

-- Two characters built from default avatars, with different shirt colors
local function makeActor(name, cframe, torsoColor)
	local desc = Instance.new("HumanoidDescription")
	desc.TorsoColor = torsoColor
	local ok, model = pcall(function()
		return Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R15)
	end)
	if not ok then -- older Studio versions only have the non-Async name
		model = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	end
	model.Name = name
	model:PivotTo(cframe)
	model.Parent = set
	return model
end

makeActor("ActorA", CFrame.new(-11, 3.5, -30), Color3.fromRGB(40, 110, 220))
makeActor("ActorB", CFrame.new(-11, 3.5, 25) * CFrame.Angles(0, math.rad(180), 0), Color3.fromRGB(220, 60, 60))

-- Camera markers: invisible parts the camera script flies between.
-- Move them around in Studio to change the shots.
local cams = Instance.new("Folder")
cams.Name = "CameraShots"
cams.Parent = set
local function shot(n, pos, lookAt)
	local p = part("Shot" .. n, Vector3.new(1, 1, 1), CFrame.lookAt(pos, lookAt), Color3.new(1, 1, 0))
	p.Transparency = 1
	p.CanCollide = false
	p.CanQuery = false
	p.Parent = cams
end
shot(1, Vector3.new(30, 25, -50), Vector3.new(-11, 3, -22)) -- wide establishing shot
shot(2, Vector3.new(0, 6, -20), Vector3.new(-11, 4, -5))   -- follows ActorA along the sidewalk
shot(3, Vector3.new(7, 5, 0), Vector3.new(-11, 3.5, 0))    -- side shot of the meeting (far enough back for a tall 9:16 frame)

print("SceneSet built.")
