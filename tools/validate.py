#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Проверка датапака без Minecraft:
  * все ссылки function/schedule function указывают на существующие файлы
  * JSON внутри tellraw / title / subtitle / actionbar корректно парсится
  * нет блоков, которых не существует в 1.16.5 (известные ловушки)
  * NBT-скобки в summon/give сбалансированы

Запуск: python3 tools/validate.py
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "map", "StoryOfEvil", "data")

KNOWN_BAD_BLOCKS = {
    "minecraft:dirt_path": "в 1.16.5 называется minecraft:grass_path",
    "minecraft:deepslate": "появился в 1.17",
    "minecraft:copper_block": "появился в 1.17",
    "minecraft:amethyst_block": "появился в 1.17",
    "minecraft:moss_block": "появился в 1.17",
    "minecraft:glow_lichen": "появился в 1.17",
    "minecraft:mangrove_planks": "появился в 1.19",
    "minecraft:cherry_planks": "появился в 1.20",
}

KNOWN_BAD_PARTICLES = {
    "minecraft:electric_spark": "появился в 1.17",
    "minecraft:glow": "появился в 1.17",
    "minecraft:block_crack": "в 1.16.5 это minecraft:block <блок>",
    "minecraft:snowflake": "появился в 1.17",
    "minecraft:falling_spore_blossom": "появился в 1.17",
    "minecraft:vibration": "появился в 1.17",
    "minecraft:sonic_boom": "появился в 1.19",
    "minecraft:sculk_soul": "появился в 1.19",
    "minecraft:shriek": "появился в 1.19",
}

KNOWN_BAD_SOUNDS = {
    "minecraft:block.amethyst_block": "появился в 1.17",
    "minecraft:block.candle": "появился в 1.17",
    "minecraft:item.bundle": "появился в 1.17",
    "minecraft:block.sculk": "появился в 1.19",
}

# команды/подкоманды, появившиеся позже 1.16.5 — в игре они просто не выполнятся
TOO_NEW = [
    (r"execute (?:if|unless) dimension\b", "1.19.4"),
    (r"execute (?:if|unless) loaded\b", "1.19.4"),
    (r"execute (?:if|unless) biome\b", "1.19.3"),
    (r"execute (?:if|unless) items\b", "1.21"),
    (r"^item replace\b", "1.17"),
    (r"^fillbiome\b", "1.19.4"),
    (r"^place (?:feature|jigsaw|structure|template)\b", "1.19"),
    (r"^(?:damage|ride|stopwatch)\b", "1.19.4+"),
    (r"^attribute\b", "1.16 ✔ но проверь синтаксис 1.17+"),
]

errors = []
warnings = []


def functions_dir(ns):
    return os.path.join(PACK, ns, "functions")


def fn_path(ref):
    ns, _, path = ref.partition(":")
    if not path:
        ns, path = "minecraft", ns
    return os.path.join(functions_dir(ns), path + ".mcfunction")


def check_json_payload(line, where):
    """Достаём JSON-аргумент из tellraw/title и парсим его."""
    if not re.match(r"^(tellraw|title|subtitle|actionbar)\b", line):
        return
    idx = min([i for i in (line.find("["), line.find("{")) if i != -1], default=-1)
    if idx == -1:
        return
    payload = line[idx:].strip()
    try:
        json.loads(payload)
    except json.JSONDecodeError as e:
        errors.append(f"{where}: битый JSON ({e.msg}) -> {line[:120]}...")


def braces_balanced(line, where):
    if not re.match(r"^(summon|give|data|execute if entity)\b", line.strip()):
        return
    depth = 0
    in_str = False
    quote = ""
    prev = ""
    for ch in line:
        if in_str:
            if ch == quote and prev != "\\":
                in_str = False
        else:
            if ch in "'\"":
                in_str = True
                quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    errors.append(f"{where}: лишняя '}}' -> {line[:100]}")
                    return
        prev = ch
    if depth != 0:
        errors.append(f"{where}: не закрыты NBT-скобки ({depth}) -> {line[:120]}...")


def main():
    files = sorted(glob.glob(os.path.join(PACK, "**", "*.mcfunction"), recursive=True))
    if not files:
        print("Не найдено ни одного .mcfunction")
        return 1

    total_cmds = 0
    for path in files:
        rel = os.path.relpath(path, PACK)
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        for n, raw in enumerate(lines, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            total_cmds += 1
            where = f"{rel}:{n}"

            for ref in re.findall(r"(?:^|\s)(?:schedule\s+)?function\s+([a-z0-9_.\-]+:[a-z0-9_./\-]+)", line):
                if not os.path.exists(fn_path(ref)):
                    errors.append(f"{where}: нет функции {ref}")

            check_json_payload(line, where)
            braces_balanced(line, where)

            for ch in line:
                if ord(ch) > 0xFFFF:
                    warnings.append(f"{where}: символ U+{ord(ch):X} вне BMP — в шрифте 1.16.5 его нет")
                    break

            for pattern, why in TOO_NEW:
                if re.match(pattern, line):
                    errors.append(f"{where}: команда появилась в {why} — 1.16.5 не поймёт: {line[:90]}")

            for bad, why in KNOWN_BAD_BLOCKS.items():
                if bad in line:
                    errors.append(f"{where}: блок {bad} — {why}")

            for m in re.finditer(r"\bparticle\s+([a-z0-9_.\-]+:[a-z0-9_./\-]+)", line):
                name = m.group(1)
                if name in KNOWN_BAD_PARTICLES:
                    errors.append(f"{where}: частица {name} — {KNOWN_BAD_PARTICLES[name]}")
            for m in re.finditer(r"\bplaysound\s+([a-z0-9_.\-]+:[a-z0-9_.\-]+)", line):
                name = m.group(1)
                if name in KNOWN_BAD_SOUNDS:
                    errors.append(f"{where}: звук {name} — {KNOWN_BAD_SOUNDS[name]}")

    # ── скоры: все используемые objective должны быть созданы в init ──────
    defined = set()
    init_path = os.path.join(functions_dir("evil"), "init.mcfunction")
    with open(init_path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"scoreboard objectives add (\S+)", line.strip())
            if m:
                defined.add(m.group(1))

    used = set()
    obj_re = re.compile(r"(?:scores=\{|,|\{|\s)(evil\.[a-z0-9_]+)\s*[=:]")
    for path in files:
        rel = os.path.relpath(path, PACK)
        with open(path, encoding="utf-8") as f:
            for n, raw in enumerate(f.read().splitlines(), 1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                for m in re.finditer(r"scoreboard players (?:set|add|remove|get|reset|enable|operation|test) "
                                     r"\S+ (evil\.[a-z0-9_]+)", line):
                    used.add(m.group(1))
                for m in re.finditer(r"scores=\{([^}]*)\}", line):
                    for part in m.group(1).split(","):
                        name = part.split("=")[0].strip()
                        if name.startswith("evil."):
                            used.add(name)
                for m in re.finditer(r'"objective"\s*:\s*"(evil\.[a-z0-9_]+)"', line):
                    used.add(m.group(1))
    for obj in sorted(used - defined):
        errors.append(f"объектив {obj} используется, но не создан в init.mcfunction")

    # ── измерения: схема 1.16.5 (min_y/height — 1.17+, monster_spawn_* — 1.19+) ──
    dt_dir = os.path.join(PACK, "evil", "dimension_type")
    dim_dir = os.path.join(PACK, "evil", "dimension")
    REQUIRED = {"ultrawarm", "natural", "coordinate_scale", "has_skylight", "has_ceiling",
                "ambient_light", "piglin_safe", "bed_works", "respawn_anchor_works",
                "has_raids", "logical_height", "infiniburn", "effects"}
    ALLOWED = REQUIRED | {"fixed_time"}
    LATER = {"min_y": "1.17", "height": "1.17",
             "monster_spawn_light_level": "1.19", "monster_spawn_block_light_limit": "1.19",
             "skybox": "1.21", "attributes": "1.21"}
    types = set()
    for path in sorted(glob.glob(os.path.join(dt_dir, "*.json"))):
        rel = os.path.relpath(path, PACK)
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: битый JSON ({e.msg})")
            continue
        types.add("evil:" + os.path.basename(path)[:-5])
        for k, ver in LATER.items():
            if k in data:
                errors.append(f"{rel}: поле {k} появилось в {ver} — 1.16.5 его не поймёт")
        for k in sorted(REQUIRED - set(data)):
            errors.append(f"{rel}: нет обязательного поля {k}")
        for k in sorted(set(data) - ALLOWED - set(LATER)):
            warnings.append(f"{rel}: неизвестное поле {k}")
        lh = data.get("logical_height")
        if isinstance(lh, int) and not 0 <= lh <= 256:
            errors.append(f"{rel}: logical_height={lh}, для 1.16.5 допустимо 0…256")
    for path in sorted(glob.glob(os.path.join(dim_dir, "*.json"))):
        rel = os.path.relpath(path, PACK)
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: битый JSON ({e.msg})")
            continue
        if data.get("type") not in types:
            errors.append(f"{rel}: type={data.get('type')} не описан в dimension_type/")
        gen = data.get("generator", {})
        if "type" not in gen:
            errors.append(f"{rel}: у generator нет поля type")
        elif gen["type"] == "minecraft:flat":
            st = gen.get("settings", {})
            for k in ("layers", "biome", "structure_overrides"):
                if k not in st:
                    errors.append(f"{rel}: плоский генератор без поля settings.{k} (нужно в 1.16.2+)")
        elif gen["type"] == "minecraft:noise":
            for k in ("settings", "biome_source"):
                if k not in gen:
                    errors.append(f"{rel}: шумовой генератор без поля {k}")

    # pack.mcmeta
    meta = os.path.join(ROOT, "map", "storyofevil_placeholder")
    with open(os.path.join(ROOT, "map", "StoryOfEvil", "pack.mcmeta"), encoding="utf-8") as f:
        pack_format = json.load(f)["pack"]["pack_format"]
    if pack_format != 6:
        errors.append(f"pack.mcmeta: pack_format={pack_format}, для 1.16.5 нужен 6")

    print(f"Файлов функций : {len(files)}")
    print(f"Команд         : {total_cmds}")
    if warnings:
        print("\nПРЕДУПРЕЖДЕНИЯ:")
        for w in warnings:
            print("  ~", w)
    if errors:
        print(f"\nОШИБКИ ({len(errors)}):")
        for e in errors:
            print("  ✗", e)
        return 1
    print("\n✓ Проверка пройдена, ошибок нет.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
