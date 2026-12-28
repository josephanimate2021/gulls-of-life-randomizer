from .constants import *
from .items_classification import ItemClassification
from .logic.logic_predicates import get_rando_settings

ITEMS_DATA = {
    #   "No Item": {
    #   'classification': ItemClassification.filler,
    #   "",
    #    'id': 0x00,
    #    'subid': 0x00
    #    },
    "Shield": {
        'classification': ItemClassification.useful,
        'id': 0x01,
        'subid': 0x01,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Bombs (10)": {
        'classification': ItemClassification.deprioritized,
        'id': 0x03,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Sword": {
        'classification': ItemClassification.progression if get_rando_settings() is not None and int(
            get_rando_settings()["starting_sword_level"]
        ) else ItemClassification.deprioritized,
        'id': 0x05,
        'subid': 0x00 if get_rando_settings() is None else int(get_rando_settings()["starting_sword_level"]),
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Sword": {
        'classification': ItemClassification.progression,
        'id': 0x05,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Spinning Boomerang": {
        'classification': ItemClassification.deprioritized,
        'id': 0x06,
        'subid': 0x04,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Lantern Of Dreams": {
        'classification': ItemClassification.progression,
        'id': 0x11,
        'subid': 0x02   ,
        'grab_mode': TREASURE_GRAB_TWO_HANDS                                                                                              
    },
    "Dream Notebook": {
        'classification': ItemClassification.useful,
        'id': 0x12,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_TWO_HANDS                                                                                                      
    },
    "Echo Hook": {
        'classification': ItemClassification.progression,
        'id': 0x0a,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Cane of Dreams": {
        'classification': ItemClassification.progression,
        'id': 0x04,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Biggoron's Sword": {
        'classification': ItemClassification.deprioritized,
        'id': 0x0c,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Bombchus (10)": {
        'classification': ItemClassification.useful,
        'id': 0x0d,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Dawn Bell": {
        'classification': ItemClassification.progression,
        'id': 0x0e,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Seed Shooter": {
        'classification': ItemClassification.deprioritized,
        'id': 0x0f,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Hourglass": {
        'classification': ItemClassification.progression, # Commit 695128f implemented a requirement for the hourglass to open a set of stairs when obtained. So we need to keep this as progression.
        'id': 0x14,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Shovel": {
        'classification': ItemClassification.useful,
        'id': 0x15,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Power Bracelet": {
        'classification': ItemClassification.deprioritized,
        'id': 0x16,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Feather": {
        'classification': ItemClassification.deprioritized,
        'id': 0x17,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Roc's Cape": {
        'classification': ItemClassification.progression,
        'id': 0x17,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },

    "Rupees (1)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Rupees (5)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x01,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Rupees (10)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Rupees (20)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Rupees (30)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x04,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Rupees (50)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x05,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Rupees (100)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x06,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Rupees (150)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x07,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Rupees (200)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x08,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Heart Container": {
        'classification': ItemClassification.filler,
        'id': 0x2a,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Piece of Heart": {
        'classification': ItemClassification.filler,
        'id': 0x2b,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Zora's Flippers": {
        'classification': ItemClassification.deprioritized,
        'id': 0x2e,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Mermaid Suit": {
        'classification': ItemClassification.deprioritized,
        'id': 0x4a,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    # Not adding back the potion (it can be obtained at the shop instead. TODO: randomize item over potion in shop at Mist Island unless Renew Potion in Shop is enabled (make setting happen))

    #"Small Key (Maku Path)": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x30,
       # 'subid': 0x00
    #},
    "Small Key (Dark Lighthouse)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x01,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (Toy Chest)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (Murmuring Reef)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (Sleeping Forge)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x04,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (Echo Cathedral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x05,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (Sky Spiral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x06,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (Frost Palace)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x07,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Small Key (The Snakes' Burrow)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x0b,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Dark Lighthouse)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x01,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Toy Chest)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x02,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Murmuring Reef)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x03,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Sleeping Forge)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x04,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Echo Cathedral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x05,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Sky Spiral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x06,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (Frost Palace)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x07,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Master Key (The Snakes' Burrow)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x0b,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Dark Lighthouse)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x01,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Toy Chest)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Murmuring Reef)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Sleeping Forge)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x04,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Echo Cathedral)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x05,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Sky Spiral)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x06,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Boss Key (Frost Palace)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x07,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    "Compass (Toy Chest)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Compass (Murmuring Reef)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Compass (Sleeping Forge)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x04,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Compass (Echo Cathedral)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x05,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Compass (Sky Spiral)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x06,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Compass (Frost Palace)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x07,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Dungeon Map (Toy Chest)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Dungeon Map (Murmuring Reef)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x03,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Dungeon Map (Sleeping Forge)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x04,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Dungeon Map (Echo Cathedral)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x05,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Dungeon Map (Sky Spiral)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x06,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Dungeon Map (Frost Palace)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x07,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },

    "Gasha Seed": {
        'classification': ItemClassification.filler,
        'id': 0x34,
        'subid': 0x01,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    },
    
    #     "Maku Seed": {
    #           'classification': ItemClassification.progression,
    #         'id': 0x36
    #     },

    "Sir Cork": {
        'classification': ItemClassification.deprioritized,
        'id': 0x41,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Letter In A Bottle": {
        'classification': ItemClassification.deprioritized,
        'id': 0x41,
        'subid': 0x01,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },
    "Painting": {
        'classification': ItemClassification.deprioritized,
        'id': 0x41,
        'subid': 0x02,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    },

    "Cathedral Key": {
        'classification': ItemClassification.deprioritized,
        'id': 0x42,
        'grab_mode': TREASURE_GRAB_ONE_HAND
    }
}

VERSES = []
for i in range(8):
    verse = f"Verse #{i + 1}"
    ITEMS_DATA[verse] = {
        'classification': ItemClassification.progression,
        'id': 0x40,
        'subid': i,
        'hidden': True,
        'grab_mode': TREASURE_GRAB_TWO_HANDS
    }
    VERSES.append(verse)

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