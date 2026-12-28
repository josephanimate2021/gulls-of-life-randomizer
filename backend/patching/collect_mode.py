from ..data.constants import *
from ..data.items import *
from .sym import sym
from ..ap.patching.z80asm.Assembler import GameboyAddress
from ..ap.patching.RomData import RomData
from ..ap.patching.Util import simple_hex
from .defines import DEFINES
from ..data.locations import locations_data
from ..data.logic.logic_predicates import *
from .helpers import *

import random
from copy import copy

class CollectMode():
    """
    Takes an item object code and changes it's collect mode to accomidate for the modifications
    """
    def __init__(self, patch_data: dict, parsed_sym: sym, bank_caves: list[int | list[int | list[int]]]):
        self.bank_caves = bank_caves
        self.patch_data = patch_data
        self.parsed_sym = parsed_sym
        self.rupee_collect_modes = False
        self.itemsCount = {}
        self.item_name_replacements = {}
        self.new_collect_modes = {}
        self.collect_mode_lens = {}
        self.existing_item_collect_subids = {}
        self.locations = {}
        dungeon_itemNames = DUNGEON_ITEM_NAMES if patch_data["romhack_version"] != "prototype" else DUNGEON_PROTO_ITEM_NAMES
        self.treasureData_addr = parsed_sym.find("label", "treasureObjectData")[0]
        self.tbank, self.toffset = self.treasureData_addr.__str__().split(":")
        self.eob = self.bank_caves.copy()[self.treasureData_addr.bank]
        self.ocupied_empty_itemids = []
        self.freed_treasure_space = False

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

            self.locations[location_name] = location_data

    def find_empty_itemids(self, type: str) -> dict[int, list[bool]]:
        unused_treasures = {
            "inventory": [0x10, 0x14, 0x18, 0x1f],
            "subscreen1": [0x35, 0x47, 0x57, 0x56, 0x5f],
            "upgrade": [0x60]
        }
        unused_treasures["inventory"].extend(i for i in range(0x1a, 0x1d))
        unused_treasures["subscreen1"].extend(i for i in range(0x38, 0x41))
        allowed_ids = []
        for i in unused_treasures[type]:
            if [i, 0x00] not in self.ocupied_empty_itemids:
                allowed_ids.append(i)
        return allowed_ids

    def modify_item_data(self, item_id: int, old_item_bytes: list[bytearray], rom: RomData, item_ids: list[int]):
        # STEP 1: Overwrite the empty treasure data first.
        item_addr = GameboyAddress(self.treasureData_addr.bank, self.treasureData_addr.offset + find_address_for_param_helper(item_id, 0))
        rom.write_bytes(item_addr.address_in_rom(), old_item_bytes)

        # STEP 2: modify the treasureDisplayData table (this is important, because if we don't do this step, then our item won't show up correctly in link's inventory)
        treasureDisplayData_labels: dict[int, str] = {
            0x41: "trade",
        }
        treasureDisplayDataAddr_old = self.parsed_sym.find("label", f"treasureDisplayData_{treasureDisplayData_labels[item_ids[0]] if item_ids[0] in treasureDisplayData_labels else 'standard'}")[0]
        treasureDisplayDataAddr_new = self.parsed_sym.find("label", "treasureDisplayData_standard")[0]
        old_display_data = rom.read_bytes(treasureDisplayDataAddr_old.address_in_rom() + find_address_for_param_helper(item_ids[1] if item_ids[0] in treasureDisplayData_labels else item_ids[0], 0, 7), 7)
        rom.write_bytes(treasureDisplayDataAddr_new.address_in_rom() + find_address_for_param_helper(item_id, -1, 7), old_display_data[1:5]) # Write new sprite data.
        rom.write_byte(treasureDisplayDataAddr_new.address_in_rom() + find_address_for_param_helper(item_id, -6, 7), old_display_data[6]) # Write new text data.

        # Final step: return stuff.
        self.ocupied_empty_itemids.append([item_id, 0x00])
        DEFINES[f"TREASURE_{simple_hex(item_ids[0])}_{simple_hex(item_ids[1])}"] = f"${simple_hex(item_id)}"
        return [item_id, 0x00]

    def free_treasure_space(self, rom: RomData, asm_code: dict):
        # Free up space on some unused treasures.
        for s in [[0x0e, 0x03], [0x11, 0x02], 0x13, 0x19, 0x2c, [0x2d, 0x29], 0x45, 0x49, 0x4c, 0x5d, 0x5e]:
            item_id = s[0] if isinstance(s, list) else s
            if not isinstance(self.bank_caves[self.treasureData_addr.bank], list):
                self.bank_caves[self.treasureData_addr.bank] = []
            addr = self.parsed_sym.find("label", f"treasureObjectData{simple_hex(item_id)}")[0]
            bank, offset = addr.__str__().split(":")
            addr_end = (addr + find_address_for_param_helper(s[1], 0)) if isinstance(s, list) else self.parsed_sym.find_addr_end(bank, offset, 0)
            self.bank_caves[self.treasureData_addr.bank].append([addr.offset, addr_end.offset])
            item_bytes = rom.read_bytes(addr.address_in_rom() + find_address_for_param_helper(s[1], 0), 4 if item_id != 0x2d else find_address_for_param_helper(5, 0)) if item_id in [0x0e, 0x11, 0x2d] else [0x80, 0x00, 0x00, 0x00]
            if item_id != 0x2d:
                rom.write_bytes(self.treasureData_addr.address_in_rom() + find_address_for_param_helper(item_id, 0), item_bytes)
            elif False: # TODO: is this the reason on why the compiler is getting an error?
                asm_code[f"{self.tbank}/{simple_hex(self.treasureData_addr.offset + find_address_for_param_helper(item_id, 0), 4)}/"] = "db $80\ndw ringObjects\ndb $00"
                code = ""
                i = 0
                for d in item_bytes:
                    if i == 0:
                        code += "db "
                    code += f"${simple_hex(int(d))}"
                    if i != 3:
                        code += ","
                        i += 1
                    else:
                        code += "\n"
                        i = 0
                asm_code[f"{self.tbank}//ringObjects"] = code[:len(code) - 1]

        self.freed_treasure_space = True

    def get_item_id_and_subid(self, location_name: str, asm_code: dict, rom: RomData):
        """
        Main method for modifying an item's collect mode for a location in the game.
        Parameters:
            location_name (str): The name of a location.
            asm_code (dict): A dictionary to place the assembly code for game patching.
            rom (RomData): A loaded ROM inside the RomData class.
        """
        if not self.freed_treasure_space:
            self.free_treasure_space(rom, asm_code)
        item_name = self.patch_data["locations"][location_name]
        grab_mode = ITEMS_DATA[copy(item_name)]['grab_mode']
        item_ids = get_item_id_and_subid(item_name)
        if item_ids[0] == 0x40: # TODO: Essence shuffle
            return item_ids
        if location_name in self.existing_item_collect_subids:
            return [item_ids[0], self.existing_item_collect_subids[location_name]]

        if item_name in self.item_name_replacements: # If there are any replacements made for the item name, inject them here.
            item_name = self.item_name_replacements[item_name]

        dungeon_items = [
            "Dungeon Map",
            "Compass"
        ]
        if get_rando_settings() is None or not get_rando_settings()["keysanity"]:
            dungeon_items.extend([
                "Small Key",
                "Master Key",
                "Boss Key"
            ])
                                    

        spawn_mode = locations_data[location_name]["treasure_spawn_mode"]
        item_addr = GameboyAddress(self.treasureData_addr.bank, self.treasureData_addr.offset + find_address_for_param_helper(item_ids[0], 0))
        item_bytes = rom.read_bytes(item_addr.address_in_rom(), 4)

        if item_bytes[0] == 0x80: # 0x80 is a pointer that goes to an address with a zero after the address.
            offset = simple_hex(item_bytes[2]) + simple_hex(item_bytes[1])
            addr = GameboyAddress(self.treasureData_addr.bank, int(offset, 16))
            item_bytes_subid = rom.read_bytes(addr.address_in_rom() + find_address_for_param_helper(item_ids[1], 0), 4)

            if item_ids[0] in [0x41] and has_fullgame_build(): # We need to change some item ids of all trade items in order to not cause conflict with them.
                new_ids = self.find_empty_itemids("subscreen1")
                print([hex(i) for i in new_ids], item_name)
                if len(new_ids) > 0:
                    for s in range(0x00, 0x70, 0x10):
                        for g in range(0x04):
                            for h in range(0x00, 0x09, 0x08):
                                if (s + g + h) == item_bytes_subid[0]:
                                    if g == TREASURE_GRAB_INSTANT:
                                        g = grab_mode
                                    item_bytes_subid[0] = (spawn_mode + g + TREASURE_SET_ITEM_ROOM_FLAG)
                                    id_to_use = random.choice(new_ids)
                                    return self.modify_item_data(id_to_use, item_bytes_subid, rom, item_ids)

            if item_ids[0] == 0x28:
                if not self.rupee_collect_modes:
                    self.rupee_collect_modes = {}
                    all_rupee_bytes = rom.read_bytes(addr.address_in_rom(), find_address_for_param_helper(9, 0))
                    if not isinstance(self.bank_caves[self.treasureData_addr.bank], list):
                        self.bank_caves[self.treasureData_addr.bank] = []
                    treasureObjectData28Addr = self.parsed_sym.find("label", "treasureObjectData28")[0]
                    bank, offset = treasureObjectData28Addr.__str__().split(":")
                    treasureObjectData28AddrEnd = self.parsed_sym.find_addr_end(bank, offset, 0)
                    self.bank_caves[self.treasureData_addr.bank].append([treasureObjectData28Addr.offset, treasureObjectData28AddrEnd.offset])
                    asm_code[f"{self.tbank}/{simple_hex(int(self.toffset, 16) + find_address_for_param_helper(0x28, 0), 4)}/"] = "db $80\ndw rupeeObjects\ndb $00"
                    for a in TREASURE_SPAWN_MODES_COMMON_IN_ORDER:
                        self.rupee_collect_modes[a] = []
                        arr = []
                        i = 0
                        for k in all_rupee_bytes:
                            if i == 4:
                                self.rupee_collect_modes[a].append(arr.copy())
                                arr = []
                                i = 0
                            if i == 0:
                                for s in range(0x00, 0x70, 0x10):
                                    for g in range(0x04):
                                        for h in range(0x00, 0x09, 0x08):
                                            if (s + g + h) == k:
                                                if g == TREASURE_GRAB_INSTANT and a != TREASURE_SPAWN_CHEST:
                                                    g = grab_mode
                                                k = a + g + TREASURE_SET_ITEM_ROOM_FLAG
                                                break
                            arr.append(k if i == 0 else int(k))
                            i += 1
                        self.rupee_collect_modes[a].append(arr)
                    code = ""
                    for a in self.rupee_collect_modes.values():
                        for b in a:
                            code += "db "
                            for c in b:
                                code += f"${simple_hex(c)},"
                            code = code[:len(code) - 1] + "\n"
                    asm_code[f"{self.tbank}//rupeeObjects"] = code[:len(code) - 1]

                self.existing_item_collect_subids[location_name] = (
                    ((TREASURE_SPAWN_MODES_COMMON_IN_ORDER.index(spawn_mode) * 0x09) + item_ids[1]) 
                    if spawn_mode in TREASURE_SPAWN_MODES_COMMON_IN_ORDER else item_ids[1]
                )
                return [item_ids[0], self.existing_item_collect_subids[location_name]]

            if self.itemsCount[item_name] == 1 and item_name not in dungeon_items:
                self.existing_item_collect_subids[location_name] = item_ids[1]
                self.write_spawn_mode(item_bytes_subid[0], addr + find_address_for_param_helper(item_ids[1], 0), spawn_mode, grab_mode, rom, location_name)
                return item_ids
            
            addr_end = self.parsed_sym.find_addr_end(self.tbank, offset, 0)
            subid = 0

            collect_modes = []
            while addr.address_in_rom() < addr_end.address_in_rom():
                collect_mode = rom.read_byte(addr.address_in_rom())
                for s in range(0x00, 0x70, 0x10):
                    for g in range(0x04):
                        for h in range(0x00, 0x09, 0x08):
                            if (s + g + h) == collect_mode:
                                collect_modes.append([subid, collect_mode, addr])
                                if s == spawn_mode and not ( # These conditions allow you to avoid certain item subids if defined correctly.
                                    (item_ids[0] == 0x06 and subid == 3) # Magic Bommerang
                                    or (item_ids[0] == 0x16 and subid == 2) # Power Glove
                                ):
                                    if item_name not in self.new_collect_modes or collect_mode not in self.new_collect_modes[item_name]:
                                        if item_name not in self.new_collect_modes:
                                            self.new_collect_modes[item_name] = []
                                        self.new_collect_modes[item_name].append(collect_mode)
                                    if item_name not in dungeon_items:
                                        rom.write_bytes(addr.address_in_rom() + 1, item_bytes_subid[1:]) # Change item parameters.
                                    self.existing_item_collect_subids[location_name] = subid
                                    return [item_ids[0], self.existing_item_collect_subids[location_name]]
                                subid += 1
                                addr += 4
                                break
            try:
                self.collect_mode = []
                def loop():
                    self.collect_mode = random.choice(collect_modes)
                    if item_name not in self.new_collect_modes or self.collect_mode not in self.new_collect_modes[item_name]:
                        if item_name not in self.new_collect_modes:
                            self.new_collect_modes[item_name] = []
                        self.new_collect_modes[item_name].append(self.collect_mode)
                        addr = self.collect_mode[2]
                        if item_name not in dungeon_items:
                            rom.write_bytes(addr.address_in_rom() + 1, item_bytes_subid[1:]) # Change item parameters.
                        return True
                    return loop()
                loop()
                self.existing_item_collect_subids[location_name] = self.collect_mode[0]
                return [item_ids[0], self.write_spawn_mode(self.collect_mode[1], self.collect_mode[2], spawn_mode, grab_mode, rom, location_name)]
            except:
                # Nothing was found (TODO: testing)
                if item_name not in self.collect_mode_lens:
                    self.collect_mode_lens[item_name] = []
                    code = ""
                    addr = GameboyAddress(self.treasureData_addr.bank, int(offset, 16))
                    label = self.parsed_sym.find("label_findFromBankAndAddr", addr)
                    all_bytes = []
                    count = 0
                    coount = 0
                    
                    if not isinstance(self.bank_caves[self.treasureData_addr.bank], list):
                        self.bank_caves[self.treasureData_addr.bank] = []
                    self.bank_caves[self.treasureData_addr.bank].append([addr.offset, addr_end.offset])

                    spawn_modes = TREASURE_SPAWN_MODES_COMMON_IN_ORDER[1:]
                    while count != len(spawn_modes):
                        current_mode = spawn_modes[count] if coount != item_ids[1] else TREASURE_SPAWN_INSTANT
                        bytes1 = bytearray(current_mode + grab_mode + TREASURE_SET_ITEM_ROOM_FLAG)
                        bytes1.extend(item_bytes_subid[1:]) # Change item parameters to match the item's subid.
                        self.collect_mode_lens[item_name].append(current_mode)
                        if coount != item_ids[1]:
                            count += 1
                        coount += 1
                        all_bytes.append(bytes1)
                        addr += 4

                    for i in all_bytes:
                        code += "db "
                        for j in i:
                            code += f"${simple_hex(int(j))},"
                        code = code[:len(code) - 1] + "\n"

                    asm_code[f"{self.tbank}/{offset}/"] = f"db $80\ndw {label}\ndb $00"
                    asm_code[f"{self.tbank}//{label}"] = code[:len(code) - 1]

                self.existing_item_collect_subids[location_name] = self.collect_mode_lens[item_name].index(spawn_mode)
                return [item_ids[0], self.existing_item_collect_subids[location_name]]

        else:
            self.existing_item_collect_subids[location_name] = 0x00
            return [item_ids[0], self.write_spawn_mode(item_bytes[0], item_addr, spawn_mode, grab_mode, rom, location_name)]

    def write_spawn_mode(self, item_byte: int, addr: GameboyAddress, spawn_mode: int, grab_mode: int, rom: RomData, location_name: str):
        for s in range(0x00, 0x70, 0x10):
            for g in range(0x04):
                for h in range(0x00, 0x09, 0x08):
                    if (s + g + h) == item_byte:
                        if h == 0x00:
                            h = 0x08
                        if g == TREASURE_GRAB_INSTANT and spawn_mode != TREASURE_SPAWN_CHEST:
                            g = grab_mode
                        rom.write_byte(addr.address_in_rom(), (spawn_mode + g + TREASURE_SET_ITEM_ROOM_FLAG))
                        return self.existing_item_collect_subids[location_name]

    def finalize_bank_caves(self):
        if isinstance(self.bank_caves[self.treasureData_addr.bank], list) and self.bank_caves[self.treasureData_addr.bank][
            len(self.bank_caves[self.treasureData_addr.bank]) - 1
        ] != self.eob:
            self.bank_caves[self.treasureData_addr.bank].append(self.eob)
