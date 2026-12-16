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
        'subid': 0x01
    },
    "Bombs (10)": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x03
    },
    "Sword": {
        'classification': ItemClassification.progression,
        'id': 0x05,
        'subid': 0x00 if get_rando_settings() is None else int(get_rando_settings()["starting_sword_level"])
    },
    "Master Sword": {
        'classification': ItemClassification.progression,
        'id': 0x05,
        'subid': 0x02
    },
    "Spinning Boomerang": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x06,
    },
    "Lantern Of Dreams": {
        'classification': ItemClassification.progression,
        'id': 0x11,
        'subid': 0x02                                                                                                 
    },
    "Dream Notebook": {
        'classification': ItemClassification.useful,
        'id': 0x12,
        'hidden': True                                                                                                      
    },
    "Echo Hook": {
        'classification': ItemClassification.progression,
        'id': 0x0a
    },
    "Cane of Dreams": {
        'classification': ItemClassification.progression,
        'id': 0x04
    },
    "Biggoron's Sword": {
        'classification': ItemClassification.progression,
        'id': 0x0c
    },
    "Bombchus (10)": {
        'classification': ItemClassification.useful,
        'id': 0x0d,
    },
    "Seed Shooter": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x0f
    },
    "Hourglass": {
        'classification': ItemClassification.progression, # Not sure if this will become useful someday. But I'm not making this a filler since that treasure is empty on older versions.
        'id': 0x14,
    },
    "Shovel": {
        'classification': ItemClassification.useful,
        'id': 0x15
    },
    "Power Bracelet": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x16,
    },
    "Feather": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x17
    },
    "Roc's Cape": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x17,
        'subid': 0x03
    },
    "Seed Satchel": {
        'classification': ItemClassification.progression,
        'id': 0x19,
        'hidden': True
    },
    #"Ember Seeds": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x20
    #},
    #"Scent Seeds": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x21
    #},
    #"Pegasus Seeds": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x22
    #},
    #"Gale Seeds": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x23
    #},
    #"Mystery Seeds": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x24
    #},
    "Rupees (1)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x00
    },
    "Rupees (5)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x01
    },
    "Rupees (10)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x02
    },
    "Rupees (20)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x03
    },
    "Rupees (30)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x04
    },
    "Rupees (50)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x05
    },
    "Rupees (100)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x06
    },
    "Rupees (200)": {
        'classification': ItemClassification.filler,
        'id': 0x28,
        'subid': 0x08
    },
    "Heart Container": {
        'classification': ItemClassification.filler,
        'id': 0x2a,
        'subid': 0x01
    },
    "Piece of Heart": {
        'classification': ItemClassification.filler,
        'id': 0x2b,
        'subid': 0x01
    },
    "Zora's Flippers": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x2e,
        'subid': 0x01,
    },
    "Mermaid Suit": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x4a
    },
    "Potion": {
        'classification': ItemClassification.filler,
        'id': 0x2f
    },

    #"Small Key (Maku Path)": {
     #   'classification': ItemClassification.progression,
      #  'id': 0x30,
       # 'subid': 0x00
    #},
    "Small Key (Dark Lighthouse)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x01
    },
    "Small Key (Toy Chest)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x02
    },
    "Small Key (Murmuring Reef)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x03
    },
    "Small Key (Sleeping Forge)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x04,
        'hidden': True
    },
    "Small Key (Echo Cathedral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x05,
        'hidden': True
    },
    "Small Key (Sky Spiral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x06,
        'hidden': True
    },
    "Small Key (Frost Palace)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x07,
        'hidden': True
    },
    "Small Key (The Snakes' Burrow)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x0b,
        'hidden': True
    },
    "Master Key (Dark Lighthouse)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x01,
        'hidden': True
    },
    "Master Key (Toy Chest)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x02,
        'hidden': True
    },
    "Master Key (Murmuring Reef)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x03,
        'hidden': True
    },
    "Master Key (Sleeping Forge)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x04,
        'hidden': True
    },
    "Master Key (Echo Cathedral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x05,
        'hidden': True
    },
    "Master Key (Sky Spiral)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x06,
        'hidden': True
    },
    "Master Key (Frost Palace)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x07,
        'hidden': True
    },
    "Master Key (The Snakes' Burrow)": {
        'classification': ItemClassification.progression,
        'id': 0x30,
        'subid': 0x0b,
        'hidden': True
    },
    "Boss Key (Dark Lighthouse)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x01
    },
    "Boss Key (Toy Chest)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x02
    },
    "Boss Key (Murmuring Reef)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x03
    },
    "Boss Key (Sleeping Forge)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x04,
        'hidden': True
    },
    "Boss Key (Echo Cathedral)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x05,
        'hidden': True
    },
    "Boss Key (Sky Spiral)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x06,
        'hidden': True
    },
    "Boss Key (Frost Palace)": {
        'classification': ItemClassification.progression,
        'id': 0x31,
        'subid': 0x07,
        'hidden': True
    },
    "Compass (Dark Lighthouse)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x01
    },
    "Compass (Toy Chest)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x02
    },
    "Compass (Murmuring Reef)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x03
    },
    "Compass (Sleeping Forge)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x04
    },
    "Compass (Echo Cathedral)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x05,
        'hidden': True
    },
    "Compass (Sky Spiral)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x06,
        'hidden': True
    },
    "Compass (Frost Palace)": {
        'classification': ItemClassification.filler,
        'id': 0x32,
        'subid': 0x07
    },
    "Dungeon Map (Dark Lighthouse)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x01
    },
    "Dungeon Map (Toy Chest)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x02
    },
    "Dungeon Map (Murmuring Reef)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x03
    },
    "Dungeon Map (Sleeping Forge)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x04,
        'hidden': True
    },
    "Dungeon Map (Echo Cathedral)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x05,
        'hidden': True
    },
    "Dungeon Map (Sky Spiral)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x06,
        'hidden': True
    },
    "Dungeon Map (Frost Palace)": {
        'classification': ItemClassification.filler,
        'id': 0x33,
        'subid': 0x07,
        'hidden': True
    },

    "Gasha Seed": {
        'classification': ItemClassification.filler,
        'id': 0x34,
        'subid': 0x01,
        'hidden': True
    },
    
    #     "Maku Seed": {
    #           'classification': ItemClassification.progression,
    #         'id': 0x36
    #     },

    # TODO: Trade Items (if any)
    "Sir Cork": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x41,
    },
    "Letter In A Bottle": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x41,
        'subid': 0x01
    },
    "Painting": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x41,
        'subid': 0x02
    },

    "Cathedral Key": {
        'classification': ItemClassification.progression_skip_if_islands_are_opened,
        'id': 0x42
    }
}

VERSES = []

for i in range(8):
    verse = f"Verse #{i + 1}"
    ITEMS_DATA[verse] = {
        'classification': ItemClassification.progression,
        'id': 0x40,
        'subid': i
    }
    VERSES.append(verse)