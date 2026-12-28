from .sym import sym
from .helpers import *
from ..ap.patching.Util import simple_hex
from ..ap.patching.RomData import RomData
from ..ap.patching.z80asm.Assembler import GameboyAddress

import json

from copy import copy
class ObjectModifier():
    """
    A class that allows you to modify objects inside an Oracles ROM.
    """
    def __init__(self, asm_code: dict, bank_caves: list[int | list[int | list[int]]], parsed_sym: sym):
        """
        First stage of setting up the ObjectModifier class before all other functions are called.
        Parameters:
            asm_code (dict): The asm_code variable provided by the Randmizer class that will later be used during ASM compilation. When modifying a dict like this, it should be like this structure otherwise things fail:
                asm_code["00/0000"] = "ld a,$67" ; Should have a bank and offset as a property, along with the assembly code as a value.
            bank_caves: (list[int | list[int | list[int]]]): End of banks that were provided by the Randomizer class. when modifying this, make sure you also provide the original EOB in your bank caves list inside a bank.
            parsed_sym (sym): The sym class whose job is to provide help with finding a label, or anything else inside a sym file and provide it as either a list of GameboyAddress, list[int], or str. None if nothing was found.
        """
        self.asm_code = asm_code
        self.bank_caves = bank_caves
        self.parsed_sym = parsed_sym
        self.group0Map00ObjectDataAddr = self.parsed_sym.find("label", "group0Map00ObjectData")[0]
        self.eob = self.bank_caves.copy()[self.group0Map00ObjectDataAddr.bank]

        self.supported_count_for_objects: list[int] = [ # 0xf0 - 0xff
            1,
            2, 4,
            2,
            2,
            2,
            3,
            5,
            3,
            5,
            3,
            None,
            None,
            None,
            0,
            0
        ]
        self.valid_obj_firstbytes = [(0xf0 + i) for i in range(len(self.supported_count_for_objects)) if self.supported_count_for_objects[i] is not None]
        self.objects_that_support_1_more_first_then_init = [0xf7, 0xfa]
        self.ignore_first_byte = False

    @staticmethod
    def assertScreenCheck(group: int, room: int):
        assert group <= 5, f"There are only 5 room groups inside the Oracle of Ages (US) ROM. Group {group} was given."
        assert room <= 0xff, f"There are only 255 rooms inside this game per group. Room {room} was given."

    def modify_objects_in_room(self, screen: int, bytes: list[list[int | str]] = [], fit_over_existing_bytes: bool = False, rom: RomData | None = None, fit_over_asm_code: bool = False, fit_over_existing_object: bool = False):
        """
        Helper for calling the modify_object_data function inside the ObjectModifer class, which modifies objects in the game. 
        This function calls it by creating some labels and pointers out of your screen parameter and your object parameters to get the job done.
        Parameters:
            screen (int): Room number inside the game as a hexdecimal.
        The last 3 parameters are explained over at the modify_object_data function.
        """
        group = screen >> 8
        room = screen & 0xff
        ObjectModifier.assertScreenCheck(group, room)

        self.modify_object_data(f"group{group}Map{simple_hex(room)}ObjectData", self.parsed_sym.find("label", f"group{group}ObjectDataTable")[0] + find_address_for_param_helper(room, 0, 2), bytes, fit_over_existing_bytes, rom, fit_over_asm_code=fit_over_asm_code, fit_over_existing_object=fit_over_existing_object)

    def get_objects_from_room(self, screen: int, rom: RomData):
        """
        Helper for calling the get_objects_from_label function inside the ObjectModifer class, which gets all the objects in the game from a label. 
        This function calls it by creating a label out of your screen parameter to get the job done.
        Parameters:
            screen (int): Room number inside the game as a hexdecimal.
        The last parameter is explained over at the get_objects_from_label function, so is the return.
        """
        group = screen >> 8
        room = screen & 0xff

        ObjectModifier.assertScreenCheck(group, room)
        return self.get_objects_from_label(f"group{group}Map{simple_hex(room)}ObjectData", rom)

    def get_objects_from_label(self, label: str, rom: RomData) -> list[list[int]]:
        """
        Allows you to get all object data from the ROM by providing a label from the game's sym file.
        Parameters:
            label (str): A string that will be used to get all the bytes of the object.
            rom (RomData): An Oracles ROM in the RomData class that will be used to get the bytes.
        Returns:
            bytes (list[list[int]]): A list containing all of the bytes from the game's objects that can be modified freely.
        """
        addr = self.parsed_sym.find("label", label)
        assert addr is not None, f"{label} was not found inside the game's sym file."
        addr = addr[0]

        bank, offset = addr.__str__().split(":")
        addr_end = self.parsed_sym.find_addr_end(bank, offset, 0)
        data = rom.read_bytes(addr.address_in_rom(), addr_end.address_in_rom() - addr.address_in_rom())
        c = 0
        sc = 0
        m_from_cc = False
        array = []

        while data[c] not in [0xfe, 0xff]:
            if data[c] in self.valid_obj_firstbytes:
                sc = self.supported_count_for_objects[data[c] - 0xf0]
            arr = []
            cc = copy(sc + c)
            cc += 1 if data[c] in self.valid_obj_firstbytes else 0
            if data[c] in self.objects_that_support_1_more_first_then_init:
                m_from_cc = True
            elif m_from_cc:
                cc -= 1
            for a in data[c:cc]:
                arr.append(a)
            while True:
                c += 1
                if c == cc or data[c] in self.valid_obj_firstbytes:
                    m_from_cc = False
                    break
            array.append(arr)

        array.append([data[c]])
        return array

    def modify_object_data(self, label: str, addr_ponter: GameboyAddress | None, bytes: list[list[int | str]] = [], fit_over_existing_bytes: bool = False, rom: RomData | None = None, ending_byte: int = 0xff, fit_over_asm_code: bool = False, fit_over_existing_object: bool = False):
        """
        Modifies the objects inside the game.
        Parameters:
            label (str): An entry point to begin editing the objects from.
            addr_ponter (GameboyAddress): A pointer that will lead to the label.
            bytes (list[list[int| str]]): A list of 5 bytes that control what the object does in the room. Here is how those bytes are supposed to be defined:
                byte 1 is the type of object used inside the room. Anything below 0xf0 is not valid.
                byte 2 is the object code that will be loaded into the room.
                byte 3 is the subid for the object.
                byte 3 is the Y position of the object.
                byte 4 is the X position of the object.
                byte 5 is var03 for the object.
            fit_over_existing_bytes (bool): When true, any objects that exist in a specified room will be carried over.
            rom (RomData | None): RomData class with the gbc rom in there that will help with reading the exising objects inside a room.
            ending_byte (int): The byte to use to end the object.
            fit_over_asm_code (bool): When true, all of the new code will be overwritten ontop of the existing code.
            fit_over_existing_object (bool): When true, new bytes will write over existing objects.
        """

        assert (not fit_over_existing_bytes and rom == None) or (fit_over_existing_bytes and rom != None), "The last 2 parameters were used incorrectly."

        no_0xff = True
        h = 0

        if len(bytes) == 0: # User wants to remove the entire thing.
            bytes.append([0xfe if not fit_over_existing_object else ending_byte])

        if addr_ponter is not None:
            bankp, offsetp = addr_ponter.__str__().split(":")
            self.asm_code[f"{bankp}/{offsetp}/"] = f"dw {label}"
        addr = self.parsed_sym.find("label", label)[0]
        bank, offset = addr.__str__().split(":")
        addr_end = self.parsed_sym.find_addr_end(bank, offset, 0)
        offsetc = offset if addr.offset != addr_end.offset and addr_ponter is not None else ""
        euig = f"{bank}/{offsetc}/{label}"
        if offsetc and addr_ponter is not None and not fit_over_existing_object:
            self.asm_code[euig] = f"db $f3\ndw {label}Func\ndb $ff"
        euigFunc = euig if offsetc and fit_over_existing_object else f"{bank}//{label}Func"
        code = ""
        if (euig if not offsetc else euigFunc) in self.asm_code and fit_over_asm_code:
            preloadCode = copy(self.asm_code[euig if not offsetc else euigFunc])
            code = preloadCode[:len(preloadCode) - 7] + "\n"
        self.ignore_first_byte = False if not fit_over_asm_code else self.ignore_first_byte
        last_byte = 0x00
        if addr_end.offset != addr.offset and len(code) == 0:
            if fit_over_existing_bytes:
                data = rom.read_bytes(addr.address_in_rom(), addr_end.address_in_rom() - addr.address_in_rom())
                c = 0
                first_byte = 0
                sc = 0
                m_from_cc = False

                while data[c] != ending_byte:
                    if data[c] in self.valid_obj_firstbytes:
                        first_byte = data[c]
                        sc = self.supported_count_for_objects[data[c] - 0xf0]
                    code += "db "
                    cc = copy(sc + c)
                    cc += 1 if data[c] in self.valid_obj_firstbytes else 0
                    if data[c] in self.objects_that_support_1_more_first_then_init:
                        m_from_cc = True
                    elif m_from_cc:
                        cc -= 1
                    for a in data[c:cc]:
                        code += f"${simple_hex(a)},"
                    code = code[:len(code) - 1] + "\n"
                    while True:
                        c += 1
                        if c == cc or data[c] in self.valid_obj_firstbytes:
                            m_from_cc = False
                            break

                if first_byte == bytes[0][0]:
                    self.ignore_first_byte = copy(first_byte)

                    
            if addr_ponter is not None and addr.offset + 5 < addr_end.offset:
                if not isinstance(self.bank_caves[addr.bank], list):
                    self.bank_caves[addr.bank] = []
                self.bank_caves[addr.bank].append([addr.offset + 5, addr_end.offset])

        has_one_validbyte = False
        while len(bytes) > 0:
            a = bytes[h]
            ending_byte = 0xfe if not fit_over_existing_object else ending_byte

            if a[0] == ending_byte:
                no_0xff = False

            if h == len(bytes) - 1 and no_0xff:
                bytes.append([ending_byte])

            assert len(a) <= self.supported_count_for_objects[bytes[0][0] - 0xf0] + 1, "The number of bytes are incorrect for how you have your interaction object set up. Current setup: " + json.dumps([
                [hex(i) for i in a] for a in bytes
            ], indent=4) + f" for {label}."

            if not has_one_validbyte:
                code += f"dw {a[0]}\n" if isinstance(a[0], str) else "db "
                if len(a) == 1 and a[0] in self.valid_obj_firstbytes and a[0] not in [0xfe, 0xff]:
                    has_one_validbyte = True
            else:
                has_one_validbyte = False

            for i in range(len(a)):
                if i == 0 and isinstance(a[0], str):
                    continue
                if not isinstance(a[i], str):
                    if a[i] in self.valid_obj_firstbytes and a[i] != ending_byte:
                        last_byte = a[i]
                    if a[i] >= 0xf0:
                        if self.ignore_first_byte != a[i] and a[i] in self.valid_obj_firstbytes:
                            self.ignore_first_byte = False
                        if self.ignore_first_byte == a[i]:
                            continue
                    coma = "," if has_one_validbyte or i != len(a) - 1 else "\n"
                    code += f"${simple_hex(a[i])}{coma}"
                else:
                    if code.endswith(","):
                        code = code[:len(code) - 1] + "\n"
                    code += f"dw {a[i]}\n"

            if not no_0xff:
                break

            h += 1

        self.ignore_first_byte = copy(last_byte)
        self.asm_code[euig if not offsetc else euigFunc] = code[:len(code) - 1]

    def finalize(self):
        b = self.group0Map00ObjectDataAddr.bank
        if not isinstance(self.bank_caves[b], list):
            self.bank_caves[b] = []
        if self.bank_caves[b][len(self.bank_caves[b]) - 1] != self.eob:
            self.bank_caves[b].append(self.eob)