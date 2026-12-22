"""Writes plan.json for "Everyone Got $1,000,000 Except Him" (run: python build_plan.py).

One beat per spoken line (lines.json), a few lines split where the place changes mid-line. Times: "wN" = the beat's
N-th word, "wN+0.5" = half a second after it starts (the action pauses after a line live at its last word + x).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

CAST = {"noah": "noah", "tyler": "remy", "emma": "nora", "wilson": "wilson", "wilson_suit": "wilson_suit",
        "mayor": "principal",
        # townspeople who get a line of action (extras fill the rest)
        "c_mia": "mia", "c_jax": "jax", "c_kai": "kai", "c_lily": "lily", "c_ben": "ben", "c_rosa": "rosa",
        "c_dex": "dex", "c_mom": "mom", "c_grandma": "grandma", "c_fogg": "fogg", "c_milo": "milo"}

beats = []


def words(text):
    return [w for w in text.split() if w.strip()]


def talk(who, text, base="smile", start=0, end=None):
    """The speaker's expression for the line. The engine now moves the mouth with the voice itself
    (plan_story._alive_faces), keeping this expression, so no per-word "talk" face swaps are needed."""
    return [{"who": who, "do": "face", "face": base, "at": "w%d" % start}]


def beat(text, set_, place, do=(), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do)}
    b.update(kw)
    beats.append(b)
    return b


# ===================================================== SCENE 1: THE HOOK (town square)
T = "One morning, everyone in Roblox Town received one million dollars."
beat(T, "town_square",
     {"c_kai": [-17, 5, -90], "c_mia": [-9, -1, 15], "c_jax": [6, -1.5, -15], "c_lily": [12, 1.5, -10],
      "c_ben": [-14, -4, 20], "c_rosa": [0, 0.5, 0]},
     [{"who": "c_kai", "do": "run", "to": [-4.5, 5], "at": 0},
      {"who": "c_kai", "do": "turn", "yaw": 0, "at": "w4+0.2"},
      {"who": "c_mia", "do": "hold", "item": "phone", "at": 0, "until": "w4"},
      {"who": "c_jax", "do": "hold", "item": "phone", "at": 0, "until": "w6"},
      {"who": "c_ben", "do": "hold", "item": "phone", "at": 0, "until": "w9"},
      {"who": "c_rosa", "do": "hold", "item": "phone", "at": 0, "until": "w7"},
      {"who": "c_mia", "do": "jump", "at": "w4", "height": 2.0},
      {"who": "c_mia", "do": "face", "face": "joy", "at": "w4"},
      {"who": "c_jax", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w6"},
      {"who": "c_jax", "do": "jump", "at": "w7", "height": 2.0},
      {"who": "c_lily", "do": "pose", "pose": "both_arms_up", "face": "love", "at": "w3"},
      {"who": "c_lily", "do": "hop", "at": "w8"},
      {"who": "c_ben", "do": "pose", "pose": "flex_r", "face": "grin", "at": "w9"},
      {"who": "c_rosa", "do": "jump", "at": "w8", "height": 2.0},
      {"who": "c_rosa", "do": "face", "face": "joy", "at": "w7"},
      {"who": "c_kai", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w5"},
      {"who": "c_kai", "do": "jump", "at": "w6", "height": 3.0}],
     signs=[{"text": "+$1,000,000", "over": "c_mia", "show": "w1", "color": "#4ade80", "sfx": "ui_confirm", "z": 10.0},
            {"text": "+$1,000,000", "over": "c_jax", "show": "w3", "color": "#4ade80", "sfx": "ui_confirm", "z": 10.0},
            {"text": "+$1,000,000", "over": "c_ben", "show": "w5", "color": "#4ade80", "sfx": "ui_confirm", "z": 10.0},
            {"text": "+$1,000,000", "over": "c_rosa", "show": "w7", "color": "#4ade80", "sfx": "ui_confirm", "z": 10.0}],
     sfx=[["sparkle", "w8", 0.6]],
     life=[2, 2],
     shots=[{"at": 0, "on": "c_kai", "size": "medium", "height": "chest", "az": -45, "follow": True},
            {"at": "w3", "on": ["c_mia", "c_rosa"], "size": "medium", "az": 0, "world_az": True},
            {"at": "w6", "on": ["c_jax", "c_lily"], "size": "medium", "az": 0, "world_az": True},
            {"at": "w8", "size": "wide", "height": "high", "az": 0, "world_az": True}])

T = "Everyone except Noah."
beat(T, "town_square",
     {"noah": [0, 0, 0], "c_mia": [-7, -3, 20], "c_jax": [7, -3.5, -20]},
     [{"who": "noah", "do": "hold", "item": "phone", "at": 0},
      {"who": "noah", "do": "face", "face": "smile", "at": 0},
      {"who": "c_mia", "do": "jump", "at": "w0", "height": 2.6},
      {"who": "c_jax", "do": "jump", "at": "w1", "height": 2.6},
      {"who": "noah", "do": "face", "face": "shock", "at": "w2"}],
     signs=[{"text": "$0.01", "over": "noah", "show": "w2", "color": "#f87171", "sfx": "ui_error"}],
     life=[1, 2],
     shots=[{"at": 0, "on": "noah", "size": "medium", "az": -10, "move": "push", "amount": 0.35},
            {"at": "w2", "on": "noah", "size": "close", "az": 15}])

T = "ONE CENT?! What am I supposed to buy? Half a chicken nugget?"
beat(T, "town_square",
     {"noah": [0, 0, 0], "c_jax": [8, -4, -30], "c_lily": [-8, -4, 30]},
     [{"who": "noah", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w0", "keep": True},
      {"who": "noah", "do": "jump", "at": "w0", "height": 1.4}]
     + talk("noah", T, "shock", 0, 2)
     + [{"who": "noah", "do": "pose", "pose": "shrug", "face": "angry", "at": "w2"}]
     + talk("noah", T, "angry", 2, 7)
     + [{"who": "noah", "do": "pose", "pose": "facepalm", "face": "sad", "at": "w7"}]
     + talk("noah", T, "sad", 7, 10)
     + [{"who": "noah", "do": "face", "face": "shock", "at": "w9+0.6"},
        {"who": "c_jax", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w3"},
        {"who": "c_lily", "do": "jump", "at": "w5", "height": 2.4}],
     sfx=[["boing", "w0", 0.5], ["whoosh", "w9+0.55", 0.6]],
     life=[1, 2],
     shots=[{"at": 0, "on": "noah", "size": "medium", "az": 0, "punch": "w0"},
            {"at": "w2", "on": "noah", "size": "medium", "az": 35},
            {"at": "w7", "on": "noah", "size": "close", "az": -25},
            {"at": "w9+0.55", "on": "noah", "size": "xclose", "az": 0, "move": "push", "amount": 0.6}])

# ===================================================== SCENE 2: THE FLEX (outside the school)
T = "Hey, Noah! Nice shoes. Did you find them in the garbage?"
beat(T, "school_front",
     {"noah": [5, 1.5, 0], "tyler": [-3.6, -0.5, -60]},
     [{"who": "tyler", "do": "hide", "at": 0},
      {"who": "tyler", "do": "show", "at": "w1"},
      {"who": "tyler", "do": "pose", "pose": "hips", "face": "smug", "at": "w1"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w2"}]
     + talk("tyler", T, "smug", 1),
     props=[{"prop": "sports_car", "name": "car", "pos": [-6.5, -4.0, 0], "yaw": -90,
             "path": [[0, -38, -4.0, -90], ["w1-0.1", -6.5, -4.0, -90]]}],
     sfx=[["whoosh", 0.0, 0.8], ["metal_heavy", "w1-0.1", 0.25]],
     life=[2, 1],
     shots=[{"at": 0, "on": "prop:car", "size": "wide", "height": "ground", "az": 40, "move": "hold"},
            {"at": "w1", "on": "tyler", "size": "medium", "az": -20},
            {"at": "w4", "on": ["noah", "tyler"], "size": "wide", "az": 10},
            {"at": "w7", "on": "tyler", "size": "close", "az": -30}])

T = "At least I can walk without needing my dad's permission."
beat(T, "school_front",
     {"noah": [5, 1.5, 70], "tyler": [-3.6, -0.5, -60]},
     [{"who": "noah", "do": "walk", "to": [4.06, 1.84], "at": "w3"},
      {"who": "noah", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w0", "keep": True},
      {"who": "tyler", "do": "face", "face": "angry", "at": "w5"},
      {"who": "tyler", "do": "pose", "pose": "hips", "face": "grin", "at": "w9+0.3"},
      {"who": "tyler", "do": "hop", "at": "w9+0.5"}]
     + talk("noah", T, "smug"),
     props=[{"prop": "sports_car", "name": "car", "pos": [-6.5, -4.0, 0], "yaw": -90}],
     sfx=[["tyler_laugh", "w9+0.25", 0.9]],
     life=[3, 1],
     shots=[{"at": 0, "on": "noah", "size": "medium", "az": -20},
            {"at": "w5", "on": "tyler", "size": "close", "az": 25, "punch": "w5"},
            {"at": "w9+0.25", "on": "tyler", "size": "medium", "az": -35}])

T = "Here. Don't spend it all at once."
beat(T, "school_front",
     {"noah": [5, 1.5, 70], "tyler": [-3.6, -0.5, -60]},
     [{"who": "tyler", "do": "hold", "item": "dollar", "at": 0, "until": "w0+0.2"},
      {"who": "tyler", "do": "pose", "pose": "point", "face": "smug", "at": "w0+0.2"},
      {"who": "noah", "do": "face", "face": "angry", "at": "w1"},
      {"who": "tyler", "do": "walk", "to": [-5.5, 0.4], "at": "w6+0.3"}]
     + talk("tyler", T, "smug"),
     props=[{"prop": "sports_car", "name": "car", "pos": [-6.5, -4.0, 0], "yaw": -90},
            {"prop": "dollar", "name": "dollar", "pos": [-2.4, 0.4, 3.0],
             "path": [["w0+0.2", -2.4, 0.4, 0, 3.0, 0], ["w0+0.55", 0.5, 0.8, 140, 2.2, 60],
                      ["w0+0.95", 3.6, 1.0, 300, 0.04, 90]], "show": "w0+0.2"}],
     sfx=[["whoosh", "w0+0.2", 0.4], ["ui_drop", "w0+0.95", 0.5]],
     life=[3, 1],
     shots=[{"at": 0, "on": "tyler", "size": "medium", "az": 20},
            {"at": "w0+0.5", "on": "noah", "size": "medium", "height": "high", "az": -25, "move": "hold"},
            {"at": "w2", "on": "noah", "size": "close", "az": -10}])

T = "Ignore him. Money doesn't make someone better."
beat(T, "school_front",
     {"noah": [5, 1.5, 30], "emma": [15, 2.5, 90]},
     [{"who": "emma", "do": "walk", "to": [10.0, 1.6], "at": 0},
      {"who": "noah", "do": "face", "face": "sad", "at": 0},
      {"who": "emma", "do": "turn", "yaw": 35, "at": "w2"},
      {"who": "noah", "do": "turn", "yaw": -35, "at": "w2"},
      {"who": "emma", "do": "pose", "pose": "hips", "face": "smile", "at": "w3"}]
     + talk("emma", T, "smile"),
     props=[{"prop": "dollar_floor", "name": "dollar", "pos": [3.6, 1.0, 0.0], "yaw": 20}],
     life=[3, 1],
     shots=[{"at": 0, "on": "emma", "size": "medium", "az": 40, "follow": True},
            {"at": "w2", "on": ["noah", "emma"], "size": "medium", "az": 0, "world_az": True},
            {"at": "w4", "on": "emma", "size": "close", "az": -20}])

T = "It would definitely make my lunch better."
beat(T, "school_front",
     {"noah": [5, 1.5, -35], "emma": [10.0, 1.6, 35]},
     [{"who": "noah", "do": "pose", "pose": "shrug", "face": "sad", "at": "w0"},
      {"who": "noah", "do": "hold", "item": "tray", "at": "w4"},
      {"who": "emma", "do": "face", "face": "grin", "at": "w6+0.2"},
      {"who": "emma", "do": "pose", "pose": "facepalm", "face": "grin", "at": "w6+0.3"}]
     + talk("noah", T, "sad"),
     props=[{"prop": "dollar_floor", "name": "dollar", "pos": [3.6, 1.0, 0.0], "yaw": 20}],
     sfx=[["boing", "w6+0.3", 0.35]],
     life=[3, 1],
     shots=[{"at": 0, "on": "noah", "size": "close", "az": 20},
            {"at": "w6+0.2", "on": ["noah", "emma"], "size": "medium", "az": 0, "world_az": True}])

# ===================================================== SCENE 3: THE STRANGER (park)
T = "Excuse me, young man. Do you have anything to eat?"
beat(T, "park",
     {"wilson": [-4.5, -0.9, 0], "noah": [-20, 1.4, -90], "c_mom": [-26, -9.0, -90], "c_dex": [-31, -10.5, -90]},
     [{"who": "wilson", "do": "sit", "on": "bench2", "x": -4.5, "y": -0.9, "yaw": 0, "splay": 8, "arms_raise": 5, "at": -0.7},
      {"who": "noah", "do": "walk", "to": [-8.6, 1.4], "at": 0},
      {"who": "noah", "do": "turn", "yaw": -65, "at": "w4"},
      {"who": "wilson", "do": "face", "face": "sad", "at": 0},
      {"who": "c_mom", "do": "hold", "item": "shopping_bags", "at": 0},
      {"who": "c_dex", "do": "eat", "item": "cookie", "at": "w9"},
      {"who": "c_mom", "do": "walk", "to": [14, -9.0], "at": "w4"},
      {"who": "c_dex", "do": "walk", "to": [10, -10.5], "at": "w5"},
      {"who": "c_mom", "do": "face", "face": "smug", "at": "w9+0.1"},
      {"who": "c_dex", "do": "face", "face": "smug", "at": "w9+0.3"},
      {"who": "noah", "do": "hold", "item": "backpack", "at": "w9+1.3", "arm": "down"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w9+1.5"}]
     + talk("wilson", T, "sad"),
     props=[{"prop": "slat_bench", "pos": [-4.5, -1.0, 0], "yaw": 0}],
     life=[2, 1],
     shots=[{"at": 0, "on": "wilson", "size": "medium", "az": 10},
            {"at": "w4", "on": "noah", "size": "medium", "az": 40},
            {"at": "w9+0.1", "on": "c_mom", "size": "wide", "az": -40, "follow": True},
            {"at": "w9+1.3", "on": "noah", "size": "close", "az": 20}])

T = "Here. I wasn't that hungry anyway."
beat(T, "park",
     {"wilson": [-4.5, -0.9, 0], "noah": [-8.6, 1.4, -65]},
     [{"who": "wilson", "do": "sit", "on": "bench2", "x": -4.5, "y": -0.9, "yaw": 0, "splay": 8, "arms_raise": 5, "at": -0.7},
      {"who": "noah", "do": "give", "to": "wilson", "item": "sandwich", "at": "w0"},
      {"who": "noah", "do": "face", "face": "smile", "at": "w1"},
      {"who": "noah", "do": "turn", "yaw": -65, "at": "w1+0.2"},
      {"who": "noah", "do": "pose", "pose": "headscrub", "face": "blushing", "at": "w5+0.55"},
      {"who": "wilson", "do": "face", "face": "smile", "at": "w2"}]
     + talk("noah", T, "smile", 1),
     sfx=[["stomach_growl", "w5+0.45", 1.0]],
     props=[{"prop": "slat_bench", "pos": [-4.5, -1.0, 0], "yaw": 0}],
     life=[2, 1],
     shots=[{"at": 0, "on": "noah", "size": "medium", "az": 0},
            {"at": "w5+0.4", "on": "noah", "size": "medium", "az": 0, "punch": "w5+0.5"}])

T = "Interesting. The poorest person in town is the only one willing to share."
beat(T, "park",
     {"wilson": [-4.5, -0.9, 0], "noah": [-8.6, 1.4, -65]},
     [{"who": "wilson", "do": "sit", "on": "bench2", "x": -4.5, "y": -0.9, "yaw": 0, "splay": 8, "arms_raise": 5, "at": -0.7},
      {"who": "wilson", "do": "hold", "item": "sandwich", "at": 0},
      {"who": "noah", "do": "face", "face": "blushing", "at": 0},
      {"who": "noah", "do": "face", "face": "smile", "at": "w8"}]
     + talk("wilson", T, "smile"),
     props=[{"prop": "slat_bench", "pos": [-4.5, -1.0, 0], "yaw": 0}],
     life=[2, 1],
     shots=[{"at": 0, "on": "wilson", "size": "close", "az": 10},
            {"at": "w5", "on": ["noah", "wilson"], "size": "medium", "az": -25, "world_az": True},
            {"at": "w9", "on": "wilson", "size": "close", "az": 30}])

# ===================================================== SCENE 4: THE MYSTERIOUS KEY (park)
T = "Go to the abandoned house at the end of Maple Street. Open the basement door before midnight."
beat(T, "park",
     {"wilson": [-7.0, -2.0, -30], "noah": [-2.0, -1.6, 30]},
     [{"who": "wilson", "do": "give", "to": "noah", "item": "golden_key", "at": "w0"},
      {"who": "noah", "do": "hold", "item": "golden_key", "at": "w2"},
      {"who": "noah", "do": "face", "face": "shock", "at": "w2"},
      {"who": "noah", "do": "pose", "pose": {"rarm.swing": 62, "rarm.raise": -6}, "at": "w2+0.05"},
      {"who": "noah", "do": "turn", "yaw": 30, "at": "w1+0.3"},
      {"who": "wilson", "do": "turn", "yaw": -30, "at": "w1+0.3"},
      {"who": "wilson", "do": "point", "xy": [-3, 12], "face": "sus", "at": "w4"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w11"}]
     + talk("wilson", T, "sus"),
     sfx=[["sparkle", "w1", 0.6]],
     life=[0, 1],
     look={"bloom": 0.6},
     shots=[{"at": 0, "on": "wilson", "size": "close", "az": -50, "world_az": True},
            {"at": "w4", "on": "noah", "size": "close", "az": 0},
            {"at": "w6", "on": "wilson", "size": "close", "az": 10},
            {"at": "w12", "on": "noah", "size": "close", "az": -15}])

T = "This is how people disappear in horror movies."
beat(T, "park",
     {"wilson": [-7.0, -2.0, -30], "noah": [-2.0, -1.6, 30]},
     [{"who": "noah", "do": "hold", "item": "golden_key", "at": 0},
      {"who": "noah", "do": "pose", "pose": {"larm.swing": 118, "larm.twist": -42, "head.tilt": -12, "head.turn": -8}, "face": "worried", "at": "w1"}]
     + talk("noah", T, "worried"),
     life=[0, 1],
     shots=[{"at": 0, "on": "noah", "size": "close", "az": -15},
            {"at": "w4", "on": ["noah", "wilson"], "size": "medium", "az": 0, "world_az": True}])

T = "Trust me."
beat(T, "park",
     {"wilson": [-7.0, -2.0, -30], "noah": [-2.0, -1.6, 30]},
     [{"who": "noah", "do": "hold", "item": "golden_key", "at": 0},
      {"who": "wilson", "do": "face", "face": "smug", "at": "w1+0.2"},
      {"who": "noah", "do": "turn", "yaw": -55, "at": "w1+0.45"},
      {"who": "noah", "do": "face", "face": "sus", "at": "w1+0.5"},
      {"who": "wilson", "do": "hide", "at": "w1+0.9"},
      {"who": "noah", "do": "turn", "yaw": 30, "at": "w1+1.15"},
      {"who": "noah", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w1+1.45", "keep": True}]
     + talk("wilson", T, "smug"),
     sfx=[["whoosh", "w1+1.15", 0.4], ["mystery_sting", "w1+1.45", 1.0]],
     life=[0, 0],
     shots=[{"at": 0, "on": "wilson", "size": "close", "az": 15},
            {"at": "w1+0.45", "on": "noah", "size": "medium", "az": 0, "world_az": True},
            {"at": "w1+1.15", "on": "noah", "size": "medium", "az": 0, "world_az": True},
            {"at": "w1+1.75", "on": "noah", "size": "xclose", "az": 0, "move": "push", "amount": 0.5}])

# ===================================================== SCENE 5: THE ABANDONED HOUSE (night)
T = "You seriously followed instructions from a random old man?"
beat(T, "old_house",
     {"emma": [-2.6, 6.0, 180], "noah": [2.6, 6.0, 180]},
     [{"who": "emma", "do": "walk", "to": [-2.6, -1.0], "at": 0},
      {"who": "noah", "do": "walk", "to": [2.6, -1.0], "at": 0},
      {"who": "emma", "do": "turn", "yaw": 0, "at": "w4"},
      {"who": "noah", "do": "turn", "yaw": 0, "at": "w4"},
      {"who": "emma", "do": "pose", "pose": "hips", "face": "sus", "at": "w5"},
      {"who": "noah", "do": "hold", "item": "golden_key", "at": 0}]
     + talk("emma", T, "sus"),
     sfx=[["owl", 0.3, 0.4]],
     life=[0, 0],
     shots=[{"at": 0, "on": ["emma", "noah"], "size": "wide", "az": 180, "world_az": True, "move": "push", "amount": 0.3},
            {"at": "w3", "on": "emma", "size": "medium", "az": 20, "follow": True},
            {"at": "w6", "on": ["emma", "noah"], "size": "medium", "az": 0, "world_az": True}])

T = "He gave me a golden key."
beat(T, "old_house",
     {"emma": [-2.6, -1.0, -20], "noah": [2.6, -1.0, 20]},
     [{"who": "noah", "do": "hold", "item": "golden_key", "at": 0},
      {"who": "noah", "do": "pose", "pose": "flex_l", "face": "grin", "at": "w2"}]
     + talk("noah", T, "grin"),
     life=[0, 0],
     shots=[{"at": 0, "on": "noah", "size": "close", "az": 15}])

T = "That's basically a side quest."
beat(T, "old_house_inside",
     {"noah": [3.0, 8.0, 180], "emma": [8.5, 8.5, 180]},
     [{"who": "noah", "do": "walk", "to": [0.2, -4.2], "at": 0},
      {"who": "emma", "do": "walk", "to": [5.5, 1.0], "at": 0.2},
      {"who": "emma", "do": "turn", "yaw": 20, "at": "w3"},
      {"who": "noah", "do": "turn", "yaw": 10, "at": "w4+0.2"},
      {"who": "noah", "do": "hold", "item": "golden_key", "at": 0},
      {"who": "emma", "do": "face", "face": "worried", "at": "w2"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w4+0.4"},
      {"who": "noah", "do": "jump", "at": "w4+1.5", "height": 2.4},
      {"who": "noah", "do": "pose", "pose": "hands_on_face", "face": "scream", "at": "w4+1.5"}]
     + talk("noah", T, "grin"),
     props=[{"prop": "vase", "name": "vase", "pos": [-1.6, -6.6, 2.5],
             "path": [["w4+1.2", -1.6, -6.6, 0, 2.5, 0], ["w4+1.35", -1.2, -6.0, 20, 2.3, 50],
                      ["w4+1.5", -0.9, -5.2, 60, 0.0, 95]], "hide": "w4+1.5"},
            {"prop": "vase_broken", "name": "vase", "pos": [-0.9, -5.0, 0.0], "show": "w4+1.5"}],
     sfx=[["creak", "w1", 0.7], ["creak", "w4+0.3", 0.8], ["plate", "w4+1.5", 1.0], ["noah_scream", "w4+1.55", 1.0]],
     life=[0, 0],
     shots=[{"at": 0, "on": "noah", "size": "wide", "az": 180, "world_az": True, "follow": True},
            {"at": "w4+0.3", "on": {"x": 0, "y": -1}, "size": "medium", "height": "high", "az": 0, "move": "hold"},
            {"at": "w4+1.1", "on": "prop:vase", "size": "medium", "height": "ground", "az": 20, "move": "hold"},
            {"at": "w4+1.5", "on": "noah", "size": "close", "az": -15, "punch": "w4+1.55"}])

T = "That was literally you."
beat(T, "old_house_inside",
     {"noah": [0.2, -4.2, 10], "emma": [5.5, 1.0, 20]},
     [{"who": "emma", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w0", "keep": True},
      {"who": "noah", "do": "face", "face": "blushing", "at": "w1"},
      {"who": "noah", "do": "walk", "to": [8.6, -7.6], "at": "w3+0.3"},
      {"who": "emma", "do": "walk", "to": [1.0, -6.4], "at": "w3+0.5"},
      {"who": "noah", "do": "turn", "yaw": 150, "at": "w3+1.3"},
      {"who": "noah", "do": "hold", "item": "golden_key", "at": "w3+1.4"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w3+1.4"},
      {"who": "emma", "do": "face", "face": "shock", "at": "w3+2.3"}]
     + talk("emma", T, "smug"),
     props=[{"prop": "vase_broken", "name": "vase", "pos": [-0.9, -5.0, 0.0]},
            {"prop": "door_leaf", "name": "basement door", "pos": [4.2, -9.75, 0.0],
             "path": [["w3+1.9", 4.2, -9.75, 0], ["w3+2.9", 4.2, -9.75, -95]]}],
     sfx=[["metal", "w3+1.6", 0.6], ["door_open", "w3+1.9", 0.9], ["creak", "w3+2.0", 0.6]],
     life=[0, 0],
     shots=[{"at": 0, "on": "emma", "size": "medium", "az": -20},
            {"at": "w2", "on": "noah", "size": "close", "az": 10},
            {"at": "w3+0.3", "on": "noah", "size": "medium", "height": "high", "az": -100, "world_az": True, "follow": True},
            {"at": "w3+1.5", "on": {"x": 5.9, "y": -9.6}, "size": "medium", "az": 0, "world_az": True, "move": "push", "amount": 0.35}])

# ===================================================== SCENE 6: THE SECRET ROOM
T = "Noah... look at this."
beat(T, "control_room",
     {"emma": [-2.6, 3.5, 20], "noah": [2.6, 4.5, -20]},
     [{"who": "emma", "do": "point", "xy": [0, -12], "face": "shock", "at": "w1"},
      {"who": "noah", "do": "face", "face": "shock", "at": "w2"},
      {"who": "noah", "do": "turn", "yaw": 150, "at": "w3"}]
     + talk("emma", T, "shock"),
     sfx=[["rise", 0.0, 0.5], ["ui_maximize", "w3+0.5", 0.6]],
     life=[0, 0],
     shots=[{"at": 0, "on": ["emma", "noah"], "size": "wide", "height": "high", "az": 0, "world_az": True, "move": "push", "amount": 0.35},
            {"at": "w1", "on": "emma", "size": "close", "az": 20},
            {"at": "w3+0.4", "on": {"x": 0, "y": -9}, "size": "wide", "height": "chest", "az": 0, "move": "push", "amount": 0.3}])

T = ("Congratulations, citizens. Today's money distribution was an experiment. At midnight, all the money will "
     "disappear.")
beat(T, "control_room",
     {"mayor": [-8.0, -5.0, 0], "emma": [0.0, 2.5, 50], "noah": [5.0, 3.0, 50]},
     [{"who": "mayor", "do": "pose", "pose": "hips", "face": "smug", "at": 0},
      {"who": "mayor", "do": "pose", "pose": "wave", "face": "smile", "at": "w0"},
      {"who": "mayor", "do": "pose", "pose": "point", "face": "smug", "at": "w7"},
      {"who": "emma", "do": "face", "face": "sus", "at": "w3"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w9"},
      {"who": "emma", "do": "face", "face": "shock", "at": "w13"},
      {"who": "noah", "do": "face", "face": "terror", "at": "w13"}]
     + talk("mayor", T, "smug"),
     sfx=[["ui_glitch", 0.0, 0.5]],
     life=[0, 0],
     shots=[{"at": 0, "on": "mayor", "size": "medium", "az": 10},
            {"at": "w4", "on": ["emma", "noah"], "size": "medium", "az": 0, "world_az": True},
            {"at": "w7", "on": "mayor", "size": "close", "az": 25},
            {"at": "w10", "on": {"x": 0, "y": -10}, "size": "medium", "height": "chest", "az": 20, "move": "push", "amount": 0.3},
            {"at": "w13", "on": "noah", "size": "close", "az": -30, "punch": "w14"}])

T = "WAIT. WHAT?"
beat(T, "control_room",
     {"emma": [0.0, 2.5, 30], "noah": [5.0, 3.0, -20]},
     [{"who": "noah", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w0", "keep": True},
      {"who": "emma", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w1"}]
     + talk("noah", T, "shock"),
     sfx=[["boing", "w1", 0.4]],
     life=[0, 0],
     shots=[{"at": 0, "on": "noah", "size": "close", "az": 0, "punch": "w1"},
            {"at": "w1+0.5", "on": {"x": -9, "y": -10}, "size": "medium", "height": "chest", "az": 10, "move": "push", "amount": 0.3}])

# ===================================================== SCENE 7: THE TRUTH
T = "SANDWICH GUY?!"
beat(T, "control_room",
     {"wilson_suit": [9.0, -8.6, 0], "emma": [-1.5, 2.5, -30], "noah": [3.5, 3.0, -30]},
     [{"who": "wilson_suit", "do": "walk", "to": [6.5, -2.5], "at": 0},
      {"who": "wilson_suit", "do": "face", "face": "smug", "at": 0},
      {"who": "noah", "do": "point", "xy": [6.5, -2.5], "face": "shock", "at": "w0"},
      {"who": "emma", "do": "face", "face": "shock", "at": "w1"}]
     + talk("noah", T, "shock"),
     sfx=[["whoosh", 0.0, 0.5]],
     life=[0, 0],
     shots=[{"at": 0, "on": "wilson_suit", "size": "medium", "az": 20, "follow": True},
            {"at": "w1", "on": "noah", "size": "close", "az": -10, "punch": "w1"}])

T = ("I own the company that funded the experiment. I wanted to discover who would remain kind when money became "
     "the only thing everyone cared about.")
beat(T, "control_room",
     {"wilson_suit": [6.5, -2.5, 60], "emma": [-1.5, 2.5, -30], "noah": [3.5, 3.0, -30]},
     [{"who": "wilson_suit", "do": "pose", "pose": "hips", "face": "smile", "at": "w0"},
      {"who": "wilson_suit", "do": "point", "xy": [9, -6], "face": "smug", "at": "w8"},
      {"who": "wilson_suit", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w14"},
      {"who": "noah", "do": "face", "face": "shock", "at": 0},
      {"who": "emma", "do": "face", "face": "sus", "at": "w4"},
      {"who": "noah", "do": "face", "face": "worried", "at": "w12"},
      {"who": "emma", "do": "face", "face": "sad", "at": "w20"}]
     + talk("wilson_suit", T, "smile"),
     life=[0, 0],
     shots=[{"at": 0, "on": "wilson_suit", "size": "close", "height": "high", "az": 60, "world_az": True},
            {"at": "w4", "on": ["noah", "emma"], "size": "medium", "az": 0, "world_az": True},
            {"at": "w8", "on": "prop:bigmon", "size": "medium", "az": 0} if False else
            {"at": "w8", "on": {"x": 9, "y": -6}, "size": "medium", "height": "chest", "az": -10, "move": "push", "amount": 0.25},
            {"at": "w14+0.25", "on": "wilson_suit", "size": "close", "height": "high", "az": 60, "world_az": True},
            {"at": "w16", "on": "noah", "size": "close", "az": 30},
            {"at": "w20", "on": "emma", "size": "close", "az": 30},
            {"at": "w24", "on": "wilson_suit", "size": "close", "az": 15}])

T = "You were the only person who helped me."
beat(T, "control_room",
     {"wilson_suit": [0.0, -4.6, 0], "emma": [-3.5, 3.0, 10], "noah": [3.5, 4.6, -10]},
     [{"who": "wilson_suit", "do": "face", "face": "smile", "at": 0},
      {"who": "noah", "do": "face", "face": "teary", "at": "w4"},
      {"who": "noah", "do": "hold", "item": "phone", "at": "w7+0.9"},
      {"who": "wilson_suit", "do": "point", "xy": [0, -2.3], "face": "smug", "at": "w7+0.3"},
      {"who": "noah", "do": "face", "face": "shock", "at": "w7+1.3"},
      {"who": "noah", "do": "fall_back", "at": "w7+1.6"},
      {"who": "emma", "do": "face", "face": "shock", "at": "w7+1.6"}]
     + talk("wilson_suit", T, "smile"),
     signs=[{"text": "$10,000,000", "over": "noah", "show": "w7+1.0", "color": "#4ade80", "sfx": "ui_confirm"}],
     sfx=[["ui_toggle", "w7+0.6", 0.8], ["ding", "w7+0.95", 0.7]],
     life=[0, 0],
     shots=[{"at": 0, "on": "wilson_suit", "size": "close", "az": 0},
            {"at": "w4", "on": "noah", "size": "close", "az": -15},
            {"at": "w7+0.3", "on": "wilson_suit", "size": "medium", "az": 0, "world_az": True},
            {"at": "w7+0.9", "on": "noah", "size": "medium", "az": 10}])

T = "NOAH?!"
beat(T, "control_room",
     {"emma": [-3.5, 3.0, -30], "noah": [3.5, 4.6, 0], "wilson_suit": [0.0, -4.6, 0]},
     [{"who": "noah", "do": "lie", "x": 3.5, "y": 0.6, "z": 0.0, "yaw": 0, "at": 0, "face": "dizzy"},
      {"who": "emma", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w0"},
      {"who": "wilson_suit", "do": "face", "face": "grin", "at": "w0+0.4"}]
     + talk("emma", T, "shock"),
     life=[0, 0],
     shots=[{"at": 0, "on": "emma", "size": "medium", "az": 15}])

# ===================================================== SCENE 8: MIDNIGHT (town square at night)
T = "Midnight."
beat(T, "town_square",
     {"c_mia": [-6, 0, 10], "c_jax": [5, -1, -10], "c_rosa": [0, 3, 0]},
     [{"who": "c_mia", "do": "hold", "item": "shopping_bags", "at": 0, "until": "w0+0.8"},
      {"who": "c_jax", "do": "hold", "item": "shopping_bags", "at": 0, "until": "w0+0.9"},
      {"who": "c_mia", "do": "face", "face": "shock", "at": "w0+0.8"},
      {"who": "c_jax", "do": "face", "face": "cry", "at": "w0+0.9"},
      {"who": "c_rosa", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w0+1.0"}],
     look="night",
     sfx=[["bell", 0.0, 1.0], ["bell", 0.9, 0.9], ["sparkle", "w0+0.8", 0.5], ["sad", "w0+1.2", 0.5]],
     life=[3, 1],
     shots=[{"at": 0, "on": ["c_mia", "c_jax", "c_rosa"], "size": "wide", "az": 10, "move": "push", "amount": 0.3}])

T = "MY LAMBO! I DIDN'T EVEN GET TO POST IT!"
beat(T, "town_square",
     {"tyler": [-3.0, 3.0, 20], "c_ben": [11, 0, -20]},
     [{"who": "tyler", "do": "pose", "pose": "hands_on_head", "face": "cry", "at": 0, "keep": True},
      {"who": "tyler", "do": "run", "to": [1.0, 6.0], "at": "w2"},
      {"who": "tyler", "do": "turn", "yaw": 0, "at": "w5"},
      {"who": "tyler", "do": "hold", "item": "phone", "at": "w8+0.2"},
      {"who": "tyler", "do": "face", "face": "sob", "at": "w8+0.3"},
      {"who": "c_ben", "do": "pose", "pose": "facepalm", "face": "sad", "at": "w3"}]
     + talk("tyler", T, "cry"),
     props=[{"prop": "tow_truck", "name": "tow truck", "pos": [18, -9.0, 0], "yaw": -90,
             "path": [[0, -9.5, -9.0, -90], ["w2", 6.5, -9.0, -90], ["w4", 40, -9.0, -90]]},
            {"prop": "sports_car", "name": "lambo", "pos": [6, -9.0, 0], "yaw": -90,
             "path": [[0, -20, -9.0, -90, 0.6, -8], ["w2", -4, -9.0, -90, 0.6, -8], ["w4", 29.5, -9.0, -90, 0.6, -8]]}],
     signs=[{"text": "$0.00", "over": "tyler", "show": "w8+0.4", "color": "#f87171", "sfx": "ui_error"}],
     look="night",
     sfx=[["truck_beep", 0.0, 0.5]],
     life=[2, 1],
     shots=[{"at": 0, "on": {"x": -10, "y": -9}, "size": "wide", "az": 0, "world_az": True, "move": "hold"},
            {"at": "w2", "on": "tyler", "size": "medium", "az": -20, "follow": True},
            {"at": "w5", "on": "tyler", "size": "close", "az": 15},
            {"at": "w8+0.3", "on": "tyler", "size": "close", "az": -10, "punch": "w8+0.4"}])

T = "Hey, Noah. Remember when we were best friends?"
beat(T, "town_square",
     {"tyler": [4.0, -1.0, 40], "noah": [-14, 3.5, -90], "emma": [-19, 3.8, -90]},
     [{"who": "noah", "do": "walk", "to": [-1.5, 3.5], "at": 0},
      {"who": "emma", "do": "walk", "to": [-6.5, 3.8], "at": 0.1},
      {"who": "noah", "do": "turn", "yaw": -30, "at": "w4"},
      {"who": "tyler", "do": "pose", "pose": "wave", "face": "grin", "at": "w0"},
      {"who": "noah", "do": "face", "face": "sus", "at": 0}]
     + talk("tyler", T, "grin"),
     look="night",
     life=[2, 1],
     shots=[{"at": 0, "on": "noah", "size": "wide", "az": 40, "follow": True},
            {"at": "w2", "on": "tyler", "size": "close", "az": -35},
            {"at": "w5", "on": ["noah", "tyler"], "size": "medium", "az": 0, "world_az": True}])

T = "No."
beat(T, "town_square",
     {"tyler": [4.0, -1.0, 40], "noah": [-1.5, 3.5, -30], "emma": [-6.5, 3.8, -90]},
     [{"who": "noah", "do": "face", "face": "smug", "at": 0},
      {"who": "noah", "do": "walk", "to": [16.0, 5.0], "at": "w0+0.3"},
      {"who": "emma", "do": "walk", "to": [11.0, 5.4], "at": "w0+0.4"},
      {"who": "emma", "do": "face", "face": "grin", "at": "w0+0.3"},
      {"who": "tyler", "do": "face", "face": "sad", "at": "w0+0.3"}]
     + talk("noah", T, "smug"),
     look="night",
     sfx=[["sad", "w0+0.4", 0.4]],
     life=[2, 1],
     shots=[{"at": 0, "on": "noah", "size": "close", "az": 10, "follow": True},
            {"at": "w0+0.4", "on": "tyler", "size": "close", "az": 80, "world_az": True}])

# ===================================================== SCENE 9: THE ENDING (Noah's restaurant)
T = "A few weeks later, Noah opened a restaurant with free meals for anyone in need."
beat(T, "restaurant",
     {"noah": [1.0, -3.0, 0], "emma": [7.0, -3.0, 0], "c_grandma": [-3.5, 1.0, -40], "c_fogg": [-9.0, 4.0, 20],
      "c_milo": [11.0, 3.0, 20]},
     [{"who": "noah", "do": "hold", "item": "free_meal", "at": 0, "until": "w9"},
      {"who": "emma", "do": "hold", "item": "free_meal", "at": 0, "until": "w12"},
      {"who": "noah", "do": "give", "to": "c_grandma", "item": "free_meal", "at": "w9"},
      {"who": "noah", "do": "face", "face": "smile", "at": 0},
      {"who": "emma", "do": "face", "face": "joy", "at": "w3"},
      {"who": "c_grandma", "do": "face", "face": "love", "at": "w10"},
      {"who": "c_fogg", "do": "eat", "item": "free_meal", "at": "w3"},
      {"who": "noah", "do": "turn", "yaw": -20, "at": "w10+0.2"},
      {"who": "c_grandma", "do": "turn", "yaw": -40, "at": "w10+0.2"},
      {"who": "c_milo", "do": "face", "face": "smile", "at": 0},
      {"who": "c_milo", "do": "wave", "at": "w11"}],
     sfx=[["sparkle", 0.0, 0.4]],
     life=[2, 1],
     shots=[{"at": 0, "size": "wide", "height": "high", "az": 0, "world_az": True, "move": "push", "amount": 0.3},
            {"at": "w4", "on": "noah", "size": "medium", "az": 20},
            {"at": "w8", "on": "c_grandma", "size": "medium", "az": -140, "world_az": True},
            {"at": "w11", "on": "emma", "size": "medium", "az": 15}])

T = "Hey... could I get something to eat?"
beat(T, "restaurant",
     {"noah": [-1.5, -0.5, -35], "emma": [7.0, -3.0, -20], "tyler": [10.0, 2.0, 100]},
     [{"who": "tyler", "do": "walk", "to": [3.5, 0.5], "at": 0},
      {"who": "tyler", "do": "face", "face": "sad", "at": 0},
      {"who": "tyler", "do": "turn", "yaw": 35, "at": "w2"},
      {"who": "noah", "do": "face", "face": "shock", "at": "w0"},
      {"who": "emma", "do": "face", "face": "sus", "at": "w1"},
      {"who": "tyler", "do": "pose", "pose": "headscrub", "face": "blushing", "at": "w3"}]
     + talk("tyler", T, "blushing"),
     life=[0, 1],
     shots=[{"at": 0, "on": "tyler", "size": "wide", "az": 0, "follow": True},
            {"at": "w2", "on": ["noah", "emma"], "size": "medium", "az": 160} if False else
            {"at": "w2", "on": "noah", "size": "close", "az": -45},
            {"at": "w4", "on": "tyler", "size": "medium", "az": 10, "follow": True}])

T = "Everyone deserves to eat."
beat(T, "restaurant",
     {"noah": [-1.5, -0.5, -35], "emma": [7.0, -3.0, -20], "tyler": [3.5, 0.5, 35]},
     [{"who": "noah", "do": "give", "to": "tyler", "item": "sandwich", "at": "w0"},
      {"who": "noah", "do": "face", "face": "smile", "at": 0},
      {"who": "noah", "do": "turn", "yaw": -35, "at": "w1+0.2"},
      {"who": "tyler", "do": "turn", "yaw": 35, "at": "w1+0.2"},
      {"who": "tyler", "do": "face", "face": "teary", "at": "w3+0.2"},
      {"who": "tyler", "do": "look", "nod": 25, "at": "w3+0.4"},
      {"who": "emma", "do": "face", "face": "smile", "at": "w2"}]
     + talk("noah", T, "smile"),
     sfx=[["sparkle", "w0+0.4", 0.35]],
     life=[1, 1],
     shots=[{"at": 0, "on": {"x": 1.0, "y": 0.0}, "size": "close", "height": "chest", "az": 0, "world_az": True, "move": "hold"},
            {"at": "w1+0.4", "on": ["noah", "tyler"], "size": "medium", "az": 0, "world_az": True},
            {"at": "w3+0.2", "on": "tyler", "size": "close", "az": 0}])

# ===================================================== SCENE 10: FINAL TWIST
T = "Did you find the right person?"
beat(T, "town_square",
     {"wilson_suit": [-6, 4, 30]},
     [{"who": "wilson_suit", "do": "hold", "item": "phone", "arm": "ear", "at": 0},
      {"who": "wilson_suit", "do": "face", "face": "sus", "at": 0}],
     sfx=[["phone_ring", 0.0, 0.6]],
     life=[3, 1],
     shots=[{"at": 0, "on": "wilson_suit", "size": "wide", "az": 25},
            {"at": "w3", "on": "wilson_suit", "size": "close", "az": -35, "move": "push", "amount": 0.35}])

T = "Yes. He's ready for phase two."
beat(T, "town_square",
     {"wilson_suit": [-6, 4, 30]},
     [{"who": "wilson_suit", "do": "hold", "item": "phone", "arm": "ear", "at": 0},
      {"who": "wilson_suit", "do": "face", "face": "evil", "at": "w5+0.2"}]
     + talk("wilson_suit", T, "smug"),
     sfx=[["mystery_sting", "w5+0.2", 0.7]],
     life=[3, 1],
     shots=[{"at": 0, "on": "wilson_suit", "size": "close", "az": -30},
            {"at": "w5+0.1", "on": "wilson_suit", "size": "xclose", "az": -25, "move": "push", "amount": 0.5}])

T = "Oh, come on."
beat(T, "restaurant",
     {"noah": [1.0, -2.0, 0]},
     [{"who": "noah", "do": "hold", "item": "phone", "at": 0, "until": "w0"},
      {"who": "noah", "do": "face", "face": "sus", "at": 0},
      {"who": "noah", "do": "pose", "pose": "facepalm", "face": "sad", "at": "w0"}]
     + talk("noah", T, "sad"),
     sfx=[["ui_maximize", 0.0, 0.8], ["end_sting", "w2+0.55", 1.0]],
     life=[1, 1],
     shots=[{"at": 0, "on": "noah", "size": "close", "az": 0, "move": "push", "amount": 0.3}])

plan = {"cast": CAST, "fps": 30, "beats": beats}
def _waive(i, d): beats[i]["not_shown"] = d
_waive(11, {"door": "Wilson describes the basement door; it appears on screen in scene 5",
            "street": "Wilson describes Maple Street; the MAPLE ST sign appears in scene 5",
            "house": "Wilson describes the house; it appears in scene 5"})
_waive(15, {"gave": "Noah talks about Wilson giving the key earlier (shown in scene 4); he holds it up"})
_waive(30, {"eat": "Tyler asks for food; Noah hands him a sandwich in the next beat"})
_waive(31, {"eat": "Noah hands Tyler a sandwich to eat"})
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w", encoding="utf8"), indent=1)
print("plan.json: %d beats" % len(beats))
