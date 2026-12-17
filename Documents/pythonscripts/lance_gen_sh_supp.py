import json, copy, os

path_to_lances = "../../Optionals/Superheavys/Base/lance/mcsupport"
os.makedirs(path_to_lances, exist_ok=True)

template = json.loads("""{
  "Description": {
    "Id": "",
    "Name": "",
    "Details": ""
  },
  "Difficulty": 1,
  "LanceTags": {
    "items": [
      "lance_type_superheavy_mcsupport"
    ]
  },
  "LanceUnits": []
}""")

slot_template = json.loads("""{
    "unitType": "Mech",
    "unitId": "Tagged",
    "pilotId": "Tagged",
    "unitTagSet": {
        "items": []
    },
    "excludedUnitTagSet": {
        "items": []
    },
    "pilotTagSet": {
        "items": []
    },
    "excludedPilotTagSet": {
        "items": []
    }
}""")

# tuple (include_tags, exclude_tags)
tags = {}
tags["t1"] = (["{CUR_TEAM.faction}", "unit_superheavy_tier1"], ["unit_no_dynamic_lances", "unit_killteam"])
tags["t2"] = (["{CUR_TEAM.faction}", "unit_superheavy_tier2"], ["unit_no_dynamic_lances", "unit_killteam"])
tags["t3"] = (["{CUR_TEAM.faction}", "unit_superheavy_tier3"], ["unit_no_dynamic_lances", "unit_killteam"])
tags["t4"] = (["{CUR_TEAM.faction}", "unit_superheavy_tier4"], ["unit_no_dynamic_lances", "unit_killteam"])
tags["veh"] = (["{CUR_TEAM.faction}", "unit_superheavy_vehicle"], ["unit_killteam"])

tags["reg_med"] = (
    ["{CUR_TEAM.faction}", "unit_mech", "unit_assault", "unit_bracket_med"],
    ["unit_noncombatant", "unit_killteam"]
)
tags["reg_high"] = (
    ["{CUR_TEAM.faction}", "unit_mech", "unit_assault", "unit_bracket_high"],
    ["unit_noncombatant", "unit_killteam"]
)
tags["reg_leg"] = (
    ["{CUR_TEAM.faction}", "unit_mech", "unit_assault", "unit_legendary"],
    ["unit_noncombatant", "unit_killteam"]
)

# a: one stronger SH
progressionA = [
    ("t1",  "reg_med",   "reg_med",   "reg_med"),   # 15
    ("t1",  "reg_med",   "reg_med",   "reg_med"),
    ("t1",  "reg_med",   "reg_med",   "reg_med"),
    ("t1",  "reg_high",  "reg_med",   "reg_med"),
    ("t1",  "reg_high",  "reg_med",   "reg_med"),
    ("t1",  "reg_high",  "reg_med",   "reg_med"),   # 20
    ("t2",  "reg_high",  "reg_high",  "reg_med"),
    ("t2",  "reg_high",  "reg_high",  "reg_med"),
    ("t2",  "reg_high",  "reg_high",  "reg_high"),
    ("t2",  "reg_high",  "reg_high",  "reg_high"),
    ("t3",  "reg_high",  "reg_high",  "reg_high"),  # 25
    ("t3",  "reg_high",  "reg_high",  "reg_high"),
    ("t3",  "reg_high",  "reg_high",  "reg_high"),
    ("t3",  "reg_leg",   "reg_high",  "reg_high"),
    ("t3",  "reg_leg",   "reg_high",  "reg_high"),
    ("t4",  "reg_leg",   "reg_high",  "reg_high")   # 30
]

# b: two SH mechs
progressionB = [
    ("t1",  "t1",  "reg_med",   "reg_med"),   # 18
    ("t1",  "t1",  "reg_high",  "reg_med"),
    ("t1",  "t1",  "reg_high",  "reg_med"),   # 20
    ("t1",  "t1",  "reg_high",  "reg_med"),
    ("t1",  "t1",  "reg_high",  "reg_med"),
    ("t2",  "t1",  "reg_high",  "reg_high"),
    ("t2",  "t1",  "reg_high",  "reg_high"),
    ("t2",  "t1",  "reg_high",  "reg_high"),  # 25
    ("t2",  "t1",  "reg_high",  "reg_high"),
    ("t2",  "t2",  "reg_high",  "reg_high"),
    ("t2",  "t2",  "reg_high",  "reg_high"),
    ("t2",  "t2",  "reg_high",  "reg_high"),
    ("t2",  "t2",  "reg_high",  "reg_high")   # 30
]

# c: SH mech + tank
progressionC = [
    ("t1",  "veh",  "reg_med",   "reg_med"),   # 18
    ("t1",  "veh",  "reg_high",  "reg_med"),
    ("t1",  "veh",  "reg_high",  "reg_med"),   # 20
    ("t1",  "veh",  "reg_high",  "reg_med"),
    ("t1",  "veh",  "reg_high",  "reg_med"),
    ("t1",  "veh",  "reg_high",  "reg_high"),
    ("t1",  "veh",  "reg_high",  "reg_high"),
    ("t1",  "veh",  "reg_high",  "reg_high"),  # 25
    ("t1",  "veh",  "reg_high",  "reg_high"),
    ("t2",  "veh",  "reg_high",  "reg_high"),
    ("t2",  "veh",  "reg_high",  "reg_high"),
    ("t2",  "veh",  "reg_high",  "reg_high"),
    ("t2",  "veh",  "reg_high",  "reg_high")   # 30
]

end_diff = 30

def make_lances(progression, indicator, start_diff):

    for num in range(0, len(progression)):
        diff = start_diff + num
        lance = copy.deepcopy(template)

        lance["Difficulty"] = diff
        id = f"lancedef_mcsupport_sh_d{diff}_{indicator.lower()}"
        lance["Description"]["Id"] = id
        lance["Description"]["Name"] = f"Superheavy MCSupport D{diff} {indicator.upper()}"

        for index in range(0, 4):

            slot = copy.deepcopy(slot_template)

            kind = progression[num][index]
            unit_tags = tags[kind]
            slot["unitTagSet"]["items"] = unit_tags[0]
            slot["excludedUnitTagSet"]["items"] = unit_tags[1]

            if kind == "veh":
                slot["unitType"] = "Vehicle"

            if kind in ["t1", "t2", "t3", "t4", "veh"]:
                slot["pilotTagSet"]["items"] = ["pilot_npc_superheavy"]
            elif kind == "reg_leg":
                slot["pilotTagSet"]["items"] = ["pilot_npc_d10", "pilot_npc_high"]
            else:
                slot["pilotTagSet"]["items"] = ["pilot_npc_d10"]

            lance["LanceUnits"].append(slot)

        with open(f"{path_to_lances}/{id}.json", 'w', newline='\n') as new_file:
            json.dump(lance, new_file, indent=2)
            new_file.write("\n")

make_lances(progressionA, "a", 15)
make_lances(progressionB, "b", 18)
make_lances(progressionC, "c", 18)
