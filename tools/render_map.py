#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Рендер карты сверху из сгенерированных .mcfunction (без Minecraft).

Читает build/*.mcfunction, находит fill/setblock, строит сетку «самый верхний блок»
и рисует PNG: обзор + три приближения. Нужен только Python 3 (zlib есть в stdlib).

Запуск: python3 tools/render_map.py
"""
import os
import re
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "map", "StoryOfEvil", "data", "evil", "functions", "build")
DOCS = os.path.join(ROOT, "docs")

# ── палитра ────────────────────────────────────────────────────────────────
C = {
    "grass_block": (104, 160, 66), "grass_path": (150, 123, 71), "dirt": (134, 96, 67),
    "coarse_dirt": (122, 88, 60), "sand": (222, 210, 166), "red_sand": (176, 96, 45),
    "water": (66, 120, 226), "gravel": (133, 126, 121), "stone": (125, 125, 125),
    "cobblestone": (110, 110, 110), "stone_bricks": (124, 124, 121),
    "mossy_cobblestone": (95, 110, 85), "mossy_stone_bricks": (100, 118, 92),
    "polished_andesite": (136, 138, 136), "andesite": (140, 140, 140),
    "chiseled_stone_bricks": (118, 118, 112), "dark_prismarine": (52, 91, 75),
    "oak_planks": (163, 131, 79), "spruce_planks": (115, 85, 49), "birch_planks": (196, 179, 123),
    "dark_oak_planks": (66, 43, 20), "jungle_planks": (160, 115, 80),
    "stripped_oak_wood": (177, 145, 91), "oak_log": (110, 86, 51), "spruce_log": (59, 38, 17),
    "birch_log": (216, 215, 210), "dark_oak_log": (54, 35, 17), "jungle_log": (86, 67, 41),
    "oak_leaves": (66, 122, 44), "dark_oak_leaves": (42, 84, 33), "birch_leaves": (112, 152, 72),
    "spruce_leaves": (47, 94, 58), "jungle_leaves": (58, 118, 38),
    "hay_block": (196, 175, 45), "white_terracotta": (210, 178, 161),
    "white_concrete": (207, 213, 214), "blue_concrete": (45, 47, 143),
    "blue_terracotta": (74, 60, 91), "blue_wool": (53, 57, 157),
    "red_wool": (161, 39, 34), "white_wool": (234, 236, 237), "green_wool": (84, 109, 27),
    "yellow_wool": (249, 198, 39), "orange_wool": (240, 118, 19), "cyan_wool": (21, 137, 145),
    "red_terracotta": (143, 61, 46), "orange_terracotta": (161, 83, 37),
    "bricks": (150, 97, 83), "red_nether_bricks": (70, 7, 9), "quartz_block": (235, 229, 222),
    "chiseled_quartz_block": (232, 226, 219), "polished_diorite": (192, 193, 194),
    "purple_stained_glass": (120, 70, 180), "white_stained_glass": (240, 240, 240),
    "light_blue_stained_glass": (100, 160, 220), "lime_stained_glass": (120, 190, 60),
    "magenta_stained_glass": (190, 90, 190), "gold_block": (247, 213, 74),
    "sea_lantern": (180, 220, 210), "glass": (200, 230, 240),
    "farmland": (95, 65, 42), "wheat": (200, 180, 70), "carrots": (230, 130, 30),
    "beetroots": (140, 40, 50), "lily_pad": (60, 130, 50), "iron_bars": (150, 150, 150),
    "oak_fence": (140, 110, 65), "spruce_fence": (100, 75, 45), "chain": (120, 120, 130),
    "granite": (150, 100, 90), "prismarine": (96, 160, 152), "prismarine_bricks": (99, 156, 151),
    "dark_prismarine": (52, 91, 75), "blackstone": (43, 38, 46),
    "polished_blackstone_bricks": (48, 42, 50), "polished_blackstone": (53, 47, 55),
    "snow_block": (245, 248, 250), "coarse_dirt": (122, 88, 60),
    "stripped_oak_wood": (177, 145, 91), "dark_oak_wood": (60, 40, 20),
    "smooth_quartz": (232, 226, 219), "chiseled_quartz_block": (232, 226, 219),
    "sea_pickle": (110, 150, 90), "kelp_plant": (85, 130, 70), "kelp": (85, 130, 70),
    "stone_brick_wall": (118, 118, 115), "iron_door": (190, 190, 190),
    "emerald_block": (60, 200, 120), "lapis_block": (40, 80, 190),
    "spruce_leaves": (47, 94, 58), "birch_leaves": (112, 152, 72),
}

EXTRA = {
    "oak_stairs": (150, 120, 70), "spruce_stairs": (105, 78, 45), "dark_oak_stairs": (62, 40, 18),
    "birch_stairs": (185, 168, 115), "brick_stairs": (150, 97, 83),
    "stone_brick_stairs": (124, 124, 121), "stone_brick_wall": (118, 118, 115),
    "cobblestone_stairs": (110, 110, 110), "oak_slab": (155, 125, 75),
    "dark_oak_slab": (66, 43, 20), "lantern": (255, 210, 120), "campfire": (255, 160, 60),
    "bell": (215, 180, 75), "lectern": (150, 120, 80), "barrel": (130, 100, 60),
    "target": (225, 200, 170), "carved_pumpkin": (200, 120, 30), "beehive": (190, 160, 90),
    "composter": (140, 110, 70), "cauldron": (90, 90, 95), "cartography_table": (140, 115, 80),
    "chain_command_block": (140, 140, 220), "oak_trapdoor": (140, 110, 70),
    "red_banner": (161, 39, 34), "blue_banner": (53, 57, 157), "white_banner": (234, 236, 237),
    "green_banner": (84, 109, 27), "prismarine_stairs": (96, 160, 152),
    "quartz_stairs": (235, 229, 222), "quartz_pillar": (235, 229, 222),
    "dark_oak_planks2": (66, 43, 20), "spruce_slab": (105, 78, 45),
    "cobblestone_wall": (110, 110, 110), "brick_wall": (150, 97, 83),
    "hay_block2": (196, 175, 45), "sea_lantern2": (180, 220, 210),
}


def block_color(name):
    key = name.split("[")[0].replace("minecraft:", "")
    if key in C:
        return C[key]
    if key in EXTRA:
        return EXTRA[key]
    for suffix, col in EXTRA.items():
        if key.endswith(suffix.replace("minecraft:", "")):
            return col
    for stem, col in C.items():
        if key.startswith(stem):
            return col
    return (128, 128, 128)


FILL_RE = re.compile(r"^fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (\S+)")
SET_RE = re.compile(r"^setblock (-?\d+) (-?\d+) (-?\d+) (\S+)")


STEP_RE = re.compile(r"execute in (evil:\w+) run function evil:build/(\S+)")


def build_grids():
    """→ {измерение: {(x,z): (y, color)}}."""
    grids = {}
    step_path = os.path.join(BUILD, "step.mcfunction")
    order = []
    if os.path.exists(step_path):
        with open(step_path, encoding="utf-8") as f:
            for line in f:
                m = STEP_RE.search(line)
                if m:
                    order.append((m.group(1), m.group(2) + ".mcfunction"))
    else:
        order = [("evil:lucifenia", n) for n in sorted(os.listdir(BUILD))]

    for dim, fname in order:
        path = os.path.join(BUILD, fname)
        if not os.path.exists(path):
            continue
        grid = grids.setdefault(dim, {})
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                m = FILL_RE.match(line)
                if m:
                    x1, y1, z1, x2, y2, z2 = (int(m.group(i)) for i in range(1, 7))
                    block = m.group(7)
                    if block.startswith("minecraft:"):
                        block = block[len("minecraft:"):]
                    if block == "air":
                        continue
                    col = block_color(block)
                    top_y = max(y1, y2)
                    for x in range(min(x1, x2), max(x1, x2) + 1):
                        for z in range(min(z1, z2), max(z1, z2) + 1):
                            cur = grid.get((x, z))
                            if cur is None or top_y >= cur[0]:
                                grid[(x, z)] = (top_y, col)
                    continue
                m = SET_RE.match(line)
                if m:
                    x, y, z = int(m.group(1)), int(m.group(2)), int(m.group(3))
                    block = m.group(4).split("{")[0].split("[")[0]
                    if block.startswith("minecraft:"):
                        block = block[len("minecraft:"):]
                    if block == "air":
                        continue
                    cur = grid.get((x, z))
                    if cur is None or y >= cur[0]:
                        grid[(x, z)] = (y, block_color(block))
    return grids


def write_png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    print(f"{os.path.relpath(path, ROOT)}: {w}×{h}")


def render(grid, x1, z1, x2, z2, scale=1):
    """Псевдо-3D: цвет блока + подсветка по высоте и по перепадам соседей."""
    w = (x2 - x1 + 1) * scale
    h = (z2 - z1 + 1) * scale
    base = [(0, 0, 0)] * (h * w)
    for zz in range(z2 - z1 + 1):
        for xx in range(x2 - x1 + 1):
            x, z = x1 + xx, z1 + zz
            cell = grid.get((x, z))
            if cell is None:
                col, y = (88, 141, 64), 4
            else:
                y, col = cell
            shade = 0.78 + min(0.55, max(-0.12, (y - 4) * 0.013))
            left = grid.get((x - 1, z))
            north = grid.get((x, z - 1))
            if left is not None and left[0] > y + 2:
                shade *= 0.80                      # тень от западной стены
            elif left is not None and y > left[0] + 2:
                shade *= 1.20                      # подсвеченный восточный склон
            if north is not None and north[0] > y + 2:
                shade *= 0.88
            r = max(0, min(255, int(col[0] * shade)))
            g = max(0, min(255, int(col[1] * shade)))
            b = max(0, min(255, int(col[2] * shade)))
            for sy in range(scale):
                for sx in range(scale):
                    base[(zz * scale + sy) * w + (xx * scale + sx)] = (r, g, b)
    rows = []
    for yy in range(h):
        row = []
        for xx in range(w):
            row.extend(base[yy * w + xx])
        rows.append(row)
    return w, h, rows


def main():
    os.makedirs(DOCS, exist_ok=True)
    grids = build_grids()
    for dim, g in grids.items():
        print(f"{dim}: {len(g)} колонок")

    luc = grids.get("evil:lucifenia", {})
    elph = grids.get("evil:elphegort", {})
    marl = grids.get("evil:marlon", {})

    views = [
        ("map_preview.png", luc, -200, -175, 200, 515, 1),
        ("map_kingdom.png", luc, -560, -600, 560, 740, 1),
        ("map_castle.png", luc, -130, -160, 130, 60, 3),
        ("map_city.png", luc, -130, 40, 130, 205, 3),
        ("map_village.png", luc, -110, 200, 110, 350, 3),
        ("map_port.png", luc, -150, 290, 150, 510, 2),
        ("map_elphegort.png", elph, -200, -175, 200, 515, 1),
        ("map_marlon.png", marl, -200, -175, 200, 515, 1),
    ]
    for name, grid, x1, z1, x2, z2, scale in views:
        if not grid:
            continue
        w, h, rows = render(grid, x1, z1, x2, z2, scale)
        write_png(os.path.join(DOCS, name), w, h, rows)


if __name__ == "__main__":
    main()
