from ..data.items import ITEMS_DATA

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