"""Convert the bundled ZBot profile database to the fields used by CSCS."""
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def read_profiles(path):
    templates = {}
    profiles = []
    block = None
    lines = iter(path.read_text(encoding="gbk", errors="replace").splitlines())
    for raw in lines:
        line = raw.partition("//")[0].strip()
        if not line:
            continue
        if block is None:
            if line == "Default":
                block = {}
                templates[line] = block
            else:
                bases, name = line.split(maxsplit=1)
                while name.count('"') % 2:
                    name += next(lines).strip()
                if bases == "Template":
                    block = {}
                    templates[name] = block
                else:
                    block = templates["Default"].copy()
                    for base in bases.split("+"):
                        block.update(templates[base])
                    block["name"] = name.strip('"')
                    profiles.append(block)
            prefs = []
        elif line == "End":
            if prefs:
                block["weapons"] = prefs
            block = None
        else:
            key, value = (part.strip() for part in line.split("=", 1))
            if key == "WeaponPreference":
                if value != "none":
                    prefs.append({"mp5": "mp5navy", "fn57": "fiveseven"}.get(value, value))
            elif key in ("Aggression", "Teamwork", "Skill"):
                block[key.lower()] = int(value)
            elif key in ("ReactionTime", "AttackDelay"):
                block[key.lower()] = float(value)
            elif key == "Difficulty":
                block["difficulty"] = value.split("+")
    return profiles


if __name__ == "__main__":
    profiles = read_profiles(PROJECT.parent / "cstrike/BotProfile.db")
    (PROJECT / "assets/zbot_profiles.json").write_text(
        json.dumps(profiles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
