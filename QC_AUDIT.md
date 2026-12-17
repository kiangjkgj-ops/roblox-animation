# Quality audit: "Everyone Got $1,000,000 Except Him" (render of 2026-12-16)

The video was checked frame by frame (one frame per second, plus a scan of every frame for black or empty
pictures, cuts and jumps), along with the baked animation data and the audio levels. Each bug below lists where it
happens in the video, its root cause in the engine, and what was changed. Status: **fixed** = engine changed and
checked on test renders; **guarded** = the new automatic check (`bounce/tools/qc.py`) now catches it; **open** =
not fixed yet, with the reason.

## Picture

| # | Time | Bug | Root cause (file) | Status |
|---|------|-----|-------------------|--------|
| 1 | 0:51.8-0:53.0 | 1.2 s of black at the start of scene 5 | Camera inside set geometry (the old house's fence/hedge). The planner cannot see set shapes, so nothing stopped it. (`bounce/render/blender_render.py`) | **fixed**: camera collision pulls the camera in front of any solid set piece between it and the subject, one factor per shot so moves stay smooth. Confirmed: same frame black without it, normal with it. |
| 2 | 1:12.1-1:12.6, 1:16.3-1:16.6 | Dark, empty frames in the control room | Same cause: the shots aimed at the monitor wall put the camera inside it | **fixed** (same change) |
| 3 | 1:03.3-1:04.5 (old render) | Purple-blue frame when the basement door opens | Emma walked right in front of the lens; checked only at shot start | **fixed** earlier in the clip; **guarded** by the new FLAT check |
| 4 | Most close-ups (0:10, 0:36-0:39, 0:58, 1:21-1:29, 1:44, 1:53-1:57) | Captions cover eyes and mouths | Captions always sat at 61 % of the frame height, exactly where faces are in close-ups (`bounce/tools/post.py`) | **fixed**: `bounce/tools/caption_place.py` projects every face from the baked camera and moves each word to the first clear height inside the Shorts/Reels/TikTok safe zone |
| 5 | 1:05-1:32 | Everyone looks blue; Emma's purple hoodie reads as blue | The "lab" look's ambient light was saturated blue (#4a7fb8) and the room's key light was cyan (`bounce/render/sets.py`, `setlib/control_room.py`) | **fixed**: paler ambient, neutral white top light, weaker cyan screen glow |
| 6 | 1:33-1:35 | Midnight plaza floor glows white like daytime | The generic night look's moon was tuned for green grass, not pale paving | **fixed**: new `night_plaza` look; a set can now name its own night version (`town_square.json`) |
| 7 | 0:15, 0:54, 1:02, 1:05 | Characters snap round 90-107° in one frame | Turns were tuned to 1-2 frames at 30 fps but the video is 24 fps, so a turn landed inside one frame (`bounce/moves/walk.py`) | **fixed**: turns take 2.5-4.5 frames (max ~55° per frame); **guarded** by the SPIN check |
| 8 | Whole video | Nobody blinks | The engine had no blinking at all | **fixed**: every character blinks every 2-5 s (sometimes twice) |
| 9 | Whole video | Mouths flap once per word and lose the expression | The clip swapped the whole face to "talk" on each word start | **fixed**: mouths follow the loudness of the actual voice, about 6 shapes a second, keeping the current expression (`tools/make_face_variants.py`, `plan_story._alive_faces`) |
| 10 | 0:44-0:47 | Lamp post in the foreground over the group | Camera path crosses a lamp post | **fixed** when the post is on the line to the subject (camera collision); off-centre posts are still possible |
| 11 | 0:31 | Backpack held up in front of Noah's face | Staging in the clip's plan (hand-insert height) | **open**: clip staging, fix when re-staging scene 3 |
| 12 | 0:27 | Wilson sits with arms spread wide | Seated pose of the "sit" verb with the hold pose | **open**: needs a seated idle pose |
| 13 | 1:27 | A pink-haired extra fills a close-up during "you were the only person..." | Monitor "footage" shot framed an extra standing in front of the screen | **open**: clip staging |
| 14 | 0:04 | Grey edge of the world visible bottom-left in the wide plaza shot | Wide shot sees past the edge of the set floor | **open**: extend the town square floor |
| 15 | 1:45 | Grandma extra has glowing red eyes in the restaurant | Her avatar's own face | **open**: give extras a friendly face in calm scenes |

## Sound

| # | Bug | Root cause | Status |
|---|-----|------------|--------|
| 16 | Voices sound robotic | Kokoro (small offline model), one fixed speed per character, no breaths | **comparison made** (see `voice_comparison`): Microsoft Edge neural voices (free) and an open expressive model. Waiting for the user's choice before re-recording |
| 17 | Music level | Measured: music sits ~23 dB under the voice, loudness -14.1 LUFS | OK; **guarded** (error if the music comes within 12 dB of the voice) |

## Process

| # | Problem | Fix |
|---|---------|-----|
| 18 | The frame check (`frame_qc.py`) only ran after `preview`, so the black shots went straight into the final | `bounce/tools/qc.py` now runs at the end of **every** render (`story_render.py`) and by hand with `python make_video.py qc <name>` |
| 19 | The frame rate was fixed at 24 | Plans can set `"fps": 30`; walk foot contacts follow it |

## The automatic check (`bounce/tools/qc.py`)

Checks after every render: missing face/avatar assets, one character drawn two ways, spins, teleports, floating,
sinking, characters inside each other, shots with no face, black or empty frames (tile test, so a caption cannot
hide an empty frame), captions over faces, captions outside the safe zone, money format, audio/video length, loudness
and true peak, and music level under the voice. Intentional moments go in `<clip>/qc.json`.

On the old render it reports the black and empty frames at 0:51.8, 1:12.1, 1:12.4 and 1:16.3 as errors, and the
seven fast turns as warnings. These are the same bugs found by eye.

## Final re-render (v2)

- ElevenLabs voices (Eleven v4), 30 fps, 120.1 s, 1080x1920 (drawn at 540x960, enlarged with lanczos).
- Automatic check: 0 errors, 1 warning (a background diner turns fast at 1:45). Captions: 0 touching a face.
  Loudness -14.4 LUFS; music 24 dB under the voice. Only black frames: the planned cut to black in the last 0.7 s.
- Fixed while rendering, found by looking at frames: no plain faces anywhere (new `smile` face, expressive extras);
  phone held up in front of the chest; phone calls held to the ear (`"arm": "ear"`); jumps keep the shocked face;
  night town square now dark; camera never passes through people (0.1 s sweep + lens guard); Noah no longer turns
  his back at "At least I can walk"; the dollar lands in shot; midnight opening shows the crowd and clock tower.
- Not checked: the sound by ear (Claude can't hear). A true 1080 render needs a PC with a graphics card:
  `python make_video.py final million`.
