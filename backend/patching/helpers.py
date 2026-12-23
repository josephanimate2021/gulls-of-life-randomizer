from ..data.items import ITEMS_DATA
from .sym import sym

# helper function that adds param2 to i unless stopped by my base case, which is helpful for finding the right rom address for a certain param in a table despite changes in the disasm code.
def find_address_for_param_helper(lineNumber, param, param2 = 4, i=0,c=0) -> int:
    return i - param if c == lineNumber else find_address_for_param_helper(lineNumber, param, param2, i + param2, c + 1)

# Finds an index in an array.
def value_in_index(arr: list, index: int):
    try:
        print("Yes, value is in index", arr[index])
        return True
    except:
        print("Things didn't go as expected.")
        return False

def get_item_id_and_subid(item_name: str) -> list[int]:
    """
    Returns the item ID and sub-ID for the given item name.
    """
    if item_name not in ITEMS_DATA:
        raise ValueError(f"Item '{item_name}' not found in ITEMS_DATA.")
    item_data = ITEMS_DATA[item_name]
    return [item_data["id"], 0x00 if "subid" not in item_data else item_data["subid"]]

def using_onedungeon_version(patch_data: dict) -> bool:
    return patch_data["romhack_version"] in ["1.0_1.1", "1.0_1", "0.3.1", "0.3", "0.2", "0.1"]

def apply_asm_code(parsed_sym: sym, asm_code: dict, label: str, code: str):
    addr = parsed_sym.find("label", label)[0]
    bank, offset = addr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = code

def apply_all_asm_codes(parsed_sym: sym, asm_code: dict, arr: list):
    for a in arr:
        apply_asm_code(parsed_sym, asm_code, a[0], a[1])

def assign_objects(*objs: list | dict) -> list | dict | None:
    list2q = []
    dict1 = {}
    for j in objs:
        if isinstance(j, dict):
            dict1 = dict1 | j
        elif isinstance(j, list):
            list2q.extend(j)
    assert len(list2q) == 0 or len(dict1) == 0, "Sorry, but assigning both dicts and lists are not supported in this function."
    return list2q if len(list2q) > 0 else dict1 if len(dict1) > 0 else None