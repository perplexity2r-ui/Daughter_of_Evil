#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Собирает готовый мир Minecraft 1.16.5 — папку сохранения, в которую уже вложен
датапак. Игроку не нужно ничего копировать вручную: распаковал архив в saves/,
зашёл в мир — королевства достроятся сами (~10 секунд).

Результат:
  dist/Story_of_Evil_1.16.5_world/Story of Evil/
      level.dat, icon.png, README.txt
      datapacks/StoryOfEvil/...        (сам датапак целиком)
  dist/Story_of_Evil_1.16.5_world.zip  (та же папка архивом, верхний уровень — «Story of Evil»)

Запуск: python3 tools/make_world.py
Зависимостей нет (NBT пишется вручную).
"""
import gzip
import os
import shutil
import struct
import time
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_SRC = os.path.join(ROOT, "map", "StoryOfEvil")
OUT_DIR = os.path.join(ROOT, "dist", "Story_of_Evil_1.16.5_world")
WORLD_NAME = "Story of Evil"
ZIP_PATH = os.path.join(ROOT, "dist", "Story_of_Evil_1.16.5_world.zip")

DATA_VERSION = 2586          # 1.16.5
VERSION_NAME = "1.16.5"

# ═══════════════════════════════════════════════════════════════════════════
#  NBT: минимальный писатель (byte/short/int/long/float/double/string/list/
#       compound/int_array/long_array) — ровно то, что нужно для level.dat
# ═══════════════════════════════════════════════════════════════════════════
(END, T_BYTE, T_SHORT, T_INT, T_LONG, T_FLOAT, T_DOUBLE, T_BYTE_ARRAY, T_STRING,
 T_LIST, T_COMPOUND, T_INT_ARRAY, T_LONG_ARRAY) = range(13)


class Tag:
    __slots__ = ("tid", "value")

    def __init__(self, tid, value):
        self.tid = tid
        self.value = value


def B(v):
    return Tag(T_BYTE, v)


def INT(v):
    return Tag(T_INT, v)


def LONG(v):
    return Tag(T_LONG, v)


def STR(v):
    return Tag(T_STRING, v)


def COMP(d):
    return Tag(T_COMPOUND, d)


def LIST(items, tid=None):
    tid = tid if tid is not None else (items[0].tid if items else END)
    return Tag(T_LIST, (tid, items))


def _w_str(out, s):
    data = s.encode("utf-8")
    out.write(struct.pack(">H", len(data)))
    out.write(data)


def _w_payload(out, tag):
    tid, v = tag.tid, tag.value
    if tid == T_BYTE:
        out.write(struct.pack(">b", v))
    elif tid == T_SHORT:
        out.write(struct.pack(">h", v))
    elif tid == T_INT:
        out.write(struct.pack(">i", v))
    elif tid == T_LONG:
        out.write(struct.pack(">q", v))
    elif tid == T_FLOAT:
        out.write(struct.pack(">f", v))
    elif tid == T_DOUBLE:
        out.write(struct.pack(">d", v))
    elif tid == T_STRING:
        _w_str(out, v)
    elif tid == T_LIST:
        sub_tid, items = v
        out.write(bytes([sub_tid]))
        out.write(struct.pack(">i", len(items)))
        for it in items:
            _w_payload(out, it)
    elif tid == T_COMPOUND:
        for key, sub in v.items():
            _w_tag(out, key, sub)
        out.write(b"\x00")
    elif tid == T_INT_ARRAY:
        out.write(struct.pack(">i", len(v)))
        out.write(struct.pack(">%di" % len(v), *v))
    elif tid == T_LONG_ARRAY:
        out.write(struct.pack(">i", len(v)))
        out.write(struct.pack(">%dq" % len(v), *v))
    else:
        raise ValueError(f"неизвестный тип тега: {tid}")


def _w_tag(out, name, tag):
    out.write(bytes([tag.tid]))
    _w_str(out, name)
    _w_payload(out, tag)


# ═══════════════════════════════════════════════════════════════════════════
#  level.dat
# ═══════════════════════════════════════════════════════════════════════════
GAMERULES = {
    "doDaylightCycle": "false",
    "doWeatherCycle": "false",
    "doMobSpawning": "false",
    "doFireTick": "false",
    "keepInventory": "true",
    "mobGriefing": "false",
    "doImmediateRespawn": "true",
    "naturalRegeneration": "true",
    "announceAdvancements": "false",
    "commandBlockOutput": "false",
    "sendCommandFeedback": "false",
    "showDeathMessages": "true",
    "randomTickSpeed": "3",
    "spawnRadius": "0",
    "doMobLoot": "true",
    "maxCommandChainLength": "65536",
}

# плоский «пятачок» из бедрока: пока идёт сборка королевств, игроку есть на чём стоять
FLAT_SETTINGS = (
    '{"layers":[{"block":"minecraft:bedrock","height":1}],'
    '"biome":"minecraft:plains","structure_overrides":[]}'
)


def dim_overworld():
    """Плоский оверворлд-«прихожая»: один слой бедрока, без структур и озёр."""
    return COMP({
        "type": STR("minecraft:overworld"),
        "generator": COMP({
            "type": STR("minecraft:flat"),
            "settings": COMP({
                "layers": LIST([COMP({"block": STR("minecraft:bedrock"), "height": INT(1)})]),
                "biome": STR("minecraft:plains"),
                "structure_overrides": LIST([]),
            }),
        }),
    })


def dim_nether():
    return COMP({
        "type": STR("minecraft:the_nether"),
        "generator": COMP({
            "type": STR("minecraft:noise"),
            "seed": LONG(0),
            "settings": STR("minecraft:nether"),
            "biome_source": COMP({
                "type": STR("minecraft:multi_noise"),
                "seed": LONG(0),
                "preset": STR("minecraft:nether"),
            }),
        }),
    })


def dim_end():
    return COMP({
        "type": STR("minecraft:the_end"),
        "generator": COMP({
            "type": STR("minecraft:noise"),
            "seed": LONG(0),
            "settings": STR("minecraft:end"),
            "biome_source": COMP({
                "type": STR("minecraft:the_end"),
                "seed": LONG(0),
            }),
        }),
    })


def level_dat_bytes():
    now = int(time.time() * 1000)
    data = {
        "DataVersion": INT(DATA_VERSION),
        "version": INT(19133),                       # версия формата уровня (не меняется с 1.13)
        "LevelName": STR("Story of Evil"),
        "GameType": INT(0),                          # 0 = выживание; датапак сам включает adventure
        "hardcore": B(0),
        "Difficulty": B(1),                          # 0 peaceful … 3 hard
        "DifficultyLocked": B(0),
        "allowCommands": B(1),                       # читы включены: нужны /function и /trigger
        "initialized": B(1),                         # мир «создан», а не в процессе генерации
        "MapFeatures": B(1),
        "RandomSeed": LONG(0),
        "LastPlayed": LONG(now),
        "Time": LONG(0),
        "DayTime": LONG(6000),
        "SpawnX": INT(0),
        "SpawnY": INT(1),
        "SpawnZ": INT(0),
        # 1.16.2+: генерация описана здесь, кастомные измерения датапака
        # добавляются к этим трём при загрузке мира
        "WorldGenSettings": COMP({
            "seed": LONG(0),
            "generate_features": B(1),
            "bonus_chest": B(0),
            "dimensions": COMP({
                "minecraft:overworld": dim_overworld(),
                "minecraft:the_nether": dim_nether(),
                "minecraft:the_end": dim_end(),
            }),
        }),
        # устаревшие поля — для совместимости со старыми сборками 1.16.x
        "generatorName": STR("flat"),
        "generatorSettings": STR(FLAT_SETTINGS),
        "wasModded": B(0),
        # флаги фич 1.16.2+: без них часть ванильных блоков может считаться выключенной
        "enabled_features": LIST([STR("minecraft:vanilla")]),
        "GameRules": COMP({k: STR(v) for k, v in GAMERULES.items()}),
        "DataPacks": COMP({
            "Enabled": LIST([STR("vanilla"), STR("file/StoryOfEvil")]),
            "Disabled": LIST([]),
        }),
        "Version": COMP({
            "Id": INT(DATA_VERSION),
            "Name": STR(VERSION_NAME),
            "Series": STR("main"),
            "Snapshot": B(0),
        }),
    }
    import io
    out = io.BytesIO()
    # корневой тег — безымянный compound, внутри единственное поле Data
    _w_tag(out, "", COMP({"Data": COMP(data)}))
    return out.getvalue()


def write_level_dat(path):
    raw = level_dat_bytes()
    with open(path, "wb") as f:
        f.write(gzip.compress(raw, 6))   # level.dat всегда gzip


# ═══════════════════════════════════════════════════════════════════════════
#  icon.png — 64×64 из уже отрисованного превью docs/map_preview.png
# ═══════════════════════════════════════════════════════════════════════════
def read_png(path):
    """Читает наш собственный PNG (8 бит, RGB, фильтры 0)."""
    with open(path, "rb") as f:
        blob = f.read()
    assert blob[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat = 8, b""
    w = h = 0
    while pos < len(blob):
        length = struct.unpack(">I", blob[pos:pos + 4])[0]
        tag = blob[pos + 4:pos + 8]
        body = blob[pos + 8:pos + 8 + length]
        if tag == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
            assert body[8] == 8 and body[9] == 2, "ожидался 8-битный RGB"
        elif tag == b"IDAT":
            idat += body
        pos += 12 + length
    raw = zlib.decompress(idat)
    stride = w * 3 + 1
    rows, prev = [], bytearray(w * 3)
    for y in range(h):
        line = raw[y * stride:(y + 1) * stride]
        assert line[0] == 0, "ожидался фильтр 0"
        cur = bytearray(line[1:])
        rows.append(cur)
        prev = cur
    return w, h, rows


def write_png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def make_icon(src, dst, size=64):
    w, h, rows = read_png(src)
    side = min(w, h)
    x0, y0 = (w - side) // 2, (h - side) // 2
    out = []
    for j in range(size):
        sy = y0 + j * side // size
        line = bytearray()
        for i in range(size):
            sx = x0 + i * side // size
            p = sy * (w * 3) + sx * 3
            line += rows[sy][sx * 3:sx * 3 + 3]
        out.append(line)
    write_png(dst, size, size, out)


# ═══════════════════════════════════════════════════════════════════════════
#  Сборка
# ═══════════════════════════════════════════════════════════════════════════
README = """STORY OF EVIL — «Дочь зла» (Minecraft Java 1.16.5)
==================================================

Это готовый мир: датапак уже внутри него, копировать ничего не нужно.

1. Распакуй папку «Story of Evil» в
      .minecraft/saves/        (Windows: %appdata%\\.minecraft\\saves\\)
2. Запусти Minecraft 1.16.5 и открой мир «Story of Evil».
3. Постой 10 секунд: в чате идёт сборка трёх королевств, потом тебя перенесёт
   в тронный зал Люцифении. Дальше — просто играй.

Полезные команды (читы уже включены):
  /trigger evil.help            подсказка и текущий этап
  /function evil:player/return  вернуться в свою точку истории
  /function evil:mg/menu        мини-игры (тир, колокольчики, загадки)
  /function evil:debug/reset    начать главу заново
  /function evil:debug/rebuild  пересобрать мир (~10 секунд)

Если при первом входе в чате тишина — выйди из мира и зайди снова,
либо выполни /reload.
"""


def build():
    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    world = os.path.join(OUT_DIR, WORLD_NAME)
    os.makedirs(world)

    shutil.copytree(PACK_SRC, os.path.join(world, "datapacks", "StoryOfEvil"))

    write_level_dat(os.path.join(world, "level.dat"))

    preview = os.path.join(ROOT, "docs", "map_preview.png")
    if os.path.exists(preview):
        try:
            make_icon(preview, os.path.join(world, "icon.png"))
        except Exception as e:                      # иконка — украшение, не критично
            print("  ~ иконку собрать не удалось:", e)

    with open(os.path.join(world, "README.txt"), "w", encoding="utf-8") as f:
        f.write(README)

    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
    zf = shutil.make_archive(ZIP_PATH[:-4], "zip", OUT_DIR)
    n_files = sum(len(fs) for _, _, fs in os.walk(os.path.join(OUT_DIR, WORLD_NAME)))
    size_kb = os.path.getsize(zf) // 1024
    print(f"{os.path.relpath(world, ROOT)}: {n_files} файлов")
    print(f"{os.path.relpath(zf, ROOT)}: {size_kb} КБ")
    return zf


if __name__ == "__main__":
    build()
