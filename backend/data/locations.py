from .items import *
from .logic.logic_predicates import *

# Setup in gameplay order.
locations_data = {
    "Mist Island (Real World): Hardhat Worker": {
        "vanila_item": "Sword",
        "shortName": "mistWorker",
        "not_compatiable_versions": ["prototype"],
        "region_name": "mist island fishermen",
        "requirements": None, # None indicates that the location is always accessible from the last point, which is why we start from the top of the list and work our way down. If a location is not always accessible, we will need to add requirements for it.
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "room": 0x1ab,
        "island": 1,
        "randomized": False if get_rando_settings() is not None and get_rando_settings()["guarentee_sword"] else True
    },
    #"Mist Island (Real World): Shop": { TODO
        #"vanila_item": "Potion",
        #"shortName": "mistShop",
        #"region_name": "mist island shop",
        #"requirements": None,
        #"treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        #"island": 1
    #},
    "Mist Island (Real World): Burried Heart": {
        "vanila_item": "Piece of Heart",
        "region_name": "mist island burried heartpiece",
        "requirements": {
            "all": [
                ("Shovel", 1)
            ]
        },
        "room": 0x189,
        "shortName": "buriedHeart",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1
    },
    "Mist Island (Real World): Rupee Minigame V1": {
        "vanila_item": "Piece of Heart",
        "region_name": "mist island rupee minigame v1",
        "requirements": None,
        "room": 0x1ac,
        "shortName": "rupeeMinigame",
        "compatiable_versions": ["1.0_1.1", "1.0_2"],
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
        "hidden": False if get_rando_settings() is not None and get_rando_settings()["shuffle_minigames_that_use_RNG"] else True
    },
    "Mist Island (Real World): Rupee Minigame V2 (Dig)": {
        "vanila_item": "Piece of Heart", # TODO: Implement rings into the rando
        "region_name": "mist island rupee minigame v2",
        "requirements": None,
        "room": 0x108,
        "bit_mask": 0x40,
        "shortName": "rupeeMinigameV2Dig",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
        "hidden": False if get_rando_settings() is not None and get_rando_settings()["shuffle_minigames_that_use_RNG"] else True
    },
    "Mist Island (Real World): Rupee Minigame V2 Chest #1": {
        "vanila_item": "Piece of Heart",
        "region_name": "mist island rupee minigame v2",
        "requirements": None,
        "room": 0x1ac,
        "bit_mask": 0x80,
        "shortName": "rupeeMinigameV2FirstChest",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
        "hidden": False if get_rando_settings() is not None and get_rando_settings()["shuffle_minigames_that_use_RNG"] else True
    },
    "Mist Island (Real World): Rupee Minigame V2 (Mamono)": {
        "vanila_item": "Piece of Heart",
        "region_name": "mist island rupee minigame v2",
        "requirements": None,
        "room": 0x5ea, # TODO: Figure out archipelago implementation for this game.
        "bit_mask": 0x40,
        "shortName": "rupeeMinigameV2Mamono",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
        "hidden": False if get_rando_settings() is not None and get_rando_settings()["shuffle_minigames_that_use_RNG"] else True
    },
    "Mist Island (Real World): Rupee Minigame V2 Chest #2": {
        "vanila_item": "Piece of Heart",
        "region_name": "mist island rupee minigame v2",
        "requirements": None,
        "room": 0x5ea,
        "bit_mask": 0x80,
        "shortName": "rupeeMinigameV2SecondChest",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
        "hidden": False if get_rando_settings() is not None and get_rando_settings()["shuffle_minigames_that_use_RNG"] else True,
    },
    "Mist Island (Real World): Rupee Minigame V2 (Lynels)": {
        "vanila_item": "Piece of Heart",
        "region_name": "mist island rupee minigame v2",
        "requirements": None,
        "room": 0x5ee,
        "bit_mask": 0x40,
        "shortName": "rupeeMinigameV2Lynels",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
    },
    "Mist Island (Real World): Rupee Minigame V2 Chest #3": { # This game isn't RNG based, and it's free to play. so it's possible to win it as long as you're careful and know pacman. Because of that, there's no need for an option for this game.
        "vanila_item": "Piece of Heart",
        "region_name": "mist island rupee minigame v2",
        "requirements": None,
        "room": 0x5ee,
        "bit_mask": 0x80,
        "shortName": "rupeeMinigameV2ThirdChest",
        "compatiable_versions": FULLGAME_VERSIONS,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "island": 1,
    },
    "Dark Lighthouse: Chest By Blue Statue": {
        "vanila_item": "Rupees (30)",
        "requirements": None,
        "room": 0x041f,
        "region_name": "d1 first blue statue chest",
        "not_compatiable_versions": ["1.0_1", "0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Chest With Pots And a Zol": {
        "vanila_item": get_item_names_from_dungeon(1)[0],
        "region_name": "d1 chest with zols",
        "requirements": None,
        "compatiable_versions": ["1.0_1", "0.3.1", "0.3", "0.2", "0.1"],
        "room": 0x041b,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Chest Around Armos": {
        "vanila_item": get_item_names_from_dungeon(1)[0],
        "requirements": require_kill_normal_enemy(True),
        "not_compatiable_versions": ["1.0_1", "0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "room": 0x041e,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Lantern Chest": {
        "vanila_item": "Lantern Of Dreams",
        "requirements": {
            "any": [
                ("conditional", has_first_version()),
                has_small_keys(1)
            ]
        }, # If we don't require one small key here, we will encounter a softlock because the creator chose to place a keydoor in a spot where it's easy to get around it without the need of a small key.
        "room": 0x0415,
        "not_compatiable_versions": ["prototype"],
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Chest With Lever": {
        "vanila_item": "Rupees (50)",
        "requirements": require_item_that_spits_ember(),
        "not_compatiable_versions": ["1.0_1", "0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "room": 0x041D,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Chest Across Holes": {
        "vanila_item": get_item_names_from_dungeon(1)[0],
        "requirements": require_kill_normal_enemy(),
        "not_compatiable_versions": ["1.0_1", "0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "room": 0x041C,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Boss Key Chest": {
        "vanila_item": get_item_names_from_dungeon(1)[2],
        "requirements": {
            "all": [
                has_small_keys(1)
            ]
        },
        "compatiable_versions": ["0.3.1", "0.3", "0.2", "0.1"],
        "room": 0x041C,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Light All Torches": {
        "vanila_item": get_item_names_from_dungeon(1)[0],
        "requirements": {
            "all": [
                has_small_keys(1, 2), 
                require_generic_boss_and_miniboss_kill()
            ]
        },
        "not_compatiable_versions": ["0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "room": 0x0417,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Chest Near Armos And Block": {
        "vanila_item": "Rupees (100)",
        "not_compatiable_versions": ["0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "requirements": {
            "all": [
                has_small_keys(1, 2), # Prevent softlock when open_all_islands is on.
            ]
        },
        "room": 0x041A,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Chest Near Blue Statue And Pots": {
        "vanila_item": get_item_names_from_dungeon(1)[2],
        "requirements": {
            "all": [
                has_small_keys(1, 3)
            ]
        },
        "not_compatiable_versions": ["1.0_1", "0.3.1", "0.3", "0.2", "0.1", "prototype"],
        "room": 0x0419,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 1
    },
    "Dark Lighthouse: Boss": {
        "vanila_item": "Heart Container",
        "requirements": {
            "all": [
                has_boss_key(1),
                {
                    "any": [
                        require_item_that_spits_ember(),
                        ("Power Bracelet", 1)
                    ]
                }
            ]
        },
        "shortName": "d1Boss",
        "room": 0x413,
        "not_compatiable_versions": ["prototype"],
        "treasure_spawn_mode": TREASURE_SPAWN_POOF,
        "dungeon": 1
    },
    "Dark Lighthouse: Verse": {
        "vanila_item": "Verse #1",
        "requirements": {
            "all": [
                has_boss_key(1) # Same thing here.
            ]
        },
        "shortName": "d1Verse",
        "room": 0x411,
        "not_compatiable_versions": ["prototype"],
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "dungeon": 1,
        "randomized": False
    },
    #"Mist Island (Real World): Mist Inn Guy": { TODO: This guy is the one who provides you a check after the end of d1. Implement static item handling first before implementing him.
        #"vanila_item": "Dream Notebook",
        #"requirements": None,
        #"treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        #"shortName": "dreamNotebookCheck",
        #"compatiable_versions": ["1.0_2"],
        #"bit_mask": 0x40,
        #"island": 1
    #},
    #"Jingle Hamlet (Real World): Shop": { TODO
     #  "vanila_item": "Bombs (10)",
      # "requirements": None,
        #"treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        #"shortName": "jingleIslandShop"
        #"compatiable_versions": MOREDUNGEONS_VERSIONS,
        #"island": 2
    #}
    "Jingle Hamlet (Real World): Chest On Seperate Island": {
        "vanila_item": "Rupees (50)",
        "requirements": {
            "any": [
                ("Zora's Flippers", 1),
                can_jump_1_wide(),
                can_dream_in_jingle()
            ]
        },
        "room": 0x0113,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 2
    },
    "Jingle Hamlet (Real World): Hide And Seek": {
        "vanila_item": "Piece of Heart",
        "requirements": can_dream_in_jingle(),
        "room": 0x0120,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "shortName": "twinsMinigame",
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 2
    },
    "Jingle Hamlet (Real World): Chest Across Pit": {
        "vanila_item": "Sir Cork",
        "requirements": {
            "all": [
                ("Bombs (10)", 1)
            ]
        },
        "room": 0x05b0,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
        "island": 2
    },
    "Toy Chest: Compass Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": can_dream_in_jingle(),
        "room": 0x043a,
        "dungeon": 2,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    "Toy Chest: Map Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": can_dream_in_jingle(),
        "room": 0x043b,
        "dungeon": 2,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    "Toy Chest: Small Key Drop": {
        "vanila_item": get_item_names_from_dungeon(2)[2],
        "requirements": require_kill_normal_enemy(True),
        "room": 0x0437,
        "dungeon": 2,
        "shortName": "d2SmallKeyDrop",
        "treasure_spawn_mode": TREASURE_SPAWN_DROP,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
        "randomized": False
    },
    "Toy Chest: Chest Across Pit": {
        "vanila_item": get_item_names_from_dungeon(2)[2],
        "requirements": {
            "all": [
                has_small_keys(2),
                {
                    "any": [
                        ("Bombs (10)", 1),
                        can_jump_3_wide()
                    ]
                }
            ]
        },
        "dungeon": 2,
        "room": 0x0434,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    "Toy Chest: Bommorang Chest": {
        "vanila_item": "Spinning Boomerang",
        "requirements": can_dream_in_jingle(),
        "room": 0x0431,
        "dungeon": 2,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    "Toy Chest: Miniboss": {
        "vanila_item": get_item_names_from_dungeon(2)[4],
        "requirements": {
            "all": [
                has_small_keys(2, 2),
                can_trigger_far_switch(),
                require_generic_boss_and_miniboss_kill(True)
            ]
        },
        "room": 0x042c,
        "dungeon": 2,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    "Toy Chest: Boss": {
        "vanila_item": "Heart Container",
        "requirements": {
            "all": [
                has_boss_key(2)
            ]
        },
        "room": 0x62b,
        "shortName": "d2Boss",
        "treasure_spawn_mode": TREASURE_SPAWN_POOF,
        "dungeon": 2,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    "Toy Chest: Verse": {
        "vanila_item": "Verse #2",
        "requirements": None,
        "room": 0x42e,
        "shortName": "d2Verse",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "dungeon": 2,
        "randomized": False,
        "compatiable_versions": MOREDUNGEONS_VERSIONS,
    },
    # TODO: Essence check (D2)
    "Lagoon of Vows (Real World): Chest Inside Cave": {
        "vanila_item": "Rupees (20)",
        "requirements": None,
        "room": 0x05b1,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Lagoon of Vows (Real World): Letter In Bottle": {
        "vanila_item": "Letter In A Bottle",
        "requirements": {
            "any": [
                ("Zora's Flippers", 1),
                ("Lantern Of Dreams", 1) # For now I will be placing this here. I am pretty sure the creator was supposed to make another way to dream on Lagoon of Vows???
            ]
        },
        "room": 0x115,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "shortName": "letterInBottle",
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Lagoon of Vows (Real World): Trade In Bottle": {
        "vanila_item": "Zora's Flippers",
        "requirements": {
            "all": [
                ("Letter In A Bottle", 1)
            ]
        },
        "room": 0x323,
        "shortName": "bottleTrade",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Lagoon of Vows (Real World): Diving Game (2m)": {
        "vanila_item": "Rupees (20)",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1)
            ]
        },
        "room": 0x7d1,
        "shortName": "divingGameGift1",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Lagoon of Vows (Real World): Diving Game (3m)": {
        "vanila_item": "Piece of Heart",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1)
            ]
        },
        "room": 0x7d2,
        "shortName": "divingGameGift2",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Lagoon of Vows (Real World): Diving Game (4m)": {
        "vanila_item": "Rupees (30)",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1)
            ]
        },
        "room": 0x7d3,
        "shortName": "divingGameGift3",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Lagoon of Vows (Real World): Diving Game (7m)": {
        "vanila_item": "Master Sword",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1)
            ]
        },
        "room": 0x7d6,
        "shortName": "divingGameGift4",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 3
    },
    "Murmuring Reef: Dungeon Map Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1)
            ]
        },
        "room": 0x0540,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "dungeon": 3,
        "compatiable_versions": FULLGAME_VERSIONS
    },
    "Murmuring Reef: Small Key Drop": {
        "vanila_item": get_item_names_from_dungeon(3)[2],
        "requirements": require_kill_normal_enemy(),
        "room": 0x053e,
        "treasure_spawn_mode": TREASURE_SPAWN_DROP,
        "compatiable_versions": FULLGAME_VERSIONS,
        "shortName": "d3SmallKeyDrop",
        "dungeon": 3,
        "randomized": False
    },
    "Murmuring Reef: Compass Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1)
            ]
        },
        "room": 0x053a,
        "dungeon": 3,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS
    },
    "Murmuring Reef: Miniboss": {
        "vanila_item": "Mermaid Suit",
        "requirements": {
            "all": [
                has_small_keys(3),
                require_generic_boss_and_miniboss_kill()
            ]
        },
        "room": 0x0537,
        "dungeon": 3,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS
    },
    "Murmuring Reef: Surfaced Rupee Chest": {
        "vanila_item": "Rupees (30)",
        "requirements": {
            "all": [
                ("Mermaid Suit", 1)
            ]
        },
        "room": 0x053d,
        "dungeon": 3,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
    },
    "Murmuring Reef: Shells Puzzle": {
        "vanila_item": get_item_names_from_dungeon(3)[4],
        "requirements": {
            "all": [
                ("Mermaid Suit", 1)
            ]
        },
        "room": 0x0539,
        "dungeon": 3,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
    },
    "Murmuring Reef: Boss": {
        "vanila_item": "Heart Container",
        "requirements": {
            "all": [
                has_boss_key(3)
            ]
        },
        "room": 0x536,
        "shortName": "d3Boss",
        "dungeon": 3,
        "treasure_spawn_mode": TREASURE_SPAWN_POOF,
        "compatiable_versions": FULLGAME_VERSIONS,
    },
    "Murmuring Reef: Verse": { # TODO: Dungeons 3-7 have the essence pedestal in the same room as the boss, somehow make AP detect this location and others following that seperately.
        "vanila_item": "Verse #3",
        "requirements": None,
        "room": 0x536,
        "shortName": "d3Verse",
        "dungeon": 3,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "randomized": False
    },
    "Ember Peak (Real World): Starting Gift": {
        "vanila_item": "Rupees (20)",
        "requirements": None,
        "room": 0x5b2,
        "shortName": "dreamPainterGift",
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "hidden": not (get_rando_settings() is not None and get_rando_settings()["starting_island"] == "Ember Peak"),
        "island": 4,
        "compatiable_versions": FULLGAME_VERSIONS,
    },
    "Ember Peak (Dream World): Pinceau's Gift": {
        "vanila_item": "Painting",
        "requirements": {
            "all": [
                ("Spinning Boomerang", 1),
                ("Zora's Flippers", 1),
                ("Lantern Of Dreams", 1)
            ]
        },
        "room": 0x019,
        "shortName": "dreamPainterGift",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 4
    },
    "Ember Peak (Real World): Red Goron's Gift": {
        "vanila_item": "Power Bracelet",
        "requirements": {
            "all": [
                ("Painting", 1)
            ]
        },
        "room": 0x12a,
        "shortName": "brasiaGift",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 4
    },
    "Sleeping Forge: Compass Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Power Bracelet", 1)
            ]
        },
        "room": 0x4b9,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Small Key Drop": {
        "vanila_item": get_item_names_from_dungeon(4)[2],
        "requirements": require_kill_normal_enemy(True),
        "room": 0x4bd,
        "shortName": "d4SmallKeyDrop",
        "treasure_spawn_mode": TREASURE_SPAWN_DROP,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4,
        "randomized": False
    },
    "Sleeping Forge: Miniboss": {
        "vanila_item": "Cane of Dreams",
        "requirements": {
            "all": [
                has_small_keys(4),
                {
                    "any": [
                        {
                            "all": [
                                ("conditional", has_medium_logic()),
                                ("Lantern Of Dreams", 1)
                            ]
                        },
                        ("Seed Shooter", 1)
                    ]
                }
            ]
        },
        "room": 0x4b1,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Chest With Pots and Ropes": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Power Bracelet", 1)
            ]
        },
        "room": 0x4b2,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Chest above Yellow Statue": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Power Bracelet", 1)
            ]
        },
        "room": 0x4af,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Chest in Giant Hole Room": {
        "vanila_item": "Rupees (30)",
        "requirements": {
            "all": [
                ("Cane of Dreams", 1)
            ]
        },
        "room": 0x4b0,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Cane Puzzle": {
        "vanila_item": get_item_names_from_dungeon(4)[4],
        "requirements": {
            "all": [
                ("Cane of Dreams", 1)
            ]
        },
        "room": 0x4ae,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Boss": {
        "vanila_item": "Heart Container",
        "requirements": {
            "all": [
                has_boss_key(4)
            ]
        },
        "room": 0x4bf,
        "shortName": "d4Boss",
        "treasure_spawn_mode": TREASURE_SPAWN_POOF,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4
    },
    "Sleeping Forge: Verse": {
        "vanila_item": "Verse #4",
        "requirements": None,
        "room": 0x4bf,
        "shortName": "d4Verse",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 4,
        "randomized": False
    },
    "Isle of Echoes (Real World): Old Man": {
        "vanila_item": "Shovel",
        "requirements": None,
        "room": 0x325,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "shortName": "graveyardOldManGift",
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 5
    },
    "Isle of Echoes (Real World): Dive": {
        "vanila_item": "Piece of Heart",
        "requirements": {
            "all": [
                ("Zora's Flippers", 1) # We only need the flippers. Plus it's better to make things less confusing for new users.
            ]
        },
        "room": 0x174,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "shortName": "graveyardDive",
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 5
    },
    "The Snakes' Burrow: Chest Under Armos": {
        "vanila_item": get_item_names_from_dungeon(11)[0],
        "requirements": require_kill_normal_enemy(True),
        "room": 0x4d3,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 11
    },
    "The Snakes' Burrow: Chest Before Rhyhtm Boss": {
        "vanila_item": "Rupees (20)",
        "requirements": {
            "all": [
                has_small_keys(11),
                require_item_that_spits_ember()
            ]
        },
        "room": 0x4d6,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 11
    },
    "Isle of Echoes (Real World): Burried Key": {
        "vanila_item": "Cathedral Key",
        "requirements": {
            "all": [
                ("Shovel", 1, True)
            ]
        },
        "room": 0x164,
        "shortName": "graveyardBuriedKey",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 5
    },
    "Isle of Echoes (Dream World): Grandma": {
        "vanila_item": "Piece of Heart",
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x164,
        "shortName": "grandmaAtGraveyard",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 5
    },
    "Echo Cathedral: Compass Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x593,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest on Right Wing": {
        "vanila_item": "Rupees (20)",
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x58e,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Dungeon Map Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x592,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest on Left Wing": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x58b,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest in Middle": {
        "vanila_item": "Echo Hook",
        "requirements": {
            "all": [
                has_small_keys(5)
            ]
        },
        "room": 0x58d,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest after Miniboss": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                has_sword() # You need your sword in order to throw back the miniboss's fireballs.
            ]
        },
        "room": 0x57c,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest on Very Left Wing": {
        "vanila_item": get_item_names_from_dungeon(5)[2],
        "requirements": {
            "any": [
                ("Echo Hook", 1),
                can_jump_3_wide()
            ]
        },
        "room": 0x580,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest on Very Right Wing": {
        "vanila_item": get_item_names_from_dungeon(5)[4],
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x589,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Chest Past Pit": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Cathedral Key", 1)
            ]
        },
        "room": 0x57f,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5
    },
    "Echo Cathedral: Verse": {
        "vanila_item": "Verse #5",
        "requirements": {
            "all": [
                has_boss_key(5),
                has_small_keys(5, 2)
            ]
        },
        "shortName": "d5Verse",
        "room": 0x57b,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 5,
        "randomized": False
    },
    "Nest of Winds (Real World): Mother Plume's Gift": {
        "vanila_item": "Feather",
        "requirements": {
            "any": [
                ("conditional", get_rando_settings() is not None and get_rando_settings()["starting_island"] == "Nest of Winds"),
                can_jump_1_wide(),
                ("Lantern Of Dreams", 1)
            ]
        },
        "room": 0x148,
        "shortName": "motherPlumeGift",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 6
    },
    "Sky Sprial: Chest in Crystals Room": {
        "vanila_item": get_item_names_from_dungeon(6)[2],
        "requirements": {
            "all": [
                can_jump_1_wide(),
                ("Cane of Dreams", 1),
                ("Echo Hook", 1)
            ]
        },
        "room": 0x43f,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Color Tiles Puzzle": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                has_small_keys(6)
            ]
        },
        "room": 0x442,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Chest in Hidden Room": {
        "vanila_item": "Rupees (100)",
        "requirements": {
            "all": [
                ("Bombs (10)", 1)
            ]
        },
        "room": 0x449,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Chest by Armos and Switch": {
        "vanila_item": "Rupees (10)",
        "requirements": require_kill_normal_enemy(True),
        "room": 0x443,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Chest by Single Crystal": {
        "vanila_item": get_item_names_from_dungeon(6)[2],
        "requirements": can_trigger_far_switch(True),
        "room": 0x446,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Miniboss": {
        "vanila_item": "Roc's Cape",
        "requirements": {
            "all": [
                require_generic_boss_and_miniboss_kill(),
                ("Shovel", 1, True)
            ]
        },
        "room": 0x447,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Boss Key Chest": {
        "vanila_item": "Roc's Cape",
        "requirements": {
            "all": [
                has_small_keys(6, 2),
                can_jump_3_wide()
            ]
        },
        "room": 0x44d,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Boss": {
        "vanila_item": "Heart Container",
        "requirements": {
            "all": [
                has_boss_key(6),
                require_item_that_spits_ember()
            ]
        },
        "room": 0x454,
        "shortName": "d6Boss",
        "treasure_spawn_mode": TREASURE_SPAWN_POOF,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 6
    },
    "Sky Sprial: Verse": {
        "vanila_item": "Verse #6",
        "requirements": None,
        "room": 0x454,
        "shortName": "d6Verse",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "randomized": False,
        "dungeon": 6
    },
    "Isle of the Great Sleep (Real World): Watchman": {
        "vanila_item": "Seed Shooter",
        "requirements": None,
        "room": 0x327,
        "shortName": "watchmanGift",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 7
    },
    "Isle of the Great Sleep (Real World): Rupee Chest": {
        "vanila_item": "Rupees (20)",
        "requirements": None,
        "room": 0x1c1,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 7
    },
    "Isle of the Great Sleep (Dream World): Rupee Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Lantern Of Dreams", 1)
            ]
        },
        "room": 0x0c1,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 7
    },
    "Frost Palace: Dungeon Map Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                ("Echo Hook", 1),
                ("Lantern Of Dreams", 1),
                ("Shovel", 1, True),
                can_jump_3_wide()
            ]
        },
        "room": 0x45c,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Chest by Pit and Torches": {
        "vanila_item": get_item_names_from_dungeon(7)[2],
        "requirements": {
            "all": [
                ("Seed Shooter", 1)
            ]
        },
        "room": 0x45c,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Miniboss": {
        "vanila_item": "Dawn Bell",
        "requirements": {
            "all": [
                ("Power Bracelet", 1)
            ]
        },
        "room": 0x45a,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Compass Chest": {
        "vanila_item": "Rupees (10)",
        "requirements": {
            "all": [
                has_small_keys(7),
                ("Dawn Bell", 1)
            ]
        },
        "room": 0x461,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Chest Near Far Switch": {
        "vanila_item": get_item_names_from_dungeon(7)[2],
        "requirements": {
            "all": [
                has_small_keys(7)
            ]
        },
        "room": 0x460,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Boss Key Chest": {
        "vanila_item": get_item_names_from_dungeon(7)[4],
        "requirements": {
            "all": [
                has_small_keys(7, 2)
            ]
        },
        "room": 0x45f,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Boss": {
        "vanila_item": "Heart Container",
        "requirements": {
            "all": [
                has_boss_key(7)
            ]
        },
        "room": 0x464,
        "treasure_spawn_mode": TREASURE_SPAWN_POOF,
        "shortName": "d7Boss",
        "compatiable_versions": FULLGAME_VERSIONS,
        "dungeon": 7
    },
    "Frost Palace: Verse": {
        "vanila_item": "Verse #7",
        "requirements": None,
        "room": 0x464,
        "shortName": "d7Verse",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "randomized": False,
        "dungeon": 7
    },
    "Isle of the Great Sleep (Real World): Gift from Sleeping Lady": {
        "vanila_item": "Piece of Heart",
        "requirements": {
            "all": [
                ("Dawn Bell", 1),
            ]
        },
        "room": 0x329,
        "bit_mask": 0x04,
        "shortName": "singerGift",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "island": 7
    },
    "Sleepless Tower: Light Torches": {
        "vanila_item": "Hourglass",
        "requirements": {
            "all": [
                {
                    "all": [
                        # TODO: Required verses to enter sleepless tower.
                        (VERSES[i], 1) for i in range(len(VERSES)) if i < 7
                    ],
                },
                ("Lantern Of Dreams", 1)
            ]
        },
        "room": 0x5c1,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "randomized": False if get_rando_settings() is None or get_rando_settings()["romhack_version"] == "dev_a94368d" else True,
        "shortName": "hourglassGift",
        "dungeon": 8
    },
    "Sleepless Tower: Chest on 4th Floor": {
        "vanila_item": "Rupees (50)",
        "requirements": {
            "all": [
                can_jump_2_wide(),
                can_trigger_far_switch()
            ],
            "any": [
                has_medium_logic(),
                ("Seed Shooter", 1)
            ]
        },
        "room": 0x5c8,
        "treasure_spawn_mode": TREASURE_SPAWN_CHEST,
        "compatiable_versions": FULLGAME_VERSIONS_UNTOUCHED,
        "dungeon": 8
    },
    "Sleepless Tower: Verse": {
        "vanila_item": "Verse #8",
        "requirements": {
            "all": [
                require_kill_normal_enemy(),
                {
                    "any": [
                        ("conditional", get_rando_settings() is None or get_rando_settings()["romhack_version"] == "dev_a94368d"), # You don't actually need the hourglass to destroy the final boss (yet), the creator just now implemented the requirement for the hourglass to open a set of stairs.
                        ("Hourglass", 1)
                    ]
                },
                {
                    "any": [
                        ("conditional", get_rando_settings() is not None and int(get_rando_settings()["starting_sword_level"]) == 1),
                        ("Master Sword", 1)
                    ],
                },
            ]
        },
        "shortName": "d8Verse",
        "room": 0x5c4,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": FULLGAME_VERSIONS,
        "randomized": False, # True if get_rando_settings() is not None and get_rando_settings()["romhack_version"] in DEV_VERSIONS_BEFORE_FULLGAME else False
        "dungeon": 8
    },
    # Postgame Locations (not randomized because I want to give out generous rupees for game completion)
    "Gull Island (Dream World): House Gift #1": {
        "vanila_item": "Rupees (150)",
        "requirements": {
            "all": [
                # TODO: Verse sanity.
                (i, 1) for i in VERSES
            ],
            "all": [
                {
                    "any": [
                        can_jump_1_wide(),
                        ("Zora's Flippers", 1)
                    ]
                },
                ("Power Bracelet", 1)
            ]
        },
        "room": 0x5bf,
        "shortName": "gameCompletionGift1",
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "compatiable_versions": DEV_VERSIONS_BEFORE_FULLGAME,
        "island": 9,
        "randomized": False
    },
    "Gull Island (Dream World): House Gift #2": {
        "vanila_item": "Rupees (200)",
        "requirements": None,
        "room": 0x5b6,
        "treasure_spawn_mode": TREASURE_SPAWN_INSTANT,
        "shortName": "gameCompletionGift2",
        "compatiable_versions": DEV_VERSIONS_BEFORE_FULLGAME,
        "island": 9,
        "randomized": False
    }
}

for loc in locations_data:
    if "flag_byte" not in locations_data[loc]:
        group = locations_data[loc]["room"] >> 8
        room = locations_data[loc]["room"] & 0xff
        locations_data[loc]["flag_byte"] = (0xc700 if group < 2 else 0xc500 if group < 6 else 0xc300) + room