from .sym import sym
from ..ap.patching.z80asm.Assembler import GameboyAddress
from ..ap.patching.RomData import RomData
from ..ap.patching.Util import simple_hex
from ..data.locations import locations_data
from ..data.constants import *
from .helpers import *


class CollectMode():
    def __init__(self, patch_data: dict, parsed_sym: sym):
        """
        Takes an item object code and changes it's collect mode to accomidate for the modifications
        """
        self.patch_data = patch_data
        self.parsed_sym = parsed_sym
        self.itemsCount = {}
        self.item_name_replacements = {}
        self.existing_item_collect_subids = {}
        dungeon_itemNames = DUNGEON_ITEM_NAMES if patch_data["romhack_version"] != "prototype" else DUNGEON_PROTO_ITEM_NAMES
        self.treasureData_addr = parsed_sym.find("label", "treasureObjectData")[0]

        # STEP 1: gather the count of each item in rooms without a chest.
        for location_name, location_data in locations_data.items():
            if (
                location_name not in patch_data["locations"]
                or "treasure_spawn_mode" not in location_data
            ):
                continue

            item_name = patch_data["locations"][location_name]

            if item_name.startswith("Rupees"):
                self.item_name_replacements[item_name] = "Rupees"

            for e in dungeon_itemNames:
                if e == item_name:
                    self.item_name_replacements[item_name] = item_name.split(" (")[0]
                    break

            if item_name in self.item_name_replacements: # If there are any replacements made for the item name, inject them here.
                item_name = self.item_name_replacements[item_name]

            # Add count to the item name.
            if item_name not in self.itemsCount:
                self.itemsCount[item_name] = 1
            else:
                self.itemsCount[item_name] += 1

    def get_item_subid(self, location_name: str, item_ids: list[int], asm_code: dict, bank_caves: list[int | list[int | list[int]]], rom: RomData):
        if location_name in self.existing_item_collect_subids:
            return self.existing_item_collect_subids[location_name]
        item_name = self.patch_data["locations"][location_name]
        if item_name in self.item_name_replacements: # If there are any replacements made for the item name, inject them here.
            item_name = self.item_name_replacements[item_name]
        spawn_mode = locations_data[location_name]["treasure_spawn_mode"]
        item_addr = GameboyAddress(self.treasureData_addr.bank, self.treasureData_addr.offset + find_address_for_param_helper(item_ids[0], 0))
        item_bytes = rom.read_bytes(item_addr.address_in_rom(), 4)
        if item_bytes[0] == 0x80: # 0x80 is a pointer that goes to an address.
            offset = simple_hex(item_bytes[2]) + simple_hex(item_bytes[1])
            addr = GameboyAddress(self.treasureData_addr.bank, int(offset, 16))
            if item_name == "Sword":
                addr += find_address_for_param_helper(item_ids[1], 0)
                self.existing_item_collect_subids[location_name] = item_ids[1]
                return self.write_spawn_mode(rom.read_byte(addr.address_in_rom()), addr, spawn_mode, rom, location_name)
            #if item_name == "Rupees":
                #pass # TODO: Rupees here work alot differently than gifts of kinomi, so I can't just simply use process of elmination to determine the subid for each collect mode, so figure that part out.
            tbank = self.treasureData_addr.__str__().split(":")[0]
            addr_end = self.parsed_sym.find_addr_end(tbank, offset, 0)
            subid = 0
            while addr != addr_end:
                addr_helper = find_address_for_param_helper(subid, 0)
                collect_mode = rom.read_byte(addr.address_in_rom() + addr_helper)
                for g in range(0x04):
                    for h in range(0x00, 0x09, 0x08):
                        print(item_name, simple_hex(spawn_mode | g | h))
                        if (spawn_mode | g | h) == collect_mode:
                            print("Found")
                            self.existing_item_collect_subids[location_name] = subid
                            return self.existing_item_collect_subids[location_name]
                addr += addr_helper
                subid += 1
        else:
            self.existing_item_collect_subids[location_name] = 0x00
            return self.write_spawn_mode(item_bytes[0], item_addr, spawn_mode, rom, location_name)

    def write_spawn_mode(self, item_byte: int, addr: GameboyAddress, spawn_mode: int, rom: RomData, location_name: str):
        for s in range(0x00, 0x70, 0x10):
            for g in range(0x04):
                for h in range(0x00, 0x09, 0x08):
                    if (s | g | h) == item_byte:
                        rom.write_byte(addr.address_in_rom(), spawn_mode | g | TREASURE_SET_ITEM_ROOM_FLAG)
                        return self.existing_item_collect_subids[location_name]
