import json

from .data.constants import *
from .patching.helpers import *
starting_island_options = {i: i for i in ISLANDS.keys()}
starting_island_options["random"] = ["Au hasard", "Random"]

SETTINGS = {
    1: {
        "romhack_version": {
            "default": "1.0.3",
            "description": ["Version du romhack « Gulls of Life » utilisée lors de la randomisation du jeu. Veuillez noter que les corrections de bugs seront intégrées le cas échéant ; la version du romhack n'est donc peut-être pas tout à fait originale, mais elle s'en rapproche suffisamment.", "Version of the gulls of life romhack used during game randomization. Please keep in mind that bugfixes will be included if there are any, so the romhack version may not be completely original, but close enough."],
            "options": {
                2: {
                    "1.0.3": ["v1.0.3 (Dernière)", "v1.0.3 (Latest)"],
                    "1.0.2": "v1.0.2",
                    "1.0.1": "v1.0.1",
                    "1.0.0": "v1.0.0",
                    "1.0_1.1": "v1.0/1.1",
                    "1.0_1": "v1.0/1",
                },
                3: {
                    "1.0_2": "v1.0/2",
                    "0.3.1": "v0.3.1",
                    "0.3": "v0.3",
                    "0.2": "v0.2",
                    "0.1": ["v0.1 (Tout le texte est en français)", "v0.1 (All text is in french)"]
                },
                4: {
                    "dev_a94368d": ["Version de développement (commit a94368d)", "Dev Build (Commit a94368d)"],
                    "dev_695128f": ["Version de développement (commit 695128f)", "Dev Build (Commit 695128f)"],
                    "prototype": ["Version prototype", "Prototype Build"]
                }
            },
            "fr": "Version Romhack"
        },
        "dream_timer": {
            "default": 7,
            "min": 6,
            "not_compatiable_romhack_builds": ["0.2", "0.1"],
            "max": 1092, # Crazy number for a time, but unless you really take a long time exploring a dream, don't use this.
            "description": ["Une fois configuré, ce paramètre modifiera la durée pendant laquelle vous pourrez rêver dans le jeu. Ce compte à rebours est calculé en ajoutant 60 images un nombre défini de fois, tel que configuré ici. Par défaut, cette valeur est fixée à 7 pour une expérience normale. N'hésitez pas à la modifier à votre guise.", "When configured, this will change how long you can dream for in the game. This timer is calculated by adding 60 frames a set number of times configured here. By default, this will stay at 7 for the normal experience. Feel free to change it as long as you like."],
        },
        "test_mode": {
            "default": False,
            "compatiable_romhack_builds": MOREDUNGEONS_VERSIONS,
            "description": ["Lorsque cette option est activée, vous apparaissez dans une pièce où s'affiche d'abord la fenêtre de sélection de la langue (comme si vous débarquiez sur la plage avec les cinématiques activées), puis s'affichent ensuite plusieurs options de débogage. Vous pouvez utiliser ces options pour accéder à certains endroits du jeu et tester chacun de ces segments avec les objets qui vous sont normalement fournis. Notez toutefois que cette option ne sera pas autorisée lors des courses « randomizer », car cela est considéré comme de la triche, et la triche n'est généralement pas autorisée lors de ces courses, sauf exception.", "When enabled, you will spawn in a room where you are then greeted with the language chooser textbox (same thing as if you would land on the beach with cutscenes turned on) and then be greeted with a bunch of debug options afterward. You can use those options to go into certain places of the game and test out each of those segments in the game with the items you are normally given. Do note that this option will not be allowed during randomizer races as that's considered cheating your way through, and cheating typically isn't allowed during randomizer races unless there's an exception."],
            "fr": "Mode test"
        },
        "vanilaize_rom": {
            "default": False,
            "description": ["Lorsque cette option est activée, toutes les corrections de bugs identifiées pour la version romhack seront supprimées, y compris le « warp to start » ! Assurez-vous d'être certain de votre choix avant de sélectionner cette option, car vous risquez davantage de vous retrouver bloqué définitivement dans le jeu si vous choisissez ce paramètre.", "When enabled, any bugfixes found for the romhack version will be removed, including warp to start! please be certain before selecting this option as you'll have more chance of being softlocked into the game entirely if you select this setting."],
            "fr": "ROM Vanilaize"
        },
        "disable_dream_timer": {
            "default": False,
            "not_compatiable_romhack_builds": ["0.2", "0.1"],
            "fr": "Désactiver Dream Timer",
            "description": ["Lorsque cette option est activée, deux octets seront mis à 0, ce qui empêchera l'affichage du chronomètre sur le HUD et rendra ainsi ce dernier totalement inactif pendant le rêve. Si vous souhaitez explorer le rêve sans que le jeu ne subisse de ralentissements, utilisez plutôt cette fonctionnalité.", "When enabled, 2 bytes will be set to 0 which will prevent the timer from being shown on the HUD, thus causing the timer to not have any effect at all during the dream. If you want to explore the dream while not lagging out the game, use this feature instead."]
        },
        "remove_cinematic_intro_sequence": {
            "default": False,
            "description": ["Lorsque cette option est activée, la séquence cinématique d'introduction sera supprimée de l'écran de titre. Une fois supprimée, seul l'écran de démarrage s'affichera.", "When enabled, the intro cinematic sequence will be removed from the titlescreen. When removed, only the start screen will be displayed."],
            "fr": "Supprimer la séquence d'introduction cinématique"
        },
        "show_ballade_cutscenes": {
            "default": False,
            "description": ["Lorsque cette fonctionnalité est activée, vous découvrirez des cinématiques mettant en scène Marin la mouette et d'autres personnages au sein de l'objet d'interaction « Ballade ». Par défaut, cette fonctionnalité est désactivée, car son implémentation dans un contexte aléatoire n'a pas de sens. N'activez cette fonctionnalité que si c'est la première fois que vous jouez à « Gulls of Life ».", "When enabled, you will be greeted with cutscenes from marin the seagull and others within the ballade interaction object. By default, this feature is disabled because it dosen't make sense to have that implemented in rando context. Only enable this feature if this is your first time playing gulls of life."],
            "fr": "Afficher les cinématiques de Ballade"
        },
        "HUD_at_the_bottom": {
            "default": False,
            "compatiable_romhack_builds": FULLGAME_VERSIONS,
            "description": ["Lorsque cette option est activée, le HUD sera déplacé vers le bas, comme dans *Link's Awakening*. Selon la version que vous choisissez, l'activation de cette option peut entraîner des bugs ; veuillez donc bien y réfléchir avant de l'activer.", "When enabled, the HUD will be moved to the bottom, just like in Link's Awakening. Depending on the version you choose, there may be bugs present when enabling this, so please consider carefully."],
            "fr": "HUD en bas de page"
        }
    },
    0: {
        "starting_sword_level": {
            "default": 0x00,
            "options": {
                0x00: ["Niveau 1", "Level 1"],
                0x01: ["Niveau 2", "Level 2"]
            },
            "description": ["When Changed, this will tell the game which sword level to give you when you first get the sword. The L3 sword is only exclusive later on in the run."],
            "fr": "Niveau de départ de l'épée"
        },
        "logic": {
            "default": "casual",
            "options": {
                "none": ["Aucune logique", "No Logic"],
                "casual": ["Logique de base", "Basic Logic"],
                "medium_logic": ["Logique moyenne", "Medium Logic"]
            },
            "description": ["À utiliser lorsque vous vous déplacez d'un endroit à l'autre dans le jeu.\n\nAucune logique : aucun « softlock » n'est pris en compte lors de la génération aléatoire d'une partie.\n\nLogique de base : vous êtes censé connaître l'itinéraire que vous avez emprunté spontanément lors de votre précédente partie du romhack. Aucune astuce n'est requise.\n\nLogique moyenne : vous êtes censé connaître le fonctionnement du moteur Oracle, ce qui implique de connaître les astuces du jeu. Aucun bug n'est requis.", "Used when shuffling around locations in the game.\n\nNo Logic: no softlocks are put into mind when randomizing a game.\n\nBasic Logic: You are expected to know the route you took casually in the romhack before. No tricks will be required.\n\nMedium Logic: You are expected to know how the oracles engine works, that means knowing tricks ingame. No glitches are required."],
            "fr": "Logique"
        },
        "shuffle_dungeons": {
            "default": False,
            "disabled": True,
            "compatiable_romhack_builds": MOREDUNGEONS_VERSIONS,
            "description": ["Modifie les portails d'une entrée de donjon pour qu'ils mènent à un autre donjon. Par exemple, l'extérieur du donjon d1 peut mener à l'intérieur du donjon d2, etc.", "Changes the warps of a dungeon entrance to lead to another dungeon. For example, outside d1 can lead to inside d2, or etc."],
            "fr": "Mélanger les donjons"
        },
        "shuffle_items": {
            "default": True,
            "description": ["Lorsque cette option est activée, tous les objets du jeu seront mélangés.", "When enabled, all ingame items will be shuffled around."],
            "fr": "Mélanger les objets"
        },
        "shuffle_minigames_that_use_RNG": {
            "default": False,
            "compatiable_romhack_builds": assign_objects(["1.0_1.1"], MOREDUNGEONS_VERSIONS),
            "description": ["Lorsque cette option est activée, tous les mini-jeux dont l'achèvement dépend d'un générateur aléatoire (RNG) devront être validés au cours de votre partie pour pouvoir progresser dans le jeu. Par défaut, cette option est désactivée afin d'éviter que vous ne restiez bloqué au cours de votre partie.", "When enabled, all minigames that rely on RNG to be completed will be required to be checked off during your run in order to get somewhere in the game. By default, this option is disabled to help prevent you from getting stuck in your run."],
            "fr": "Mini-jeux aléatoires utilisant un générateur de nombres aléatoires (RNG)"
        },
        "keysanity": {
            "default": False,
            "disabled": True,
            "description": ["Lorsque cette option est activée, les clés de boss et les petites clés seront mélangées en dehors des donjons.", "When enabled, boss and small keys will be shuffled outside dungeons."],
            "fr": "La clé de la santé mentale"
        },
        "shuffle_bosses": {
            "default": False,
            "disabled": True,
            "compatiable_romhack_builds": MOREDUNGEONS_VERSIONS,
            "description": ["Lorsque cette option est activée, tous les boss des donjons seront mélangés. Par exemple, la salle du boss d1 pourrait accueillir le boss d2, et ainsi de suite.", "When enabled, all dungeon bosses will be shuffled around. For example, the d1 boss room could have a d2 boss or etc."],
            "fr": "Mélanger les boss"
        },
        "shuffle_all": {
            "default": False,
            "description": ["Lorsque cette option est activée, absolument tout sera mélangé.", "When enabled, absolutely everything will be shuffled around."],
            "fr": "Tout mélanger"
        },
        "guarentee_sword": {
            "default": True,
            "description": ["Lorsque cette option est activée, un ouvrier portant un casque de chantier sur l'île de Mist aura toujours une épée sur lui, quelles que soient les conditions logiques.", "When enabled, a hardhat worker on mist island will always have a sword on him, no matter the logic conditions."],
            "fr": "Assurer une épée"
        },
        "open_all_islands": {
            "default": False,
            "fr": "Ouvrir toutes les îles",
            "compatiable_romhack_builds": MOREDUNGEONS_VERSIONS,
            "description": ["Lorsque cette option est activée, toutes les îles s'ouvrent dès le lancement du jeu, ce qui permet d'accéder librement au monde ouvert sans avoir à terminer les donjons dans l'ordre.", "When enabled, all islands will open up the second the game is started, allowing for open world access and not completing dungeons in order."]
        }
    },
    5: {
        "max_out_dream_timer": {
            "default": False,
            "not_compatiable_romhack_builds": ["0.2", "0.1"],
            "description": ["Permet de régler le « dream timer » au maximum en modifiant les 2 octets qui le contrôlent pour leur attribuer la valeur 0xff, au lieu de celle calculée à partir du réglage du « dream timer ». Ce réglage entraînera inévitablement des ralentissements dans votre jeu, que ce soit sur une Game Boy originale ou sur l'émulateur BGB ou tout autre émulateur similaire. Veuillez ne pas cocher cette option, sauf si vous souhaitez faire vos propres essais.", "Maxes out the dream timer by modifying 2 bytes responsible for the dream timer to be 0xff instead of what's calculated from the dream timer setting. This setting will absolutely lag your game on a real gameboy and on the bgb emulator or others similar to it. Please do not check this setting unless you want to experiment for yourself."]
        },
        "starting_island": { # TODO: Convert this option into an island map feature a user or the rando can change around.
            "default": list(ISLANDS.keys())[0],
            "options": starting_island_options,
            "compatiable_romhack_builds": MOREDUNGEONS_VERSIONS,
            "fr": "Île de départ",
            "disabled": True,
            "description": ["Une fois configuré, le lien vous mènera vers l'île de votre choix. L'option « Aléatoire » vous enverra sur une île choisie au hasard. Si vous sélectionnez une île autre que Mist Island, toutes les îles seront accessibles, transformant ainsi le jeu en monde ouvert (pour le moment, jusqu'à ce que le générateur aléatoire d'expérience de jeu soit ajouté).", "When configured, link will end up in an island of your choosing. the Random option will put you onto a random island. If any other island outside of Mist Island is selected, all islands will open up, making the game open world (for now until the gameplay experience randomizer is added)"]
        }
    }
}

CATS_BY_LANG = [
    ["Options logiques", "Logic Options"],
    ["Divers", "Misc"],
    ["Versions stables", "Stable Builds"],
    ["Versions bêta", "Beta Builds"],
    ["Versions pour développeurs", "Developer Builds"],
    ["Options expérimentales", "Experimental Options"]
]

def stringify_settings(lang_index):
    settings = {}
    for p in list(SETTINGS.keys()):
        m_settings = SETTINGS[p].copy()
        for p2 in list(SETTINGS[p].keys()):
            if "options" in SETTINGS[p][p2]:
                for p3 in list(SETTINGS[p][p2]["options"].keys()):
                    if isinstance(SETTINGS[p][p2]["options"][p3], dict):
                        m_settings[p2]["options"][CATS_BY_LANG[p3][lang_index]] = SETTINGS[p][p2]["options"][p3]
                        del m_settings[p2]["options"][p3]
        settings[CATS_BY_LANG[p][lang_index]] = m_settings
    return json.dumps(settings)