# Everyone Got $1,000,000 Except Him (about 120 s, 9:16)

The whole film's source: the lines and voices (`lines.json`), the staging (`build_plan.py` writes `plan.json`),
the phone pop-ups, countdown, light flicker and ending (`overlay.py`), the music (`make_music.py`) and the caption
words to highlight (`keywords.json`).

Make it again on your own computer, at full 1080x1920:

```
mkdir bounce/clips/million
cp examples/million/* bounce/clips/million/
python audio_tools/dialogue.py bounce/clips/million --target 120
python bounce/clips/million/make_music.py
python make_video.py check million
python make_video.py final million
```

The video ends up in `bounce/clips/million/out.mp4`.
Characters used: noah, remy (Tyler), nora (Emma), wilson, wilson_suit, principal (the Mayor) and townspeople.
Sets: town_square, school_front, park, old_house, old_house_inside, control_room, restaurant.
Extra sounds come from `python audio_tools/make_extra_sfx.py` (already in assets/sfx).
