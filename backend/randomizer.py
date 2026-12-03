import random
import hashlib
import json
import base64

from .data.locations import locations_data, ROM_HASH
from .data.constants import DUNGEON_NAMES
from .data.items import *
from .ap.patching.RomData import RomData
from .ap.patching.z80asm.Assembler import *
from .patching.functions import *
from .patching.sym import sym
from .patching.defines import DEFINES
from .patching.set_rom_flags import RomGlobalFlags

class Randomizer():
    def __init__(self):
        self.rom = open("ages.gbc", "rb").read()
        self.location_data = {}
        self.rando_settings = {}

    def get_filler_item(self, d: int | None = None):
        filler_items = []
        for p, vv in ITEMS_DATA.items():
            if vv["classification"] == ItemClassification.filler:
                if d is None:
                    if p not in DUNGEON_ITEM_NAMES:
                        filler_items.append(p)
                else:
                    if p in DUNGEON_ITEM_NAMES:
                        if p.endswith(f"({DUNGEON_NAMES[d]})"):
                            filler_items.append(p)
                    else:
                        filler_items.append(p)
        return random.choice(filler_items)

    def generate_seed(self, b64settings: str):
        settings = json.loads(base64.b64decode(b64settings).decode())
        # Check to see if the shuffle_all setting is checked. If so, check all other items assosiated with it.
        self.settings_copy = settings.copy()
        open("rando_settings.json", "w").write(json.dumps(settings))
        excempt_settings = ["guarentee_sword", "show_ballade_cutscenes", "disable_dream_timer", "vanilaize_rom", "max_out_dream_timer",
                            "remove_cinematic_intro_sequence", "open_all_islands"]
        if settings["shuffle_all"]:
            for p, v in settings.items():
                if p == "shuffle_all":
                    continue
                if isinstance(v, bool) and p not in excempt_settings:
                    self.settings_copy[p] = True

        # Shuffle locations if the seed dosen't contain any.
        if len(settings["locations"]) == 0:
            def shuffle_locations(fill_loc_data: bool = False):
                van_items = []
                for location, info in locations_data.items():
                    if (
                        "not_compatiable_versions" in info and settings["romhack_version"] in info["not_compatiable_versions"]
                    ) or (
                        "compatiable_versions" in info and settings["romhack_version"] not in info["compatiable_versions"]
                    ): 
                        continue
                    if fill_loc_data:
                        self.location_data[location] = info
                    van_items.append(info["vanila_item"])
                    settings["locations"][location] = info["vanila_item"]
                if self.settings_copy["shuffle_items"]:
                    if settings["guarentee_sword"]:
                        array = []
                        l = 1
                        for i in range(l, len(van_items)):
                            array.append(van_items[i])
                        random.shuffle(array)
                        while len(van_items) > l:
                            van_items.pop()
                        van_items.extend(array)
                    else:
                        random.shuffle(van_items)
                    for i, location in enumerate(settings["locations"]):
                        settings["locations"][location] = van_items[i]
                print(settings["locations"])
            shuffle_locations(True)
            if len(self.location_data) == 0 and self.settings_copy["shuffle_items"]:
                raise Exception("No locations were found to randomize. Please check the locations.py file to ensure everything lines up with user settings.")
            if not self.settings_copy["shuffle_items"]:
                print("Using Vanila Locations because item shuffling was not selected.")
            else: # Run the randomizer if shuffle items or shuffle_all is enabled.
                # Pre fill dungeon items before running the randomizer logic.
                arr = list(settings["locations"].keys())
                i = 0
                print("Running Prefill...")
                while i != len(arr):
                    loc = arr[i]
                    item = settings["locations"][loc]
                    arr2 = []
                    if "dungeon" not in self.location_data[loc]:
                        if (
                            (
                                (
                                    item.startswith("Dungeon Map")
                                    or item.startswith("Compass")
                                )
                            ) or (
                                (
                                    item.startswith("Small Key")
                                    or item.startswith("Boss Key")
                                ) and not settings["keysanity"]
                            )
                        ):
                            arr2.append(67)
                            settings["locations"][loc] = self.get_filler_item()
                            i = -1
                    else:
                        d = self.location_data[loc]["dungeon"]
                        if len(arr2) > 0:
                            ditems = [
                                "Small Key",
                                "Boss Key",
                                "Dungeon Map",
                                "Compass"
                            ]
                            settings["locations"][loc] = f"{random.choice(ditems)} ({DUNGEON_NAMES[d]})"
                            arr2.pop()
                            i = -1
                        if item in DUNGEON_ITEM_NAMES and not item.endswith(f"({DUNGEON_NAMES[d]})"):
                            if (
                                (
                                    item.startswith("Small Key")
                                    or item.startswith("Boss Key")
                                ) and not settings["keysanity"]
                            ) or (
                                (
                                    item.startswith("Dungeon Map")
                                    or item.startswith("Compass")
                                ) # TODO: Implement dungeon map/compass sanity.
                            ):
                                settings["locations"][loc] = item.split("(")[0] + f"({DUNGEON_NAMES[d]})"
                                i = -1
                    i += 1
                print("Successfully ran the prefill script!", settings["locations"])
                if settings["logic"] != "none": # Run the actual randomizer logic
                    locations_in_logic = {}
                    outside_locations = {}
                    self.temp_locations = {}
                    self.post_check = False
                    in_dungeon = False
                    self.gen_attempts = 0
                    gen_limit = 3
                    self.loc_count = 0
                    self.loc_array = list(self.location_data.keys())
                    self.modifed_locs = []
                    while True:
                        if self.loc_count == len(self.loc_array) or self.gen_attempts == gen_limit:
                            break
                        print(f"Generation Attempt #{self.gen_attempts + 1}")
                        if self.loc_count == 0:
                            self.modifed_locs = []
                            self.temp_locations = {}
                        loic = self.loc_array[self.loc_count]
                        data = self.location_data[loic]
                        if not settings["keysanity"]:
                            if "dungeon" in data and not in_dungeon:
                                in_dungeon = True
                                self.temp_locations = {} # Ensure that dungeon related items stay within their own dungeon.
                            elif in_dungeon:
                                in_dungeon = False
                        def append_loc():
                            self.temp_locations[loic] = settings["locations"][loic]
                            if not self.post_check:
                                locations_in_logic[loic] = self.temp_locations[loic]
                            if not in_dungeon:
                                outside_locations[loic] = locations_in_logic[loic]
                            self.loc_count += 1
                            if self.loc_count == len(self.loc_array) - 1 and not self.post_check:
                                for loc in settings["locations"].keys(): # Append any missing locations before running a final check.
                                    if loc not in locations_in_logic: 
                                        locations_in_logic[loc] = settings["locations"][loc]
                                self.post_check = True
                                self.loc_count = 0
                                print(f"Running final checks (attempt {self.gen_attempts + 1} is almost done).")
                                self.gen_attempts = 0
                            return True
                        
                        if data["requirements"] is not None:
                            if len(locations_in_logic) == 0:
                                raise Exception("There needs to be at least one location in there that dosen't require logic in order to continue filling locations.")
                            def recuursive_loop(r: dict = {}):
                                for type, arr in r.items():
                                    for i in range(len(arr)):
                                        req = arr[i]
                                        if isinstance(req, dict) and recuursive_loop(req):
                                            if type == "any" or i == len(arr) - 1:
                                                return True
                                            continue
                                        item, req_ct = req
                                        if (
                                            item == "conditional" and req_ct
                                        ) or ("Sword" in item and settings["guarentee_sword"]):
                                            if type == "any" or i == len(arr) - 1:
                                                return append_loc()
                                            continue
                                        if loic in locations_in_logic and locations_in_logic[loic] == item: # Ensure that there are no self locking items during the post check.
                                            locations_in_logic[loic] = self.get_filler_item(data["dungeon"] if in_dungeon else None)
                                        item_count = 0
                                        item_cLocs = []
                                        for h in locations_in_logic.keys():
                                            if locations_in_logic[h] == item and h != loic:
                                                item_count += 1
                                                item_cLocs.append(h)

                                        for loc in settings["locations"].keys():
                                            if settings["locations"][loc] == item:
                                                settings["locations"][loc] = self.get_filler_item(data["dungeon"] if "dungeon" in data else None)
                                        if item_count < req_ct:
                                            # Attempt to find locations with junk items to replace with logical items relative to them.
                                            junk_locs = []
                                            for l in locations_in_logic.keys():
                                                if ( # Ensure that the generated item is classified as a filler.
                                                    ITEMS_DATA[locations_in_logic[l]]['classification'] == ItemClassification.filler
                                                ) and l != loic: # and then ensure that there are no self locking items.
                                                    junk_locs.append(l)
                                            if len(junk_locs) > 0 and (
                                                item.startswith("Small Key")
                                                or item.startswith("Boss Key")
                                            ) and not settings["keysanity"]:
                                                arr2 = []
                                                for loc in junk_locs:
                                                    if (
                                                        "dungeon" in self.location_data[loc] 
                                                        and self.location_data[loc]["dungeon"] == data["dungeon"]
                                                        and not loc.endswith("Boss")
                                                    ):
                                                        arr2.append(loc)
                                                junk_locs = arr2
                                            print(junk_locs)
                                            if len(junk_locs) == 0: # If nothing is found, use what we gathered so far.
                                                junk_locs = list(self.temp_locations.keys())
                                            if len(junk_locs) == 0: # Use outside locations if any.
                                                junk_locs = list(outside_locations.keys())
                                            if len(junk_locs) == 0: # Likely bad RNG. try shuffling again.
                                                if type == "any" and i != len(arr) - 1:
                                                    continue
                                                settings["locations"] = {}
                                                print("Hit some bad RNG. trying again...")
                                                self.gen_attempts += 1
                                                self.post_check = False
                                                shuffle_locations()
                                                self.loc_count = 0
                                                for i in list(locations_in_logic.keys()):
                                                    del locations_in_logic[i]
                                                return True
                                            for _ in range(item_count, req_ct):
                                                rando_loc = ""
                                                while True:
                                                    rando_loc = random.choice(junk_locs)
                                                    if rando_loc not in self.modifed_locs:
                                                        self.modifed_locs.append(rando_loc)
                                                        break
                                                locations_in_logic[rando_loc] = item
                                            self.temp_locations = {}
                                        elif item_count > req_ct:
                                            for i in range(req_ct, item_count):
                                                locations_in_logic[item_cLocs[i]] = self.get_filler_item(data["dungeon"] if "dungeon" in data else None)
                                        else:
                                            append_loc()

                                        # Return if the array iteration is done depending on the type.
                                        if type == "any" or i == len(arr) - 1:
                                            return True
                                            
                            recuursive_loop(data["requirements"])
                        else:
                            append_loc()
                    if self.gen_attempts == gen_limit:
                        raise Exception(f"Seed generation cannot continue any futher. All {gen_limit} attempts were used up. Please try generating your seed again.")
                    settings["locations"] = locations_in_logic
                    print(locations_in_logic)
        open("settings_copy.json", "w").write(json.dumps(self.settings_copy))
        open("rando_result.json", "w").write(json.dumps(settings))
        return True

    def patch_rom(self, lang_index: int) -> dict[str, str]:
        patch_data = json.loads(open("rando_result.json").read())
        patch_data["apply_fr_lang"] = lang_index == 0
        # Define variables
        rom = open("romhack.gbc", "rb").read()
        rom_data = RomData(rom)
        settings_copy = json.loads(open("settings_copy.json", "r").read())
        parsed_sym = sym("romhack.sym")
        asm_code = {}
        init_flags = RomGlobalFlags(parsed_sym, asm_code) if patch_data["romhack_version"] not in ["0.1", "0.2"] else None

        # define assembler things inside the Randomizer class.
        bank_caves: list[int | list[int | list[int]]] = [int(i, 0) for i in json.loads(open("romhack.json").read())]

        # Remove unneeded stuff.
        tokayArr: list[str | list[str]] = ["getWildTokayObjectDataIndex", "tokayIslandStolenItems", "panic", "loadTileset", "loadUniqueGfxHeader", "updateTilesetUniqueGfx",
                    "screenTransitionState4", "screenTransitionState5Substate2@state4", "screenTransitionState5Substate1@state4",
                    ["interactionCode89", "interactionCode91"], ["vasuScript", "gameCompleteDialogScript"], ["vasu_giveRingBox", "gameCompleteDialog_markGameAsComplete"],
                    ["runRingMenu", "saveQuitMenu_checkIsGameOver"]]
        endbanks2append = {}
        for a in range(len(tokayArr)):
            label = tokayArr[a]
            if isinstance(tokayArr[a], list):
                label = tokayArr[a][0]
            getWildTokayObjectDataIndexAddr = parsed_sym.find("label", label)[0]
            if not isinstance(bank_caves[getWildTokayObjectDataIndexAddr.bank], list):
                endbanks2append[getWildTokayObjectDataIndexAddr.bank] = bank_caves[getWildTokayObjectDataIndexAddr.bank]
                bank_caves[getWildTokayObjectDataIndexAddr.bank] = []
            if not isinstance(tokayArr[a], list):
                bank, offset = getWildTokayObjectDataIndexAddr.__str__().split(":")
                bank_caves[getWildTokayObjectDataIndexAddr.bank].append([getWildTokayObjectDataIndexAddr.offset, parsed_sym.find_addr_end(bank, offset, 0).offset])
            else:
                addrEnd = parsed_sym.find("label", tokayArr[a][1])[0]
                bank_caves[getWildTokayObjectDataIndexAddr.bank].append([getWildTokayObjectDataIndexAddr.offset, addrEnd.offset])
        for i, b in endbanks2append.items():
            bank_caves[i].append(b)
        bank_caves[0x14] = 0x3c99 # Manually modifying bank 14 because the size of a function in there is oversized.

        if patch_data["romhack_version"] in ["dev"] and not (
            patch_data["show_ballade_cutscenes"] or patch_data["vanilaize_rom"]
        ):
            for a in [["arrivalTalk", "raft"], ["praise", "kissCheck"]]:
                arrivalTalkAddr = parsed_sym.find("label", a[0])[0]
                arrivalTalkAddrEnd = parsed_sym.find("label", a[1])[0]
                bank_caves[arrivalTalkAddr.bank] = [
                    [arrivalTalkAddr.offset + 3, arrivalTalkAddrEnd.offset],
                    bank_caves[arrivalTalkAddr.bank] # end of bank
                ]

        # Call all functions for rom patching.
        #modify_collect_mode(patch_data, parsed_sym, asm_code, bank_caves)
        apply_randomized_locations(rom_data, patch_data, settings_copy, parsed_sym, bank_caves, asm_code)
        remove_additional_fileselect_options(parsed_sym, asm_code)
        remove_unneccessary_cutscenes(rom_data, parsed_sym, patch_data, init_flags, asm_code, settings_copy)
        if not patch_data["vanilaize_rom"]:
            make_start_quicker(parsed_sym, patch_data, asm_code)
            apply_bugfixes(rom_data, parsed_sym)
            add_warp_to_start(parsed_sym, asm_code)
            if patch_data["romhack_version"] not in ["0.2", "0.1", "prototype"]:
                modify_dream_timer(patch_data, parsed_sym, asm_code)
        if patch_data["romhack_version"] not in ["0.1", "0.2"] and patch_data["apply_fr_lang"]:
            init_flags.insert_code("ld a,$01\nld (wActiveLanguage),a")
        # Sets an initial flag that allows the player to use their bombs with marin the seagull early (Will not do anything on versions below 1.0/2).
        init_flags.insert_code("ld a,$58\ncall setGlobalFlag") # GLOBALFLAG_BALLADE_MARINE_BOMB

        # Compile ASM code.
        for p, v in parsed_sym.get_labels(as_defines=True).items():
            DEFINES[p] = v
        print(bank_caves)
        assembler = Z80Assembler(bank_caves, DEFINES, rom)
        print(f"Compiling ASM files...")
        print(asm_code)
        for metalabel, contents in asm_code.items():
            assembler.add_block(Z80Block(metalabel, contents))
        assembler.compile_all()
        for block in assembler.blocks:
            rom_data.write_bytes(block.addr.address_in_rom(), block.byte_array)

        # Update checksums
        rom_data.update_header_checksum()
        rom_data.update_checksum(0x14e)

        # Write the ROM result and then return the infomation.
        open("romhack.gbc", "wb").write(rom_data.output())
        return json.dumps({
            "seed": base64.b64encode(str(patch_data).encode("ascii")).decode("ascii"),
            "patched": True,
            "patch_data": json.dumps(patch_data)
        })

    def validate_rom(self) -> bool:
        """
        Validates the ROM by checking its hash against the expected hash.
        Returns:
            bool: True if the ROM is valid, False otherwise.
        """
        rom_hash = hashlib.md5(self.rom).hexdigest()
        return rom_hash == ROM_HASH

    def stringify_locations(self):
        return json.dumps(locations_data)

    def stringify_items(self):
        return json.dumps(ITEMS_DATA)

rando = Randomizer()