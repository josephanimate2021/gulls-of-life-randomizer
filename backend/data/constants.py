from .items import ITEMS_DATA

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
DUNGEON_PROTO_ITEM_NAMES = []
for gh in [(DUNGEON_ITEM_NAMES, DUNGEON_NAMES), (DUNGEON_PROTO_ITEM_NAMES, DUNGEON_PROTO_NAMES)]:
    d_itemNames, d_names = gh
    for d in d_names:
        if d == "":
            continue
        arr = []
        for a in [
            f"Dungeon Map ({d})",
            f"Compass ({d})",
            f"Small Key ({d})",
            f"Master Key ({d})",
            f"Boss Key ({d})"
        ]:
            if a in ITEMS_DATA:
                arr.append(a)
        d_itemNames.extend(arr)

def get_item_names_from_dungeon(d: int | None, proto: bool = False) -> list[str]:
    if d is None:
        return []
    dname = ALL_DUNGEONS[d][1 if proto else 0]
    d_itemnames = DUNGEON_ITEM_NAMES if not proto else DUNGEON_PROTO_ITEM_NAMES
    arr = []
    for k in d_itemnames:
        if k.endswith(f"({dname})"):
            arr.append(k)
    return arr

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
        "compatiable_with": ["1.0_2", "dev"],
        "room": 0x11,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Lagoon of Vows": {
        "compatiable_with": ["dev"],
        "room": 0x07,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Ember Peak": {
        "compatiable_with": ["dev"],
        "room": 0x28,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Isle of Echoes": {
        "compatiable_with": ["dev"],
        "room": 0x52,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Nest of Winds": {
        "compatiable_with": ["dev"],
        "room": 0x48,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    "Isle of the Great Sleep": {
        "compatiable_with": ["dev"],
        "room": 0xb1,
        "group": 1,
        "x_pos": 0x20,
        "y_pos": 0x40
    },
    # Not doing the final island cuz that will be used as go mode.
}