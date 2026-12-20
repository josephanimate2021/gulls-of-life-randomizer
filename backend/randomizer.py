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
from .patching.modify_object_data import ObjectModifier

class Randomizer():
    def __init__(self):
        self.rom = open("ages.gbc", "rb").read()
        self.location_data = {}
        self.rando_settings = {}

    def get_filler_item(self, d: int | None = None, proto: int = False):
        filler_items = []
        for p, vv in ITEMS_DATA.items():
            if vv["classification"] == ItemClassification.filler:
                if p in (DUNGEON_ITEM_NAMES if not proto else DUNGEON_PROTO_ITEM_NAMES):
                    if p in get_item_names_from_dungeon(d, proto):
                        filler_items.append(p)
                else:
                    filler_items.append(p)
                            
        return random.choice(filler_items)

    def initRandoVars(self, post_check: bool = False, check_before_post: bool = False):
        self.outside_locations = {}
        self.temp_locations = {}
        self.in_dungeon = False
        self.gen_limit = 1000
        self.post_check = post_check
        self.check_before_post = check_before_post
        self.modifed_locs = []

    def generate_seed(self):
        settings = get_rando_settings()
        if "compatiable_with" in ISLANDS[settings["starting_island"]] and settings["romhack_version"] not in ISLANDS[settings["starting_island"]]["compatiable_with"]:
            raise ValueError("Your starting island is not compatiable with romhack version " + settings["romhack_version"])

        # Check to see if the shuffle_all setting is checked. If so, check all other items assosiated with it.
        self.settings_copy = settings.copy()
        open("rando_settings.json", "w").write(json.dumps(settings))
        if settings["shuffle_all"]:
            shuffle_settings = ["keysanity"]
            for p, v in settings.items():
                if p == "shuffle_all":
                    continue
                if isinstance(v, bool) and (p.startswith("shuffle_") or p.endswith("_shuffle") or p in shuffle_settings):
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
                    ) or "hidden" in info and info["hidden"]: 
                        continue
                    if fill_loc_data:
                        self.location_data[location] = info
                    van_items.append(info["vanila_item"])
                    settings["locations"][location] = info["vanila_item"]
                if self.settings_copy["shuffle_items"]:
                    info = {}
                    for i, location in enumerate(settings["locations"]):
                        loc_info = self.location_data[location]
                        if "randomized" not in loc_info or loc_info["randomized"]:
                            info[i] = van_items[i]
                    array = list(info.values())
                    random.shuffle(array)
                    info = dict(zip(info, array))
                    for i in info.keys():
                        van_items[i] = info[i]
                    for i, location in enumerate(settings["locations"]):
                        settings["locations"][location] = van_items[i]
                print(settings["locations"])
            shuffle_locations(True)
            if len(self.location_data) < 2 and self.settings_copy["shuffle_items"]:
                raise Exception("No locations were found to randomize. Please check the locations.py file to ensure everything lines up with user settings.")
            if not self.settings_copy["shuffle_items"]:
                print("Using Vanila Locations because item shuffling was not selected.")
            else: # Run the randomizer if shuffle items or shuffle_all is enabled.
                # Pre fill dungeon items before running the randomizer logic.
                arr = list(settings["locations"].keys())
                def prefill():
                    i = 0
                    print("Running Prefill...")
                    while i != len(arr):
                        loc = arr[i]
                        item = settings["locations"][loc]
                        arr2 = []
                        loc_info = self.location_data[loc]
                        if "randomized" not in loc_info or loc_info["randomized"]:
                            if "dungeon" not in loc_info:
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
                                d = loc_info["dungeon"]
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
                    for i in settings["locations"].keys():
                        loc_info = self.location_data[i]
                        if settings["locations"][i] not in ITEMS_DATA and ("randomized" not in loc_info or loc_info["randomized"]):
                            settings["locations"][i] = self.get_filler_item()
                    print("Successfully ran the prefill script!", settings["locations"])
                prefill()
                if settings["logic"] != "none": # Run the actual randomizer logic
                    self.initRandoVars(check_before_post=not settings["open_all_islands"])
                    self.gen_attempts = 0
                    self.locations_in_logic = {}
                    ignored_locations = []
                    while self.gen_attempts != self.gen_limit:
                        if len(self.locations_in_logic) == 0:
                            ignored_locations = []
                        loic = True
                        for loc in arr:
                            data = self.location_data[loc]
                            if loc in self.locations_in_logic or loc in ignored_locations:
                                continue
                            if data["requirements"] == None or ("randomized" in data and not data["randomized"]):
                                self.locations_in_logic[loc] = settings["locations"][loc]
                            elif not (settings["open_all_islands"] and not self.post_check and not self.check_before_post):
                                loic = loc
                                break
                        if isinstance(loic, bool):
                            if self.post_check:
                                break
                            self.initRandoVars(self.check_before_post, True)
                            ignored_locations = []
                            continue
                        data = self.location_data[loic]
                        if not settings["keysanity"]:
                            if "dungeon" in data and not self.in_dungeon:
                                self.in_dungeon = True
                                self.temp_locations = {} # Ensure that dungeon related items stay within their own dungeon.
                            elif self.in_dungeon:
                                self.in_dungeon = False
                        def append_loc():
                            item_name = settings["locations"][loic]
                            self.temp_locations[loic] = item_name
                            self.locations_in_logic[loic] = self.temp_locations[loic]
                            if not self.in_dungeon and ("randomized" not in data or data["randomized"]):
                                self.outside_locations[loic] = self.locations_in_logic[loic]
                            return True
                        
                        if len(self.locations_in_logic) == 0:
                            raise Exception("There needs to be at least one location in there that dosen't require logic in order to continue filling locations.")
                        def recuursive_loop(r: dict = data["requirements"], items: list = [], calculated_item_count: bool = False):
                            for type, arr1 in r.items():
                                for i in range(len(arr1)):
                                    C = i == len(arr1) - 1 or type == "any"
                                    req = random.choice(items) if type == "any" and calculated_item_count else arr1[i]

                                    if type == "any" and not calculated_item_count:
                                        items.append(req)

                                    if isinstance(req, dict):
                                        if recuursive_loop(req):
                                            if C:
                                                return True
                                            continue
                                        else:
                                            if type == "any":
                                                continue
                                            ignored_locations.append(loic)
                                            return False
                                    if value_in_index(req, 2):
                                        item, req_ct, _ = req
                                    else:
                                        item, req_ct = req
                                    if item == "conditional":
                                        if req_ct:
                                            if C:
                                                return append_loc()
                                            continue
                                        else:
                                            if type == "any":
                                                continue
                                            ignored_locations.append(loic)
                                            return False
                                    item_count = 0
                                    item_cLocs = []
                                    for h in self.locations_in_logic.keys():
                                        if self.locations_in_logic[h] == item and h != loic:
                                            item_count += 1
                                            item_cLocs.append(h)

                                    if item_count < req_ct:
                                        for loc in arr:
                                            if settings["locations"][loc] == item:
                                                loc_info = self.location_data[loc]
                                                settings["locations"][loc] = self.get_filler_item(
                                                    # Prevent filler dungeon items from going outside a dungeon
                                                    data["dungeon"] if "dungeon" in data and "dungeon" in loc_info and loc_info["dungeon"] == data["dungeon"] else None
                                                ) if "randomized" not in loc_info or loc_info["randomized"] else settings["locations"][loc]

                                        if type == "any" and not calculated_item_count:
                                            if i == len(arr1) - 1:
                                                return recuursive_loop(r, items, True)
                                            continue

                                        # Attempt to find locations with junk items to replace with logical items relative to them.
                                        junk_locs = []
                                        for l in self.locations_in_logic.keys():
                                            loc_info = self.location_data[l]
                                            if ( # Ensure that the generated item is classified as a filler.
                                                self.locations_in_logic[l] in ITEMS_DATA
                                                and ITEMS_DATA[self.locations_in_logic[l]]['classification'] == ItemClassification.filler
                                                and ("randomized" not in loc_info or loc_info["randomized"])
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
                                                    and not loc.endswith(" Boss")
                                                    and (
                                                        "randomized" not in self.location_data[loc]
                                                        or self.location_data[loc]["randomized"]
                                                    )
                                                ) and loc != loic:
                                                    arr2.append(loc)
                                            junk_locs = arr2.copy()
                                        if len(junk_locs) == 0: # If nothing is found, use what we gathered so far.
                                            arr2 = []
                                            for a in self.temp_locations.keys():
                                                if "randomized" not in self.location_data[a] or self.location_data[a]["randomized"]:
                                                    arr2.append(a)
                                            junk_locs = arr2.copy()
                                        if len(junk_locs) == 0 and not (((
                                            item.startswith("Small Key")
                                            or item.startswith("Boss Key")
                                        ) and not settings["keysanity"]) or ((
                                            item.startswith("Dungeon Map")
                                            or item.startswith("Compass")
                                        ))): # Use outside locations if any.
                                            arr2 = []
                                            for l in self.outside_locations.keys():
                                                if l != loic:
                                                    arr2.append(l)
                                            junk_locs = arr2.copy()
                                        print(junk_locs, item)
                                        def failsafe():
                                            settings["locations"] = {}
                                            print("Hit some bad RNG. trying again...")
                                            self.initRandoVars()
                                            self.gen_attempts += 1
                                            shuffle_locations()
                                            for i in list(self.locations_in_logic.keys()):
                                                del self.locations_in_logic[i]
                                            prefill() # We need to run this otherwise we're screwed.
                                            return False
                                        if len(junk_locs) == 0: # Likely bad RNG. try shuffling again.
                                            if ITEMS_DATA[item]['classification'] == ItemClassification.progression or (
                                                ITEMS_DATA[item]['classification'] == ItemClassification.deprioritized and not settings["open_all_islands"]
                                            ) or self.post_check or (value_in_index(req, 2) and req[2]): # Only trigger the failsafe on progression items.
                                                return failsafe()
                                            ignored_locations.append(loic)
                                            continue
                                        for _ in range(item_count, req_ct):
                                            rando_loc = {}
                                            def rtoei():
                                                rando_loc["67"] = random.choice(junk_locs)
                                                rando_loc["info"] = self.location_data[rando_loc["67"]]
                                                if rando_loc["67"] not in self.modifed_locs:
                                                    self.modifed_locs.append(rando_loc["67"])
                                                    return
                                                rtoei()
                                            try:
                                                rtoei()
                                            except:
                                                return failsafe()
                                            self.locations_in_logic[rando_loc["67"]] = item
                                        self.temp_locations = {}
                                    elif item_count > req_ct:
                                        for i in range(req_ct, item_count):
                                            loc_info = self.location_data[item_cLocs[i]]
                                            self.locations_in_logic[item_cLocs[i]] = self.get_filler_item(data["dungeon"] if "dungeon" in data else None) if "randomized" not in loc_info or loc_info["randomized"] else self.locations_in_logic[item_cLocs[i]]
                                    elif C:
                                        return append_loc()

                                    # Start the loop over incase nothing has been done. We only return true or false if we actually did something.
                                    if i == len(arr) - 1:
                                        return recuursive_loop(r, items, calculated_item_count)
                        recuursive_loop()        
                    if self.gen_attempts == self.gen_limit:
                        raise Exception(f"Seed generation cannot continue any futher. All {self.gen_limit} attempts were used up. Please try generating your seed again.")
                    for i in settings["locations"].keys():
                        if i in self.locations_in_logic:
                            settings["locations"][i] = self.locations_in_logic[i]
                    print(settings["locations"])
        open("settings_copy.json", "w").write(json.dumps(self.settings_copy))
        open("rando_result.json", "w").write(json.dumps(settings))
        return True

    def patch_rom(self, lang_index: int) -> dict[str, str]:
        # Define variables
        patch_data = json.loads(open("rando_result.json").read())
        patch_data["apply_fr_lang"] = lang_index == 0
        rom = open("romhack.gbc", "rb").read()
        rom_data = RomData(rom)
        settings_copy = json.loads(open("settings_copy.json", "r").read())
        parsed_sym = sym("romhack.sym")
        asm_code = {}
        init_flags = RomGlobalFlags(parsed_sym, asm_code) if patch_data["romhack_version"] not in ["0.1", "0.2"] else None

        # define assembler things inside the Randomizer class.
        bank_caves: list[int | list[int | list[int]]] = [int(i, 0) for i in json.loads(open("romhack.json").read())]
        obj_modfier = ObjectModifier(asm_code, bank_caves, parsed_sym)

        if settings_copy["shuffle_items"] and patch_data["romhack_version"] == "dev":
            obj_modfier.modify_objects_in_room(0x015) # Remove the bottle from the dream world of lagoon island to prevent conflicts.
            obj_modfier.modify_objects_in_room(0x064) # Same thing with the buried key in the Isle of Echoes.

        if not patch_data["vanilaize_rom"]:

            # Add miniboss portals to each dungeon because the creator for some reason chose not to include them, making dungeon navigation abit more inconvient than it needs to be.
            if patch_data["romhack_version"] not in ["0.3.1", "0.3", "0.2", "0.1", "prototype"]:
                interactionCode7eAddr = parsed_sym.find("label", "interactionCode7e@dungeonRoomTable")[0]
                bank, offset = interactionCode7eAddr.__str__().split(":")
                # Params of the dungeonRoomTable for the miniboss portal interaction:
                # param 1 is the room number for the miniboss room.
                # param 2 is the room number for the dungeon entrance.
                # You cannot include the room's group number inside those parameters. For example, 0x1aa cannot be included, only 0xaa.
                asm_code[f"{bank}/{simple_hex(int(offset, 16) + find_address_for_param_helper(5, 0, 2), 4)}/"] = (
                    "db $83,$aa\n" # D5
                    "db $47,$3c\n" # D6
                    "db $5a,$55" # D7
                )
                miniboss_portal_bytes = [0x7e, 0x00, 0x58, 0x78]
                arr1 = [0xf2]
                
                arr1.extend(miniboss_portal_bytes)
                groups_and_rooms = [
                    [0x424, [arr1]], # d1 entrance
                    [0x418, [arr1]], # d1 miniboss arena
                ]
                if patch_data["romhack_version"] in ["dev"]:
                    groups_and_rooms.extend([
                        [0x5aa, [arr1]], # d5 entrance
                        [0x583, [arr1]], # d5 miniboss arena
                        [0x43c, [arr1]], # d6 entrance
                        [0x447, [arr1]], # d6 miniboss arena
                        [0x455, [arr1]], # d7 entrance
                        [0x45a, [arr1]], # d7 miniboss arena
                    ])
                for a in groups_and_rooms:
                    gj = not value_in_index(a, 2) or not a[2]
                    obj_modfier.modify_objects_in_room(a[0], a[1], gj, rom_data if gj else None)

        # Remove unneeded stuff (gives us lots of space on a bunch of banks).
        tokayArr: list[str | list[str]] = ["panic", "loadTileset", "loadUniqueGfxHeader", "updateTilesetUniqueGfx",
            "screenTransitionState4", "screenTransitionState5Substate2@state4", "screenTransitionState5Substate1@state4",
            ["interactionCode89", "interactionCode91"], ["vasuScript", "gameCompleteDialogScript"], ["vasu_giveRingBox", "gameCompleteDialog_markGameAsComplete"],
            ["runGaleSeedMenu", "runMapMenu"], ["impaNpc_determineTextAndPositionInHouse@val00", "impaNpc_determineTextAndPositionInHouse@setTextAndPosition"],
            ["runRingMenu", "saveQuitMenu_checkIsGameOver"], ["runSecretListMenu", "loadRememberedCompanion" if patch_data["romhack_version"] != "dev" else "balladeTunicEditorStart"]]
        if patch_data["romhack_version"] != "prototype":
            for group in range(2): # Remove outdoor interactions that aren't needed.
                for i in range(0x00, 0xe0, 0x10):
                    tokayArr.append(f"group{group}Map{simple_hex(i | 0x0d)}ObjectData")
                tokayArr.extend([
                    [f"group{group}Map49ObjectData", f"group{group}Map4dObjectData"],
                    [f"group{group}Mapa5ObjectData", f"group{group}Mapa9ObjectData"],
                ])
                for i in range(0x50, 0x70, 0x10):
                    tokayArr.append([f"group{group}Map{simple_hex(i | 0x09)}ObjectData", f"group{group}Map{simple_hex(i | 0x0b)}ObjectData"])
                for i in range(0x80, 0xa0, 0x10):
                    tokayArr.append([f"group{group}Map{simple_hex(i)}ObjectData", f"group{group}Map{simple_hex(i | 0x09)}ObjectData"])
                for i in range(0xb0, 0xe0, 0x10):
                    tokayArr.extend([
                        [f"group{group}Map{simple_hex(i | 0x05)}ObjectData", f"group{group}Map{simple_hex(i | 0x08)}ObjectData"],
                        [f"group{group}Map{simple_hex(i | 0x0b)}ObjectData", f"group{group}Map{simple_hex(i | 0x0d)}ObjectData"]
                    ])
            tokayArr.extend(["getWildTokayObjectDataIndex", "tokayIslandStolenItems"])
            if settings_copy["shuffle_items"]:
                tokayArr.append(["balladeNpc01Script", 0x4000])
                if patch_data["romhack_version"] == "dev":
                    tokayArr.append("hasBottle")

        endbanks2append = {}
        for a in range(len(tokayArr)):
            label = tokayArr[a]
            if isinstance(tokayArr[a], list):
                label = tokayArr[a][0]
            getWildTokayObjectDataIndexAddr = parsed_sym.find("label", label)[0]
            if not isinstance(bank_caves[getWildTokayObjectDataIndexAddr.bank], list):
                endbanks2append[getWildTokayObjectDataIndexAddr.bank] = copy(bank_caves[getWildTokayObjectDataIndexAddr.bank])
                bank_caves[getWildTokayObjectDataIndexAddr.bank] = []
            bank, offset = getWildTokayObjectDataIndexAddr.__str__().split(":")
            au = [getWildTokayObjectDataIndexAddr.offset, 
                  parsed_sym.find_addr_end(bank, offset, 0).offset if not isinstance(tokayArr[a], list) else tokayArr[a][1] if isinstance(tokayArr[a][1], int) else parsed_sym.find("label", tokayArr[a][1])[0].offset]
            if au[0] < au[1] and au not in bank_caves[getWildTokayObjectDataIndexAddr.bank] and au[0]:
                bank_caves[getWildTokayObjectDataIndexAddr.bank].append(au)
        bank_caves[0x14] = 0x3c99 # Manually modifying bank 14 because the size of a function in there is oversized.

        if patch_data["romhack_version"] in ["dev"] and not (
            patch_data["show_ballade_cutscenes"] or patch_data["vanilaize_rom"]
        ):
            eobs = {}
            for a in [
                ["arrivalTalk", "windCatchUp"], ["praise", "kissCheck"], 
                ["dreamComment", "checkSunAndMoon"],
                ["windCatchUp", "raft"]
            ]:
                arrivalTalkAddr = parsed_sym.find("label", a[0])[0]
                arrivalTalkAddrEnd = parsed_sym.find("label", a[1])[0]
                if not isinstance(bank_caves[arrivalTalkAddr.bank], list):
                    eobs[arrivalTalkAddr.bank] = copy(bank_caves[arrivalTalkAddr.bank])
                    bank_caves[arrivalTalkAddr.bank] = []
                bank_caves[arrivalTalkAddr.bank].append([arrivalTalkAddr.offset + 3, arrivalTalkAddrEnd.offset])
            for i, b in eobs.items():
                bank_caves[i].append(b)
        for i, b in endbanks2append.items():
            if bank_caves[i][len(bank_caves[i]) - 1] != b:
                bank_caves[i].append(b)

        # Call all functions for rom patching.
        apply_randomized_locations(rom_data, patch_data, settings_copy, parsed_sym, bank_caves, asm_code)
        remove_additional_fileselect_options(parsed_sym, asm_code)
        remove_unneccessary_cutscenes(rom_data, parsed_sym, patch_data, init_flags, asm_code, settings_copy, obj_modfier)
        check_test_mode(rom_data, asm_code, parsed_sym, patch_data)

        # Fix a bug in the singer's house that warps link to the wrong room when the singer is woken up.
        if patch_data["romhack_version"] == "dev":
            apply_asm_code(parsed_sym, asm_code, "singer@flags", "call getThisRoomFlags")

        # Call more functions that rely heavily on the vanilaize rom setting not being selected.
        if not patch_data["vanilaize_rom"]:
            make_start_quicker(parsed_sym, patch_data, asm_code)
            apply_bugfixes(rom_data, parsed_sym)
            if patch_data["romhack_version"] not in ["0.2", "0.1", "prototype"]:
                modify_dream_timer(patch_data, parsed_sym, asm_code)

        if patch_data["romhack_version"] not in ["0.1", "0.2"] and patch_data["apply_fr_lang"]:
            init_flags.insert_code("ld a,$01\nld (wActiveLanguage),a")
            
        # Sets an initial flag that allows the player to use their bombs with marin the seagull early (Will not do anything on versions below 1.0/2).
        if init_flags is not None:
            init_flags.insert_code("ld a,$58\ncall setGlobalFlag") # GLOBALFLAG_BALLADE_MARINE_BOMB

        # Compile ASM code.
        obj_modfier.finalize()
        for p, v in parsed_sym.get_labels(as_defines=True).items():
            DEFINES[p] = v
        print(bank_caves)
        assembler = Z80Assembler(bank_caves, DEFINES, rom)
        print(f"Compiling ASM files...")
        print(json.dumps(asm_code, indent=4))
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