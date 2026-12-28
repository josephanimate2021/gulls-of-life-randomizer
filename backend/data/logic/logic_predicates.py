from ..constants import *

import os
import json
from typing import Any

swords = ["Biggoron's Sword", "Sword", "Master Sword"]


# item specific predicates ###########################################

def has_small_keys(dungeon_id: int, amount: int = 1): # TODO: Master Keys
    return (f"Small Key ({DUNGEON_NAMES[dungeon_id]})", amount)

def has_boss_key(dungeon_id: int):
    return (f"Boss Key ({DUNGEON_NAMES[dungeon_id]})", 1)

def require_item_that_spits_ember():
    return {"any": [("Lantern Of Dreams", 1), ("Seed Shooter", 1)]}

def can_dream_in_jingle():
    return {"any": [("Sir Cork", 1), ("Lantern Of Dreams", 1)]}

def has_sword():
    return {"any": [(i, 1) for i in swords]}

def can_trigger_far_switch(pit_available: bool = False, can_use_bombs: bool = False, can_use_sword_easily: bool = False):
    possible_items = ["Spinning Boomerang", "Seed Shooter", "Echo Hook"]
    if can_use_bombs:
        possible_items.extend(["Bombs (10)", "Bombchus (10)"])
    if not pit_available:
        possible_items.append({
            "all": [
                ("conditional", has_medium_logic() or can_use_sword_easily),
                {
                    "any": [
                        (i, 1) for i in swords.copy()
                    ]
                }
            ]
        })
    return {"any": [(i if isinstance(i, dict) else (i, True if i == "conditional" else 1)) for i in possible_items]}


# Break / kill predicates ########################################### 

def require_kill_normal_enemy(can_kill_with_hook: bool = False, pit_available: bool = False, pots_around: bool = False):
    rando_settings = get_rando_settings()
    possible_items = swords.copy()
    if rando_settings is not None:
        if rando_settings["guarentee_sword"]:
            possible_items = ["conditional"]
        else:
            if pit_available:
                possible_items.append("Shield")
            if can_kill_with_hook:
                possible_items.append("Echo Hook")
            if pots_around:
                possible_items.append("Power Bracelet")
            if has_medium_logic():
                possible_items.extend(["Bombs (10)", "Cane of Dreams", "Bombchus (10)"])
                possible_items.extend(i[0] for i in require_item_that_spits_ember())
    return {"any": [(i, True if i == "conditional" else 1) for i in possible_items]}

def require_generic_boss_and_miniboss_kill(can_use_bombs: bool = False):
    rando_settings = get_rando_settings()
    possible_items = swords.copy()
    if rando_settings is not None:
        if rando_settings["guarentee_sword"]:
            possible_items = ["conditional"]
        else:
            if can_use_bombs and has_medium_logic():
                possible_items.append("Bombs (10)")
    return {"any": [(i, True if i == "conditional" else 1) for i in possible_items]}


# Option related predicates ###########################################

def has_fullgame_build():
    rando_settings = get_rando_settings()
    return rando_settings["romhack_version"] in FULLGAME_VERSIONS if rando_settings is not None else False

def has_first_version():
    rando_settings = get_rando_settings()
    return rando_settings["romhack_version"] in ["1.0_1", "0.3.1", "0.3", "0.2", "0.1"] if rando_settings is not None else False

def get_rando_settings() -> dict[str, Any] | None:
    return json.loads(open("rando_settings.json").read()) if os.path.exists("rando_settings.json") else None

def has_medium_logic():
    rando_settings = get_rando_settings()
    return True if rando_settings is not None and (rando_settings["logic"] == "medium" or rando_settings["logic"] == "hard") else False

def has_hard_logic():
    rando_settings = get_rando_settings()
    return True if rando_settings is not None and rando_settings["logic"] == "hard" else False


# Jump-related predicates ###########################################

def can_jump_1_wide():
    return {
        "any": [
            ("Feather", 1),
            ("Roc's Cape", 1)
        ]
    }


def can_jump_2_wide():
    return {
        "any": [
            ("Roc's Cape", 1),
            {
                "all": [
                    ("conditional", has_hard_logic()),
                    ("Feather", 1),
                    ("Bombs (10)", 1)
                ]
            }
        ]
    }


def can_jump_3_wide():
    return {
        "all": [
            ("Roc's Cape", 1)
        ]
    }