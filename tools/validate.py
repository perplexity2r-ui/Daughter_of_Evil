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

            for bad, why in KNOWN_BAD_BLOCKS.items():
                if bad in line:
                    errors.append(f"{where}: блок {bad} — {why}")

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
