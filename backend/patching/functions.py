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
        if patch_data["romhack_version"] in MOREDUNGEONS_VERSIONS:
            shuffle_keydrops(patch_data, parsed_sym, asm_code)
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

        if patch_data["romhack_version"] in ["1.0_1.1", "1.0_2"]:
            if patch_data["shuffle_minigames_that_use_RNG"]:
                fill_older_rupee_minigame_loc(parsed_sym, asm_code)
                
        if has_fullgame_build():
            fill_burried_heart_loc(parsed_sym, asm_code)
            fill_bottle_loc(parsed_sym, asm_code)
            fill_tradebottle_loc(parsed_sym, asm_code)
            fill_hideandseek_loc(parsed_sym, asm_code)
            fill_diving_locs(parsed_sym, asm_code)
            change_lila_tradeitem(parsed_sym, asm_code)
            fill_red_goron_loc(parsed_sym, asm_code)
            fill_red_hardhat_worker_loc(parsed_sym, asm_code)
            fill_graveyard_grandma_loc(parsed_sym, asm_code)
            fill_graveyard_buriedKey_loc(parsed_sym, asm_code)
            fill_graveyard_old_man(parsed_sym, asm_code)
            fill_mother_plume_loc(parsed_sym, asm_code)
            fill_watchman_loc(parsed_sym, asm_code)
            fill_singer_loc(parsed_sym, asm_code)
            fill_graveyard_dive_loc(parsed_sym, asm_code)
            fill_rupee_minigame_loc(parsed_sym, asm_code, patch_data["shuffle_minigames_that_use_RNG"])
            change_subscreen(parsed_sym, asm_code)
            if patch_data["romhack_version"] == "dev":
                fill_d8_torches_loc(parsed_sym, asm_code)

        # Make the seed shooter give a pair of ember seeds.
        extraItemsToAddTableAddr = parsed_sym.find("label", "giveTreasure_body@extraItemsToAddTable")[0]
        rom.write_byte(extraItemsToAddTableAddr.address_in_rom(), 0x0f)
        rom.write_byte(extraItemsToAddTableAddr.address_in_rom() + 2, 0x99) # 99 ember seeds just to he safe.

def fill_d8_torches_loc(parsed_sym: sym, asm_code: dict):
    # Make lighting the torches in sleepless tower give the user a normal gift.
    apply_asm_code(parsed_sym, asm_code, "moonTorches@sablier", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "ld bc,locations.hourglassGift\n"
        "call nz,giveTreasureAboveLink"
    ))

def fill_rupee_minigame_loc(parsed_sym: sym, asm_code: dict, shuffled_2_games: bool = False):
    fake_assembler = Z80Assembler([0], {}, bytes())

    # Make all treasure chests give seperate items.
    forainChestEmptyAddr = parsed_sym.find("label", "forainChest@empty")[0]
    bank, offset = forainChestEmptyAddr.__str__().split(":")
    fake_assembler.add_block(Z80Block("00/0000/", (
        "ld bc,$0000\n"
        "call $0001\n"
        "ld e,$00\n"
        "ld a,$02\n"
        "ld (de),a\n"
        "ret"
    )))
    fake_assembler.compile_all()
    asm_code[f"{bank}/{simple_hex(int(offset, 16) - len(fake_assembler.blocks[0].byte_array), 4)}/"] = f"ld bc,locations.rupeeMinigameV2ThirdChest\ncall giveSeperateItemsFromChests"
    globalFlagSetTable = "\ncall setGlobalFlag\n".join([("ld a,$" + simple_hex(i)) for i in range(0x67, 0x6a)])
    asm_code[f"{bank}//giveSeperateItemsFromChests"] = (
        "call forainChest@index\n"
        "and $02\n"
        "jr nz,@giveTreasure\n"
        "call forainChest@index\n"
        "and $01\n"
        "ld bc,locations.rupeeMinigameV2SecondChest\n"
        "jr nz,@giveTreasure\n"
        "ld bc,locations.rupeeMinigameV2FirstChest\n"
    "@giveTreasure:\n"
        "call giveTreasureAtLink\n"
        "ret"
    ) if shuffled_2_games else (
        "call giveTreasureAtLink\n"
        "ld a,$80\n"
        "ld ($c8ac),a\n"
        "ld ($caea),a\n"
        f"{globalFlagSetTable}\n"
        "call setGlobalFlag\n"
        "ret"
    )

    # Make the lynel minigame give link a normal item instead of a ring.
    mainEndingAddr = parsed_sym.find("label", "main@ending")[0]
    bank, offset = mainEndingAddr.__str__().split(":")
    asm_code[f"{bank}/{offset}/"] = (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "ld e,$71\n" # Interaction.var31
        "ld a,(de)\n"
        "or a\n"
        "jr z,@stage2\n"
        "cp $01\n"
        "jr nz,@stage1\n"
        "inc a\n"
        "ld (de),a\n"
        "ld e,$47\n"
        "ld a,$5a\n"
        "ld (de),a\n"
        "ret\n"
    "@stage1:\n"
        "ld e,$47\n" # Interaction.counter2
        "ld a,(de)\n"
        "dec a\n"
        "ld (de),a\n"
        "ret nz\n"
        "ld e,$71\n"
        "xor a\n"
        "ld (de),a\n"
    "@stage2:\n"
        "ld a,(wActiveRoom)\n"
        "cp $ee\n"
        "jr nz,@stage3\n"
        "ld a,(wBalladePacState)\n"
        "cp $02\n"
        "jr nz,@stage3\n"
        "call getThisRoomFlags\n"
        "bit 6,(hl)\n"
        "jr nz,@stage3\n"
        "call lynelGiveItem\n"
        "ld e,$71\n"
        "ld a,$01\n"
        "ld (de),a\n"
        "ret\n"
    "@stage3:\n"
        "ld e,$44\n"
        "ld a,$03\n"
        "ld (de),a\n"
        "ld a,(wBalladePacState)\n"
        "cp $02\n"
        "jr nz,@toBarker\n"
        "ld a,(wActiveRoom)\n"
        "cp $ee\n"
        "jr z,@toBarker\n"
        "ld a,$85\n"
        "ld (wWarpDestGroup),a\n"
        "ld a,$ee\n"
        "ld (wWarpDestRoom),a\n"
        "ld a,$77\n"
        "ld (wWarpDestPos),a\n"
        "xor a\n"
        "ld (wWarpTransition),a\n"
        "ld a,$03\n"
        "ld (wWarpTransition2),a\n"
        "ld a,SND_ENTERCAVE\n"
        "jp playSound\n"
    "@toBarker:\n"
        "ld a,$81\n"
        "ld (wWarpDestGroup),a\n"
        "ld a,$ac\n"
        "ld (wWarpDestRoom),a\n"
        "ld a,$27\n"
        "ld (wWarpDestPos),a\n"
        "xor a\n"
        "ld (wWarpTransition),a\n"
        "ld a,$03\n"
        "ld (wWarpTransition2),a\n"
        "ret"
    )
    asm_code[f"{bank}//lynelGiveItem"] = (
        "call getThisRoomFlags\n"
        "set 6,(hl)\n"
        "ld bc,locations.rupeeMinigameV2Lynels\n"
        "call createTreasure\n"
        "ret nz\n"
        "push de\n"
        "ld de,w1Link.yh\n"
        "call objectCopyPosition_rawAddress\n"
        "pop de\n"
        "xor a\n"
        "ret"
    )
    if shuffled_2_games:
        # Make the mamono minigame give link a normal treasure.
        mainDefeatedAddr = parsed_sym.find("label", "main@defeated")[0]
        bank, offset = mainDefeatedAddr.__str__().split(":")
        asm_code[f"{bank}/{offset}/"] = (
            "ld a,(wBalladeMamonoTmp)\n"
            "ld hl,wBalladeMamonoXp\n"
            "add a,(hl)\n"
            "ld (hl),a\n"
            "call main@checkLevelUp\n"
            "ld hl,wBalladeMamonoLeft\n"
            "dec (hl)\n"
            "ret nz\n"
            "ld a,$02\n"
            "ld (wBalladeMamonoState),a\n"
            "ld a,SND_SOLVEPUZZLE\n"
            "call playSound\n"
            "ld a,(wBalladeCreuseLevel)\n"
            "or a\n"
            "ld bc,$5a48\n"
            "jp z,showText\n"
            "ld a,(wBalladeMamonoHurt)\n"
            "or a\n"
            "ld bc,$5b3e\n"
            "jp nz,@giveItem\n"
            "ld a,$68\n" # GLOBALFLAG_BALLADE_FORAIN_MAMONO
            "call checkGlobalFlag\n"
            "jr nz,@onlyOne\n"
            "ld a,$68\n"
            "call setGlobalFlag\n"
            "ld bc,$5c32\n"
            "jp @giveItem\n"
        "@onlyOne:\n"
            "ld bc,$5b3f\n"
            "jp showText\n"
        "@giveItem:\n"
            "call showText\n"
            "call getThisRoomFlags\n"
            "set 6,(hl)\n"
            "ld bc,locations.rupeeMinigameV2Mamono\n"
            "jp mamonoGiveItem"
        )
        asm_code[f"{bank}//mamonoGiveItem"] = (
            "call createTreasure\n"
            "ret nz\n"
            "ld a,$10\n"
            "ld ($c8ea),a\n"
            "ld ($c808),a\n"
            "ld de,w1Link.yh\n"
            "jp objectCopyPosition_rawAddress"
        )

        # Make the rupee dig minigame give link a normal item.
        mainMineWinAddr = parsed_sym.find("label", "main@mineWin")[0]
        bank, offset = mainMineWinAddr.__str__().split(":")
        asm_code[f"{bank}/{offset}/"] = (
            "ld a,$02\n"
            "ld (wBalladeMamonoState),a\n"
            "ld a,SND_SOLVEPUZZLE\n"
            "call playSound\n"
            "ld bc,$5a48\n"
            "ld a,(wBalladeCreuseLevel)\n"
            "or a\n"
            "jr z,@giveItem\n"
            "ld a,$67\n" # GLOBALFLAG_BALLADE_FORAIN_CREUSE (Hey, it's the 67 meme)
            "call checkGlobalFlag\n"
            "jr nz,@giveItem\n"
            "ld a,$67\n"
            "call setGlobalFlag\n"
            "ld bc,$5c31\n"
        "@giveItem:\n"
            "call showText\n"
            "jp rupeeDigGiveitem"
        )
        asm_code[f"{bank}//rupeeDigGiveitem"] = (
            "ld a,$40\n"
            "ld ($c808),a\n"
            "ld bc,locations.rupeeMinigameV2Dig\n"
            "jp mamonoGiveItem"
        )

def fill_older_rupee_minigame_loc(parsed_sym: sym, asm_code: dict):
    # Make the npc give link a normal treasure after the minigame is played.
    fake_assembler = Z80Assembler([0], {}, bytes())
    fake_assembler.add_block(Z80Block("00/0000/", (
        "ld bc,$0002\n"
        "call $0000\n"
        "ret nz\n"
        "ld de,$00\n"
        "jp $0001"
    )))
    fake_assembler.compile_all()
    mainBoomAddr = parsed_sym.find("label", "main@boom")[0]
    bank, offset = mainBoomAddr.__str__().split(":")
    asm_code[f"{bank}/{simple_hex(int(offset, 16) - len(fake_assembler.blocks[0].byte_array), 4)}/"] = "ld bc,locations.rupeeMinigame"

def fill_singer_loc(parsed_sym: sym, asm_code: dict):
    # Make the lady give link a normal treasure + fix some weird bugs with warping and room 129 changing to the singer's house.
    apply_asm_code(parsed_sym, asm_code, "singer@idle", (
        "call getThisRoomFlags\n"
        "bit 2,a\n"
        "jr z,@asleep\n"
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "call getThisRoomFlags\n"
        "bit 1,a\n"
        "ld bc,$5ac9\n"
        "ld a,$02\n"
        "jp nz,npcSay\n"
        "ld bc,$5ac8\n"
        "ld a,$03\n"
        "jp npcSay\n"

    "@asleep:\n"
        "ld a,(wLinkPlayingInstrument)\n"
        "or a\n"
        "jr z,@singerTalk\n"
        "ld bc,$2828\n"
        "call objectCheckLinkWithinDistance\n"
        "jr nc,@singerTalk\n"
        "call getThisRoomFlags\n"
        "set 2,(hl)\n"
        "ld a,SND_SOLVEPUZZLE\n"
        "jp playSound\n"
    "@singerTalk:\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "ld bc,$5ac7\n"
        "ld a,$02\n"
        "jp npcSay\n"

    "@gift:\n"
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "call getThisRoomFlags\n"
        "set 1,(hl)\n"
        "ld bc,locations.singerGift\n"
        "call giveTreasureAtLink\n"
        "xor a\n"
        "ld (wDisabledObjects),a\n"
        "ld e,$44\n"
        "inc a\n"
        "ld (de),a\n"
        "ret"
    ))

def fill_watchman_loc(parsed_sym: sym, asm_code: dict):
    # Make the watchman check an item flag instead of the seed shooter and seeds.
    apply_asm_code(parsed_sym, asm_code, "watchman@idle", (
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "jr z,@first\n"
        "ld bc,$5ac0\n"
        "ld a,$02\n"
        "jp npcSay\n"
    "@first:\n"
        "ld bc,$5abf\n"
        "ld a,$03\n"
        "jp npcSay"
    ))

    # And then make him give link a treasure.
    apply_asm_code(parsed_sym, asm_code, "watchman@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "ld bc,locations.watchmanGift\n"
        "call giveTreasureAtLink\n"
        "xor a\n"
        "ld (wDisabledObjects),a\n"
        "ld e,$44\n"
        "inc a\n"
        "ld (de),a\n"
        "ret"
    ))

def change_subscreen(parsed_sym: sym, asm_code: dict):
    apply_asm_code(parsed_sym, asm_code, "subscreen1TreasureData", (
        "; Row 1\n"
		"db TREASURE_FLIPPERS,			$01, $00\n"
		"db TREASURE_MERMAID_SUIT,		$01, $00\n"
		"db TREASURE_POTION,			$04, $01\n"
		"db TREASURE_41_02,			$07, $02\n"
		"db TREASURE_EMPTY_BOTTLE,		$0a, $03\n"
		"db TREASURE_FAIRY_POWDER,		$0a, $03\n"
		"db TREASURE_ZORA_SCALE,			$0a, $03\n"
		"db TREASURE_TOKAY_EYEBALL,		$0a, $03\n"
		"db TREASURE_MAKU_SEED,			$0a, $03\n"
		"db TREASURE_GASHA_SEED,			$0d, $04\n"

		"; Row 2\n"
		"db TREASURE_GRAVEYARD_KEY,		$31, $05\n"
		"db TREASURE_CHEVAL_ROPE,		$34, $06\n"
		"db TREASURE_RICKY_GLOVES,		$34, $06\n"
		"db TREASURE_41_01,		$34, $06\n"
		"db TREASURE_MEMBERS_CARD,		$34, $06\n"
		"db TREASURE_41_00,		$37, $07\n"
		"db TREASURE_TUNI_NUT,			$37, $07\n"
		"db TREASURE_BOMB_FLOWER,		$27, $07\n"
		"db TREASURE_BOMB_FLOWER_LOWER_HALF,	$47, $07\n"
		"db TREASURE_CROWN_KEY,			$37, $07\n"
		"db TREASURE_BROTHER_EMBLEM,		$3a, $08\n"
		"db TREASURE_SLATE,			$3d, $09\n"

		"; Row 3\n"
		"db TREASURE_LAVA_JUICE,			$61, $0a\n"
		"db TREASURE_GORON_LETTER,		$61, $0a\n"
		"db TREASURE_MERMAID_KEY,		$61, $0a\n"
		"db TREASURE_ROCK_BRISKET,		$64, $0b\n"
		"db TREASURE_GORON_VASE,			$64, $0b\n"
		"db TREASURE_GORONADE,			$64, $0b\n"
		"db TREASURE_OLD_MERMAID_KEY,		$64, $0b\n"
		"db TREASURE_LIBRARY_KEY,		$67, $0c\n"
		"db TREASURE_BOOK_OF_SEALS,		$6a, $0d\n"
		"db TREASURE_RING,			$6d, $0e\n"
		"db $00"
    ))

def fill_bottle_loc(parsed_sym: sym, asm_code: dict):
    # Ensure that the bottle always stays on shore.
    apply_asm_code(parsed_sym, asm_code, "bottle", (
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
    ))

def fill_tradebottle_loc(parsed_sym: sym, asm_code: dict):
    new_tradeitem_label = 'TREASURE_41_01'
    if new_tradeitem_label not in DEFINES:
        DEFINES[new_tradeitem_label] = "$00"
    code_stuff = []

    # Redirect gspard's idle call to my custom function.
    gaspardAddr = parsed_sym.find("label", "gaspard")[0]
    bank = gaspardAddr.__str__().split(":")[0]
    code_stuff.append(["gaspard", (
        "ld e,$44\n"
        "ld a,(de)\n"
        "rst 00\n"
        "dw npcInit\n"
        "dw gaspardIdleCustomFunction\n"
        "dw npcWaitText\n"
        "dw gaspard@gift"
    )])

    # Change gaspard's code to only require the new tradeitem treasure instead of the normal tradeitem treasure.
    asm_code[f"{bank}//gaspardIdleCustomFunction"] = (
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "ld bc,$5a73\n"
        "jr nz,@say\n"
        f"ld a,{new_tradeitem_label}\n"
        "call checkTreasureObtained\n"
        "ld bc,$5a71\n"
        "jr nc,@say\n"
        "ld a,$03\n"
        "ld bc,$5a72\n"
        "jp npcSay\n"
    "@say:\n"
        "ld a,$02\n"
        "jp npcSay"
    )

    # Make gaspard give a new treasure.
    code_stuff.append(["gaspard@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        f"ld a,{new_tradeitem_label}\n"
        "call loseTreasure\n"
        "ld bc,locations.bottleTrade"
    )])

    # Apply code
    apply_all_asm_codes(parsed_sym, asm_code, code_stuff)

def fill_hideandseek_loc(parsed_sym: sym, asm_code: dict):
    apply_asm_code(parsed_sym, asm_code, "twins@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "call getThisRoomFlags\n"
        "set 5,(hl)\n"
        "ld bc,locations.twinsMinigame\n"
        "call giveTreasureAtLink\n"
        # TODO: Figure out ring implementation. For now, have the twins give link a normal treasure.
        "xor a\n"
        "ld (wDisabledObjects),a\n"
        "ld e,$44\n"
        "inc a\n"
        "ld (de),a\n"
        "ret"
    ))

def fill_red_goron_loc(parsed_sym: sym, asm_code: dict):
    new_tradeitem_label = 'TREASURE_41_02'
    if new_tradeitem_label not in DEFINES:
        DEFINES[new_tradeitem_label] = "$00"
    code_stuff = []

    # Force the red goron to check for a roomflag and new treasure instead of the power bracelet and tradeitem.
    code_stuff.append(["brasia@idle", (
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "ld bc,$5a83\n"
        "jr nz,@say\n"
        f"ld a,{new_tradeitem_label}\n"
        "call checkTreasureObtained\n"
        "ld bc,$5a81\n"
        "jr nc,@say\n"
        "ld a,$03\n"
        "ld bc,$5a82\n"
        "jp npcSay\n"
    "@say:\n"
        "ld a,$02\n"
        "jp npcSay"
    )])

    # Make the red goron give the user a normal treasure.
    code_stuff.append(["brasia@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        f"ld a,{new_tradeitem_label}\n"
        "call loseTreasure\n"
        "ld bc,locations.brasiaGift"
    )])

    # Apply code
    apply_all_asm_codes(parsed_sym, asm_code, code_stuff)

def fill_red_hardhat_worker_loc(parsed_sym: sym, asm_code: dict):
    code_suff = []

    # Ensure that pinceau (in a dream) checks for an item roomflag and not tradeitem stats to prevent him from doing the same item give action again.
    code_suff.append(["dreamPainter@idle", (
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "call getThisRoomFlags\n"
        "and $20\n"
        "ld bc,$5a87\n"
        "jr nz,@say\n"
        "ld a,($c819)\n"
        "and PAINT_ALL\n"
        "cp PAINT_ALL\n"
        "ld bc,$5b6a\n"
        "jr nz,@say\n"
        "ld a,$03\n"
        "ld bc,$5a86\n"
        "jp npcSay\n"
    "@say:\n"
        "ld a,$02\n"
        "jp npcSay"
    )])

    # Same thing for the one in the real world.
    code_suff.append(["painter@idle", (
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "ld a,(wEssencesObtained)\n"
        "and $08\n" # The user would be in go mode anyway, so there's no point of coming back to this guy if he's filled with an item that didn't help them progress further.
        "ld bc,$5a85\n"
        "jr nz,@say\n"
        "ld a,($c719)\n"
        "and $20\n"
        "ld bc,$5b70\n"
        "jr nz,@say\n"
        "ld a,($c819)\n"
        "and PAINT_ALL\n"
        "ld bc,$5a84\n"
        "jr z,@say\n"
        "cp PAINT_ALL\n"
        "ld bc,$5b69\n"
        "jr z,@say\n"
        "ld bc,$5b66\n"
        "bit 1,a\n"
        "jr z,@say\n"
        "inc c\n"
        "bit 2,a\n"
        "jr z,@say\n"
        "inc c\n"
    "@say:\n"
        "ld a,$02\n"
        "jp npcSay"
    )])

    # Have pinceau give link a normal treasure.
    code_suff.append(["dreamPainter@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "ld bc,locations.dreamPainterGift"
    )])

    # Append code
    apply_all_asm_codes(parsed_sym, asm_code, code_suff)

def fill_diving_locs(parsed_sym: sym, asm_code: dict):
    code_stuff = []

    # Have the surf instructor not check for anything.


    code_stuff.append(["surfInstructor@idle", (
        "call interactionAnimateAsNpc\n"
        "ld a,$61\n" # GLOBALFLAG_BALLADE_CONTRE
        "call checkGlobalFlag\n"
        "jr nz,@npcTalkStage1\n"
        "ld a,$62\n" # GLOBALFLAG_BALLADE_CONTRE_PRET
        "call checkGlobalFlag\n"
        "jr z,@npcTalkStage1\n"
        "ld a,(wScrollMode)\n"
        "and $01\n"
        "ret z\n"
        "ld a,$61\n"
        "call setGlobalFlag\n"
        "ld a,$91\n"
        "ld (wDisabledObjects),a\n"
        "ld a,SND_GETITEM\n"
        "call playSound\n"
        "ld bc,$5b34\n"
        "ld a,$02\n"
        "jp npcSay\n"
    "@npcTalkStage1:\n"
        "ld a,$65\n" # GLOBALFLAG_BALLADE_SYNCOPE
        "call checkGlobalFlag\n"
        "jr z,@noSyncope\n"
        "ld a,(wScrollMode)\n"
        "and $01\n"
        "ret z\n"
        "ld a,$65\n" # GLOBALFLAG_BALLADE_SYNCOPE
        "call unsetGlobalFlag\n"
        "ld a,$91\n"
        "ld (wDisabledObjects),a\n"
        "ld bc,$5be6\n"
        "ld a,$02\n"
        "jp npcSay\n"
    "@noSyncope:\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "ld a,$5a\n" # GLOBALFLAG_BALLADE_SURF
        "call checkGlobalFlag\n"
        "jr nz,@offer\n"
        "ld bc,$5adf\n"
        "ld a,$03\n"
        "jp npcSay\n"

    "@offer:\n"
        "ld bc,$5ae1\n"
        "ld a,($cad6)\n"
        "and $20\n"
        "jr z,@prepNpcTalkStage2\n"
        "ld c,$e6\n"
        "jr @npcTalkStage2\n"
    "@prepNpcTalkStage2:\n"
        "ld a,($cad2)\n"
        "and $20\n"
        "jr nz,@npcTalkStage2\n"
        "ld bc,$5be5\n"
    "@npcTalkStage2:\n"
        "ld a,$04\n"
        "jp npcSay"
    )])

    # Modify fosse frames to my new one.
    code_stuff.append(["fosseAir@init", (
        "call interactionIncState\n"
        "ld l,$46\n" # Interaction.counter1
        "ld (hl),FOSSE_FRAMES"
    )])

    # Have the max depth function check for flippers instead to prevent link from dying.
    code_stuff.append(["fosseMaxDepth", (
        "ld a,TREASURE_FLIPPERS\n"
	    "call checkTreasureObtained\n"
        "ret nc\n"
        "ld a,$ff\n"
        "ret"
    )])

    # Modify the fosse timer in the breathe section of fosseAir.
    fosseAirBreatheAddr = parsed_sym.find("label", "fosseAir@breathe")[0]
    bank, offset = fosseAirBreatheAddr.__str__().split(":")
    fake_assembler = Z80Assembler([0], {}, bytes())
    fake_assembler.add_block(Z80Block("00/0000/", (
        "ld a,($0000)\n"
        "or a\n"
        "ret nz\n"
        "ld a,($0001)\n"
        "and $81\n"
        "ret nz\n"
        "ld a,($0002)\n"
        "cp $00\n"
        "jr nz,@stuff1\n"
        "ld a,($0003)\n"
        "cp $0c\n"
        "jr nc,@stuff1\n"
        "ld a,($0004)\n"
        "and $01\n"
        "jr nz,@stuff2\n"
        "ld a,$0c\n"
        "ld ($0005),a\n"
        "jr @stuff1\n"
    "@stuff2:\n"
        "call $0006\n"
        "jp $0007\n"
    "@stuff1:\n"
        "call $0008\n"
        "ret nz"
    )))
    fake_assembler.compile_all()
    asm_code[f"{bank}/{simple_hex(int(offset, 16) + len(fake_assembler.blocks[0].byte_array), 4)}/"] = "ld (hl),FOSSE_FRAMES"

    # Make mutiple standing fosse treasures random items.
    code_stuff.append(["fosseTreasure", (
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
    )])

    # Make the master sword interaction check for an item roomflag instead of sword level.
    code_stuff.append(["masterSword@init", (
        "call getThisRoomFlags\n"
        "and $20\n"
        "jp nz,interactionDelete"
    )])

    # Make adjustments to the master sword code to give a normal treasure instead.
    code_stuff.append(["masterSword@idle", (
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
    )])

    # Append code
    apply_all_asm_codes(parsed_sym, asm_code, code_stuff)

def change_lila_tradeitem(parsed_sym: sym, asm_code: dict):
    code_stuff = []
    new_tradeitem_label = "TREASURE_41_00"
    if new_tradeitem_label not in DEFINES:
        DEFINES[new_tradeitem_label] = "TREASURE_NONE"

    # Step 1, change the treasure to be our modified tradeitem.
    code_stuff.append(["lila@idle", (
        "ld a,(wEssencesObtained)\n"
        "and $02\n" # There's no point of a trade sequence if we already completed D2 while being able to dream without the Sir Cork.
        "jr nz,@beginTalking\n"
        "ld a,$59 ; GLOBALFLAG_BALLADE_LILA_ASLEEP\n"
        "call checkGlobalFlag\n"
        "jr z,@beginTalking\n"
        "call objectCreatePuff\n"
        "jp interactionDelete\n"
    "@beginTalking:\n"
        "call interactionAnimateAsNpc\n"
        "call npcCheckTalk\n"
        "ret z\n"
        "ld a,(wEssencesObtained)\n"
        "and $02\n"
        "ld bc,$5a6e\n"
        "jr nz,@say\n"
        "ld a,$59\n"
        "call checkGlobalFlag\n"
        "ld bc,$5a5c\n"
        "jr nz,@say\n"
        f"ld a,{new_tradeitem_label}\n"
        "call checkTreasureObtained\n"
        "jr nc,@sad\n"
        "ld a,$03\n"
        "ld bc,$5a5a\n"
        "jp npcSay\n"
    "@sad:\n"
        "ld bc,$5a59\n"
    "@say:\n"
        "ld a,$02\n"
        "jp npcSay"
    )])

    # Step 2, loose the modified tradeitem
    code_stuff.append(["lila@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        f"ld a,{new_tradeitem_label}\n"
        "call loseTreasure\n"
        "ld a,$59\n"
        "call setGlobalFlag\n"
        "ld a,$04\n"
        "ld bc,$5a5b\n"
        "jp npcSay"
    )])

    # Append code
    apply_all_asm_codes(parsed_sym, asm_code, code_stuff)

def fill_burried_heart_loc(parsed_sym: sym, asm_code: dict):
    burriedHeartAddr = parsed_sym.find("label", "buriedHeart@watch")[0]
    bank, offset = burriedHeartAddr.__str__().split(":")
    fake_assembler = Z80Assembler([0], {}, bytes())
    fake_assembler.add_block(Z80Block("00/0000/", (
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

def fill_graveyard_dive_loc(parsed_sym: sym, asm_code: dict):
    # Give a randomized item from the dive.
    mainSurfacedAddr = parsed_sym.find("label", "main@surfaced")[0]
    mainResetAddr = parsed_sym.find("label", "main@reset")[0]
    mainResetLowByte = simple_hex(value_to_byte_array(mainResetAddr.offset, 2)[0])
    apply_asm_code(parsed_sym, asm_code, "main@watching", (
        "cp $01\n"
        "ret nz\n"
        "ld a,(wLinkSwimmingState)\n"
        "rlca\n"
        f"jr nc,${simple_hex(value_to_byte_array(mainSurfacedAddr.offset, 2)[0])}\n"
        "ld a,(w1Link.yh)\n"
        "and $f0\n"
        "cp $60\n" # TRESOR_ROW (Y position)
        f"jr nz,${mainResetLowByte}\n"
        "ld a,(w1Link.xh)\n"
        "and $e0\n"
        "cp $40\n" # TRESOR_X
        f"jr nz,${mainResetLowByte}\n"

        # Remove requirement for the mermaid suit.
        "nop\n"
        "nop\n"
        "nop\n"

        "ld a,$78\n"
        "ld ($d007),a\n" # w1Link.counter2

        "ld h,d\n"
        "ld l,$46\n"
        "inc (hl)\n"
        "ld a,(hl)\n"
        "cp $3c\n"
        "ret c\n"
        "ld (hl),$00\n"
        "inc l\n"
        "inc (hl)\n"
        "ld a,(hl)\n"
        "cp $00\n" # Change the seconds to 0 to make things less confusing and because most people may prefer they fetch the item on instant dives (like seasons archipelago randomizer)
        "ret c\n"
        "ld l,$44\n"
        "ld (hl),$02\n"
        "call getThisRoomFlags\n"
        "set 6,(hl)\n"
        "ld a,$01\n"
        "ld ($d007),a\n"
        "ld a,SND_SOLVEPUZZLE\n"
        "call playSound\n"
        "ld bc,locations.graveyardDive\n"
        "call createTreasure\n"
        "ret nz\n"
        "ld de,w1Link.yh\n"
        "jp objectCopyPosition_rawAddress"
    ))

def fill_graveyard_grandma_loc(parsed_sym: sym, asm_code: dict):
    # Make the grandma give link a normal treasure
    apply_asm_code(parsed_sym, asm_code, "grandma@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "call getThisRoomFlags\n"
        "set 5,(hl) ; ROOMFLAG_ITEM\n"
        "ld bc,locations.grandmaAtGraveyard"
    ))

def fill_graveyard_old_man(parsed_sym, asm_code: dict):
    # Make the old man check an item flag instead of the shovel being obtained.
    apply_asm_code(parsed_sym, asm_code, "gravedigger@idle", (
        'call interactionAnimateAsNpc\n'
        'call npcCheckTalk\n'
        'ret z\n'
        'call getThisRoomFlags\n'
        'and $20\n'
        'ld bc,$5a93\n'
        'jr nz,@say\n'
        'ld a,$03\n'
        'ld bc,$5a92\n'
        'jp npcSay\n'
    '@say:\n'
        'ld a,$02\n'
        'jp npcSay'
    ))

    # And then have him give link a treasure.
    apply_asm_code(parsed_sym, asm_code, "gravedigger@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "ld bc,locations.graveyardOldManGift"
    ))

def fill_mother_plume_loc(parsed_sym, asm_code: dict):
    # Make mother plume check an item flag instead of the feather being obtained.
    apply_asm_code(parsed_sym, asm_code, "motherPlume@idle", (
        'call interactionAnimateAsNpc\n'
        'call npcCheckTalk\n'
        'ret z\n'
        'call getThisRoomFlags\n'
        'and $20\n'
        'ld bc,$5ab7\n'
        'ld a,$02\n'
        'jp nz,npcSay'
    ))

    # And then have her give link a treasure.
    apply_asm_code(parsed_sym, asm_code, "motherPlume@gift", (
        "ld a,(wTextIsActive)\n"
        "or a\n"
        "ret nz\n"
        "ld bc,locations.motherPlumeGift"
    ))

def fill_graveyard_buriedKey_loc(parsed_sym: sym, asm_code: dict):
    # Make the buried key behave like the buried heartpiece at mist island for the correct item text to show up (including sprite)
    apply_asm_code(parsed_sym, asm_code, "buriedKey", (
        "ld e,$44\n"
        "ld a,(de)\n"
        "or a\n"
        "jr nz,@watch\n"
        "call getThisRoomFlags\n"
        "bit 6,a\n"
        "jp nz,interactionDelete\n"
        "call interactionIncState\n"
        "call objectGetTileAtPosition\n"
        "ld e,$70 ; Interaction.var30\n"
        "ld (de),a\n"
        "ret\n"

    "@watch:\n"
        "call objectGetTileAtPosition\n"
        "ld b,a\n"
        "ld e,$70\n"
        "ld a,(de)\n"
        "cp b\n"
        "ret z\n"
        "call getThisRoomFlags\n"
        "set 6,(hl)\n"
        "ld a,SND_SOLVEPUZZLE\n"
        "call playSound\n"
        "ld bc,locations.graveyardBuriedKey\n"
        "call createTreasure\n"
        "jp nz,interactionDelete\n"
        "call objectCopyPosition\n"
        "jp interactionDelete\n"
    ))

def shuffle_boss_items(patch_data: dict, parsed_sym: sym, asm_code: dict):
    bossItemTable = []
    maxDungeons = 0
    for i in patch_data["locations"].keys():
        d = locations_data[i]
        if "dungeon" in d and maxDungeons < d["dungeon"]:
            if d["dungeon"] != 11:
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
    apply_asm_code(parsed_sym, asm_code, "spawnHeartContainer", "db asm15\ndw spawnBossItem")

def shuffle_keydrops(patch_data: dict, parsed_sym: sym, asm_code: dict):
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
            if "shortName" in d and d["shortName"] == f"d{i}SmallKeyDrop":
                bossItemTable[i] = f"dwbe locations.d{i}SmallKeyDrop"
                break
    asm_code["15//keyDropsTable"] = '\n'.join(bossItemTable)
    asm_code["15//dropCustomItem"] = (
        "push hl\n"
        "ld hl,keyDropsTable\n"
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
    apply_asm_code(parsed_sym, asm_code, "dropSmallKeyWhenNoEnemiesScript", (
        "db stopifitemflagset\n" # Stop if already got the key
        "db checknoenemies\n"
        "db asm15\n"
        "dw dropCustomItem\n"
        "db scriptend"
    ))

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
                if has_fullgame_build():
                    # Remove prompt for the photos hint.
                    apply_asm_code(parsed_sym, asm_code, "photosHint", "ret")
                    # Apply more functions for interaction deletion.
                    arr.extend(["praise", "dreamComment"])
                for s in arr: # Same thing with the praise block
                    apply_asm_code(parsed_sym, asm_code, s, "jp interactionDelete")

                label = "marineToBeContinuedScript@go"
                required_verses = 7 # TODO: Implement required verses for opening sleepless tower + beating the final boss to give a user an option to shorten their run.
                if not settings_copy["open_all_islands"]:
                    # Skips the text and sets some flags for jingle island ontop of the marin ending beach script.
                    apply_asm_code(parsed_sym, asm_code, label, (
                        "db orroomflag,$40\n"
                        "db setglobalflag,$50\n" # GLOBALFLAG_BALLADE_RAFT
                        "db setglobalflag,$51\n" # GLOBALFLAG_BALLADE_ISLAND2"
                        "db scriptend"
                    ))
                    if has_fullgame_build():
                        obj_modifier.modify_objects_in_room(0x1aa, [[0xf2, 0xeb, 0x12, 0x08, 0x08]])
                else:
                    # Skips all text
                    apply_asm_code(parsed_sym, asm_code, label, (
                        "db orroomflag,$40\n" # Still setting roomflag 40 anyway for tracking purposes and to ensure the cutscene won't trigger again.
                        "db scriptend"
                    ))

                    # Open up all islands when the open_all_islands setting is set or the starting island option isn't Mist Island (until I figure out a way to either randomize or plandomize the gameplay experience)
                    apply_asm_code(parsed_sym, asm_code, "marineBeachScript", "\n".join([f"db setglobalflag,$5{i}" for i in range(required_verses if has_fullgame_build() else 3)]) + "\ndb scriptend")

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

                if has_fullgame_build():
                    # D3-D7

                    # Sounds indicator to tell the user what dungeon they just finished. The starting number for this list is 3.
                    snds = ["SND_NONE", "SND_NONE", "SND_TUNE_OF_ECHOES", "MUS_BALLADE_TEMPETES", "SND_SOLVEPUZZLE_2"]

                    # Loop until all of the code is inserted into the appropriate places.
                    for i in range(3, required_verses + 1):
                        offsetAsInt += 6
                        asm_code[f"{bank}/{simple_hex(offsetAsInt, 4)}/"] = f"dw setEndFlagsD{i}"
                        asm_code[f"{bank}//setEndFlagsD{i}"] = (
                            (
                                f"db $0{ENDINGS_ENUM.index('END_SOUND')},{snds[i - 3]}\n" 
                                f"db $0{ENDINGS_ENUM.index('END_FLAG')},$5{i}\n"
                            ) if not settings_copy["open_all_islands"] or i == required_verses else "" # TODO: Verse requirements for sleepless tower entry.
                        ) + f"db $0{ENDINGS_ENUM.index('END_DONE')}"
                        if i == 3: # Special case for d3.
                            offsetAsInt += 6

                    if required_verses < 7:
                        code = ""
                        for i in range(required_verses, 8):
                            if i == 7:
                                code += f"db $0{ENDINGS_ENUM.index('END_SOUND')},{snds[i - 3]}\n"
                            code += f"db $0{ENDINGS_ENUM.index('END_FLAG')},$5{i}\n"
                        asm_code[f"{bank}//setEndFlagsD{required_verses}"] = code + f"db $0{ENDINGS_ENUM.index('END_DONE')}"

            else:
                # Cancels the d1 ending sequence.
                apply_asm_code(parsed_sym, asm_code, "marineToBeContinuedScript", "db scriptend")

            if patch_data["romhack_version"] not in ["0.3.1", "0.3"]: # Remove the jack dialog from the game.
                marineHumanScriptAddr = parsed_sym.find("label", "marineJackScript")[0]
                bank, offset = marineHumanScriptAddr.__str__().split(":")
                asm_code[f"{bank}/{simple_hex(int(offset, 16) + 1, 4)}/"] = "db scriptend"
    write_over_rombytes = patch_data["show_ballade_cutscenes"] or patch_data["open_all_islands"]
    obj_modifier.modify_objects_in_room(0x1aa, [[0xf1, 0x4f, 0x00]], write_over_rombytes, fit_over_asm_code=True, rom=rom_data if write_over_rombytes else None)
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

def check_test_mode(rom_data: RomData, asm_code: dict, parsed_sym: sym, patch_data: dict):
    if patch_data["test_mode"] and has_fullgame_build():
        change_link_spawn(patch_data, rom_data, asm_code, parsed_sym, 0x03, 0x9f, x_pos=0x40)
    else:
        island_info = ISLANDS[patch_data["starting_island"]]
        change_link_spawn(patch_data, rom_data, asm_code, parsed_sym, island_info["group"], island_info["room"], island_info["y_pos"], island_info["x_pos"])

def change_link_spawn(patch_data: dict, rom_data: RomData, asm_code: dict, parsed_sym: sym, group: int = 0x01, room: int = 0xaa, y_pos: int = 0x40, x_pos: int = 0x20):
    initialFileVariablesAddr = parsed_sym.find("label", "initialFileVariables")[0]
    steps = [group, room, y_pos + 0x08, x_pos + 0x08]
    x = x_pos >> 4
    for i in range(8, 12):
        print(i, simple_hex(steps[i - 8]))
        rom_data.write_byte(initialFileVariablesAddr.address_in_rom() + find_address_for_param_helper(i, -1, 2), steps[i - 8])
    add_warp_to_start(parsed_sym, asm_code, patch_data, group, room, y_pos + x)

def add_warp_to_start(parsed_sym: sym, asm_code: dict, patch_data: dict, warp_group: int = 0x01, warp_room: int = 0xaa, warp_position: int = 0x42):
    if patch_data["vanilaize_rom"]:
        pass
    menuFadeAddr = parsed_sym.find("label", "menuStateFadeIntoMenu")[0]
    bank, offset = menuFadeAddr.__str__().split(":")
    offsetAsInt = int(f"0x{offset}", 0)
    asm_code[f"{bank}/{simple_hex(offsetAsInt + 26, 4)}/"] = "call checkWarpToStart"
    asm_code[f"{bank}//checkWarpToStart"] = (
        "ld a,(wKeysPressed)\n"
        "and BTN_B | BTN_A\n"
        "cp BTN_B | BTN_A\n"
        "jr nz,@done\n"
        
        f"ld a,${simple_hex(warp_group)}\n"
        "set 7,a\n"
        "ld (wWarpDestGroup),a\n"
        f"ld a,${simple_hex(warp_room)}        ; room ID\n"
        "ld (wWarpDestRoom),a\n"
        f"ld a,${simple_hex(warp_position)}         ; Position in a room\n"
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