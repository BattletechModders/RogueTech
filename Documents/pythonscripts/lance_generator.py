import json, os

# writes standard dynamic lances for RT Core and Optionals
# run with python3 lance_generator.py
# adjust script, run script, inspect git diff for changes

CORE_LANCES   = "../../Core/RogueTechCore/Lances/"
MC_LANCES     = "../../Core/MissionControl/overrides/lances/"
ELITES_LANCES = "../../Optionals/RogueElites/Base/Lances/"
RISC_LANCES   = "../../Optionals/RISCtech/Base/lances/"
URBIE_LANCES  = "../../Optionals/Urbocalypse/Base/Lances/"

bracket_map = [
    [(0,2), (0,1), (0,1), (0,1)],
    [(0,2), (0,2), (0,1), (0,1)],
    [(1,2), (0,2), (0,2), (0,1)],
    [(1,2), (1,2), (0,2), (0,2)],
    [(1,3), (1,2), (0,2), (0,2)], #5
    [(2,3), (1,3), (1,2), (0,2)],
    [(2,4), (2,3), (1,3), (1,2)],
    [(3,4), (2,4), (1,3), (1,3)],
    [(3,5), (3,4), (2,4), (1,3)],
    [(4,5), (3,5), (2,4), (2,4)], #10
    [(4,6), (4,5), (3,5), (2,4)],
    [(5,6), (4,6), (3,5), (3,5)],
    [(5,7), (5,6), (4,6), (3,5)],
    [(6,7), (5,7), (4,6), (4,6)],
    [(6,8), (6,7), (5,7), (4,6)], #15
    [(7,8), (6,8), (5,7), (5,7)],
    [(7,9), (7,8), (6,8), (5,7)],
    [(7,9), (7,9), (6,8), (6,8)],
    [(8,9), (7,9), (7,9), (6,8)],
    [(8,9), (8,9), (7,9), (6,9)], #20
]

WEIGHTS = {"ass": "unit_assault", "hvy": "unit_heavy", "med": "unit_medium", "light": "unit_light"}

def weight_excludes(allowed):
    return [tag for name, tag in WEIGHTS.items() if name not in allowed.split("/")]

weight_map = [
    ["light","light","light","light"],
    ["med/light","light","light","light"],
    ["med/light","med/light","light","light"],
    ["med","med/light","med/light","light"],
    ["med","med","med/light","light"], #5
    ["med","med","med/light","med/light"], 
    ["hvy/med","med","med","med/light"],
    ["hvy/med","hvy/med","med","med/light"],
    ["hvy","hvy/med","med","med/light"],
    ["hvy","hvy","hvy/med","med/light"], #10
    ["hvy","hvy","hvy/med","hvy/med/light"],
    ["ass/hvy","hvy","hvy/med","hvy/med/light"],
    ["ass/hvy","ass/hvy","hvy","hvy/med/light"],
    ["ass/hvy","ass/hvy","hvy","hvy/med"],
    ["ass/hvy","ass/hvy","hvy","hvy/med"], #15
    ["ass","ass/hvy","ass/hvy","ass/hvy/med"],
    ["ass","ass/hvy","ass/hvy","ass/hvy/med"],
    ["ass","ass","ass/hvy","ass/hvy/med"],
    ["ass","ass","ass/hvy","ass/hvy/med"],
    ["ass","ass","ass/hvy","ass/hvy"] #20
]

convoy_excludes = [
    "unit_noconvoy",
    "unit_vtol",
    "unit_airship",
    "unit_hover",
    "unit_vbied",
    "unit_thumper",
    "unit_sniper",
    "unit_longtom",
    "unit_arrow"
]

mechconvoy_excludes = [
    "unit_urbie",
    "unit_noconvoy",
    "unit_thumper",
    "unit_sniper",
    "unit_longtom",
    "unit_arrow"
]

lance_tags = {
    "battle": ["lance_type_battle"],
    "cavalry": ["lance_type_cavalry"],
    "fire": ["lance_type_fire"],
    "recon": ["lance_type_recon"],
    "support": ["lance_type_support"],
    "convoy": [], # tagged on composition
    "solo": ["lance_type_solo"],
    "duel": ["lance_type_duel"],
    "turret": ["lance_type_turret"],
    "coupe": ["lance_type_coupe"],
    "special": ["lance_type_special"],
}

type_tags = {
    "mech":["lance_type_mech", "lance_type_notallvehicles"],
    "mixed": ["lance_type_mixed", "lance_type_notallvehicles"],
    "vehicle": ["lance_type_vehicle"],
    "allied": ["lance_type_convoy"],
    "opfor": ["lance_type_OpForConvoy"],
    "mechconvoy": ["lance_type_mechconvoy"],
    "standard": [],
    "artillery": ["lance_type_arty_turret"],
    "bug": ["lance_type_bug"],
}

# per slot include tags for theming
roles = {
    ("battle", ""): [["unit_lance_tank"]],
    ("cavalry", ""): [["unit_lance_vanguard"]] * 2,
    ("fire", ""): [["unit_lance_assassin"]] * 2,
    ("fire", "elite"): [["unit_elite"], ["unit_advanced"]],
    ("recon", ""): [["unit_predator"], [], [], ["unit_role_scout"]],
    ("recon", "hover"): [["unit_predator"]],
    ("support", ""): [["unit_lance_tank"], ["unit_lance_support"], ["unit_lance_support"]],
    ("support", "indirect"): [["unit_indirectFire"]] * 4,
    ("support", "command"): [["unit_lance_tank"], ["unit_indirectFire"], ["unit_indirectFire"], ["unit_command"]],
    ("support", "carrier"): [["unit_predator"], ["unit_carrier"], ["unit_carrier"]],
    ("solo", ""): [["unit_legendary"], ["unit_littlefriend"], ["unit_littlefriend"]],
    ("solo", "advanced"): [["unit_legendary"], ["unit_advanced"]],
    ("solo", "elite"): [["unit_elite"], ["unit_littlefriend"], ["unit_littlefriend"]],
    ("gladiator", ""): [["unit_legendary"]],
    ("coupe", ""): [["unit_elite"], ["unit_legendary"], ["unit_advanced"], ["unit_advanced"]],
    ("duel", ""): [["unit_legendary"]] * 2,
    ("duel", "advanced"): [["unit_advanced"]] * 2,
}

size_extras = ["small", "medium", "heavy", "assault"]

extra_tags = {
    "demolisher": "unit_demolisher",
    "urbie": "unit_urbie",
    "medium": "unit_medium",
    "heavy": "unit_heavy",
    "assault": "unit_assault",
    "vtol": "unit_vtol",
    "hover": "unit_hover",
    "primitive": "unit_primitive",
    "risc": "unit_risc",
}

hero_tags = ["unit_legendary", "unit_elite", "unit_advanced"]

no_faction_tags = ["unit_elite", "unit_risc", "unit_urbie", "unit_primitive", "unit_artilleryturret"]

special_categories = ["solo", "duel", "coupe", "gladiator"]

def get_slot_count(category, extra, diff):
    if extra == "small" or category == "solo":
        return 3
    if category == "duel":
        return 2
    if category == "gladiator" and diff < 10:
        return 3
    return 4

def get_unit_and_type(composition, index):
    if composition in ["vehicle", "allied", "opfor"]:
        return "unit_vehicle", "Vehicle"
    if composition == "mixed" and index in [1, 2]:
        return "unit_vehicle", "Vehicle"
    if composition == "artillery" and index in [0, 1]:
        return "unit_artilleryturret", "Turret"
    if composition in ["standard", "artillery"]:
        return "unit_turret", "Turret"
    if composition == "bug":
        return "unit_bug", "Mech"

    return "unit_mech", "Mech"

def has_extra_tag(extra, unit, diff, index):
    if extra in ["demolisher", "urbie", "medium", "heavy", "assault"]:
        return True
    if extra in ["vtol", "hover"]:
        return unit == "unit_vehicle"
    if extra == "primitive":
        return index in [0, 2] or (index == 1 and diff <= 6) or (index == 3 and diff <= 3)
    if extra == "risc":
        return index in [0, 1] or (index == 2 and diff > 10)
    return False

def get_role_tags(category, extra, diff, index, unit):
    table = roles.get((category, "" if extra in size_extras else extra), [])
    tags = list(table[index]) if index < len(table) else []
    if "unit_role_scout" in tags and (unit != "unit_mech" or diff >= 10):
        tags.remove("unit_role_scout") # only mech scouts, and few heavy ones
    return tags

def get_include_tags(category, composition, extra, diff, index, unit):
    include = ["{CUR_TEAM.faction}", unit]
    if composition == "allied":
        include.append("unit_vehicle_apc")
    if composition == "opfor":
        include.append("unit_convoy_cargo" if index in [0, 1] else "unit_convoy")
    if composition == "mechconvoy" and index == 3:
        include.append("unit_convoy_cargo")
    include += get_role_tags(category, extra, diff, index, unit)
    if has_extra_tag(extra, unit, diff, index):
        include.append(extra_tags[extra])

    if any(tag in no_faction_tags for tag in include):
        include.remove("{CUR_TEAM.faction}")
    return include

def get_exclude_tags(category, composition, extra, diff, index, unit, include):
    primitive = "unit_primitive" in include

    exclude = ["unit_killteam"]
    if composition not in ["allied", "opfor"] and "unit_command" not in include:
        exclude.append("unit_noncombatant")

    if not (primitive or extra == "demolisher" or composition == "bug"):
        start, end = bracket_map[diff-1][index]
        exclude += [f"unit_bracket_{i}" for i in range(10) if not start <= i <= end]

    if composition in ["allied", "opfor"]:
        exclude += convoy_excludes
    elif composition == "mechconvoy":
        exclude += mechconvoy_excludes
    elif composition == "bug":
        exclude += weight_excludes(weight_map[diff-1][index])

    if unit == "unit_turret" and diff < 5:
        exclude.append("unit_artilleryturret")

    if primitive:
        if diff < 3:
            exclude += weight_excludes("light")
        elif diff < 6:
            exclude += weight_excludes("med/light")
        elif diff < 9:
            exclude += weight_excludes("hvy/med")
        else:
            exclude += weight_excludes("ass/hvy/med")

    if extra == "indirect":
        if diff < 5:
            exclude += ["unit_sniper", "unit_arrow"]
        if diff < 10:
            exclude += ["unit_longtom", "unit_nuke"]

    if category == "duel":
        exclude.append("unit_nuke")

    if any(tag in include for tag in hero_tags) or (unit == "unit_mech" and diff < 3 and index in [0, 1]):
        exclude.append("unit_squad")

    # limit legendaries in the back slots at low diff
    if unit == "unit_mech" and category not in special_categories:
        if (diff < 6 and index > 0) or (diff < 12 and index > 1) or (diff < 16 and index > 2):
            exclude.append("unit_legendary")

    return exclude

def get_pilot_tags(category, composition, extra, diff, index, unit):
    pilot_diff = diff if extra == "urbie" else (diff + 1) // 2 # urbie lances use full diff pilots
    if category == "coupe" or extra == "elite":
        return [f"pilot_elite_d{pilot_diff}"]
    if extra == "risc":
        return [f"pilot_npc_d{pilot_diff}", "pilot_risc"]
    if unit == "unit_vehicle":
        return [f"pilot_npc_tanker_d{pilot_diff}", "{CUR_TEAM.faction}"]
    if unit in ["unit_turret", "unit_artilleryturret"]:
        return [f"pilot_turret_d{pilot_diff}"]
    if composition == "mechconvoy":
        return [f"pilot_npc_d{pilot_diff}", "pilot_npc_low"]
    pilot = [f"pilot_npc_d{pilot_diff}"] # mechs and bugs
    if index == 0:
        pilot.append("pilot_npc_high")
    return pilot

def tag_set(items, source):
    return {"items": items, "tagSetSourceFile": source}

def make_slot(unit_type="Mech", unit_id="Tagged", include=[], exclude=[], pilot=[]):
    return {
        "unitType": unit_type,
        "unitId": unit_id,
        "pilotId": "Tagged",
        "unitTagSet": tag_set(include, "Tags/UnitTags"),
        "excludedUnitTagSet": tag_set(exclude, "Tags/UnitTags"),
        "pilotTagSet": tag_set(pilot, "Tags/PilotTags"),
        "excludedPilotTagSet": tag_set([], "Tags/PilotTags"),
        "locked": False,
    }

def build_slot(category, composition, extra, diff, index):
    unit, unit_type = get_unit_and_type(composition, index)
    include = get_include_tags(category, composition, extra, diff, index, unit)
    exclude = get_exclude_tags(category, composition, extra, diff, index, unit, include)
    pilot = get_pilot_tags(category, composition, extra, diff, index, unit)
    return make_slot(unit_type, include=include, exclude=exclude, pilot=pilot)

def get_lance_tags(category, composition, extra, slots):
    if category == "gladiator":
        return ["lance_type_gladiator"]
    tags = ["lance_type_roguetech", "lance_type_dynamic"]
    if slots < 4:
        tags.append("lance_type_notfull")
    tags += lance_tags[category]
    if category not in ["duel", "coupe"]:
        tags += type_tags[composition]
    if composition == "vehicle" and extra == "vtol":
        tags.append("lance_type_vtol")
    if extra == "primitive":
        tags.append("lance_type_primitive")
    return tags

number = 0

def build_lances(category, composition, start_diff, stop_diff, extra = "", location = CORE_LANCES):

    folder = f"{location}{category.capitalize()}/{composition.capitalize()}/"
    os.makedirs(folder, exist_ok=True)

    for diff in range(start_diff, stop_diff+1):
        lance_id = f"lancedef_{category}_{composition}_d{diff}"
        if extra:
            lance_id += "_" + extra

        slots = get_slot_count(category, extra, diff)

        lancedef = {
            "Description": {
                "Id": lance_id,
                "Name": f"D{diff} {category.capitalize()} {composition.capitalize()}",
                "Details": "",
                "Icon": "",
                "Cost": 0,
                "Rarity": 0,
                "Purchasable": False,
            },
            "Difficulty": diff,
            "LanceTags": tag_set(get_lance_tags(category, composition, extra, slots), "Tags/LanceTags"),
            "LanceUnits": [build_slot(category, composition, extra, diff, index) if index < slots
                           else make_slot(unit_id="mechDef_None")
                           for index in range(4)],
        }

        with open(folder + lance_id + ".json", 'w', newline='\n') as new_file:
            json.dump(lancedef, new_file, indent=2)
            new_file.write("\n")

        global number
        number += 1

## CORE

# lance_type_battle - tank

build_lances("battle", "mech", 1, 2, extra="small")
build_lances("battle", "mech", 1, 20)
build_lances("battle", "mech", 5, 10, extra="medium")
build_lances("battle", "mech", 10, 15, extra="heavy")
build_lances("battle", "mech", 15, 20, extra="assault")
build_lances("battle", "mech", 1, 10, extra="primitive")

build_lances("battle", "mixed", 1, 2, extra="small")
build_lances("battle", "mixed", 1, 20)
build_lances("battle", "mixed", 5, 10, extra="medium")
build_lances("battle", "mixed", 10, 15, extra="heavy")
build_lances("battle", "mixed", 15, 20, extra="assault")
build_lances("battle", "mixed", 1, 10, extra="primitive")

build_lances("battle", "vehicle", 1, 2, extra="small")
build_lances("battle", "vehicle", 1, 20)
build_lances("battle", "vehicle", 5, 10, extra="medium")
build_lances("battle", "vehicle", 10, 15, extra="heavy")
build_lances("battle", "vehicle", 15, 20, extra="assault")
build_lances("battle", "vehicle", 15, 20, extra="demolisher")

# lance_type_cavalry - vanguard

build_lances("cavalry", "mech", 1, 2, extra="small")
build_lances("cavalry", "mech", 1, 20)
build_lances("cavalry", "mech", 5, 10, extra="medium")
build_lances("cavalry", "mech", 10, 15, extra="heavy")
build_lances("cavalry", "mech", 15, 20, extra="assault")

build_lances("cavalry", "mixed", 1, 2, extra="small")
build_lances("cavalry", "mixed", 1, 20)
build_lances("cavalry", "mixed", 5, 10, extra="medium")
build_lances("cavalry", "mixed", 10, 15, extra="heavy")
build_lances("cavalry", "mixed", 15, 20, extra="assault")

build_lances("cavalry", "vehicle", 1, 2, extra="small")
build_lances("cavalry", "vehicle", 1, 20)

# lance_type_fire - assassin

build_lances("fire", "mech", 1, 2, extra="small")
build_lances("fire", "mech", 1, 20)
build_lances("fire", "mech", 5, 10, extra="medium")
build_lances("fire", "mech", 10, 15, extra="heavy")
build_lances("fire", "mech", 15, 20, extra="assault")

build_lances("fire", "mixed", 1, 2, extra="small")
build_lances("fire", "mixed", 1, 20)
build_lances("fire", "mixed", 5, 10, extra="medium")
build_lances("fire", "mixed", 10, 15, extra="heavy")
build_lances("fire", "mixed", 15, 20, extra="assault")

build_lances("fire", "vehicle", 1, 2, extra="small")
build_lances("fire", "vehicle", 1, 20)

# lance_type_recon - predator

build_lances("recon", "mech", 1, 2, extra="small")
build_lances("recon", "mech", 1, 20)
build_lances("recon", "mech", 5, 10, extra="medium")
build_lances("recon", "mech", 10, 15, extra="heavy")
build_lances("recon", "mech", 15, 20, extra="assault")

build_lances("recon", "mixed", 1, 2, extra="small")
build_lances("recon", "mixed", 1, 20)
build_lances("recon", "mixed", 5, 10, extra="medium")
build_lances("recon", "mixed", 10, 15, extra="heavy")
build_lances("recon", "mixed", 15, 20, extra="assault")
build_lances("recon", "mixed", 5, 20, extra="vtol")
build_lances("recon", "mixed", 5, 20, extra="hover")

build_lances("recon", "vehicle", 1, 2, extra="small")
build_lances("recon", "vehicle", 1, 20)
build_lances("recon", "vehicle", 5, 10, extra="medium")
build_lances("recon", "vehicle", 10, 15, extra="heavy")
build_lances("recon", "vehicle", 15, 20, extra="assault")
build_lances("recon", "vehicle", 5, 20, extra="vtol")

# lance_type_support - support

build_lances("support", "mech", 1, 2, extra="small")
build_lances("support", "mech", 1, 20)
build_lances("support", "mech", 5, 10, extra="medium")
build_lances("support", "mech", 10, 15, extra="heavy")
build_lances("support", "mech", 15, 20, extra="assault")
build_lances("support", "mech", 1, 20, extra="indirect")

build_lances("support", "mixed", 1, 2, extra="small")
build_lances("support", "mixed", 1, 20)
build_lances("support", "mixed", 5, 10, extra="medium")
build_lances("support", "mixed", 10, 15, extra="heavy")
build_lances("support", "mixed", 15, 20, extra="assault")
build_lances("support", "mixed", 10, 20, extra="carrier")
build_lances("support", "mixed", 10, 20, extra="indirect")
build_lances("support", "mixed", 10, 20, extra="command")

build_lances("support", "vehicle", 1, 2, extra="small")
build_lances("support", "vehicle", 1, 20)
build_lances("support", "vehicle", 5, 10, extra="medium")
build_lances("support", "vehicle", 10, 15, extra="heavy")
build_lances("support", "vehicle", 15, 20, extra="assault")
build_lances("support", "vehicle", 10, 20, extra="carrier")
build_lances("support", "vehicle", 10, 20, extra="indirect")
build_lances("support", "vehicle", 10, 20, extra="command")

# lance_type_convoy, allied side escort convoy
# lance_type_OpForConvoy, ambush convoy target
# lance_type_mechconvoy, both sides, bad pilots
build_lances("convoy", "allied", 1, 20)
build_lances("convoy", "opfor", 1, 20)
build_lances("convoy", "mechconvoy", 1, 20)

# lance_type_solo, assassination, high prio target + lights (for when few other contracts call them)
build_lances("solo", "mech", 1, 20)
build_lances("solo", "mech", 1, 20, extra="advanced")

# lance_type_gladiator, limited drop and some other fps
build_lances("gladiator", "mech", 1, 20)

# lance_type_turret
build_lances("turret", "standard", 1, 20)
build_lances("turret", "artillery", 18, 20)

# Mission control

build_lances("duel", "mech", 1, 20, location=MC_LANCES)
build_lances("duel", "mech", 1, 20, location=MC_LANCES, extra="advanced")

## Elites submod

# lance_type_coupe, challenge coupe & friends, mechs kitted to gills
build_lances("coupe", "mech", 1, 20, location=ELITES_LANCES)
# roaming elites
build_lances("solo", "mech", 5, 20, location=ELITES_LANCES, extra="elite")
build_lances("fire", "mech", 11, 20, location=ELITES_LANCES, extra="elite")

## RISC submod

build_lances("battle", "mech", 5, 20, location=RISC_LANCES, extra="risc")
build_lances("battle", "mixed", 5, 20, location=RISC_LANCES, extra="risc")

## Urbie  submod

build_lances("battle", "mech", 1, 8, location=URBIE_LANCES, extra="urbie")
build_lances("battle", "mixed", 4, 8, location=URBIE_LANCES, extra="urbie")

## Lances for specific things

build_lances("special", "bug", 1, 15)

print(f"Finished writing {number} LanceDefs.")
