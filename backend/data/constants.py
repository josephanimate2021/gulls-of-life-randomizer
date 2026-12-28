# Commonly used throughout ages.
TREASURE_SPAWN_INSTANT = 0x00
TREASURE_SPAWN_POOF = 0x10
TREASURE_SPAWN_DROP = 0x20
TREASURE_SPAWN_CHEST = 0x30

# Extras
TREASURE_SPAWN_DIVE = 0x40
TREASURE_SPAWN_DIG = 0x50
TREASURE_SPAWN_DELAYED_CHEST = 0x60

TREASURE_SPAWN_MODES_ALL_IN_ORDER = [i for i in range(0x00, 0x70, 0x10)] # 0x00 always being first for archipelago.
"""Used for collect mode if all spawn modes are required."""

TREASURE_SPAWN_MODES_COMMON_IN_ORDER = [i for i in range(0x00, 0x40, 0x10)] # 0x00 always being first for archipelago.
"""Used for collect mode if only the common spawn modes are required."""

TREASURE_GRAB_INSTANT = 0x00
TREASURE_GRAB_ONE_HAND = 0x01
TREASURE_GRAB_TWO_HANDS = 0x02
TREASURE_GRAB_SPIN_SLASH = 0x03

TREASURE_SET_ITEM_ROOM_FLAG = 0x08

ROM_HASH = "c4639cc61c049e5a085526bb6cac03bb"

DEV_VERSIONS_BEFORE_FULLGAME = ["dev_a94368d", "dev_695128f"]
FULLGAME_VERSIONS_UNTOUCHED = [f"1.0.{i}" for i in range(4)]
FULLGAME_VERSIONS = FULLGAME_VERSIONS_UNTOUCHED.copy()
FULLGAME_VERSIONS.extend(DEV_VERSIONS_BEFORE_FULLGAME.copy())
MOREDUNGEONS_VERSIONS = ["1.0_2"]
MOREDUNGEONS_VERSIONS.extend(FULLGAME_VERSIONS.copy())

ALL_DUNGEONS = [
    ["", "Maku Path"],
    ["Dark Lighthouse", "Spirit's Grave"],
    ["Toy Chest", "Wing Dungeon"],
    ["Murmuring Reef", "Moonlit Grotto"],
    ["Sleeping Forge", "Skull Dungeon"],
    ["Echo Cathedral", "Crown Dungeon"],
    ["Sky Spiral", "Mermaid's Cave"],
    ["Frost Palace", "Jabu-Jabu's Belly"],
    ["Sleepless Tower", "Ancient Tomb"],
    ["", ""],
    ["", ""],
    ["The Snakes' Burrow", "Hero's Cave"]
]
DUNGEON_PROTO_NAMES = [d[1] for d in ALL_DUNGEONS]
DUNGEON_NAMES = [d[0] for d in ALL_DUNGEONS]

# Use this if you want to tell the endings block how to behave without getting confused. 
# It should go without saying that the list starts at zero and ends at 5, and there's 6 total functions here.
# Use ENDINGS_ENUM.index(<function_name>) to give out an index for your function.
ENDINGS_ENUM = [
    "END_DONE",
    "END_TEXT",
    "END_WARP",
    "END_FLAG",
    "END_STEP",
    "END_SOUND",
    "END_WAIT"
]

ISLANDS = {
    "Mist Island": {
        "room": 0xaa,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Jingle Hamlet": {
        "compatiable_with": MOREDUNGEONS_VERSIONS,
        "room": 0x11,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Lagoon of Vows": {
        "compatiable_with": FULLGAME_VERSIONS,
        "room": 0x07,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Ember Peak": {
        "compatiable_with": FULLGAME_VERSIONS,
        "room": 0x28,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Isle of Echoes": {
        "compatiable_with": FULLGAME_VERSIONS,
        "room": 0x52,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Nest of Winds": {
        "compatiable_with": FULLGAME_VERSIONS,
        "room": 0x48,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Isle of the Great Sleep": {
        "compatiable_with": FULLGAME_VERSIONS,
        "room": 0xb1,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    # Not doing the final island cuz that will be used as go mode.
}