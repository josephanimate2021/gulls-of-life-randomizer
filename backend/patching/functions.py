import os

from .collect_mode import CollectMode
from ..ap.patching.RomData import RomData
from .sym import sym
from ..data.locations import *
from .helpers import *
from ..ap.patching.Util import simple_hex
from ..ap.patching.z80asm.Assembler import Z80Assembler, Z80Block, GameboyAddress
from ..ap.patching.z80asm.Util import value_to_byte_array
from .set_rom_flags import RomGlobalFlags
from .modify_object_data import ObjectModifier
from .defines import DEFINES


def apply_bugfixes(rom_data: RomData, parsed_sym: sym) -> None:
    """
    Applies bugfixes to the ROM data.
    """
    if os.path.exists("romhack_bugfixes.txt"):
        for line in open("romhack_bugfixes.txt").readlines():
            l = parsed_sym.find("label", line.strip().split(".")[0])
            if l is not None:
                rom_data.write_bytes(l[0].address_in_rom(), open(f"bugfixes/{line.strip()}", "rb").read())

def apply_randomized_locations(rom: RomData, patch_data: dict, settings_copy: dict, parsed_sym: sym, bank_caves: list[int | list[int | list[int]]], asm_code: dict) -> None:
    """
    Applies randomized locations to the ROM data.
    """
    if settings_copy["shuffle_items"]:
        collect_mode = CollectMode(patch_data, parsed_sym, bank_caves)
        for location_name, location_data in collect_mode.locations.items():
            item_name = patch_data["locations"][location_name]
            item_ids = collect_mode.get_item_id_and_subid(location_name, asm_code, rom)
            if "shortName" in location_data:
                wholeid = (item_ids[0] << 8) + item_ids[1]
                sname = location_data["shortName"]
                DEFINES[f"locations.{sname}"] = f"${simple_hex(wholeid, 4)}"
                DEFINES[f"locations.{sname}.id"] = f"${simple_hex(item_ids[0])}"
                DEFINES[f"locations.{sname}.subid"] = f"${simple_hex(item_ids[1])}"
            if location_data['treasure_spawn_mode'] == TREASURE_SPAWN_CHEST and "room" in location_data:
                table_addr = parsed_sym.find("label", "chestDataGroupTable")[0]
                chest_addr = rom.get_chest_addr(location_data['room'], table_addr.bank, table_addr.offset)
                if (
                    item_name.startswith("Small Key")
                    or item_name.startswith("Boss Key")
                ) and not patch_data["keysanity"]:
                    item_ids[1] = 0x03
                if (
                    item_name.startswith("Dungeon Map")
                    or item_name.startswith("Compass")
                ): # TODO: implement compass/map sanity.
                    item_ids[1] = 0x02
                print(item_name, item_ids)
                rom.write_bytes(chest_addr, item_ids)
                
        shuffle_boss_items(patch_data, parsed_sym, asm_code)
        collect_mode.finalize_bank_caves()
        if patch_data["romhack_version"] != "prototype": # Make the mist island fishermen give link a randomized item.
            balladeNpc01ScriptStartAddr = parsed_sym.find("label", "balladeNpc01Script")[0]
            bank = balladeNpc01ScriptStartAddr.__str__().split(":")[0]
            bank_caves[balladeNpc01ScriptStartAddr.bank] = [
                [balladeNpc01ScriptStartAddr.offset, 0x4000],
                bank_caves[balladeNpc01ScriptStartAddr.bank]
            ]
            asm_code[f"{bank}//getItemFromMistWorker"] = (
                "db initcollisions\n"
            "@loop:\n"
                "db checkabutton\n"
                "db turntofacelink\n"
                "db jumpifroomflagset,$20\n"
                "dw @hasItem\n"
                "db showtext,$5a,$2b\n"
                "db orroomflag,$20\n"
                "db giveitem,locations.mistWorker.id,locations.mistWorker.subid\n"
                "db setanimation,$02\n"
                "db jumpalways\n"
                "dw @loop\n"
            "@hasItem:\n"
                "db showtext,$5a,$21\n"
                "db setanimation,$02\n"
                "db jumpalways\n"
                "dw @loop"
            )

            b = ["scripts"]
            if not has_first_version():
                b.append("scriptsSaved")
            for a in b:
                interactionCodee8ScriptsAddr = parsed_sym.find("label", f"interactionCodee8@{a}")[0]
                bank, offset = interactionCodee8ScriptsAddr.__str__().split(":")
                offsetAsInt = int(offset, 16) + 2
                asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = "dw getItemFromMistWorker"
                
        if patch_data["romhack_version"] == "dev":
            fill_burried_heart_loc(parsed_sym, asm_code)
            fill_tradebottle_loc(parsed_sym, asm_code)
            fill_hideandseek_loc(parsed_sym, asm_code)
            fill_diving_minigame_locs(parsed_sym, asm_code)

        # Make the seed shooter give a pair of ember seeds.
        extraItemsToAddTableAddr = parsed_sym.find("label", "giveTreasure_body@extraItemsToAddTable")[0]
        rom.write_byte(extraItemsToAddTableAddr.address_in_rom(), 0x0f)
        rom.write_byte(extraItemsToAddTableAddr.address_in_rom() + 2, 0x99) # 99 ember seeds just to he safe.

def fill_tradebottle_loc(parsed_sym: sym, asm_code: dict):
    # Ensure that the bottle always stays on shore.
    bottleAddr = parsed_sym.find("label", "bottle")[0]
    bank, offset = bottleAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = (
        "ld e,$44\n" # Interaction.state
        "ld a,(de)\n"
        "or a\n"
        "jr nz,@idle\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "jp nz,interactionDelete\n"
        "call interactionInitGraphics\n"
        "call interactionIncState\n"
        "ld h,d\n"
        "ld l,$66\n" # Interaction.collisionRadiusY
        "ld (hl),$0a\n"
        "inc l\n"
        "ld (hl),$0a\n"
        "ld e,$71\n" # Interaction.pressedAButton
        "call objectAddToAButtonSensitiveObjectList\n"
        "jp objectSetVisible82\n"

    "@idle:\n"
        "ld c,$0e\n"
        "call objectCheckLinkWithinDistance\n"
        "jr c,@givebottle\n"
        "ld e,$71\n" # Interaction.pressedAButton
        "ld a,(de)\n"
        "or a\n"
        "ret z\n"

    "@givebottle:\n"
        "ld e,$40\n" # Interaction.start
        "call objectRemoveFromAButtonSensitiveObjectList\n"
        "ld bc,locations.letterInBottle\n"
        "call giveTreasureAtLink\n" # Convient function the creator placed in for us. No need to make one ourselves.
        "jp interactionDelete"
    )

    # Now it's gaspard's turn.
    gaspardAddr = parsed_sym.find("label", "gaspard@gift")[0]
    bank, offset = gaspardAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "ld a,TREASURE_TRADEITEM\n"
        "call loseTreasure\n"
        "ld bc,locations.bottleTrade\n"
        "call giveTreasureAtLink\n"
        "xor a\n"
        "ld (wDisabledObjects),a\n"
        "ld e,$44\n"
        "inc a\n"
        "ld (de),a\n"
        "ret"
    )
    pass

def fill_hideandseek_loc(parsed_sym: sym, asm_code: dict):
    twinsGiftAddr = parsed_sym.find("label", "twins@gift")[0]
    bank, offset = twinsGiftAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "ld bc,locations.twinsMinigame\n"
        "call giveTreasureAtLink\n"
        "xor a\n"
        "ld (wDisabledObjects),a\n"
        "ld e,$44\n"
        "inc a\n"
        "ld (de),a\n"
        "ret"
    )

def fill_diving_minigame_locs(parsed_sym: sym, asm_code: dict):
    fosseTreasureAddr = parsed_sym.find("label", "fosseTreasure")[0]
    bank, offset = fosseTreasureAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = (
        "ld e,$44\n"
        "ld a,(de)\n"
        "or a\n"
        "jr nz,@sparkle\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "jp nz,interactionDelete\n"
        "call interactionIncState\n"
        "ld l,$46\n"
        "ld (hl),$14\n"
        "ld a,(wActiveRoom)\n"
        "ld bc,locations.divingGameGift2\n"
        "cp $d2\n"
        "jr z,@makeTreasure\n"
        "ld bc,locations.divingGameGift1\n"
        "cp $d1\n"
        "jr z,@makeTreasure\n"
        "ld bc,locations.divingGameGift3\n"
    "@makeTreasure:\n"
        "call createTreasure\n"
        "ret nz\n"
        "jp objectCopyPosition\n"
    "@sparkle:\n" # Including the sparkle action myself because the assembler wouldn't let me use the one from the game.
        "call getThisRoomFlags\n"
        "and $20\n"
        "jp nz,interactionDelete\n"
        "ld a,(wActiveRoom)\n"
        "cp $d2\n"
        "ret nz\n"
        "call interactionDecCounter1\n"
        "ret nz\n"
        "ld (hl),$28\n"
        "call getFreeInteractionSlot\n"
        "ret nz\n"
        "ld (hl),$84\n" # INTERAC_SPARKLE
        "inc l\n"
        "ld (hl),$00\n"
        "push hl\n"
        "call getRandomNumber\n"
        "pop hl\n"
        "ld b,a\n"
        "and $0f\n"
        "sub $08\n"
        "ld e,$4b\n" # Interaction.yh
        "ld c,a\n"
        "ld a,(de)\n"
        "add a,c\n"
        "ld l,$4b\n"
        "ld (hl),a\n"
        "ld a,b\n"
        "swap a\n"
        "and $0f\n"
        "sub $08\n"
        "ld c,a\n"
        "ld e,$4d\n" # Interaction.xh
        "ld a,(de)\n"
        "add a,c\n"
        "ld l,$4d\n"
        "ld (hl),a\n"
        "ret"
    )

    # Make adjustments to the master sword code to give a normal treasure instead.
    masterSwordAddr = parsed_sym.find("label", "masterSword@idle")[0]
    bank, offset = masterSwordAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = (
        "call objectCheckCollidedWithLink\n"
        "jr c,@giveTreasure\n"
        "call npcCheckTalk\n"
        "ret z\n"
    "@giveTreasure:\n"
        "xor a\n"
        "ld (wDisabledObjects),a\n"
        "call interactionIncState\n"
        "ld l,$46\n"
        "ld (hl),$1e\n"
        "call objectSetInvisible\n"
        "call objectUnmarkSolidPosition\n"
        "ld bc,locations.divingGameGift4\n"
        "jp giveTreasureAtLink"
    )

def fill_burried_heart_loc(parsed_sym: sym, asm_code: dict):
    burriedHeartAddr = parsed_sym.find("label", "buriedHeart@watch")[0]
    bank, offset = burriedHeartAddr.__str__().split(":")
    fake_assembler = Z80Assembler([0], {}, bytes())
    fake_assembler.add_block(Z80Block(f"00/0000/", (
        "call $0000\n"
        "ld b,a\n"
        "ld e,$71\n"
        "ld a,(de)\n"
        "cp b\n"
        "ret z\n"
        "call $0001\n"
        "set 6,(hl)\n"
        "ld a,$00\n"
        "call $0002"
    )))
    fake_assembler.compile_all()
    offsetAsInt = int(offset, 16) + len(fake_assembler.blocks[0].byte_array)
    asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = "ld bc,locations.buriedHeart"


def shuffle_boss_items(patch_data: dict, parsed_sym: sym, asm_code: dict):
    bossItemTable = []
    maxDungeons = 0
    for i in patch_data["locations"].keys():
        d = locations_data[i]
        if "dungeon" in d and maxDungeons < d["dungeon"]:
            maxDungeons = d["dungeon"]
    for i in range(maxDungeons + 1):
        if not value_in_index(bossItemTable, i):
            bossItemTable.append(67)
        bossItemTable[i] = "db $00,$00"
        for g in patch_data["locations"].keys():
            d = locations_data[g]
            if "shortName" in d and d["shortName"] == f"d{i}Boss":
                bossItemTable[i] = f"dwbe locations.d{i}Boss"
                break
    asm_code["15//bossItemTable"] = '\n'.join(bossItemTable)
    asm_code["15//spawnBossItem"] = (
        "push hl\n"
        "ld hl,bossItemTable\n"
        "ld a,(wDungeonIndex)\n"
        "rst 18\n"
        "ld b,(hl)\n"
        "inc hl\n"
        "ld c,(hl)\n"
        "call createTreasure\n"
        "call objectCopyPosition\n"
        "pop hl\n"
        "ret"
    )
    spawnHeartContainerAddr = parsed_sym.find("label", "spawnHeartContainer")[0]
    bank, offset = spawnHeartContainerAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = "db asm15\ndw spawnBossItem"


def make_start_quicker(parsed_sym: sym, patch_data: dict, asm_code: dict):
    if patch_data["remove_cinematic_intro_sequence"]:
        runStageAddr = parsed_sym.find("label", "intro_runStage")[0]
        bank, offset = runStageAddr.__str__().split(":")
        offsetAsInt = int(offset, 16) + 4
        titleScreenAddr = parsed_sym.find("label", "intro_titlescreen")[0]
        offset2 = titleScreenAddr.__str__().split(":")[1]
        offset2AsInt = int(offset2, 16)
        restartAddr = parsed_sym.find("label", "intro_restart")[0]
        offset3 = restartAddr.__str__().split(":")[1]
        offset3AsInt = int(offset3, 16)
        asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = f"db ${simple_hex(offset2AsInt & 0xff)},${simple_hex(offset2AsInt >> 8)},${simple_hex(offset3AsInt & 0xff)},${simple_hex(offset3AsInt >> 8)}"
        mainLoopaddr = parsed_sym.find("label", "_mainLoop")[0]
        bank, offset = mainLoopaddr.__str__().split(":")
        offsetAsInt = int(offset, 16) + 6
        asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = "nop\nnop"
    else:
        capcomScreenState1Addr = parsed_sym.find("label", "intro_capcomScreen@state1")[0]
        bank, offset = capcomScreenState1Addr.__str__().split(":")
        asm_code[f"{bank}/{offset}/"] = "call checkSkipCapcom"
        enableIntroInputsAddr = parsed_sym.find("label", "enableIntroInputs")[0]
        offset = simple_hex(int(enableIntroInputsAddr.__str__().split(":")[1], 16) + 5, 4)
        asm_code[f"{bank}//checkSkipCapcom"] = (
            "ld hl,wTmpcbb3\n"
            "ld a,$94\n"
            "cp (hl)\n"
            'ret c\n'
            f"jp ${offset}"
        )

def remove_additional_fileselect_options(parsed_sym: sym, asm_code: dict):
    fileSelectMode1state2Addr = parsed_sym.find("label", "fileSelectMode1@state2")[0]
    bank, offset = fileSelectMode1state2Addr.__str__().split(":")
    asm_code[f"{bank}/{simple_hex(int(offset, 16) - 10, 4)}/"] = "db $02"
        
def remove_unneccessary_cutscenes(rom_data: RomData, parsed_sym: sym, patch_data: dict, rom_flags: RomGlobalFlags | None, asm_code: dict, settings_copy: dict, obj_modifier: ObjectModifier) -> None:
    """
    Removes unnecessary cutscenes and interactions from the ROM data.
    """
    if patch_data["vanilaize_rom"]:
        pass
    if not patch_data["show_ballade_cutscenes"]:
        rooms_for_applyflag40 = [] # for cutscenes with INTERAC_MARINE (and a few others)
        if patch_data["romhack_version"] != "prototype":
            # Change the condition to check for an always set global flag instead of a room flag for the first time marin interaction in a dream.
            marineHumanScriptAddr = parsed_sym.find("label", "marineHumanScript")[0]
            bank, offset = marineHumanScriptAddr.__str__().split(":")
            asm_code[f"{bank}/{simple_hex(int(offset, 16) + 1, 4)}/"] = "db jumpifglobalflagset,GLOBALFLAG_INTRO_DONE"
            if not using_onedungeon_version(patch_data):
                # D1         

                # Interaction removal for any calls to all blocks listed inside the arr variable because those aren't needed in rando context.
                # (Gives us some space here and to set flags, and fixes the bridge apearing on it's own in one of the d2 rooms for some reason)
                arr = ["arrivalTalk", "windCatchUp"]
                if patch_data["romhack_version"] in ["dev"]:
                    arr.extend(["praise", "dreamComment"])
                for s in arr: # Same thing with the praise block
                    praiseAddr = parsed_sym.find("label", s)[0]
                    bank, offset = praiseAddr.__str__().split(":")
                    asm_code[f"{bank}/{offset}/"] = "jp interactionDelete"


                marineToBeContinuedScriptGoAddr = parsed_sym.find("label", "marineToBeContinuedScript@go")[0]
                bank, offset = marineToBeContinuedScriptGoAddr.__str__().split(":")

                if not settings_copy["open_all_islands"]:

                    # Skips the text and sets some flags for jingle island ontop of the marin ending beach script.
                    asm_code[f"{bank}/{offset}/"] = (
                        "db orroomflag,$40\n"
                        "db setglobalflag,$50\n" # GLOBALFLAG_BALLADE_RAFT
                        "db setglobalflag,$51\n" # GLOBALFLAG_BALLADE_ISLAND2"
                        "db scriptend"
                    )
                else:
                    asm_code[f"{bank}/{offset}/"] = (
                        "db orroomflag,$40\n" # Still setting roomflag 40 anyway for tracking purposes.
                        "db scriptend"
                    )

                    # Open up all islands when the open_all_islands setting is set or the starting island option isn't Mist Island (until I figure out a way to either randomize or plandomize the gameplay experience)
                    marineBeachScriptAddr = parsed_sym.find("label", "marineBeachScript")[0]
                    bank, offset = marineBeachScriptAddr.__str__().split(":")
                    asm_code[f"{bank}/{offset}/"] = "\n".join([f"db setglobalflag,$5{i}" for i in range(7 if patch_data["romhack_version"] in ["dev"] else 3)]) + "\ndb scriptend"

                # D2
                # Start with modifying the d2 portion of the endings block before going down the line.
                chapterEndingAddr = parsed_sym.find("label", "chapterEnding@endings")[0]
                bank, offset = chapterEndingAddr.__str__().split(":")
                offsetAsInt = int(offset, 16) + 4
                asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = "dw setEndFlagsD2beg"
                asm_code[f"{bank}//setEndFlagsD2beg"] = (
                    (
                        f"db $0{ENDINGS_ENUM.index('END_SOUND')},$d0\n"
                        f"db $0{ENDINGS_ENUM.index('END_FLAG')},$52\n"
                    ) if not settings_copy["open_all_islands"] else ""
                    f"db $0{ENDINGS_ENUM.index('END_STEP')},$11"
                )
                offsetAsInt += 6
                asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = "dw setEndFlagsD2End"
                asm_code[f"{bank}//setEndFlagsD2End"] = (
                    f"db $0{ENDINGS_ENUM.index('END_STEP')},$00\n"
                    f"db $0{ENDINGS_ENUM.index('END_DONE')}"
                )

                if patch_data["romhack_version"] in ["dev"]:
                    obj_modifier.modify_objects_in_room(0x1aa, [[0xf2, 0xeb, 0x12, 0x08, 0x08]])
                    # D3-D7

                    # Sounds indicator to tell the user what dungeon they just finished. The starting number for this list is 3.
                    snds = ["SND_TELEPORT", "SND_SOLVEPUZZLE", "SND_TUNE_OF_ECHOES", "MUS_BALLADE_TEMPETES", "SND_SOLVEPUZZLE_2"]

                    # Loop until all of the code is inserted into the appropriate places.
                    for i in range(3, 7):
                        offsetAsInt += 6
                        asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = f"dw setEndFlagsD{i}"
                        asm_code[f"{bank}//setEndFlagsD{i}"] = (
                            (
                                f"db $0{ENDINGS_ENUM.index('END_SOUND')},{snds[i - 3]}\n" 
                                f"db $0{ENDINGS_ENUM.index('END_FLAG')},$5{i}\n"
                            ) if not settings_copy["open_all_islands"] else ""
                            f"db $0{ENDINGS_ENUM.index('END_DONE')}"
                        )
                        if i == 3: # Special case for d3.
                            offsetAsInt += 6

                #set_room_flags(0x40, rooms_for_applyflag40, rom_flags)
            else:
                # Cancels the d1 ending sequence.
                marineToBeContinuedScriptGoAddr = parsed_sym.find("label", "marineToBeContinuedScript")[0]
                bank, offset = marineToBeContinuedScriptGoAddr.__str__().split(":")
                asm_code[f"{bank}/{offset}/"] = "db scriptend"

            if patch_data["romhack_version"] not in ["0.3.1", "0.3"]: # Remove the jack dialog from the game.
                marineHumanScriptAddr = parsed_sym.find("label", "marineJackScript")[0]
                bank, offset = marineHumanScriptAddr.__str__().split(":")
                asm_code[f"{bank}/{simple_hex(int(offset, 16) + 1, 4)}/"] = "db scriptend"

    obj_modifier.modify_objects_in_room(0x1aa, [[0xf1, 0x4f, 0x00]], patch_data["show_ballade_cutscenes"], fit_over_asm_code=True, rom=rom_data if patch_data["show_ballade_cutscenes"] else None)
    set_impa_script(parsed_sym, asm_code)

def set_impa_script(parsed_sym: sym, asm_code: dict):
    setScriptAddr = parsed_sym.find("label", "impaNpc_determineTextAndPositionInHouse")[0]
    bank, offset = setScriptAddr.__str__().split(":")

    fake_assembler = Z80Assembler([0], {}, bytes())
    fake_assembler.add_block(Z80Block("00/0000/", (
        "ld e,$03\n"
        "ld (de),a\n"
        "rst 00"
    )))
    fake_assembler.compile_all()

    asm_code[f"{bank}/{simple_hex(int(offset, 16) + len(fake_assembler.blocks[0].byte_array), 4)}/"] = "dw impaScriptBeg"
    asm_code[f"{bank}//impaScriptBeg"] = (
        "ld bc,$3838\n"
        "ld a,$20\n"
        "call impaNpc_determineTextAndPositionInHouse@setTextAndPosition\n"
        "ld (de),a\n"
        "ld hl,impaScriptMid\n"
        "ret"
    )

    impaScriptAddr = parsed_sym.find("label", "impaNpcScript_lookingAtPassage")[0]
    bank, offset = impaScriptAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/impaScriptMid"] = (
        "db initcollisions\n"
    "@npcLoop:\n"
        "db checkabutton\n"
        "db turntofacelink\n"
        "db showtext,$01,$20\n"
        "db asm15\n"
        "dw impaScriptEnd\n"
        "db jumpalways\n"
        "dw @npcLoop"
    )

    asm_code["15//impaScriptEnd"] = (
        "push de\n"
        "push hl\n"
        
        "ld b,TREASURE_EMBER_SEEDS\n"
        "ld hl,wNumEmberSeeds\n"
        
    "@refillSeedsLoop:\n"
        "ld a,b\n"
        "call checkTreasureObtained\n"
        "jr nc,@refillBombs\n"
        "ld a,(hl)           ; currently owned seeds\n"
        "cp $99\n"
        "jr nc,@refillBombs\n"
        "ld (hl),$99\n"
        
    "@refillBombs:\n"
        "ld a,TREASURE_BOMBS\n"
        "call checkTreasureObtained\n"
        "jr nc,@refillBombchus\n"
        "ld hl,wMaxBombs\n"
        "ldd a,(hl)\n"
        "ld (hl),a\n"
        
    "@refillBombchus:\n"
        "ld a,TREASURE_BOMBCHUS\n"
        "call checkTreasureObtained\n"
        "jr nc,@refillHealth\n"
        "ld hl,wNumBombchus\n"
        "ld a,$10\n"
        "ld (hl),a\n"
        
    "@refillHealth:\n"
        "ld hl,wLinkMaxHealth\n"
        "ldd a,(hl)\n"
        "ld (hl),a\n"
        
        "; Play a sound and update status bar to give feedback\n"
        "ld a,SND_GETSEED\n"
        "call playSound\n"
        "ld a,$03\n"
        "ld (wStatusBarNeedsRefresh),a\n"
        
        "pop hl\n"
        "pop de\n"
        "ret"
    )

def set_room_flags(flag: int, rooms: int | list[int], rom_flags: RomGlobalFlags):
    if not isinstance(rooms, list) and isinstance(rooms, int):
        rooms = [rooms]
    if len(rooms) > 0:
        for room in rooms:
            startflag = 0xc300 if room >= 0x600 else 0xc500 if room >= 0x200 else 0xc700
            rom_flags.insert_code(f"ld (${simple_hex(startflag + room, 4)}),a")
        rom_flags.insert_code(f"ld a,${simple_hex(flag)}")

def add_warp_to_start(parsed_sym: sym, asm_code: dict):
    menuFadeAddr = parsed_sym.find("label", "menuStateFadeIntoMenu")[0]
    bank, offset = menuFadeAddr.__str__().split(":")
    offsetAsInt = int(f"0x{offset}", 0)
    asm_code[f"{bank}/{simple_hex(offsetAsInt + 26, 4)}/"] = "call checkWarpToStart"
    asm_code[f"{bank}//checkWarpToStart"] = (
        "ld a,(wKeysPressed)\n"
        "and BTN_B | BTN_A\n"
        "cp BTN_B | BTN_A\n"
        "jr nz,@done\n"
        
        "ld a,$01\n"
        "set 7,a\n"
        "ld (wWarpDestGroup),a\n"
        f"ld a,$aa        ; room ID\n"
        "ld (wWarpDestRoom),a\n"
        f"ld a,$42         ; Position in a room\n"
        "ld (wWarpDestPos),a\n"
        "ld a,$05\n"
        "ld (wWarpTransition),a\n"
        "ld a,$03\n"
        "ld (wWarpTransition2),a\n"
        "ld a,$ff\n"
        "ld (wDisabledObjects),a\n"

        "ld a,SND_TELEPORT\n"
        "call playSound\n"
    
        "ld a,$03\n"
        "call setMusicVolume\n"
        "call clearStaticObjects\n"
        
        "ld a,$d0\n"
        "ld (wLinkObjectIndex),a\n"
        
        "ld a,$03\n"
        "ld (wMenuLoadState),a\n"
        "pop af      ; pop return addr from stack\n"
        "ret\n"
        
        "@done:\n"
        "jp menuStateFadeIntoMenu@openMenu"
    )

def modify_dream_timer(patch_data: dict, parsed_sym: sym, asm_code: dict):
    # Create variables for the loop.
    code_array = [
        "call $0000\n",
        "call $0010\n",
        "call $0020\n",
        "ld hl,$0030\n",
        "ldi a,(hl)\n",
        "or (hl)\n",
        "jr nz,$0050\n",
    ]
    code = ""
    if not using_onedungeon_version(patch_data):
        code_array[3] = (
            "ld e,$00\n"
            "ld a,(de)\n"
            "cp $02\n"
            "jr z,$0040\n"
            f"{code_array[3]}"
        ) if patch_data["romhack_version"] != "1.0_2" else code_array[3]
    for c in code_array:
        code += c
    frames = 60 * int(patch_data["dream_timer"])
    interactionCodee9State0Addr = parsed_sym.find("label", "interactionCodee9@state0")[0]
    bank = interactionCodee9State0Addr.__str__().split(":")[0]
    frame_array = [0, 0] if patch_data["disable_dream_timer"] else [
        simple_hex(0xff), simple_hex(0xff)
    ] if patch_data["max_out_dream_timer"] else [
        simple_hex(i) for i in reversed(value_to_byte_array(frames, 2))
    ]

    # Loop the way to adding code.
    for i in range(len(frame_array)):
        # Convert the asm code into bytes with the assembler.
        fake_assembler = Z80Assembler([0], {}, bytes())
        fake_assembler.add_block(Z80Block("00/0000/", code))
        fake_assembler.compile_all()

        # create variables for modifying the dream timer using the compiled code bytes.
        addr = GameboyAddress(interactionCodee9State0Addr.bank, interactionCodee9State0Addr.offset + len(fake_assembler.blocks[0].byte_array))
        offset = addr.__str__().split(":")[1]

        # Modify the asm code before preparing for the next iteration.
        asm_code[f"{bank}/{offset}/"] = f"ld (hl),${frame_array[i]}"
        code += asm_code[f"{bank}/{offset}/"] + "\n" + ("dec l\n" if i == 0 else "")