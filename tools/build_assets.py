#!/usr/bin/env python3
"""Rebuild the Godot assets from files in the adjacent original game tree."""

import hashlib
import json
import shutil
import struct
import subprocess

from PIL import Image
import sys
from pathlib import Path

from mdl_to_gltf import Studio


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GAME_ROOT = PROJECT_ROOT.parent
ASSET_ROOT = PROJECT_ROOT / "assets"

MODEL_BUILDS = [
    {
        "source": "cstrike/models/v_m4a1.mdl",
        "outputs": [
            {
                "path": "assets/viewmodels/m4a1_gsg9.glb",
                "body": 0,
                "sequences": ["idle_unsil", "shoot1_unsil", "reload_unsil", "draw_unsil"],
                "role": "GSG9 手部，使用 v_m4a1 的 hands 部件组 0",
            },
            {
                "path": "assets/viewmodels/m4a1_anna.glb",
                "body": 1,
                "sequences": ["idle_unsil", "shoot1_unsil", "reload_unsil", "draw_unsil"],
                "role": "安娜手部，使用 v_m4a1 的 hands 部件组 1",
            },
        ],
    },
    {
        "source": "cstrike/models/v_knife.mdl",
        "outputs": [
            {
                "path": "assets/viewmodels/knife_gsg9.glb",
                "body": 0,
                "sequences": ["idle", "draw", "midslash1", "midslash2", "stab"],
                "role": "GSG9 默认刀手部",
            }
        ],
    },
    {
        "source": "cstrike/models/nst_wpn/v_knife_w.mdl",
        "outputs": [
            {
                "path": "assets/viewmodels/knife_anna.glb",
                "body": 0,
                "sequences": ["idle", "draw", "midslash1", "midslash2", "stab"],
                "role": "安娜默认刀手部，原版 ref_state 已核对",
            }
        ],
    },
    {
        "source": "cstrike/models/player/gsg9/gsg9.mdl",
        "outputs": [
            {"path": "assets/players/gsg9.glb", "body": 0, "sequences": ["idle1", "walk", "run", "jump"], "role": "GSG9 角色"}
        ],
    },
    {
        "source": "cstrike/models/player/yuri2/yuri2.mdl",
        "outputs": [
            {"path": "assets/players/anna.glb", "body": 0, "sequences": ["idle1", "walk", "run", "jump"], "role": "安娜 Limited Edition 角色"}
        ],
    },
]

MODEL_BUILDS.append({
    "source": "cstrike/models/w_shield.mdl",
    "outputs": [{"path": "assets/equipment/shield.glb", "body": 0, "sequences": [], "role": "CT 盾牌"}],
})

SHIELD_PISTOLS = ("usp", "glock18", "p228", "deagle", "fiveseven")
for pistol in SHIELD_PISTOLS:
    for perspective in ("v", "p"):
        source = f"cstrike/models/shield/{perspective}_shield_{pistol}.mdl"
        sequences = ["idle1", "shoot1", "reload", "draw", "shield_idle", "shield_up", "shield_down"] if perspective == "v" else []
        MODEL_BUILDS.append({"source": source, "outputs": [{
            "path": f"assets/equipment/{perspective}_shield_{pistol}.glb",
            "body": 0, "sequences": sequences, "role": "CT 持盾手枪",
        }]})

SOURCE_REFERENCES = [
    "hl.exe",
    "hw.dll",
    "cstrike/de_dust20009.bmp",
	"cstrike/liblist.gam",
	"cstrike/cl_dlls/client.dll",
	"cstrike/dlls/mp.dll",
	"cstrike/addons/metamod/plugins.ini",
    "cstrike/config.cfg",
    "cstrike/listenserver.cfg",
    "cstrike/resource/UI/Classmenu_CT.res",
    "cstrike/resource/UI/Classmenu_TER.res",
    "cstrike/sprites/hud.txt",
    "cstrike/sprites/weapon_m4a1.txt",
    "cstrike/addons/amxmodx/configs/nst_player.ini",
    "cstrike/addons/amxmodx/configs/plugins.ini",
    "cstrike/addons/amxmodx/plugins/NST_Add_Player.amxx",
    "cstrike/addons/amxmodx/plugins/NST_Wpn_Hand.amxx",
    "cstrike/addons/amxmodx/plugins/NST_Wpn_Knife.amxx",
]


def source_path(relative_path: str) -> Path:
    path = (GAME_ROOT / relative_path).resolve()
    if not path.is_relative_to(GAME_ROOT.resolve()):
        raise ValueError(f"素材路径超出当前游戏目录: {relative_path}")
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_models() -> list[dict[str, object]]:
    records = []
    for build in MODEL_BUILDS:
        source_relative = build["source"]
        source = source_path(source_relative)
        converter = Studio(source)
        for output in build["outputs"]:
            destination = PROJECT_ROOT / output["path"]
            converter.convert(destination, output["body"], output["sequences"])
            records.append({
                "source": source_relative,
                "source_sha256": sha256(source),
                "output": output["path"],
                "body": output["body"],
                "sequences": output["sequences"],
                "role_mapping": output["role"],
            })
    return records


def build_map(name="cf_dust") -> dict[str, object]:
    bsp_relative = f"cstrike/maps/{name}.bsp"
    bsp = source_path(bsp_relative)
    converter = PROJECT_ROOT / "tools/bsp_to_gltf.py"
    subprocess.run(
        [sys.executable, str(converter), str(bsp), str(GAME_ROOT / "cstrike"), str(ASSET_ROOT / "maps")],
        check=True,
    )
    return map_record(name)


def map_record(name):
    bsp_relative = f"cstrike/maps/{name}.bsp"
    bsp = source_path(bsp_relative)
    entities = json.loads((ASSET_ROOT / f"maps/{name}_entities.json").read_text())
    world = next(e for e in entities if e["classname"] == "worldspawn")
    dependencies = []
    for reference in world.get("wad", "").split(";"):
        filename = Path(reference.replace(chr(92), "/")).name
        if filename:
            for directory in ("cstrike", "valve"):
                path = GAME_ROOT / directory / filename
                if path.is_file():
                    dependencies.append({"source": str(path.relative_to(GAME_ROOT)), "sha256": sha256(path)})
                    break
    return {
        "source": bsp_relative,
        "source_sha256": sha256(bsp),
        "wad_dependencies": dependencies,
        "output": f"assets/maps/{name}.glb",
        "entities_output": f"assets/maps/{name}_entities.json",
        "lightmap_output": f"assets/maps/{name}_lightmap.png",
    }


def build_sky(source_dir="valve", sky="desert"):
    records = []
    for side in ("rt", "lf", "bk", "ft", "up", "dn"):
        path = source_path(f"{source_dir}/gfx/env/{sky}{side}.tga")
        output = ASSET_ROOT / "sky" / f"{sky.lower()}{side}.png"
        output.parent.mkdir(exist_ok=True)
        with Image.open(path) as image:
            image.convert("RGB").save(output)
        records.append({"source": str(path.relative_to(GAME_ROOT)), "source_sha256": sha256(path),
                        "output": str(output.relative_to(PROJECT_ROOT))})
    return records


def build_sprites():
    records = []
    for name in ("640hud7", "radar640", "muzzleflash2"):
        path = source_path(f"cstrike/sprites/{name}.spr")
        data = path.read_bytes()
        magic, version, _, mode, _, _, _, frames, _, _, colors = struct.unpack_from("<4siiifiiifiH", data)
        if (magic, version, frames, mode) != (b"IDSP", 2, 1, 1):
            raise ValueError(f"Expected a single-frame additive Studio sprite: {path}")
        offset = 42 + 3 * colors
        group, _, _, width, height = struct.unpack_from("<5i", data, offset)
        if group:
            raise ValueError(f"Expected a single sprite frame: {path}")
        image = Image.frombytes("P", (width, height), data[offset+20:])
        image.putpalette(data[42:offset])
        rgba = image.convert("RGBA")
        category = "effects" if name == "muzzleflash2" else "hud"
        output = ASSET_ROOT / category / f"{name}.png"
        output.parent.mkdir(exist_ok=True)
        rgba.save(output)
        records.append({"source": str(path.relative_to(GAME_ROOT)), "source_sha256": sha256(path),
                        "output": str(output.relative_to(PROJECT_ROOT))})
    return records


def build_impact():
    path = source_path("cstrike/decals.wad")
    data = path.read_bytes()
    _, count, directory = struct.unpack_from("<4sii", data)
    for index in range(count):
        offset, _, _, _, compressed, _, name = struct.unpack_from("<iiiBBH16s", data, directory + index * 32)
        if compressed or name.rstrip(b"\0") != b"{shot1":
            continue
        width, height, base, _, _, smallest = struct.unpack_from("<6I", data, offset + 16)
        size = width * height
        palette = offset + smallest + size // 64 + 2
        image = Image.frombytes("P", (width, height), data[offset+base:offset+base+size])
        image.putpalette(data[palette:palette+768])
        image.info["transparency"] = 255
        output = ASSET_ROOT / "effects" / "shot1.png"
        output.parent.mkdir(exist_ok=True)
        image.convert("RGBA").save(output)
        return {"source": str(path.relative_to(GAME_ROOT)), "source_sha256": sha256(path),
                "entry": "{shot1", "output": str(output.relative_to(PROJECT_ROOT))}
    raise ValueError("Missing bullet impact decal in decals.wad")


def build_footsteps():
    records = []
    for i in range(1, 5):
        source = source_path(f"cstrike/sound/player/pl_step{i}.wav")
        target = ASSET_ROOT / "sounds" / source.name
        shutil.copyfile(source, target)
        records.append({"source": str(source.relative_to(GAME_ROOT)), "source_sha256": sha256(source),
                        "output": str(target.relative_to(PROJECT_ROOT))})
    return records


def main() -> None:
    maps = [build_map(name) for name in ("cf_dust", "de_dust2", "de_inferno", "de_nuke", "zm_abyss")]
    model_records = build_models()
    sounds = []
    for name in ("m4a1_unsil-1", "knife_slash1", "knife_slash2", "m4a1_deploy",
                 "m4a1_clipout", "m4a1_clipin", "m4a1_boltpull"):
        source = source_path(f"cstrike/sound/weapons/{name}.wav")
        target = ASSET_ROOT / "sounds" / source.name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(source, target)
        sounds.append({"source": str(source.relative_to(GAME_ROOT)), "source_sha256": sha256(source),
                       "output": str(target.relative_to(PROJECT_ROOT))})
    sounds.extend(build_footsteps())
    source = source_path("valve/sound/ambience/cricket.wav")
    output = ASSET_ROOT / "sounds" / source.name
    shutil.copyfile(source, output)
    sounds.append({"source": str(source.relative_to(GAME_ROOT)), "source_sha256": sha256(source),
                   "output": str(output.relative_to(PROJECT_ROOT))})
    references = []
    for relative_path in SOURCE_REFERENCES:
        path = source_path(relative_path)
        references.append({"source": relative_path, "sha256": sha256(path)})
    manifest = {
        "source_root": "..",
        "asset_policy": "Only read source files inside the adjacent original game tree. Never use /tmp as an input source.",
        "maps": maps,
        "sprites": build_sprites(),
        "sky": build_sky()+build_sky("cstrike","Des")+build_sky("cstrike","green"),
        "impact": build_impact(),
        "models": model_records,
        "sounds": sounds,
        "runtime_reference_files": references,
        "verification_note": "Role, sex, hand and viewmodel verified in cf_dust on the original client. See 逆向分析记录.md and tmp/first-person-comparison.jpg.",
    }
    output = PROJECT_ROOT / "assets/source_manifest.json"
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {output.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
