---
name: roblox-studio-scene
description: Build and film an animated scene inside Roblox Studio through Studio's MCP connection: build the set, place and move characters, play animations and fly the camera, then playtest so the user can screen-record it. Use when the user wants to make a video or scene "in Roblox Studio" or "in Studio", asks to connect Claude to Studio, or wants the real Roblox look from Studio instead of the Blender engine. Includes a ready-made test scene (two characters meet on a street and wave).
---

# Make a scene in Roblox Studio

This is the **other** way to make videos, next to the Blender engine (`make-town-video`):

| | Roblox Studio (this skill) | Blender engine (`make-town-video`) |
|---|---|---|
| look | the real Roblox look, the whole Roblox library | Roblox-style, drawn by Blender |
| output | the user screen-records a playtest | a finished `out.mp4` with voice and captions |
| best for | the user's own channel | paid client work and things they sell |

Talk like the rest of this folder: friendly, short sentences, plain words, one step at a time. Do the work yourself.

## 0. Safety first (say this once)

Claude can read and change everything in the place that is open in Studio. Ask the user to work in a **copy** or a
new Baseplate, never a game they care about. Before they earn money from Roblox footage, they should read Roblox's
Terms of Use. Don't claim it is allowed or forbidden.

## 1. Check that Studio is connected

Look for Roblox Studio tools in your tool list (names mention Studio, or tools such as running Luau code,
creating instances or starting a playtest). If you can call one, list the top-level children of Workspace to prove it
works, then go to step 2.

If there are **no Studio tools**, you can't reach Studio from here. Walk the user through this, one step at a time:

1. Update Roblox Studio, then open a place (File > New > Baseplate is perfect). Studio must show a place, not the
   start screen.
2. Open the **Assistant** panel, click **… > Manage MCP Servers**, and turn on **Enable Studio as MCP server**.
3. Use **quick connect** for Claude. Wait for the **green light**.
4. Restart the Claude desktop app and start a new chat (or a new Code session in this folder).

Studio and the Claude app must be on the **same computer**. A cloud session (claude.ai/code in a browser, or a
phone) can't reach Studio. Menu names can move between Studio versions. If a step doesn't match, point them to
https://create.roblox.com/docs/studio/mcp.

If you still can't reach Studio, fall back: give the user the three files in `scripts/` and the "by hand" steps in
section 5.

## 2. Build the test scene

The files are next to this skill, in `.claude/skills/roblox-studio-scene/scripts/`. Read each one and send its
contents to Studio:

1. **The set:** run `build_set.lua` as Luau code in **edit mode** (not during a playtest). It makes a `SceneSet`
   folder in Workspace with the street, two buildings, a lamp, two actors (`ActorA`, `ActorB`) and three invisible
   camera markers (`SceneSet/CameraShots/Shot1..3`). It's safe to run again.
2. **The actors:** create a **Script** named `ActorDirector` in **ServerScriptService** with the contents of
   `ActorDirector.server.lua`. The actors walk toward each other, face each other and wave.
3. **The camera:** create a **LocalScript** named `CameraDirector` in **StarterPlayer > StarterPlayerScripts** with
   the contents of `CameraDirector.client.lua`. It hides the player's own avatar and flies the camera through the shots.
4. Start a **playtest**, wait about 15 seconds, then read the Output for errors. Fix any you find and run it again.
5. Stop the playtest when it's done. Changes made *during* a playtest are thrown away, so always edit in edit mode.

Tell the user what they should see: a wide shot of the street, a push-in as the two walk, then a side shot of the wave.

## 3. Make the user's own scene

Don't start over. Change the test scene to match what they describe:

- **Set:** add parts in `build_set.lua` style (anchored, inside `SceneSet`). For bigger sets, use Toolbox models only
  if the user asks, and say they come from other creators.
- **Characters:** `Players:CreateHumanoidModelFromDescriptionAsync` (see `makeActor` in `build_set.lua`) with a `HumanoidDescription`. Set colours, or
  catalog asset ids for shirts, pants, hair and accessories if the user gives them. To copy a real account's look,
  `Players:GetHumanoidDescriptionFromUserId(id)` (only for the user's own account, or with permission).
- **Acting:** `Humanoid:MoveTo` + `MoveToFinished:Wait()` to walk, `Humanoid.Jump = true` to jump, and an
  `Animation` loaded on the `Animator` for emotes. The default R15 wave is `rbxassetid://507770239`.
- **Faces and talking:** captions and voice are added later in a video editor, so leave dialogue out of the scene
  unless the user asks for speech bubbles.
- **Camera:** add more `Shot` markers and edit the shot list at the bottom of `CameraDirector`: `cut(n)` jumps,
  `glide(n, seconds)` moves smoothly. Keep shots short (2-4 s) for Shorts.
- **Keep acting and camera in step with beats.** The server and the player's camera start at different moments in a
  playtest (the player loads a second or two later), so never time one against the other with plain waits.
  `ActorDirector` calls `beat(n)` at each story moment (it sets the `Beat` attribute on `SceneSet`), and
  `CameraDirector` calls `waitForBeat(n)` before each camera move. Add a new beat for every new moment, and leave
  the camera a moment (about 1-1.5 s) to arrive before the action it should catch.
- **Check the framing for tall video.** A 9:16 frame is narrow: at FieldOfView 50, people standing 6 studs apart
  need the camera about 15+ studs away to keep both in shot.
- **Vertical video:** for Shorts/TikTok, tell the user to make the Studio window tall and narrow (or crop to 9:16 in
  their editor). Frame people in the middle third.

The actors' clock starts when the first player joins, not when the server starts.

## 4. Recording (the user does this)

1. Start the screen recorder **before** pressing Play: OBS (free), Xbox Game Bar on Windows (Win+Alt+R), or
   Cmd+Shift+5 on a Mac. Record only the game view.
2. Close side panels so the game view is big. Trim the start and end in the editor.
3. Add voice and captions in their editor (CapCut, DaVinci Resolve, Premiere). Our `audio_tools/make_voice.py` can
   make the narration if they want the same free voices as the engine.

You can't see or hear the recording. Ask the user to check it.

## 5. By hand (no Studio connection)

1. View > **Command Bar**: paste all of `build_set.lua` and press Enter.
2. Right-click **ServerScriptService** > Insert Object > **Script**, name it `ActorDirector`, and paste in
   `ActorDirector.server.lua`.
3. Right-click **StarterPlayer > StarterPlayerScripts** > Insert Object > **LocalScript**, name it
   `CameraDirector`, and paste in `CameraDirector.client.lua`.
4. Press **Play** (F5).

## Problems and fixes

| what happens | fix |
|---|---|
| actors slide without moving their legs | they have no `Animate` script. Copy the `Animate` LocalScript from a player's character during a playtest into each actor (as a Script with the same animations), or play walk animations yourself while they move. |
| the camera shows the player's normal view | `CameraDirector` must be a **LocalScript** in **StarterPlayerScripts**. |
| `SceneSet is not a valid member` / infinite yield | `build_set.lua` wasn't run in edit mode, or it ran during a playtest and was thrown away. |
| making the actors fails | run it from a playtest Script instead (it needs the server), or insert a rig with the Avatar tab's Rig Builder and rename it `ActorA` / `ActorB`. |
| nothing happens on Play | read the Output window (View > Output) and fix the red lines. |
