TREASURE_SPAWN_INSTANT = 0x00
TREASURE_SPAWN_POOF = 0x10
TREASURE_SPAWN_DROP = 0x20
TREASURE_SPAWN_CHEST = 0x30
TREASURE_SPAWN_DIVE = 0x40
TREASURE_SPAWN_DIG = 0x50
TREASURE_SPAWN_DELAYED_CHEST = 0x60

TREASURE_GRAB_INSTANT = 0x00
TREASURE_GRAB_ONE_HAND = 0x01
TREASURE_GRAB_TWO_HANDS = 0x02
TREASURE_GRAB_SPIN_SLASH = 0x03

TREASURE_SET_ITEM_ROOM_FLAG = 0x08

ROM_HASH = "c4639cc61c049e5a085526bb6cac03bb"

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

DUNGEON_ITEM_NAMES = []
for d in DUNGEON_NAMES:
    if d == "":
        continue
    DUNGEON_ITEM_NAMES.extend([
        f"Dungeon Map ({d})",
        f"Compass ({d})",
        f"Small Key ({d})",
        f"Master Key ({d})",
        f"Boss Key ({d})"
    ])

DUNGEON_PROTO_ITEM_NAMES = []
for d in DUNGEON_PROTO_NAMES:
    if d == "":
        continue
    DUNGEON_PROTO_ITEM_NAMES.extend([
        f"Dungeon Map ({d})",
        f"Compass ({d})",
        f"Small Key ({d})",
        f"Master Key ({d})",
        f"Boss Key ({d})"
    ])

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
        "link_starting_position": 0x42,
    },
    "Jingle Hamlet": {
        "room": 0x11,
        "group": 1,
        "link_starting_position": 0x42,
    },
    "Lagoon of Vows": {
        "room": 0x07,
        "group": 1,
        "link_starting_position": 0x42,
    },
    "Ember Peak": {
        "room": 0x28,
        "group": 1,
        "link_starting_position": 0x42,
    },
    "Isle of Echoes": {
        "room": 0x52,
        "group": 1,
        "link_starting_position": 0x42,
    },
    "Nest of Winds": {
        "room": 0x67,
        "group": 1,
        "link_starting_position": 0x42,
    },
    "Isle of the Great Sleep": {
        "room": 0xb1,
        "group": 1,
        "link_starting_position": 0x42,
    },
    "Eye of Insomnis": {
        "room": 0xd9,
        "group": 1,
        "link_starting_position": 0x41,
    },
}