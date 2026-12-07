#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор мира для сюжетной карты «Story of Evil: Дочь зла» (Minecraft 1.16.5).

Скрипт не требует Minecraft: он собирает .mcfunction-файлы с командами fill/setblock,
которые датапак выполняет один раз при первом запуске мира
(см. data/evil/functions/build/all.mcfunction).

Запуск:  python3 tools/gen_build.py
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "map", "StoryOfEvil", "data", "evil", "functions", "build")

MAX_VOL = 30000          # лимит /fill в 1.16.5 — 32768 блоков, берём с запасом
GROUND = 4               # верхний слой травы во флэт-мире
random.seed(777)


def B(block: str) -> str:
    return block if ":" in block else "minecraft:" + block


class Fn:
    """Один .mcfunction-файл."""

    def __init__(self, name):
        self.name = name
        self.lines = []

    # --- базовое ---------------------------------------------------------
    def cmd(self, c):
        self.lines.append(c)

    def fill(self, p1, p2, block, mode=""):
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        x1, x2 = sorted((x1, x2))
        y1, y2 = sorted((y1, y2))
        z1, z2 = sorted((z1, z2))
        sx = max(1, min(x2 - x1 + 1, 32))
        sz = max(1, min(z2 - z1 + 1, 32))
        sy = max(1, min(y2 - y1 + 1, MAX_VOL // (sx * sz)))
        suffix = (" " + mode) if mode else ""
        for xs in range(x1, x2 + 1, sx):
            xe = min(x2, xs + sx - 1)
            for zs in range(z1, z2 + 1, sz):
                ze = min(z2, zs + sz - 1)
                for ys in range(y1, y2 + 1, sy):
                    ye = min(y2, ys + sy - 1)
                    self.cmd(f"fill {xs} {ys} {zs} {xe} {ye} {ze} {B(block)}{suffix}")

    def set(self, p, block):
        self.cmd(f"setblock {p[0]} {p[1]} {p[2]} {B(block)}")

    def box_hollow(self, p1, p2, block):
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        self.fill((x1, y1, z1), (x2, y1, z2), block)          # пол
        self.fill((x1, y2, z1), (x2, y2, z2), block)          # потолок
        self.fill((x1, y1, z1), (x2, y2, z1), block)          # стены
        self.fill((x1, y1, z2), (x2, y2, z2), block)
        self.fill((x1, y1, z1), (x1, y2, z2), block)
        self.fill((x2, y1, z1), (x2, y2, z2), block)

    def crenellate(self, p1, p2, block, step=2):
        """Зубцы по периметру (p1/p2 — линия стены, y — верхний слой)."""
        (x1, y1, z1), (x2, y2, z2) = p1, p2
        for x in range(min(x1, x2), max(x1, x2) + 1, step):
            for z in range(min(z1, z2), max(z1, z2) + 1, step):
                self.set((x, y1, z), block)

    def pyramid_roof(self, cx, cz, r, y, block):
        for i in range(r):
            k = r - i
            self.fill((cx - k, y + i, cz - k), (cx + k, y + i, cz + k), block)

    def tower(self, cx, cz, r, y0, h, wall, roof):
        self.fill((cx - r, y0, cz - r), (cx + r, y0 + h - 1, cz + r), wall, "hollow")
        # декоративные пояса
        self.fill((cx - r, y0 + 2, cz - r), (cx + r, y0 + 2, cz + r), "minecraft:polished_andesite")
        self.fill((cx - r, y0 + h - 1, cz - r), (cx + r, y0 + h - 1, cz + r), "minecraft:polished_andesite")
        # зубцы
        for x in range(cx - r, cx + r + 1, 2):
            for z in range(cz - r, cz + r + 1, 2):
                if abs(x - cx) == r or abs(z - cz) == r:
                    self.set((x, y0 + h, z), wall)
        self.pyramid_roof(cx, cz, r, y0 + h + 1, roof)
        self.set((cx, y0 + h + r + 1, cz), "minecraft:gold_block")
        # окна-бойницы
        for y in (y0 + 5, y0 + 10):
            self.set((cx, y, cz + r), "minecraft:black_stained_glass_pane")
            self.set((cx, y, cz - r), "minecraft:black_stained_glass_pane")
            self.set((cx + r, y, cz), "minecraft:black_stained_glass_pane")
            self.set((cx - r, y, cz), "minecraft:black_stained_glass_pane")

    def tree(self, x, y, z, log="oak_log", leaves="oak_leaves", h=5):
        self.fill((x, y, z), (x, y + h - 1, z), log)
        top = y + h - 1
        self.fill((x - 2, top - 1, z - 2), (x + 2, top - 1, z + 2), leaves, "replace air")
        self.fill((x - 2, top, z - 2), (x + 2, top, z + 2), leaves, "replace air")
        self.fill((x - 1, top + 1, z - 1), (x + 1, top + 1, z + 1), leaves, "replace air")
        self.set((x, top + 2, z), leaves)

    def house(self, cx, cz, w, d, y, wall, roof, door_side=2):
        x1, x2 = cx - w // 2, cx + w // 2
        z1, z2 = cz - d // 2, cz + d // 2
        h = 4
        self.fill((x1, y, z1), (x2, y, z2), "minecraft:cobblestone")
        self.fill((x1, y + 1, z1), (x2, y + h, z2), wall, "hollow")
        # крыша: три ступени внутрь
        for i in range(3):
            pad = 1 - i
            self.fill((x1 - pad, y + h + 1 + i, z1 - pad), (x2 + pad, y + h + 1 + i, z2 + pad), roof)
        # дверь (по умолчанию — на южной стороне)
        if door_side == 2:
            self.fill((cx - 1, y + 1, z2), (cx, y + 2, z2), "minecraft:air")
            self.set((cx - 1, y + 3, z2), "minecraft:lantern")
        elif door_side == 0:
            self.fill((cx - 1, y + 1, z1), (cx, y + 2, z1), "minecraft:air")
            self.set((cx - 1, y + 3, z1), "minecraft:lantern")
        # окна
        for dz in (z1 + 2, z2 - 2):
            self.set((x1, y + 2, dz), "minecraft:glass_pane")
            self.set((x2, y + 2, dz), "minecraft:glass_pane")
        self.set((cx, y + h - 1, cz), "minecraft:lantern")
        # маленький садик
        for dx in range(-3, 4, 2):
            self.set((cx + dx, y + 1, z2 + 1), "minecraft:poppy" if dx % 4 else "minecraft:cornflower")

    def lamp(self, x, z, y=GROUND + 1, fence="minecraft:spruce_fence", light="minecraft:lantern"):
        self.set((x, y, z), fence)
        self.set((x, y + 1, z), fence)
        self.set((x, y + 2, z), light)

    def banner(self, x, z, y=GROUND + 1, color="red"):
        self.set((x, y, z), "minecraft:polished_andesite")
        self.set((x, y + 1, z), "minecraft:spruce_fence")
        self.set((x, y + 2, z), "minecraft:spruce_fence")
        self.set((x, y + 3, z), f"minecraft:{color}_banner")

    def wall_ring(self, x1, z1, x2, z2, y0, h, block, gate_sides=(), gate_half=6, cap="minecraft:polished_andesite"):
        """Прямоугольная стена толщиной 3 с воротами по сторонам N/E/S/W."""
        t = 3
        # полоса по X (север/юг)
        self.fill((x1, y0, z1), (x2, y0 + h, z1 + t - 1), block)
        self.fill((x1, y0, z2 - t + 1), (x2, y0 + h, z2), block)
        # полоса по Z (запад/восток)
        self.fill((x1, y0, z1), (x1 + t - 1, y0 + h, z2), block)
        self.fill((x2 - t + 1, y0, z1), (x2, y0 + h, z2), block)
        # вырезаем ворота
        mx = (x1 + x2) // 2
        mz = (z1 + z2) // 2
        gh = min(gate_half, h - 2)
        if "S" in gate_sides:
            self.fill((mx - gh, y0, z2 - t), (mx + gh, y0 + gh + 1, z2), "minecraft:air")
        if "N" in gate_sides:
            self.fill((mx - gh, y0, z1), (mx + gh, y0 + gh + 1, z1 + t - 1), "minecraft:air")
        if "E" in gate_sides:
            self.fill((x2 - t, y0, mz - gh), (x2, y0 + gh + 1, mz + gh), "minecraft:air")
        if "W" in gate_sides:
            self.fill((x1, y0, mz - gh), (x1 + t - 1, y0 + gh + 1, mz + gh), "minecraft:air")
        # карниз + зубцы
        self.fill((x1 - 1, y0 + h + 1, z1 - 1), (x2 + 1, y0 + h + 1, z2 + 1), cap)
        for x in range(x1, x2 + 1, 2):
            self.set((x, y0 + h + 2, z1), block)
            self.set((x, y0 + h + 2, z2), block)
        for z in range(z1, z2 + 1, 2):
            self.set((x1, y0 + h + 2, z), block)
            self.set((x2, y0 + h + 2, z), block)
        # факелы на стене
        for x in range(x1 + 8, x2 - 4, 16):
            self.set((x, y0 + h - 1, z2), "minecraft:lantern")
            self.set((x, y0 + h - 1, z1), "minecraft:lantern")

    def save(self):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, self.name + ".mcfunction")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# Автогенерация: tools/gen_build.py -> build/{self.name}.mcfunction\n")
            f.write("\n".join(self.lines) + "\n")
        print(f"{self.name:12s} {len(self.lines):6d} команд")
        return f"evil:build/{self.name}"


# =====================================================================
# 1. ЗАМОК ЛЮЦИФЕНИИ
# =====================================================================
def build_castle():
    f = Fn("castle")
    Y0 = 4  # верх травы

    # --- плато ---------------------------------------------------------
    f.fill((-55, Y0, -60), (55, Y0 + 2, 20), "minecraft:stone_bricks")
    f.fill((-55, Y0 + 2, -60), (55, Y0 + 2, 20), "minecraft:polished_andesite")
    # ступени с юга
    for i in range(4):
        f.fill((-9, Y0 + 2 - i, 21 + i), (9, Y0 + 2 - i, 21 + i), "minecraft:stone_brick_stairs[facing=south,half=bottom,shape=straight]")

    # --- внешние стены замка -------------------------------------------
    f.wall_ring(-45, -50, 45, 10, Y0 + 3, 16, "minecraft:stone_bricks", gate_sides=("S",), gate_half=5)
    # башни по углам
    for (tx, tz) in ((-42, -47), (42, -47), (-42, 7), (42, 7)):
        f.tower(tx, tz, 5, Y0 + 3, 22, "minecraft:stone_bricks", "minecraft:dark_prismarine")
    # ворота: рама + подъёмная решётка (декор)
    f.fill((-6, Y0 + 3, 8), (-6, Y0 + 9, 10), "minecraft:polished_andesite")
    f.fill((6, Y0 + 3, 8), (6, Y0 + 9, 10), "minecraft:polished_andesite")
    f.fill((-6, Y0 + 9, 8), (6, Y0 + 9, 10), "minecraft:polished_andesite")
    f.fill((-5, Y0 + 7, 9), (5, Y0 + 7, 9), "minecraft:iron_bars")
    f.fill((-5, Y0 + 5, 9), (5, Y0 + 5, 9), "minecraft:iron_bars")

    # --- донжон (главная башня с тронным залом) -------------------------
    KX1, KZ1, KX2, KZ2 = -18, -30, 18, 2
    f.fill((KX1, Y0 + 3, KZ1), (KX2, Y0 + 34, KZ2), "minecraft:stone_bricks", "hollow")
    # внешние пояса и пилястры
    f.fill((KX1 - 1, Y0 + 3, KZ1 - 1), (KX2 + 1, Y0 + 3, KZ2 + 1), "minecraft:polished_andesite")
    for y in range(Y0 + 8, Y0 + 33, 8):
        f.fill((KX1 - 1, y, KZ1 - 1), (KX2 + 1, y, KZ2 + 1), "minecraft:chiseled_stone_bricks")
        f.fill((KX1 - 1, y, KZ1 - 1), (KX2 + 1, y - 1, KZ1 - 1), "minecraft:polished_andesite")
        f.fill((KX1 - 1, y, KZ2 + 1), (KX2 + 1, y - 1, KZ2 + 1), "minecraft:polished_andesite")
    # вход
    f.fill((-3, Y0 + 4, KZ2), (3, Y0 + 7, KZ2), "minecraft:air")
    f.fill((-4, Y0 + 8, KZ2), (4, Y0 + 8, KZ2), "minecraft:polished_andesite")
    # окна-витражи
    for (wx, wz) in ((-14, KZ1), (14, KZ1), (KX1, -20), (KX2, -20), (KX1, -8), (KX2, -8)):
        f.fill((wx, Y0 + 12, wz), (wx, Y0 + 16, wz), "minecraft:white_stained_glass")
        f.set((wx, Y0 + 12, wz), "minecraft:purple_stained_glass")
        f.set((wx, Y0 + 16, wz), "minecraft:purple_stained_glass")
    # крыша-пирамида
    f.pyramid_roof(0, (KZ1 + KZ2) // 2, 14, Y0 + 33, "minecraft:dark_prismarine")
    f.set((0, Y0 + 47, (KZ1 + KZ2) // 2), "minecraft:gold_block")
    for (dx, dz) in ((12, -22), (-12, -22), (12, -6), (-12, -6)):
        f.set((dx, Y0 + 34 + 8, dz), "minecraft:red_banner")

    # --- тронный зал ----------------------------------------------------
    # пол
    f.fill((-16, Y0 + 3, -28), (16, Y0 + 3, 0), "minecraft:polished_diorite")
    # ковровая дорожка
    f.fill((-3, Y0 + 4, -20), (3, Y0 + 4, 0), "minecraft:red_carpet")
    # колонны
    for cz in (-24, -18, -12, -6):
        for cx in (-12, 12):
            f.fill((cx, Y0 + 4, cz), (cx, Y0 + 28, cz), "minecraft:quartz_pillar")
            f.set((cx, Y0 + 4, cz), "minecraft:chiseled_quartz_block")
    # постамент + трон
    f.fill((-5, Y0 + 4, -27), (5, Y0 + 4, -21), "minecraft:quartz_block")
    f.fill((-5, Y0 + 5, -27), (5, Y0 + 5, -21), "minecraft:red_carpet")
    f.fill((-2, Y0 + 5, -27), (2, Y0 + 5, -26), "minecraft:gold_block")
    f.fill((0, Y0 + 5, -28), (0, Y0 + 12, -28), "minecraft:dark_oak_planks")  # спинка
    f.set((0, Y0 + 13, -28), "minecraft:gold_block")
    f.set((-1, Y0 + 6, -27), "minecraft:red_carpet")
    f.set((1, Y0 + 6, -27), "minecraft:red_carpet")
    # светильники-люстры
    for cz in (-22, -14, -6):
        f.fill((0, Y0 + 28, cz), (0, Y0 + 24, cz), "minecraft:chain")
        f.set((0, Y0 + 23, cz), "minecraft:lantern")
    # знамёна по стенам
    for cz in (-24, -16, -8):
        f.set((-15, Y0 + 10, cz), "minecraft:red_wall_banner[facing=east]")
        f.set((15, Y0 + 10, cz), "minecraft:red_wall_banner[facing=west]")
    # канделябры у входа
    f.set((-6, Y0 + 4, -1), "minecraft:lantern")
    f.set((6, Y0 + 4, -1), "minecraft:lantern")

    # --- двор замка -----------------------------------------------------
    f.fill((-30, Y0 + 2, 12), (30, Y0 + 2, 16), "minecraft:grass_block")
    for dx in (-24, -8, 8, 24):
        f.tree(dx, Y0 + 3, 14, "minecraft:spruce_log", "minecraft:spruce_leaves", 4)
    f.fill((-2, Y0 + 3, -2), (2, Y0 + 3, 18), "minecraft:andesite")  # дорожка от ворот к донжону
    for dz in (0, 6, 12):
        f.banner(-10, dz, Y0 + 3, "red")
        f.banner(10, dz, Y0 + 3, "red")
    return f


# =====================================================================
# 2. КОРОЛЕВСКИЙ ГОРОД ЛЮЦИФЕНИИ
# =====================================================================
def build_city():
    f = Fn("city")
    Y = GROUND + 1  # 5 — уровень пола построек (стоим на y=5)

    # --- городская стена ----------------------------------------------
    f.wall_ring(-60, 30, 60, 105, GROUND, 9, "minecraft:cobblestone", gate_sides=("N", "S"), gate_half=6)
    f.tower(-57, 33, 4, GROUND, 13, "minecraft:cobblestone", "minecraft:bricks")
    f.tower(57, 33, 4, GROUND, 13, "minecraft:cobblestone", "minecraft:bricks")
    f.tower(-57, 102, 4, GROUND, 13, "minecraft:cobblestone", "minecraft:bricks")
    f.tower(57, 102, 4, GROUND, 13, "minecraft:cobblestone", "minecraft:bricks")

    # --- мостовая и площадь -------------------------------------------
    f.fill((-6, GROUND, 20), (6, GROUND, 110), "minecraft:stone_bricks")
    f.fill((-30, GROUND, 55), (30, GROUND, 85), "minecraft:polished_andesite")
    f.fill((-30, GROUND, 55), (-26, GROUND, 85), "minecraft:stone_bricks")
    f.fill((26, GROUND, 55), (30, GROUND, 85), "minecraft:stone_bricks")

    # --- фонтан в центре площади --------------------------------------
    f.fill((-6, GROUND, 64), (6, GROUND, 76), "minecraft:stone_bricks")
    f.fill((-4, GROUND, 66), (4, GROUND, 74), "minecraft:water")
    f.fill((-5, GROUND + 1, 65), (5, GROUND + 1, 65), "minecraft:stone_brick_wall")
    f.fill((-5, GROUND + 1, 75), (5, GROUND + 1, 75), "minecraft:stone_brick_wall")
    f.fill((-5, GROUND + 1, 65), (-5, GROUND + 1, 75), "minecraft:stone_brick_wall")
    f.fill((5, GROUND + 1, 65), (5, GROUND + 1, 75), "minecraft:stone_brick_wall")
    f.fill((0, GROUND + 1, 70), (0, GROUND + 4, 70), "minecraft:chiseled_stone_bricks")
    f.set((0, GROUND + 5, 70), "minecraft:gold_block")

    # --- дома горожан ---------------------------------------------------
    palette = [
        ("minecraft:oak_planks", "minecraft:bricks"),
        ("minecraft:white_concrete", "minecraft:dark_oak_planks"),
        ("minecraft:birch_planks", "minecraft:red_nether_bricks"),
        ("minecraft:cobblestone", "minecraft:spruce_planks"),
    ]
    i = 0
    for cz in (44, 58, 72, 86, 98):
        for cx, side in ((-34, 0), (34, 0)):
            wall, roof = palette[i % len(palette)]
            f.house(cx, cz, 11, 9, GROUND + 1, wall, roof, door_side=1)
            i += 1

    # лавки/навесы на площади
    for (sx, sz) in ((-20, 60), (20, 60), (-20, 80), (20, 80)):
        f.fill((sx - 2, GROUND + 3, sz - 2), (sx + 2, GROUND + 3, sz + 2), "minecraft:red_wool")
        f.set((sx - 2, GROUND + 1, sz - 2), "minecraft:oak_fence")
        f.set((sx + 2, GROUND + 1, sz - 2), "minecraft:oak_fence")
        f.set((sx - 2, GROUND + 1, sz + 2), "minecraft:oak_fence")
        f.set((sx + 2, GROUND + 1, sz + 2), "minecraft:oak_fence")

    # фонари и знамёна вдоль улицы
    for z in range(34, 108, 12):
        f.lamp(-8, z)
        f.lamp(8, z)
    for z in (50, 66, 82, 98):
        f.banner(-22, z, GROUND + 1, "red")
        f.banner(22, z, GROUND + 1, "red")

    # клумбы и деревья у стен
    for (tx, tz) in ((-45, 40), (45, 40), (-45, 95), (45, 95), (-50, 60), (50, 60)):
        f.tree(tx, GROUND + 1, tz, "minecraft:oak_log", "minecraft:oak_leaves", 5)
    for x in range(-50, 51, 5):
        if abs(x) > 36:
            f.set((x, GROUND + 1, 88), "minecraft:poppy" if x % 2 else "minecraft:oxeye_daisy")
    return f


# =====================================================================
# 3. ЭЛЬФЕГОРТ — королевство зелени
# =====================================================================
def build_elphegort():
    f = Fn("elphegort")
    CX, CZ = 330, 40
    Y = GROUND + 1

    # --- дорога от Люцифении -------------------------------------------
    f.fill((60, GROUND, 67), (295, GROUND, 73), "minecraft:grass_path")
    f.fill((288, GROUND, 40), (295, GROUND, 73), "minecraft:grass_path")

    # --- лес ------------------------------------------------------------
    for _ in range(150):
        ang = random.uniform(0, math.tau)
        dist = random.uniform(48, 135)
        x = int(CX + math.cos(ang) * dist)
        z = int(CZ + math.sin(ang) * dist * 0.8)
        if abs(z - CZ) < 26 and abs(x - CX) < 70:
            continue
        kind = random.choice(
            [("minecraft:oak_log", "minecraft:oak_leaves"),
             ("minecraft:birch_log", "minecraft:birch_leaves"),
             ("minecraft:dark_oak_log", "minecraft:dark_oak_leaves")]
        )
        f.tree(x, Y, z, kind[0], kind[1], random.randint(4, 7))

    # --- луга и цветы ---------------------------------------------------
    for _ in range(220):
        x = CX + random.randint(-70, 70)
        z = CZ + random.randint(-55, 55)
        f.set((x, Y, z), random.choice(
            ["minecraft:poppy", "minecraft:oxeye_daisy", "minecraft:cornflower",
             "minecraft:dandelion", "minecraft:azure_bluet", "minecraft:lily_of_the_valley"]))

    # --- деревня --------------------------------------------------------
    f.fill((CX - 20, GROUND, CZ - 20), (CX + 20, GROUND, CZ + 20), "minecraft:grass_path")
    # колодец
    f.fill((CX - 2, GROUND, CZ - 2), (CX + 2, GROUND, CZ + 2), "minecraft:mossy_cobblestone")
    f.fill((CX - 1, GROUND, CZ - 1), (CX + 1, GROUND, CZ + 1), "minecraft:water")
    f.fill((CX - 2, GROUND + 3, CZ - 2), (CX + 2, GROUND + 3, CZ + 2), "minecraft:oak_slab")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        f.fill((CX + dx, GROUND + 1, CZ + dz), (CX + dx, GROUND + 2, CZ + dz), "minecraft:oak_fence")

    # хижины по кругу
    for ang in [0, 60, 120, 180, 240, 300]:
        hx = int(CX + math.cos(math.radians(ang)) * 26)
        hz = int(CZ + math.sin(math.radians(ang)) * 22)
        f.house(hx, hz, 9, 8, GROUND + 1, "minecraft:spruce_planks", "minecraft:spruce_log", door_side=0)
        f.set((hx, GROUND + 2, hz), "minecraft:lantern")
        for dx in (-3, 3):
            f.set((hx + dx, GROUND + 1, hz + 5), "minecraft:oak_fence")

    # --- поля -----------------------------------------------------------
    for px in range(CX - 60, CX - 40, 6):
        f.fill((px, GROUND, CZ - 30), (px + 3, GROUND, CZ + 30), "minecraft:farmland[moisture=7]")
        f.fill((px, GROUND + 1, CZ - 30), (px + 3, GROUND + 1, CZ + 30), "minecraft:wheat[age=7]")
    for px in range(CX + 44, CX + 64, 6):
        f.fill((px, GROUND, CZ - 30), (px + 3, GROUND, CZ + 30), "minecraft:farmland[moisture=7]")
        f.fill((px, GROUND + 1, CZ - 30), (px + 3, GROUND + 1, CZ + 30), "minecraft:carrots[age=7]")

    # --- тысячелетнее древо (центр сцены) -------------------------------
    TX, TZ = CX - 14, CZ - 34
    f.fill((TX - 1, Y, TZ - 1), (TX + 1, Y + 26, TZ + 1), "minecraft:dark_oak_log")
    f.fill((TX - 2, Y, TZ - 2), (TX + 2, Y + 3, TZ + 2), "minecraft:dark_oak_log")
    for (dy, r) in ((22, 9), (25, 8), (28, 6), (31, 4)):
        f.fill((TX - r, Y + dy, TZ - r), (TX + r, Y + dy, TZ + r), "minecraft:oak_leaves", "replace air")
    f.fill((TX - 3, Y + 33, TZ - 3), (TX + 3, Y + 33, TZ + 3), "minecraft:oak_leaves", "replace air")
    # светлячки (фонари под кроной)
    for (dx, dz) in ((-6, 0), (6, 0), (0, -6), (0, 6)):
        f.fill((TX + dx, Y + 12, TZ + dz), (TX + dx, Y + 10, TZ + dz), "minecraft:chain")
        f.set((TX + dx, Y + 9, TZ + dz), "minecraft:lantern")

    # --- забор по опушке ------------------------------------------------
    for x in range(CX - 48, CX + 49, 3):
        f.set((x, Y, CZ - 36), "minecraft:oak_fence")
        f.set((x, Y, CZ + 36), "minecraft:oak_fence")
    return f


# =====================================================================
# 4. МАРЛОН — синий port
# =====================================================================
def build_marlon():
    f = Fn("marlon")
    PZ = 300

    # --- берег и море ---------------------------------------------------
    f.fill((-120, GROUND, 315), (120, GROUND, 340), "minecraft:sand")
    f.fill((-120, 1, 335), (120, GROUND, 470), "minecraft:water")
    f.fill((-120, GROUND, 470), (120, GROUND, 500), "minecraft:sand")
    f.fill((-120, GROUND, 500), (120, GROUND, 560), "minecraft:grass_block")

    # --- набережная -----------------------------------------------------
    f.fill((-40, GROUND, 308), (40, GROUND, 318), "minecraft:stone_bricks")
    f.fill((-40, GROUND + 1, 318), (40, GROUND + 1, 318), "minecraft:stone_brick_wall")
    for x in range(-38, 39, 10):
        f.set((x, GROUND + 1, 318), "minecraft:lantern")
        f.set((x, GROUND + 2, 308), "minecraft:lantern")

    # --- причал ---------------------------------------------------------
    f.fill((-5, GROUND + 1, 318), (5, GROUND + 1, 345), "minecraft:oak_planks")
    for x in (-5, 5):
        for z in range(320, 346, 6):
            f.fill((x, GROUND, z), (x, GROUND + 1, z), "minecraft:oak_log")
    for z in range(322, 346, 8):
        f.set((0, GROUND + 2, z), "minecraft:lantern")

    # --- корабли --------------------------------------------------------
    def ship(cx, cz, color):
        f.fill((cx - 6, GROUND + 1, cz - 12), (cx + 6, GROUND + 4, cz + 12), "minecraft:dark_oak_planks", "hollow")
        f.fill((cx - 4, GROUND + 4, cz - 10), (cx + 4, GROUND + 4, cz + 10), "minecraft:air")
        f.fill((cx - 5, GROUND + 5, cz - 11), (cx + 5, GROUND + 5, cz + 11), "minecraft:spruce_planks")
        f.fill((cx, GROUND + 2, cz), (cx, GROUND + 18, cz), "minecraft:oak_log")
        f.fill((cx - 1, GROUND + 12, cz), (cx + 1, GROUND + 16, cz), f"minecraft:{color}_wool")
        f.set((cx, GROUND + 19, cz), "minecraft:gold_block")
        f.fill((cx - 4, GROUND + 6, cz - 8), (cx + 4, GROUND + 6, cz - 4), "minecraft:spruce_planks")
        f.set((cx + 4, GROUND + 7, cz + 8), "minecraft:lantern")

    ship(-30, 352, "blue")
    ship(34, 360, "white")

    # --- маяк -----------------------------------------------------------
    LX, LZ = 62, 312
    f.fill((LX - 4, GROUND, LZ - 4), (LX + 4, GROUND + 18, LZ + 4), "minecraft:white_concrete", "hollow")
    f.fill((LX - 4, GROUND + 6, LZ - 4), (LX + 4, GROUND + 6, LZ + 4), "minecraft:blue_concrete")
    f.fill((LX - 4, GROUND + 12, LZ - 4), (LX + 4, GROUND + 12, LZ + 4), "minecraft:blue_concrete")
    f.fill((LX - 5, GROUND + 19, LZ - 5), (LX + 5, GROUND + 19, LZ + 5), "minecraft:stone_bricks")
    f.fill((LX - 3, GROUND + 20, LZ - 3), (LX + 3, GROUND + 23, LZ + 3), "minecraft:glass")
    f.set((LX, GROUND + 21, LZ), "minecraft:lantern")
    f.fill((LX - 4, GROUND + 24, LZ - 4), (LX + 4, GROUND + 24, LZ + 4), "minecraft:blue_concrete")
    f.fill((LX - 1, GROUND + 25, LZ), (LX + 1, GROUND + 27, LZ), "minecraft:blue_concrete")

    # --- портовые дома и таверна ---------------------------------------
    f.house(-22, 300, 13, 10, GROUND + 1, "minecraft:white_concrete", "minecraft:blue_concrete", 2)
    f.house(24, 302, 11, 9, GROUND + 1, "minecraft:oak_planks", "minecraft:blue_concrete", 2)
    f.house(-45, 296, 10, 8, GROUND + 1, "minecraft:white_concrete", "minecraft:blue_terracotta", 2)
    f.house(48, 294, 10, 8, GROUND + 1, "minecraft:white_concrete", "minecraft:blue_terracotta", 2)
    # вывеска таверны «Синий кит»
    f.set((24, GROUND + 5, 307), "minecraft:blue_banner")
    f.fill((-24, GROUND, 285), (24, GROUND, 308), "minecraft:stone_bricks")

    # --- дорога от города ----------------------------------------------
    f.fill((-4, GROUND, 108), (4, GROUND, 285), "minecraft:grass_path")
    for z in range(120, 285, 24):
        f.lamp(-7, z)
        f.lamp(7, z)
    return f


# =====================================================================
# 5. КРАСНЫЙ ЛАГЕРЬ РЕВОЛЮЦИИ
# =====================================================================
def build_camp():
    f = Fn("camp")
    CX, CZ = -260, 40
    Y = GROUND + 1

    # --- дорога на запад ------------------------------------------------
    f.fill((-255, GROUND, 37), (-60, GROUND, 43), "minecraft:grass_path")

    # --- красные скалы ---------------------------------------------------
    for (bx, bz, h) in ((-300, 20, 14), (-292, 58, 18), (-320, 40, 22), (-280, 12, 10), (-275, 70, 12)):
        for i in range(h):
            r = max(0, (h - i) // 2)
            f.fill((bx - r, Y + i, bz - r), (bx + r, Y + i, bz + r),
                   "minecraft:red_terracotta" if i % 3 else "minecraft:orange_terracotta")

    # --- лагерь ----------------------------------------------------------
    f.fill((CX - 26, GROUND, CZ - 22), (CX + 26, GROUND, CZ + 22), "minecraft:coarse_dirt")
    # костёр в центре
    f.fill((CX - 2, GROUND, CZ - 2), (CX + 2, GROUND, CZ + 2), "minecraft:cobblestone")
    f.set((CX, GROUND + 1, CZ), "minecraft:campfire[lit=true]")
    f.set((CX - 2, GROUND + 1, CZ), "minecraft:oak_log")
    f.set((CX + 2, GROUND + 1, CZ), "minecraft:oak_log")

    # палатки
    for (tx, tz) in ((CX - 16, CZ - 12), (CX + 16, CZ - 12), (CX - 16, CZ + 12), (CX + 16, CZ + 12),
                     (CX, CZ - 18), (CX, CZ + 18)):
        f.fill((tx - 4, Y, tz - 3), (tx + 4, Y + 3, tz + 3), "minecraft:red_wool", "hollow")
        f.fill((tx - 1, Y, tz + 3), (tx + 1, Y + 2, tz + 3), "minecraft:air")
        f.set((tx, Y + 4, tz), "minecraft:red_banner")
        f.set((tx, Y + 3, tz), "minecraft:lantern")

    # навесы и столы
    for (sx, sz) in ((CX - 8, CZ), (CX + 8, CZ)):
        f.fill((sx - 3, Y + 3, sz - 2), (sx + 3, Y + 3, sz + 2), "minecraft:red_wool")
        for (dx, dz) in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
            f.fill((sx + dx, Y, sz + dz), (sx + dx, Y + 2, sz + dz), "minecraft:oak_fence")
        f.set((sx, Y + 1, sz), "minecraft:barrel")
        f.set((sx + 1, Y + 1, sz), "minecraft:lantern")

    # частокол
    for x in range(CX - 28, CX + 30, 3):
        f.fill((x, Y, CZ - 24), (x, Y + 2, CZ - 24), "minecraft:oak_log")
        f.fill((x, Y, CZ + 24), (x, Y + 2, CZ + 24), "minecraft:oak_log")
    for z in range(CZ - 24, CZ + 25, 3):
        f.fill((CX - 28, Y, z), (CX - 28, Y + 2, z), "minecraft:oak_log")
        f.fill((CX + 28, Y, z), (CX + 28, Y + 2, z), "minecraft:oak_log")
    # вход в лагерь с востока
    f.fill((CX + 28, Y, CZ - 3), (CX + 28, Y + 2, CZ + 3), "minecraft:air")

    # тренировочные манекены (стойки)
    for (mx, mz) in ((CX - 6, CZ - 8), (CX - 6, CZ + 8), (CX + 6, CZ - 8), (CX + 6, CZ + 8)):
        f.set((mx, Y, mz), "minecraft:hay_block")
        f.set((mx, Y + 1, mz), "minecraft:hay_block")
        f.set((mx, Y + 2, mz), "minecraft:carved_pumpkin")

    # стяги
    for (bx, bz) in ((CX - 24, CZ - 20), (CX + 24, CZ - 20), (CX - 24, CZ + 20), (CX + 24, CZ + 20)):
        f.banner(bx, bz, Y, "red")
    return f


# =====================================================================
# 6. ПЕЙЗАЖ: холмы, пруды, деревья вдоль дорог
# =====================================================================
def wild(f, x1, z1, x2, z2, n_trees=40, n_hills=3, n_flowers=120, ponds=0):
    """Разбросанная природа внутри заданной области (выполняется, пока чанки загружены)."""
    Y = GROUND
    for _ in range(n_trees):
        x = random.randint(x1, x2)
        z = random.randint(z1, z2)
        f.tree(x, Y + 1, z, random.choice(["minecraft:oak_log", "minecraft:birch_log", "minecraft:spruce_log"]),
               random.choice(["minecraft:oak_leaves", "minecraft:birch_leaves", "minecraft:spruce_leaves"]),
               random.randint(4, 7))
    for _ in range(n_hills):
        hx = random.randint(x1 + 12, max(x1 + 13, x2 - 12))
        hz = random.randint(z1 + 12, max(z1 + 13, z2 - 12))
        r = random.randint(5, 9)
        for i in range(r):
            k = r - i
            f.fill((hx - k, Y + 1 + i, hz - k), (hx + k, Y + 1 + i, hz + k),
                   "minecraft:grass_block" if i < r // 2 else "minecraft:dirt")
    for _ in range(n_flowers):
        x = random.randint(x1, x2)
        z = random.randint(z1, z2)
        f.set((x, Y + 1, z), random.choice(
            ["minecraft:grass", "minecraft:tall_grass", "minecraft:poppy", "minecraft:dandelion",
             "minecraft:cornflower", "minecraft:oxeye_daisy"]))
    for _ in range(ponds):
        px = random.randint(x1 + 15, max(x1 + 16, x2 - 15))
        pz = random.randint(z1 + 15, max(z1 + 16, z2 - 15))
        r = random.randint(6, 10)
        f.fill((px - r, Y - 2, pz - r), (px + r, Y, pz + r), "minecraft:sand")
        f.fill((px - r + 3, Y, pz - r + 3), (px + r - 3, Y, pz + r - 3), "minecraft:water")


def forceload_cmds(x1, z1, x2, z2, action):
    """Разбивает область на несколько forceload-команд (лимит — 256 чанков на команду)."""
    cx1, cx2 = x1 // 16, x2 // 16
    cz1, cz2 = z1 // 16, z2 // 16
    nz = cz2 - cz1 + 1
    step = max(1, 256 // nz)
    cmds = []
    cx = cx1
    while cx <= cx2:
        ce = min(cx2, cx + step - 1)
        cmds.append(f"forceload {action} {cx * 16} {cz1 * 16} {ce * 16 + 15} {cz2 * 16 + 15}")
        cx = ce + 1
    return cmds


REGIONS = [
    # (имя, границы x1 z1 x2 z2, деревья, холмы, цветы, пруды)
    ("capital",   (-105, -70, 105, 112), 40, 2, 120, 0),
    ("south",     (-70, 112, 70, 292),   45, 3, 120, 1),
    ("elphegort", (185, -70, 470, 152),  0, 0, 0, 0),
    ("marlon",    (-125, 150, 125, 565), 30, 2, 60, 0),
    ("camp",      (-335, -40, -185, 95), 25, 3, 40, 0),
    ("west",      (-270, 0, -55, 100),   45, 4, 90, 1),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    builders = {
        "capital": [build_castle, build_city],
        "elphegort": [build_elphegort],
        "marlon": [build_marlon],
        "camp": [build_camp],
        "south": [], "west": [],
    }

    steps = []
    for (name, box, nt, nh, nf, npd) in REGIONS:
        x1, z1, x2, z2 = box
        # --- load
        load = Fn(f"load_{name}")
        for c in forceload_cmds(x1, z1, x2, z2, "add"):
            load.cmd(c)
        steps.append(load.save())
        # --- build
        for b in builders[name]:
            steps.append(b().save())
        w = Fn(f"wild_{name}")
        if nt or nh or nf or npd:
            wild(w, x1 + 4, z1 + 4, x2 - 4, z2 - 4, nt, nh, nf, npd)
            steps.append(w.save())
        # --- unload
        un = Fn(f"unload_{name}")
        for c in forceload_cmds(x1, z1, x2, z2, "remove"):
            un.cmd(c)
        steps.append(un.save())

    # --- пошаговый диспетчер сборки ---
    with open(os.path.join(OUT, "step.mcfunction"), "w", encoding="utf-8") as f:
        f.write("# Пошаговая сборка мира: одна операция за тик\n")
        f.write("scoreboard players add #bstep evil.tmp 1\n")
        delay = 0
        for ref in steps:
            delay += 1
            f.write(f"execute if score #bstep evil.tmp matches {delay} run function {ref}\n")
            if ref.startswith("evil:build/load_"):
                delay += 5      # даём серверу время подгрузить чанки
        f.write(f"execute if score #bstep evil.tmp matches {delay + 5} run function evil:build/finish\n")
    print(f"step.mcfunction: {len(steps)} шагов, финал на тике {delay + 5}")

    with open(os.path.join(OUT, "finish.mcfunction"), "w", encoding="utf-8") as f:
        f.write("# Мир собран\n")
        f.write("scoreboard players set #built evil.tmp 1\n")
        f.write('tellraw @a [{"text":"[Story of Evil] ","color":"gold"},{"text":"Королевства построены. Добро пожаловать.","color":"white"}]\n')


if __name__ == "__main__":
    main()
