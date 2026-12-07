#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор мира для сюжетной карты «Story of Evil: Дочь зла» (Minecraft 1.16.5).

Скрипт не требует Minecraft: он собирает .mcfunction-файлы с командами fill/setblock.
Датапак выполняет их пошагово при первом запуске мира
(см. data/evil/functions/build/step.mcfunction).

v2 — «красивая» версия: скатные крыши из ступеней, круглые башни со шпилями,
река с мостом и водопадом, рынок, корабли с оснасткой, сады, таблички, стражи.

Запуск:  python3 tools/gen_build.py
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "map", "StoryOfEvil", "data", "evil", "functions", "build")

MAX_VOL = 30000          # лимит /fill в 1.16.5 — 32768 блоков, берём с запасом
GROUND = 4               # верхний слой травы во флэт-мире
random.seed(2024)

# ── палитры ────────────────────────────────────────────────────────────────
CASTLE_WALL = "minecraft:stone_bricks"
CASTLE_TRIM = "minecraft:polished_andesite"
CASTLE_ROOF = "minecraft:dark_prismarine"
GOLD = "minecraft:gold_block"


def B(block: str) -> str:
    return block if ":" in block else "minecraft:" + block


class Fn:
    """Один .mcfunction-файл."""

    def __init__(self, name):
        self.name = name
        self.lines = []

    # ── базовое ────────────────────────────────────────────────────────────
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

    def sign(self, p, lines, wood="oak"):
        nbt = ",".join(f'Text{i + 1}:\'{{"text":"{ln}","color":"black"}}\'' for i, ln in enumerate(lines[:4]))
        self.cmd(f"setblock {p[0]} {p[1]} {p[2]} minecraft:{wood}_sign{{{nbt}}}")

    def sign_post(self, x, y, z, lines, wood="oak", base="minecraft:oak_planks"):
        """Табличка на собственной подставке (для мест без готового пола)."""
        self.set((x, y - 1, z), base)
        self.sign((x, y, z), lines, wood)

    def summon(self, x, y, z, nbt):
        self.cmd(f"summon {nbt} {x} {y} {z}")

    def save(self):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, self.name + ".mcfunction")
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(f"# Автогенерация: tools/gen_build.py -> build/{self.name}.mcfunction\n")
            fp.write("\n".join(self.lines) + "\n")
        print(f"{self.name:14s} {len(self.lines):6d} команд")
        return f"evil:build/{self.name}"

    def box_hollow(self, p1, p2, block):
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        self.fill((x1, y1, z1), (x2, y1, z2), block)
        self.fill((x1, y2, z1), (x2, y2, z2), block)
        self.fill((x1, y1, z1), (x2, y2, z1), block)
        self.fill((x1, y1, z2), (x2, y2, z2), block)
        self.fill((x1, y1, z1), (x1, y2, z2), block)
        self.fill((x2, y1, z1), (x2, y2, z2), block)

    # ── геометрия круга ────────────────────────────────────────────────────
    def disc(self, cx, cz, r, y, block, inner=-1):
        for dz in range(-r, r + 1):
            half = int(math.sqrt(max(0, r * r - dz * dz)))
            if inner <= 0:
                self.fill((cx - half, y, cz + dz), (cx + half, y, cz + dz), block)
                continue
            ih = int(math.sqrt(max(0, inner * inner - dz * dz)))
            if ih >= half:
                continue
            self.fill((cx - half, y, cz + dz), (cx - ih - 1, y, cz + dz), block)
            self.fill((cx + ih + 1, y, cz + dz), (cx + half, y, cz + dz), block)

    def round_tower(self, cx, cz, r, y0, h, wall=CASTLE_WALL, band=CASTLE_TRIM,
                    cone=CASTLE_ROOF, cap=GOLD, windows=True):
        for y in range(y0, y0 + h):
            self.disc(cx, cz, r, y, wall, r - 2)
        for y in (y0 + 1, y0 + h // 2, y0 + h - 1):
            self.disc(cx, cz, r, y, band, r - 2)
        # зубцы
        self.disc(cx, cz, r, y0 + h, wall, r - 1)
        # окна-бойницы
        if windows:
            for y in (y0 + 4, y0 + 9, y0 + 14):
                if y < y0 + h - 1:
                    self.set((cx, y, cz + r), "minecraft:black_stained_glass_pane")
                    self.set((cx, y, cz - r), "minecraft:black_stained_glass_pane")
                    self.set((cx + r, y, cz), "minecraft:black_stained_glass_pane")
                    self.set((cx - r, y, cz), "minecraft:black_stained_glass_pane")
        # конус
        for i in range(r):
            self.disc(cx, cz, r - i, y0 + h + 1 + i, cone)
        self.set((cx, y0 + h + r + 1, cz), cap)

    # ── крыши ──────────────────────────────────────────────────────────────
    def gable_roof(self, cx, cz, hw, hd, y, stair, ridge="minecraft:dark_oak_slab"):
        """Двускатная крыша: конёк вдоль оси X, скаты — на север и юг."""
        for i in range(hd):
            yy = y + i
            zs = cz + hd - i          # южный скат (поднимается к северу)
            zn = cz - hd + i          # северный скат (поднимается к югу)
            self.fill((cx - hw, yy, zs), (cx + hw, yy, zs), f"{stair}[facing=north]")
            self.fill((cx - hw, yy, zn), (cx + hw, yy, zn), f"{stair}[facing=south]")
        self.fill((cx - hw, y + hd, cz), (cx + hw, y + hd, cz), ridge)

    def hip_roof(self, cx, cz, hw, hd, y, stair, cap="minecraft:dark_oak_slab"):
        """Четырёхскатная крыша."""
        steps = min(hw, hd)
        for i in range(steps):
            yy = y + i
            kx, kz = hw - i, hd - i
            self.fill((cx - kx, yy, cz - kz), (cx + kx, yy, cz - kz), f"{stair}[facing=south]")
            self.fill((cx - kx, yy, cz + kz), (cx + kx, yy, cz + kz), f"{stair}[facing=north]")
            self.fill((cx - kx, yy, cz - kz + 1), (cx - kx, yy, cz + kz - 1), f"{stair}[facing=east]")
            self.fill((cx + kx, yy, cz - kz + 1), (cx + kx, yy, cz + kz - 1), f"{stair}[facing=west]")
        self.fill((cx - 1, y + steps, cz - 1), (cx + 1, y + steps, cz + 1), cap)

    def ring(self, x1, z1, x2, z2, y, block, t=1):
        """Рамка по периметру (карнизы, пояса) — не заливает внутренность."""
        self.fill((x1, y, z1), (x2, y, z1 + t - 1), block)
        self.fill((x1, y, z2 - t + 1), (x2, y, z2), block)
        self.fill((x1, y, z1), (x1 + t - 1, y, z2), block)
        self.fill((x2 - t + 1, y, z1), (x2, y, z2), block)

    def spire(self, cx, cz, r, y, stair, cap=GOLD):
        for i in range(r):
            k = r - i
            self.fill((cx - k, y + i, cz - k), (cx + k, y + i, cz + k), stair)
        self.set((cx, y + r, cz), cap)

    # ── мелочи ─────────────────────────────────────────────────────────────
    def lamp_post(self, x, z, y=GROUND + 1, h=3, post="minecraft:spruce_fence", light="minecraft:lantern"):
        self.fill((x, y, z), (x, y + h - 1, z), post)
        self.set((x, y + h, z), light)

    def chandelier(self, x, y, z, drop=4):
        self.fill((x, y, z), (x, y - drop, z), "minecraft:chain")
        self.set((x, y - drop - 1, z), "minecraft:lantern")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            self.set((x + dx, y - 1, z + dz), "minecraft:chain")
            self.set((x + dx, y - 2, z + dz), "minecraft:lantern")

    def window(self, x, y, z, pane="minecraft:glass_pane", frame="minecraft:oak_trapdoor", facing="south"):
        self.set((x, y, z), pane)
        self.set((x, y - 1, z), frame + f"[facing={facing},half=top,open=false]")

    def banner(self, x, y, z, color="red"):
        self.set((x, y, z), "minecraft:polished_andesite")
        self.set((x, y + 1, z), "minecraft:spruce_fence")
        self.set((x, y + 2, z), "minecraft:spruce_fence")
        self.set((x, y + 3, z), f"minecraft:{color}_banner")

    def hedge(self, x1, z1, x2, z2, y=GROUND + 1, block="minecraft:oak_leaves"):
        self.fill((x1, y, z1), (x2, y, z2), block, "replace air")
        self.fill((x1, y + 1, z1), (x2, y + 1, z2), block, "replace air")

    def flowerbed(self, x1, z1, x2, z2, y, palette=None):
        palette = palette or ["minecraft:poppy", "minecraft:oxeye_daisy", "minecraft:cornflower",
                              "minecraft:dandelion", "minecraft:azure_bluet", "minecraft:allium"]
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if (x + z) % 2 == 0:
                    self.set((x, y, z), random.choice(palette))

    def statue(self, x, y, z, block="minecraft:quartz_block", accent=GOLD):
        """Маленькая статуя на постаменте (2 блока в высоту + акцент)."""
        self.fill((x - 1, y, z - 1), (x + 1, y, z + 1), "minecraft:chiseled_stone_bricks")
        self.set((x, y + 1, z), block)
        self.set((x, y + 2, z), block)
        self.set((x, y + 3, z), accent)

    def guard_stand(self, x, y, z, rot=0):
        """Страж-манекен в латах (декор)."""
        self.cmd(
            f"summon minecraft:armor_stand {x} {y} {z} {{NoGravity:1b,Invulnerable:1b,ShowArms:1b,"
            f"Rotation:[{rot}f,0f],"
            f'ArmorItems:[{{id:"minecraft:iron_helmet",Count:1b}},{{id:"minecraft:iron_chestplate",Count:1b}},'
            f'{{id:"minecraft:iron_leggings",Count:1b}},{{id:"minecraft:iron_boots",Count:1b}}],'
            f'HandItems:[{{id:"minecraft:iron_sword",Count:1b}},{{id:"minecraft:shield",Count:1b}}]}}'
        )

    # ── природа ────────────────────────────────────────────────────────────
    def tree(self, x, y, z, log="minecraft:oak_log", leaves="minecraft:oak_leaves", h=5):
        self.fill((x, y, z), (x, y + h - 1, z), log)
        top = y + h - 1
        self.fill((x - 2, top - 1, z - 2), (x + 2, top - 1, z + 2), leaves, "replace air")
        self.fill((x - 2, top, z - 2), (x + 2, top, z + 2), leaves, "replace air")
        self.fill((x - 1, top + 1, z - 1), (x + 1, top + 1, z + 1), leaves, "replace air")
        self.set((x, top + 2, z), leaves)

    def tree_big(self, x, y, z, log="minecraft:dark_oak_log", leaves="minecraft:dark_oak_leaves", h=8):
        """Большое дерево с ветвями — для леса Эльфегорта и рощ."""
        self.fill((x, y, z), (x, y + h - 1, z), log)
        top = y + h - 1
        for (dx, dz, dy) in ((1, 0, h - 3), (-1, 0, h - 4), (0, 1, h - 2), (0, -1, h - 3)):
            self.set((x + dx * 2, y + dy, z + dz * 2), log)
            self.set((x + dx * 3, y + dy + 1, z + dz * 3), log)
        self.fill((x - 3, top, z - 3), (x + 3, top, z + 3), leaves, "replace air")
        self.fill((x - 2, top + 1, z - 2), (x + 2, top + 1, z + 2), leaves, "replace air")
        self.fill((x - 1, top + 2, z - 1), (x + 1, top + 2, z + 1), leaves, "replace air")
        self.set((x, top + 3, z), leaves)

    def spruce(self, x, y, z, h=9):
        self.fill((x, y, z), (x, y + h - 1, z), "minecraft:spruce_log")
        for i in range(h - 2):
            yy = y + 2 + i
            r = max(0, (h - 2 - i) // 2)
            self.fill((x - r, yy, z - r), (x + r, yy, z + r), "minecraft:spruce_leaves", "replace air")

    def hill(self, cx, cz, r, h, grass="minecraft:grass_block", dirt="minecraft:dirt", stone="minecraft:stone"):
        for i in range(h):
            k = max(0, r - i)
            block = grass if i < h // 3 else (dirt if i < 2 * h // 3 else stone)
            self.fill((cx - k, GROUND + 1 + i, cz - k), (cx + k, GROUND + 1 + i, cz + k), block)

    def pond(self, cx, cz, r):
        self.fill((cx - r, GROUND - 2, cz - r), (cx + r, GROUND, cz + r), "minecraft:sand")
        self.fill((cx - r + 3, GROUND - 1, cz - r + 3), (cx + r - 3, GROUND, cz + r - 3),
                  "minecraft:water[level=0]")
        for ang in range(0, 360, 30):
            x = cx + int(math.cos(math.radians(ang)) * (r - 2))
            z = cz + int(math.sin(math.radians(ang)) * (r - 2))
            self.set((x, GROUND + 1, z), "minecraft:lily_pad")
            self.set((cx + int(math.cos(math.radians(ang)) * r), GROUND + 1,
                      cz + int(math.sin(math.radians(ang)) * r)), "minecraft:oak_fence")

    # ── постройки ──────────────────────────────────────────────────────────
    def house2(self, cx, cz, w, d, y, wall="minecraft:oak_planks", roof="minecraft:oak_stairs",
               beam="minecraft:dark_oak_planks", door_side="south", awning=None,
               chimney=True, floors=2, lantern=True):
        """Дом в две высоты со скатной крышей, дымоходом и навесом над дверью."""
        x1, x2 = cx - w // 2, cx + w // 2
        z1, z2 = cz - d // 2, cz + d // 2

        self.fill((x1, y, z1), (x2, y, z2), "minecraft:cobblestone")
        top = y
        for f in range(floors):
            base = top + 1
            self.fill((x1, base, z1), (x2, base + 3, z2), wall, "hollow")
            # балки по углам
            for (bx, bz) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
                self.fill((bx, base, bz), (bx, base + 3, bz), beam)
            # окна
            for wz in (z1, z2):
                for wx in range(x1 + 2, x2 - 1, 3):
                    self.set((wx, base + 2, wz), "minecraft:glass_pane")
            # перекрытие
            self.fill((x1, base + 3, z1), (x2, base + 3, z2), beam)
            top = base + 3

        # крыша
        hw, hd = w // 2 + 1, d // 2 + 1
        self.gable_roof(cx, cz, hw, hd, top + 1, roof)

        # дверь + навес + фонарь
        if door_side == "south":
            self.fill((cx - 1, y + 1, z2), (cx + 1, y + 2, z2), "minecraft:air")
            self.set((cx, y + 3, z2), "minecraft:lantern" if lantern else beam)
            if awning:
                self.fill((cx - 3, y + 4, z2 + 1), (cx + 3, y + 4, z2 + 2), awning)
                self.set((cx - 3, y + 3, z2 + 2), "minecraft:oak_fence")
                self.set((cx + 3, y + 3, z2 + 2), "minecraft:oak_fence")
            else:
                self.set((cx - 3, y + 1, z2 + 1), "minecraft:potted_poppy")
                self.set((cx + 3, y + 1, z2 + 1), "minecraft:potted_dandelion")
        else:  # север
            self.fill((cx - 1, y + 1, z1), (cx + 1, y + 2, z1), "minecraft:air")
            self.set((cx, y + 3, z1), "minecraft:lantern" if lantern else beam)

        # дымоход
        if chimney:
            chx = x2 - 1
            chz = z1 + 1
            self.fill((chx, top, chz), (chx, top + 4, chz), "minecraft:bricks")
            self.set((chx, top + 5, chz), "minecraft:campfire[lit=true]")

    def market_stall(self, x, z, y, color_a="minecraft:red_wool", color_b="minecraft:white_wool"):
        # стойка
        for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            self.fill((x + dx, y, z + dz), (x + dx, y + 2, z + dz), "minecraft:oak_fence")
        # полосатый навес
        for i in range(-2, 3):
            self.fill((x + i, y + 3, z - 2), (x + i, y + 3, z + 2), color_a if i % 2 else color_b)
        # прилавок и товар
        self.fill((x - 2, y + 1, z), (x + 2, y + 1, z), "minecraft:oak_slab")
        self.set((x - 1, y + 2, z), "minecraft:barrel")
        self.set((x + 1, y + 2, z), "minecraft:cartography_table")
        self.set((x, y + 2, z), "minecraft:lantern")

    def clock_tower(self, cx, cz, y, h=24, wall="minecraft:stone_bricks", roof="minecraft:dark_prismarine"):
        self.fill((cx - 3, y, cz - 3), (cx + 3, y + h, cz + 3), wall, "hollow")
        for yy in (y + 4, y + 12):
            self.fill((cx - 3, yy, cz - 3), (cx + 3, yy, cz + 3), CASTLE_TRIM)
        # циферблат с четырёх сторон
        for (dx, dz) in ((0, 3), (0, -3), (3, 0), (-3, 0)):
            self.fill((cx + dx - 1, y + h - 4, cz + dz - 1), (cx + dx + 1, y + h - 2, cz + dz + 1),
                      "minecraft:white_concrete")
            self.set((cx + dx, y + h - 3, cz + dz), "minecraft:black_concrete")
        # колокол под крышей
        self.set((cx, y + h - 1, cz), "minecraft:bell[attachment=floor]")
        # крыша
        self.spire(cx, cz, 4, y + h + 1, roof)
        self.set((cx, y + h + 6, cz), GOLD)
        # вход
        self.fill((cx - 1, y + 1, cz + 3), (cx + 1, y + 3, cz + 3), "minecraft:air")

    def bridge(self, x1, z1, x2, z2, y, deck="minecraft:oak_planks", rail="minecraft:oak_fence"):
        self.fill((x1, y, z1), (x2, y, z2), deck)
        for x in range(x1, x2 + 1, 2):
            self.set((x, y + 1, z1), rail)
            self.set((x, y + 1, z2), rail)
        # опоры
        for x in range(x1, x2 + 1, 6):
            self.fill((x, y - 4, z1 + 1), (x, y - 1, z2 - 1), "minecraft:oak_log")

    def ship(self, cx, cz, y, sail="minecraft:white_wool", hull="minecraft:dark_oak_planks"):
        # корпус (сужение к носу)
        for i, half in enumerate((6, 6, 5, 5, 4, 3, 2, 1)):
            zz = cz - 12 + i * 3
            self.fill((cx - half, y, zz), (cx + half, y + 2, zz + 2), hull, "hollow")
            self.fill((cx - half + 1, y + 1, zz + 1), (cx + half - 1, y + 2, zz + 1), "minecraft:air")
        # палуба
        self.fill((cx - 5, y + 3, cz - 10), (cx + 5, y + 3, cz + 8), "minecraft:spruce_planks")
        # мачты и реи
        self.fill((cx, y + 3, cz - 4), (cx, y + 18, cz - 4), "minecraft:oak_log")
        self.fill((cx, y + 3, cz + 5), (cx, y + 14, cz + 5), "minecraft:oak_log")
        # паруса
        self.fill((cx - 4, y + 9, cz - 4), (cx + 4, y + 15, cz - 4), sail)
        self.fill((cx - 3, y + 7, cz + 5), (cx + 3, y + 11, cz + 5), sail)
        # флажок и фонари
        self.set((cx, y + 19, cz - 4), "minecraft:blue_banner")
        for (dx, dz) in ((-4, -8), (4, -8), (-4, 6), (4, 6)):
            self.set((cx + dx, y + 4, cz + dz), "minecraft:lantern")

    def crane(self, x, z, y):
        self.fill((x, y, z), (x, y + 6, z), "minecraft:oak_log")
        self.fill((x - 4, y + 6, z), (x, y + 6, z), "minecraft:oak_log")
        self.fill((x - 4, y + 6, z), (x - 4, y + 2, z), "minecraft:chain")
        self.set((x - 4, y + 1, z), "minecraft:hay_block")


# ═══════════════════════════════════════════════════════════════════════════
#  СТОЛИЦА: ЗАМОК
# ═══════════════════════════════════════════════════════════════════════════
def castle_walls():
    f = Fn("castle_walls")
    Y = GROUND
    top = Y + 2                      # y = 6 — уровень двора

    # ── плато ─────────────────────────────────────────────────────────────
    f.fill((-55, Y, -60), (55, top, 20), CASTLE_WALL)
    f.fill((-55, top, -60), (55, top, 20), "minecraft:stone_bricks")
    f.fill((-56, top, -61), (56, top, 21), CASTLE_TRIM)

    # парадная лестница с юга: три ступени от земли до плато
    for i in range(3):
        z = 22 + i
        y = Y + i
        f.fill((-9, y, z), (9, y, z),
               "minecraft:stone_brick_stairs[facing=north,half=bottom,shape=straight]")
        f.fill((-9, y + 1, z), (9, y + 1, z), "minecraft:air")
    f.fill((-11, Y + 1, 22), (-10, Y + 3, 24), "minecraft:stone_brick_wall")
    f.fill((10, Y + 1, 22), (11, Y + 3, 24), "minecraft:stone_brick_wall")
    f.set((-11, Y + 4, 22), "minecraft:lantern")
    f.set((11, Y + 4, 22), "minecraft:lantern")

    # ── внешние стены ─────────────────────────────────────────────────────
    t = 3
    x1, x2, z1, z2 = -45, 45, -50, 10
    h = 14
    f.fill((x1, top + 1, z1), (x2, top + h, z1 + t - 1), CASTLE_WALL)
    f.fill((x1, top + 1, z2 - t + 1), (x2, top + h, z2), CASTLE_WALL)
    f.fill((x1, top + 1, z1), (x1 + t - 1, top + h, z2), CASTLE_WALL)
    f.fill((x2 - t + 1, top + 1, z1), (x2, top + h, z2), CASTLE_WALL)
    # карниз (только по периметру!)
    f.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, top + h + 1, CASTLE_TRIM, 2)
    # зубцы
    for x in range(x1, x2 + 1, 2):
        f.set((x, top + h + 2, z1), CASTLE_WALL)
        f.set((x, top + h + 2, z2), CASTLE_WALL)
    for z in range(z1, z2 + 1, 2):
        f.set((x1, top + h + 2, z), CASTLE_WALL)
        f.set((x2, top + h + 2, z), CASTLE_WALL)
    # бойницы
    for x in range(x1 + 6, x2 - 4, 10):
        for y in (top + 4, top + 9):
            f.set((x, y, z2), "minecraft:black_stained_glass_pane")
            f.set((x, y, z1), "minecraft:black_stained_glass_pane")

    # ── ворота: арка, решётка, стражи ─────────────────────────────────────
    f.fill((-6, top + 1, z2 - t + 1), (6, top + 8, z2), "minecraft:air")
    for i in range(3):
        f.fill((-6 + i, top + 9 + i, z2 - t + 1), (6 - i, top + 9 + i, z2), CASTLE_WALL)
    f.fill((-7, top + 1, z2), (-7, top + 9, z2), CASTLE_TRIM)
    f.fill((7, top + 1, z2), (7, top + 9, z2), CASTLE_TRIM)
    f.fill((-5, top + 6, z2 - 1), (5, top + 6, z2 - 1), "minecraft:iron_bars")
    f.fill((-5, top + 3, z2 - 1), (5, top + 3, z2 - 1), "minecraft:iron_bars")
    f.fill((-6, top + 10, z2 - t + 1), (6, top + 10, z2), "minecraft:chiseled_stone_bricks")
    f.banner(-8, top + 1, z2 + 1, "red")
    f.banner(8, top + 1, z2 + 1, "red")
    f.guard_stand(-5, top + 1, z2 - 2, 180)
    f.guard_stand(5, top + 1, z2 - 2, 180)

    # ── угловые круглые башни ─────────────────────────────────────────────
    for (tx, tz) in ((-42, -47), (42, -47), (-42, 7), (42, 7)):
        f.round_tower(tx, tz, 5, top + 1, 20)
        f.banner(tx, top + 21, tz + 5, "red")

    # ── дорожка от ворот к донжону ────────────────────────────────────────
    f.fill((-3, top, 0), (3, top, z2 - t), "minecraft:andesite")
    f.fill((-4, top, 0), (-4, top, z2 - t), CASTLE_TRIM)
    f.fill((4, top, 0), (4, top, z2 - t), CASTLE_TRIM)
    return f


def castle_keep():
    f = Fn("castle_keep")
    Y = GROUND
    top = Y + 2
    KX1, KZ1, KX2, KZ2 = -18, -30, 18, 2

    # ── корпус донжона ────────────────────────────────────────────────────
    f.fill((KX1, top + 1, KZ1), (KX2, top + 32, KZ2), CASTLE_WALL, "hollow")
    f.fill((KX1 - 1, top + 1, KZ1 - 1), (KX2 + 1, top + 1, KZ2 + 1), CASTLE_TRIM)

    # пояса, пилястры, контрфорсы
    for y in range(top + 8, top + 31, 8):
        f.ring(KX1 - 1, KZ1 - 1, KX2 + 1, KZ2 + 1, y, "minecraft:chiseled_stone_bricks", 2)
    for (bx, bz) in ((KX1, KZ1), (KX2, KZ1), (KX1, KZ2), (KX2, KZ2)):
        f.fill((bx, top + 1, bz), (bx, top + 30, bz), CASTLE_TRIM)
    for z in range(KZ1 + 4, KZ2 - 2, 6):
        f.fill((KX1, top + 2, z), (KX1, top + 16, z), CASTLE_TRIM)
        f.fill((KX2, top + 2, z), (KX2, top + 16, z), CASTLE_TRIM)

    # ── вход ──────────────────────────────────────────────────────────────
    f.fill((-3, top + 1, KZ2), (3, top + 7, KZ2), "minecraft:air")
    for i in range(2):
        f.fill((-3 + i, top + 8 + i, KZ2), (3 - i, top + 8 + i, KZ2), CASTLE_WALL)
    f.fill((-4, top + 1, KZ2), (-4, top + 8, KZ2), "minecraft:chiseled_quartz_block")
    f.fill((4, top + 1, KZ2), (4, top + 8, KZ2), "minecraft:chiseled_quartz_block")
    f.set((-2, top + 8, KZ2 + 1), "minecraft:lantern")
    f.set((2, top + 8, KZ2 + 1), "minecraft:lantern")
    f.sign((3, top + 1, KZ2 + 1), ["ТРОННЫЙ ЗАЛ"])

    # ── витражи и роза-окно ───────────────────────────────────────────────
    for (wx, wz) in ((KX1, -20), (KX2, -20), (KX1, -8), (KX2, -8)):
        f.fill((wx, top + 12, wz - 1), (wx, top + 18, wz + 1), "minecraft:light_blue_stained_glass")
        f.fill((wx, top + 12, wz), (wx, top + 18, wz), "minecraft:white_stained_glass")
        f.set((wx, top + 19, wz), "minecraft:purple_stained_glass")
    # роза-окно на южном фасаде
    f.fill((-4, top + 18, KZ2), (4, top + 18, KZ2), "minecraft:purple_stained_glass")
    f.fill((-3, top + 19, KZ2), (3, top + 19, KZ2), "minecraft:magenta_stained_glass")
    f.fill((-2, top + 20, KZ2), (2, top + 20, KZ2), "minecraft:purple_stained_glass")
    f.fill((-3, top + 17, KZ2), (3, top + 17, KZ2), "minecraft:magenta_stained_glass")
    f.fill((-4, top + 16, KZ2), (4, top + 16, KZ2), "minecraft:purple_stained_glass")

    # ── крыша и шпиль ─────────────────────────────────────────────────────
    f.spire(0, (KZ1 + KZ2) // 2, 12, top + 33, CASTLE_ROOF)
    f.fill((-3, top + 46, -14), (3, top + 46, -14), GOLD)
    f.set((0, top + 47, -14), "minecraft:end_rod")
    for (dx, dz) in ((9, -22), (-9, -22), (9, -6), (-9, -6)):
        f.set((dx, top + 34, dz), "minecraft:red_banner")

    # ── тронный зал ───────────────────────────────────────────────────────
    f.fill((-16, top + 1, -28), (16, top + 1, 0), "minecraft:polished_diorite")
    f.fill((-3, top + 2, -20), (3, top + 2, 0), "minecraft:red_carpet")
    f.fill((-3, top + 2, -22), (3, top + 2, -21), "minecraft:red_carpet")
    # колонны с капителями
    for cz in (-24, -18, -12, -6):
        for cx in (-12, 12):
            f.fill((cx, top + 2, cz), (cx, top + 26, cz), "minecraft:quartz_pillar")
            f.set((cx, top + 26, cz), "minecraft:chiseled_quartz_block")
            f.set((cx, top + 1, cz), "minecraft:chiseled_quartz_block")
            f.set((cx, top + 27, cz), "minecraft:lantern")
    # постамент и трон
    for i in range(3):
        f.fill((-5 + i // 2, top + 2 + i, -27 + i), (5 - i // 2, top + 2 + i, -21 - i), "minecraft:quartz_block")
    f.fill((-4, top + 5, -26), (4, top + 5, -22), "minecraft:red_carpet")
    f.fill((-2, top + 5, -25), (2, top + 5, -23), "minecraft:gold_block")
    f.fill((0, top + 5, -27), (0, top + 11, -27), "minecraft:dark_oak_planks")
    f.set((0, top + 12, -27), GOLD)
    f.set((-1, top + 6, -26), "minecraft:red_carpet")
    f.set((1, top + 6, -26), "minecraft:red_carpet")
    f.set((-2, top + 6, -24), "minecraft:lantern")
    f.set((2, top + 6, -24), "minecraft:lantern")
    # люстры и знамёна
    for cz in (-22, -14, -6):
        f.chandelier(0, top + 26, cz, 3)
    for cz in (-24, -16, -8):
        f.set((-15, top + 8, cz), "minecraft:red_wall_banner[facing=east]")
        f.set((15, top + 8, cz), "minecraft:red_wall_banner[facing=west]")
    # канделябры и стражи у входа
    f.set((-6, top + 2, -1), "minecraft:lantern")
    f.set((6, top + 2, -1), "minecraft:lantern")
    f.guard_stand(-4, top + 2, -2, 180)
    f.guard_stand(4, top + 2, -2, 180)
    return f


def castle_garden():
    f = Fn("castle_garden")
    Y = GROUND
    top = Y + 2

    # ── двор: газон вместо каменной плиты (замок дышит) ───────────────────
    f.fill((-44, top, -49), (44, top, -31), "minecraft:grass_block")
    f.fill((-44, top, 3), (44, top, 9), "minecraft:grass_block")
    f.fill((-44, top, -30), (-19, top, 2), "minecraft:grass_block")
    f.fill((19, top, -30), (44, top, 2), "minecraft:grass_block")
    f.fill((-56, top, 10), (56, top, 20), "minecraft:grass_block")
    # мостовые дорожки
    f.fill((-3, top, 2), (3, top, 21), "minecraft:andesite")
    f.fill((-3, top, -30), (3, top, -21), "minecraft:andesite")
    f.fill((-19, top, -2), (19, top, -1), "minecraft:andesite")
    f.fill((-19, top, 0), (-14, top, 1), "minecraft:andesite")
    f.fill((14, top, 0), (19, top, 1), "minecraft:andesite")

    # ── сад перед донжоном ────────────────────────────────────────────────
    f.fill((-14, top, 2), (14, top, 8), "minecraft:grass_block")
    f.hedge(-14, 2, 14, 2)
    f.hedge(-14, 8, 14, 8)
    f.hedge(-14, 2, -14, 8)
    f.hedge(14, 2, 14, 8)
    f.flowerbed(-12, 3, -6, 7, top + 1)
    f.flowerbed(6, 3, 12, 7, top + 1)
    # фонтан в центре
    f.fill((-3, top, 4), (3, top, 6), "minecraft:stone_bricks")
    f.fill((-2, top, 5), (2, top, 5), "minecraft:water[level=0]")
    f.fill((-3, top + 1, 4), (3, top + 1, 4), "minecraft:stone_brick_wall")
    f.fill((-3, top + 1, 6), (3, top + 1, 6), "minecraft:stone_brick_wall")
    f.fill((0, top + 1, 5), (0, top + 3, 5), "minecraft:chiseled_stone_bricks")
    f.set((0, top + 4, 5), GOLD)
    # статуи и фонари
    for x in (-10, 10):
        f.statue(x, top, 3)
        f.statue(x, top, 7)
    for x in (-7, 7):
        f.lamp_post(x, 9, top + 1, 3)

    # ── часовня на западе двора ───────────────────────────────────────────
    CX1, CX2, CZ1, CZ2 = -43, -29, -38, -20
    f.fill((CX1, top + 1, CZ1), (CX2, top + 16, CZ2), CASTLE_WALL, "hollow")
    f.fill((CX1 - 1, top + 17, CZ1 - 1), (CX2 + 1, top + 17, CZ2 + 1), CASTLE_TRIM)
    for i in range(6):
        f.fill((CX1 + i, top + 18 + i, CZ1 + i), (CX2 - i, top + 18 + i, CZ2 - i), CASTLE_ROOF)
    f.set((CX1 + 5, top + 24, CZ1 + 5), GOLD)
    # стрельчатые окна
    for z in (CZ1 + 5, CZ1 + 12):
        f.fill((CX2, top + 6, z), (CX2, top + 10, z), "minecraft:lime_stained_glass")
        f.set((CX2, top + 11, z), "minecraft:lime_stained_glass")
    f.fill((CX1 + 5, top + 1, CZ2), (CX1 + 9, top + 4, CZ2), "minecraft:air")
    f.set((CX1 + 7, top + 5, CZ2 + 1), "minecraft:lantern")
    f.sign((CX1 + 10, top + 1, CZ2 + 1), ["ЧАСОВНЯ"])

    # ── конюшня на востоке ────────────────────────────────────────────────
    f.fill((26, top, -30), (40, top, -18), "minecraft:coarse_dirt")
    for (sx, sz) in ((27, -29), (39, -29), (27, -19), (39, -19)):
        f.fill((sx, top, sz), (sx, top + 4, sz), "minecraft:oak_log")
    f.fill((26, top + 5, -30), (40, top + 5, -18), "minecraft:hay_block")
    f.fill((26, top + 1, -18), (40, top + 3, -18), "minecraft:oak_fence")
    f.fill((26, top + 4, -18), (40, top + 4, -18), "minecraft:oak_fence")
    for x in (30, 34, 38):
        f.set((x, top + 1, -26), "minecraft:hay_block")
    f.set((33, top + 6, -24), "minecraft:lantern")
    # телега с сеном
    f.fill((31, top + 1, -22), (35, top + 1, -21), "minecraft:oak_planks")
    f.fill((31, top + 2, -22), (35, top + 2, -21), "minecraft:hay_block")

    # ── аллея перед воротами и партеры ────────────────────────────────────
    for z in range(12, 20, 3):
        f.tree(-10, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 5)
        f.tree(10, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 5)
        f.lamp_post(-6, z, top + 1, 3)
        f.lamp_post(6, z, top + 1, 3)
    for (px1, px2) in ((-34, -20), (20, 34)):
        f.fill((px1, top, -14), (px2, top, 8), "minecraft:grass_block")
        f.hedge(px1, -14, px2, -14, top + 1)
        f.hedge(px1, 8, px2, 8, top + 1)
        f.hedge(px1, -14, px1, 8, top + 1)
        f.hedge(px2, -14, px2, 8, top + 1)
        f.flowerbed(px1 + 2, -12, px2 - 2, -8, top + 1)
        f.flowerbed(px1 + 2, 2, px2 - 2, 6, top + 1)
    f.statue(-27, top, -3)
    f.statue(27, top, -3)

    # ── деревья и знамёна во дворе ────────────────────────────────────────
    for (tx, tz) in ((-24, -6), (24, -6), (-24, 4), (24, 4)):
        f.tree(tx, top + 1, tz, "minecraft:spruce_log", "minecraft:spruce_leaves", 5)
    for (bx, bz) in ((-20, 9), (20, 9), (-30, -14), (30, -14)):
        f.banner(bx, top + 1, bz, "red")
    f.guard_stand(-16, top + 1, 6, 90)
    f.guard_stand(16, top + 1, 6, 270)
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  СТОЛИЦА: ГОРОД
# ═══════════════════════════════════════════════════════════════════════════
def city_streets():
    f = Fn("city_streets")
    Y = GROUND
    y = Y + 1

    # ── городская стена ───────────────────────────────────────────────────
    x1, x2, z1, z2 = -60, 60, 30, 105
    h = 9
    f.fill((x1, Y, z1), (x2, Y + h, z1 + 2), "minecraft:cobblestone")
    f.fill((x1, Y, z2 - 2), (x2, Y + h, z2), "minecraft:cobblestone")
    f.fill((x1, Y, z1), (x1 + 2, Y + h, z2), "minecraft:cobblestone")
    f.fill((x2 - 2, Y, z1), (x2, Y + h, z2), "minecraft:cobblestone")
    f.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, Y + h + 1, CASTLE_TRIM, 2)
    for x in range(x1, x2 + 1, 2):
        f.set((x, Y + h + 2, z1), "minecraft:mossy_cobblestone")
        f.set((x, Y + h + 2, z2), "minecraft:mossy_cobblestone")
    for z in range(z1, z2 + 1, 2):
        f.set((x1, Y + h + 2, z), "minecraft:mossy_cobblestone")
        f.set((x2, Y + h + 2, z), "minecraft:mossy_cobblestone")
    # проёмы ворот
    f.fill((-6, Y, z1), (6, Y + 7, z1 + 2), "minecraft:air")
    f.fill((-6, Y, z2 - 2), (6, Y + 7, z2), "minecraft:air")
    for zz in (z1, z2 - 2):
        for i in range(3):
            f.fill((-6 + i, Y + 8 + i, zz), (6 - i, Y + 8 + i, zz + 2), "minecraft:cobblestone")

    # ── башни по углам и у ворот ──────────────────────────────────────────
    for (tx, tz) in ((-57, 33), (57, 33), (-57, 102), (57, 102)):
        f.round_tower(tx, tz, 4, Y, 14, wall="minecraft:cobblestone", band=CASTLE_TRIM,
                      cone="minecraft:bricks", cap="minecraft:lantern")
    for (tx, tz) in ((-9, 105), (9, 105)):
        f.round_tower(tx, tz, 3, Y, 11, wall="minecraft:cobblestone", band=CASTLE_TRIM,
                      cone="minecraft:bricks", cap="minecraft:lantern")
    f.banner(-12, Y + 1, 106, "red")
    f.banner(12, Y + 1, 106, "red")

    # ── мостовые ──────────────────────────────────────────────────────────
    f.fill((-6, Y, 20), (6, Y, 110), "minecraft:stone_bricks")
    f.fill((-7, Y, 20), (-7, Y, 110), "minecraft:andesite")
    f.fill((7, Y, 20), (7, Y, 110), "minecraft:andesite")
    f.fill((-30, Y, 55), (30, Y, 85), "minecraft:polished_andesite")
    # узор площади
    for i in range(-30, 31, 6):
        f.fill((i, Y, 55), (i, Y, 85), "minecraft:stone_bricks")
    f.fill((-30, Y, 70), (30, Y, 70), "minecraft:stone_bricks")
    f.fill((-30, Y, 55), (-26, Y, 85), "minecraft:cobblestone")
    f.fill((26, Y, 55), (30, Y, 85), "minecraft:cobblestone")

    # ── фонтан ────────────────────────────────────────────────────────────
    f.fill((-6, Y, 64), (6, Y, 76), "minecraft:stone_bricks")
    f.fill((-4, Y, 66), (4, Y, 74), "minecraft:water[level=0]")
    for i in range(-5, 6):
        f.set((i, Y + 1, 65), "minecraft:stone_brick_wall")
        f.set((i, Y + 1, 75), "minecraft:stone_brick_wall")
    for z in range(65, 76):
        f.set((-5, Y + 1, z), "minecraft:stone_brick_wall")
        f.set((5, Y + 1, z), "minecraft:stone_brick_wall")
    f.fill((0, Y + 1, 70), (0, Y + 5, 70), "minecraft:chiseled_stone_bricks")
    f.set((0, Y + 6, 70), GOLD)
    for (dx, dz) in ((0, 3), (0, -3), (3, 0), (-3, 0)):
        f.set((dx, Y + 2, 70 + dz), "minecraft:stone_brick_wall")
    # скамейки у фонтана
    for (bx, bz) in ((-10, 66), (10, 66), (-10, 74), (10, 74)):
        f.fill((bx - 2, Y + 1, bz), (bx + 2, Y + 1, bz), "minecraft:oak_slab")
        f.set((bx - 2, Y + 1, bz + 1), "minecraft:oak_fence")
        f.set((bx + 2, Y + 1, bz + 1), "minecraft:oak_fence")

    # ── часы-башня ────────────────────────────────────────────────────────
    f.clock_tower(-22, 94, Y, 22)
    f.sign((-22, Y + 1, 98), ["РАТУША"])

    # ── фонари, знамёна, клумбы ───────────────────────────────────────────
    for z in range(34, 108, 12):
        f.lamp_post(-9, z, Y + 1, 3)
        f.lamp_post(9, z, Y + 1, 3)
    for z in (50, 66, 82, 98):
        f.banner(-24, Y + 1, z, "red")
        f.banner(24, Y + 1, z, "red")
    for x in range(-44, 45, 4):
        if abs(x) > 34:
            f.set((x, Y + 1, 88), "minecraft:poppy" if x % 2 else "minecraft:oxeye_daisy")
    return f


def city_houses():
    f = Fn("city_houses")
    Y = GROUND
    y = Y + 1
    styles = [
        ("minecraft:oak_planks", "minecraft:oak_stairs", "minecraft:red_wool"),
        ("minecraft:white_terracotta", "minecraft:dark_oak_stairs", "minecraft:blue_wool"),
        ("minecraft:birch_planks", "minecraft:spruce_stairs", "minecraft:green_wool"),
        ("minecraft:cobblestone", "minecraft:brick_stairs", "minecraft:yellow_wool"),
        ("minecraft:stripped_oak_wood", "minecraft:dark_oak_stairs", "minecraft:cyan_wool"),
    ]
    i = 0
    # два ряда домов вдоль улицы
    for cz in (40, 52, 84, 96):
        for cx in (-34, 34):
            wall, roof, awn = styles[i % len(styles)]
            f.house2(cx, cz, 11, 8, y, wall=wall, roof=roof, awning=None if i % 2 else awn)
            i += 1
    # дома у площади (лицом внутрь)
    for cz in (58, 72):
        for cx in (-40, 40):
            wall, roof, awn = styles[i % len(styles)]
            f.house2(cx, cz, 10, 10, y, wall=wall, roof=roof, floors=2)
            i += 1
    # маленькая кофейня с террасой
    f.house2(-46, 66, 9, 9, y, wall="minecraft:spruce_planks", roof="minecraft:spruce_stairs",
             awning="minecraft:red_wool")
    f.sign_post(-46, y, 72, ["ТАВЕРНА", "«ЗОЛОТОЙ", "ХЛЕБ»"])
    for (tx, tz) in ((-52, 74), (-46, 76), (-40, 74)):
        f.fill((tx, y, tz), (tx + 1, y, tz + 1), "minecraft:oak_slab")
        f.set((tx, y + 1, tz), "minecraft:oak_fence")
    # садики у домов
    for cx in (-34, 34):
        for cz in (46, 90):
            f.hedge(cx - 5, cz - 6, cx + 5, cz - 6)
            f.flowerbed(cx - 4, cz - 5, cx + 4, cz - 4, y)
    return f


def city_market():
    f = Fn("city_market")
    Y = GROUND
    y = Y + 1
    # ── рынок на площади ──────────────────────────────────────────────────
    colors = [("minecraft:red_wool", "minecraft:white_wool"),
              ("minecraft:blue_wool", "minecraft:white_wool"),
              ("minecraft:green_wool", "minecraft:yellow_wool"),
              ("minecraft:orange_wool", "minecraft:white_wool")]
    spots = [(-20, 58), (20, 58), (-20, 82), (20, 82)]
    for i, (sx, sz) in enumerate(spots):
        a, b = colors[i % len(colors)]
        f.market_stall(sx, sz, y, a, b)
    # товары и ящики
    for (bx, bz) in ((-24, 62), (24, 62), (-24, 78), (24, 78)):
        f.set((bx, y, bz), "minecraft:barrel")
        f.set((bx + 1, y, bz), "minecraft:barrel")
        f.set((bx, y + 1, bz), "minecraft:composter")
    # прилавок с рыбой
    f.fill((-3, y, 60), (3, y, 60), "minecraft:oak_slab")
    for x in (-2, 0, 2):
        f.set((x, y + 1, 60), "minecraft:cauldron")
    f.sign((-23, y, 60), ["РЫНОК"])
    # телеги
    for (tx, tz) in ((-14, 88), (14, 88)):
        f.fill((tx - 2, y, tz), (tx + 2, y, tz + 1), "minecraft:oak_planks")
        f.fill((tx - 2, y + 1, tz), (tx + 2, y + 1, tz + 1), "minecraft:hay_block")
    # стража у ворот
    f.guard_stand(-5, y, 103, 0)
    f.guard_stand(5, y, 103, 0)
    # уличные детали
    for (px, pz) in ((-8, 56), (8, 56), (-8, 84), (8, 84)):
        f.set((px, y, pz), "minecraft:potted_blue_orchid")
    # деревья по углам площади и клумбы по краю
    for (tx, tz) in ((-28, 58), (28, 58), (-28, 82), (28, 82)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 5)
        f.fill((tx - 1, Y, tz - 1), (tx + 1, Y, tz + 1), "minecraft:grass_block")
    for z in range(56, 86, 4):
        f.flowerbed(-32, z, -31, z + 1, y)
        f.flowerbed(31, z, 32, z + 1, y)
    for z in range(38, 104, 8):
        f.flowerbed(-8, z, -7, z, y)
        f.flowerbed(7, z, 8, z, y)
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ЭЛЬФЕГОРТ
# ═══════════════════════════════════════════════════════════════════════════
def elph_forest():
    f = Fn("elph_forest")
    CX, CZ = 330, 40
    Y = GROUND + 1

    # ── дорога от столицы ─────────────────────────────────────────────────
    f.fill((60, GROUND, 67), (295, GROUND, 73), "minecraft:grass_path")
    f.fill((288, GROUND, 40), (295, GROUND, 73), "minecraft:grass_path")
    for z in range(76, 290, 20):
        f.lamp_post(-4, z, GROUND + 1, 3)
        f.lamp_post(4, z, GROUND + 1, 3)

    # ── опушка и лес ──────────────────────────────────────────────────────
    for _ in range(190):
        ang = random.uniform(0, math.tau)
        dist = random.uniform(50, 135)
        x = int(CX + math.cos(ang) * dist)
        z = int(CZ + math.sin(ang) * dist * 0.82)
        if abs(z - CZ) < 28 and abs(x - CX) < 62:
            continue
        if abs(z - CZ) < 8 and x < CX:      # не загораживать дорогу
            continue
        r = random.random()
        if r < 0.45:
            f.tree_big(x, Y, z, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves", random.randint(7, 9))
        elif r < 0.8:
            f.tree(x, Y, z, "minecraft:oak_log", "minecraft:oak_leaves", random.randint(5, 7))
        else:
            f.spruce(x, Y, z, random.randint(7, 10))

    # ── поляны: трава, цветы, грибы, ягоды ────────────────────────────────
    for _ in range(320):
        x = CX + random.randint(-80, 80)
        z = CZ + random.randint(-60, 60)
        f.set((x, Y, z), random.choice(
            ["minecraft:grass", "minecraft:tall_grass", "minecraft:fern", "minecraft:poppy",
             "minecraft:oxeye_daisy", "minecraft:cornflower", "minecraft:azure_bluet",
             "minecraft:lily_of_the_valley", "minecraft:brown_mushroom", "minecraft:red_mushroom"]))
    for _ in range(40):
        x = CX + random.randint(-70, 70)
        z = CZ + random.randint(-50, 50)
        f.set((x, Y, z), "minecraft:sweet_berry_bush[age=3]")

    # ── забор по опушке у дороги ──────────────────────────────────────────
    for x in range(240, 290, 3):
        f.set((x, Y, 66), "minecraft:oak_fence")
        f.set((x, Y, 74), "minecraft:oak_fence")
    return f


def elph_village():
    f = Fn("elph_village")
    CX, CZ = 330, 40
    Y = GROUND + 1

    # ── площадь и колодец ─────────────────────────────────────────────────
    f.fill((CX - 22, GROUND, CZ - 22), (CX + 22, GROUND, CZ + 22), "minecraft:grass_path")
    f.fill((CX - 3, GROUND, CZ - 3), (CX + 3, GROUND, CZ + 3), "minecraft:mossy_cobblestone")
    f.fill((CX - 2, GROUND, CZ - 2), (CX + 2, GROUND, CZ + 2), "minecraft:water[level=0]")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        f.fill((CX + dx, GROUND + 1, CZ + dz), (CX + dx, GROUND + 3, CZ + dz), "minecraft:oak_fence")
    f.fill((CX - 3, GROUND + 4, CZ - 3), (CX + 3, GROUND + 4, CZ + 3), "minecraft:oak_slab")
    f.set((CX, GROUND + 5, CZ), "minecraft:lantern")

    # ── хижины с соломенными крышами ──────────────────────────────────────
    for ang in (0, 60, 120, 180, 240, 300):
        hx = int(CX + math.cos(math.radians(ang)) * 30)
        hz = int(CZ + math.sin(math.radians(ang)) * 26)
        f.fill((hx - 4, GROUND, hz - 4), (hx + 4, GROUND, hz + 4), "minecraft:coarse_dirt")
        f.fill((hx - 4, Y, hz - 4), (hx + 4, Y + 3, hz + 4), "minecraft:spruce_planks", "hollow")
        f.fill((hx - 3, Y + 3, hz - 3), (hx + 3, Y + 3, hz + 3), "minecraft:oak_planks")
        f.fill((hx - 5, Y + 4, hz - 5), (hx + 5, Y + 4, hz + 5), "minecraft:hay_block")
        f.fill((hx - 3, Y + 5, hz - 3), (hx + 3, Y + 5, hz + 3), "minecraft:hay_block")
        f.fill((hx - 1, Y + 6, hz - 1), (hx + 1, Y + 6, hz + 1), "minecraft:hay_block")
        # дверь внутрь площади
        dx = -1 if hx > CX else 1
        f.fill((hx + dx, Y, hz), (hx + dx, Y + 1, hz), "minecraft:air")
        f.set((hx + dx * 2, Y + 2, hz), "minecraft:lantern")
        # огород и ульи
        f.fill((hx - 4, Y, hz + 6), (hx + 4, Y, hz + 8), "minecraft:farmland[moisture=7]")
        f.fill((hx - 4, Y + 1, hz + 6), (hx + 4, Y + 1, hz + 6), "minecraft:wheat[age=7]")
        f.fill((hx - 4, Y + 1, hz + 7), (hx + 4, Y + 1, hz + 7), "minecraft:carrots[age=7]")
        f.fill((hx - 4, Y + 1, hz + 8), (hx + 4, Y + 1, hz + 8), "minecraft:beetroots[age=3]")
        f.set((hx + 5, Y, hz - 5), "minecraft:beehive")
        f.set((hx - 5, Y, hz - 5), "minecraft:barrel")
        f.set((hx + 5, Y, hz + 5), "minecraft:composter")

    # ── рынок и табличка ──────────────────────────────────────────────────
    f.market_stall(CX - 12, CZ + 8, Y, "minecraft:green_wool", "minecraft:white_wool")
    f.market_stall(CX + 12, CZ + 8, Y, "minecraft:yellow_wool", "minecraft:brown_wool")
    f.sign((CX - 4, Y, CZ + 22), ["ЭЛЬФЕГОРТ", "страна зелени"])
    # зелёные островки и клумбы на площади
    for _ in range(70):
        x = CX + random.randint(-20, 20)
        z = CZ + random.randint(-20, 20)
        if abs(x - CX) < 7 and abs(z - CZ) < 7:
            continue
        if abs(x - CX) > 6 or abs(z - CZ) > 6:
            f.set((x, GROUND, z), "minecraft:grass_block")
            if random.random() < 0.6:
                f.set((x, Y, z), random.choice(["minecraft:grass", "minecraft:poppy",
                                                "minecraft:oxeye_daisy", "minecraft:dandelion"]))
    for (bx, bz) in ((-18, -18), (18, -18), (-18, 18), (18, 18)):
        f.lamp_post(CX + bx, CZ + bz, Y, 3)

    # ── Тысячелетнее древо ────────────────────────────────────────────────
    TX, TZ = CX - 16, CZ - 36
    f.fill((TX - 2, Y, TZ - 2), (TX + 2, Y + 26, TZ + 2), "minecraft:dark_oak_log")
    f.fill((TX - 3, Y, TZ - 3), (TX + 3, Y + 3, TZ + 3), "minecraft:dark_oak_log")
    # корни
    for (dx, dz) in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4)):
        f.fill((TX + dx, Y, TZ + dz), (TX + dx, Y + 1, TZ + dz), "minecraft:dark_oak_log")
        f.fill((TX + dx // 2, Y, TZ + dz // 2), (TX + dx // 2, Y + 1, TZ + dz // 2), "minecraft:dark_oak_log")
    # крона
    for (dy, r) in ((20, 11), (24, 10), (28, 8), (32, 6), (35, 3)):
        f.fill((TX - r, Y + dy, TZ - r), (TX + r, Y + dy, TZ + r), "minecraft:oak_leaves", "replace air")
    # фонари в кроне
    for (dx, dz) in ((-7, 0), (7, 0), (0, -7), (0, 7)):
        f.fill((TX + dx, Y + 16, TZ + dz), (TX + dx, Y + 12, TZ + dz), "minecraft:chain")
        f.set((TX + dx, Y + 11, TZ + dz), "minecraft:lantern")
    # святилище у подножия
    f.fill((TX - 4, Y, TZ + 6), (TX + 4, Y, TZ + 12), "minecraft:mossy_stone_bricks")
    f.fill((TX - 3, Y + 1, TZ + 7), (TX + 3, Y + 1, TZ + 11), "minecraft:mossy_stone_bricks")
    f.set((TX - 3, Y + 2, TZ + 7), "minecraft:mossy_stone_brick_wall")
    f.set((TX + 3, Y + 2, TZ + 7), "minecraft:mossy_stone_brick_wall")
    f.fill((TX - 2, Y + 2, TZ + 9), (TX + 2, Y + 2, TZ + 9), "minecraft:oak_slab")
    f.set((TX, Y + 3, TZ + 9), "minecraft:lectern[has_book=true]")
    f.set((TX - 2, Y + 3, TZ + 9), "minecraft:lantern")
    f.set((TX + 2, Y + 3, TZ + 9), "minecraft:lantern")
    f.sign_post(TX + 6, Y, TZ + 9, ["ДРЕВО", "ТЫСЯЧЕЛЕТИЙ"])
    f.set((TX, Y + 3, TZ + 6), "minecraft:oak_fence")
    f.set((TX, Y + 2, TZ + 6), "minecraft:oak_fence")
    return f


def elph_river():
    f = Fn("elph_river")
    CX, CZ = 330, 40
    Y = GROUND

    # ── река с севера на юг ───────────────────────────────────────────────
    RX = 372
    f.fill((RX - 6, Y - 3, -40), (RX + 6, Y, 150), "minecraft:water[level=0]")
    # берега
    f.fill((RX - 8, Y, -40), (RX - 7, Y, 150), "minecraft:sand")
    f.fill((RX + 7, Y, -40), (RX + 8, Y, 150), "minecraft:sand")
    for z in range(-36, 148, 6):
        f.set((RX + random.randint(-4, 4), Y, z), "minecraft:lily_pad")
        f.set((RX + random.choice([-5, 5]), Y + 1, z + 2), "minecraft:sea_pickle[waterlogged=true,pickles=2]")
    # мост через реку
    f.bridge(RX - 10, CZ - 4, RX + 10, CZ + 4, Y + 1)
    f.fill((RX - 10, Y + 1, CZ - 4), (RX + 10, Y + 1, CZ - 4), "minecraft:stone_bricks")
    f.fill((RX - 10, Y + 1, CZ + 4), (RX + 10, Y + 1, CZ + 4), "minecraft:stone_bricks")
    f.fill((RX - 10, Y + 2, CZ - 5), (RX + 10, Y + 2, CZ - 5), "minecraft:oak_fence")
    f.fill((RX - 10, Y + 2, CZ + 5), (RX + 10, Y + 2, CZ + 5), "minecraft:oak_fence")
    f.sign((RX - 9, Y + 2, CZ - 3), ["МОСТ"])

    # ── водопад: скала с руслом ───────────────────────────────────────────
    f.fill((RX - 12, Y, -52), (RX + 12, Y + 12, -42), "minecraft:stone")
    f.fill((RX - 13, Y + 12, -53), (RX + 13, Y + 12, -41), "minecraft:mossy_stone_bricks")
    f.fill((RX - 13, Y + 13, -53), (RX + 13, Y + 13, -41), "minecraft:grass_block")
    # русло в скале
    f.fill((RX - 1, Y, -47), (RX + 1, Y + 12, -43), "minecraft:air")
    f.fill((RX - 2, Y, -47), (RX - 2, Y + 12, -43), "minecraft:mossy_cobblestone")
    f.fill((RX + 2, Y, -47), (RX + 2, Y + 12, -43), "minecraft:mossy_cobblestone")
    # вода на гребне — падает в русло
    f.fill((RX - 1, Y + 11, -46), (RX + 1, Y + 12, -44), "minecraft:water[level=0]")
    f.fill((RX - 1, Y + 12, -47), (RX + 1, Y + 12, -47), "minecraft:water[level=0]")

    # ── каменный круг на поляне ───────────────────────────────────────────
    SCX, SCZ = 300, 80
    for ang in range(0, 360, 30):
        x = int(SCX + math.cos(math.radians(ang)) * 8)
        z = int(SCZ + math.sin(math.radians(ang)) * 8)
        f.fill((x, Y + 1, z), (x, Y + 3, z), "minecraft:mossy_stone_bricks")
    f.fill((SCX - 2, Y, SCZ - 2), (SCX + 2, Y, SCZ + 2), "minecraft:mossy_stone_bricks")
    f.set((SCX, Y + 1, SCZ), "minecraft:lantern")

    # ── пруд с лилиями ────────────────────────────────────────────────────
    f.pond(268, 20, 11)
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  МАРЛОН
# ═══════════════════════════════════════════════════════════════════════════
def marlon_town():
    f = Fn("marlon_town")
    Y = GROUND
    y = Y + 1
    PZ = 300

    # ── мостовая и дорога из столицы ──────────────────────────────────────
    f.fill((-4, Y, 108), (4, Y, 292), "minecraft:grass_path")
    for z in range(120, 292, 20):
        f.lamp_post(-7, z, Y + 1, 3)
        f.lamp_post(7, z, Y + 1, 3)
    f.fill((-34, Y, 288), (34, Y, 306), "minecraft:stone_bricks")
    f.fill((-34, Y, 292), (34, Y, 292), "minecraft:andesite")
    f.fill((-34, Y, 300), (34, Y, 300), "minecraft:andesite")

    # ── дома в порту ──────────────────────────────────────────────────────
    spots = [(-24, 296, "minecraft:white_terracotta", "minecraft:blue_terracotta"),
             (24, 297, "minecraft:white_concrete", "minecraft:blue_concrete"),
             (-42, 293, "minecraft:white_terracotta", "minecraft:blue_wool"),
             (44, 294, "minecraft:quartz_block", "minecraft:blue_concrete")]
    for (hx, hz, wall, roof_mat) in spots:
        stair = "minecraft:dark_oak_stairs" if "terracotta" in roof_mat else "minecraft:blue_stairs" \
            if False else "minecraft:dark_oak_stairs"
        f.house2(hx, hz, 11, 9, y, wall=wall, roof=stair, door_side="south")
        f.flowerbed(hx - 4, hz + 5, hx + 4, hz + 6, y,
                    ["minecraft:cornflower", "minecraft:oxeye_daisy", "minecraft:azure_bluet"])
    # таверна «Синий кит» с террасой
    f.house2(2, 292, 13, 10, y, wall="minecraft:stripped_oak_wood", roof="minecraft:dark_oak_stairs",
             awning="minecraft:blue_wool")
    f.sign((8, y, 298), ["ТАВЕРНА", "«СИНИЙ КИТ»"])
    for (tx, tz) in ((-4, 304), (2, 306), (8, 304)):
        f.fill((tx, y, tz), (tx + 1, y, tz + 1), "minecraft:oak_slab")
        f.set((tx, y + 1, tz), "minecraft:oak_fence")
        f.set((tx, y + 2, tz), "minecraft:lantern")
    # рыбный рынок
    for (sx, sz) in ((-14, 296), (-8, 296)):
        f.market_stall(sx, sz, y, "minecraft:light_blue_wool", "minecraft:white_wool")
    for x in range(-16, 0, 2):
        f.set((x, y + 1, 291), "minecraft:barrel")
    f.sign((-20, y, 306), ["МАРЛОН"])

    # ── портовые краны и склады ───────────────────────────────────────────
    f.crane(-30, 312, Y)
    f.crane(28, 312, Y)
    for (bx, bz) in ((-38, 306), (-36, 306), (36, 306), (38, 306)):
        f.set((bx, y, bz), "minecraft:barrel")
        f.set((bx, y + 1, bz), "minecraft:barrel")
    return f


def marlon_harbor():
    f = Fn("marlon_harbor")
    Y = GROUND
    y = Y + 1

    # ── море ──────────────────────────────────────────────────────────────
    f.fill((-120, Y - 3, 335), (120, Y, 470), "minecraft:water[level=0]")
    f.fill((-120, Y, 470), (120, Y, 500), "minecraft:sand")
    f.fill((-120, Y, 500), (120, Y + 1, 560), "minecraft:grass_block")
    # буйки и водоросли
    for x in range(-100, 101, 24):
        f.fill((x, Y, 360), (x, Y + 2, 360), "minecraft:oak_fence")
        f.set((x, Y + 3, 360), "minecraft:white_wool")
    for _ in range(120):
        x = random.randint(-110, 110)
        z = random.randint(345, 465)
        f.set((x, Y - 1, z), "minecraft:kelp_plant")
    for _ in range(60):
        x = random.randint(-110, 110)
        z = random.randint(345, 465)
        f.set((x, Y, z), "minecraft:sea_pickle[waterlogged=true,pickles=3]")

    # ── набережная со стеной ──────────────────────────────────────────────
    f.fill((-42, Y, 306), (42, Y, 320), "minecraft:stone_bricks")
    f.fill((-42, Y + 1, 320), (42, Y + 1, 320), "minecraft:stone_brick_wall")
    f.fill((-42, Y, 318), (42, Y, 318), "minecraft:polished_andesite")
    for x in range(-40, 41, 8):
        f.set((x, Y + 1, 320), "minecraft:lantern")
    for x in range(-40, 41, 16):
        f.fill((x, Y + 1, 306), (x, Y + 2, 306), "minecraft:stone_brick_wall")
        f.set((x, Y + 3, 306), "minecraft:lantern")

    # ── пирс ──────────────────────────────────────────────────────────────
    f.fill((-5, Y + 1, 320), (5, Y + 1, 348), "minecraft:oak_planks")
    for x in (-5, 5):
        for z in range(322, 349, 6):
            f.fill((x, Y - 1, z), (x, Y + 1, z), "minecraft:oak_log")
    for z in range(324, 348, 6):
        f.set((0, Y + 2, z), "minecraft:lantern")
    f.fill((-2, Y + 1, 340), (2, Y + 1, 340), "minecraft:oak_planks")
    f.set((-4, Y + 2, 344), "minecraft:barrel")
    f.set((4, Y + 2, 344), "minecraft:barrel")

    # ── маяк ──────────────────────────────────────────────────────────────
    LX, LZ = 62, 312
    for i in range(18):
        r = 4 if i < 12 else 3
        block = "minecraft:white_concrete" if (i // 3) % 2 == 0 else "minecraft:blue_concrete"
        f.disc(LX, LZ, r, Y + i, block, r - 2)
    f.disc(LX, LZ, 5, Y + 19, "minecraft:stone_bricks", 3)
    f.fill((LX - 3, Y + 20, LZ - 3), (LX + 3, Y + 23, LZ + 3), "minecraft:glass")
    f.set((LX, Y + 21, LZ), "minecraft:sea_lantern")
    f.set((LX, Y + 22, LZ), "minecraft:lantern")
    f.fill((LX - 4, Y + 24, LZ - 4), (LX + 4, Y + 24, LZ + 4), "minecraft:blue_concrete")
    for i in range(4):
        k = 4 - i
        f.fill((LX - k, Y + 25 + i, LZ - k), (LX + k, Y + 25 + i, LZ + k), "minecraft:blue_concrete")
    f.fill((LX - 2, Y, LZ - 2), (LX + 2, Y + 4, LZ + 2), "minecraft:chiseled_stone_bricks")

    # ── дюны на пляже ─────────────────────────────────────────────────────
    for (dx, dz) in ((-70, 480), (-40, 490), (0, 484), (44, 492), (80, 478)):
        for i in range(4):
            k = 4 - i
            f.fill((dx - k, Y + i, dz - k), (dx + k, Y + i, dz + k), "minecraft:sand")
        f.fill((dx - 2, Y + 4, dz - 2), (dx + 2, Y + 4, dz + 2), "minecraft:sand")
    # ── острова в море ────────────────────────────────────────────────────
    for (ix, iz, r) in ((-70, 412, 7), (62, 432, 6), (8, 456, 5), (-34, 470, 8)):
        f.fill((ix - r, Y - 2, iz - r), (ix + r, Y, iz + r), "minecraft:stone")
        f.fill((ix - r + 2, Y, iz - r + 2), (ix + r - 2, Y, iz + r - 2), "minecraft:sand")
        f.fill((ix - r + 4, Y + 1, iz - r + 4), (ix + r - 4, Y + 1, iz + r - 4), "minecraft:grass_block")
        f.spruce(ix, Y + 2, iz, 7)
        f.set((ix + 2, Y + 1, iz + 2), "minecraft:sea_pickle[waterlogged=true,pickles=2]")

    # пальмовая роща = дубы на пляже
    for (tx, tz) in ((-52, 505), (-20, 512), (12, 508), (48, 516), (84, 503)):
        f.tree(tx, Y + 1, tz, "minecraft:jungle_log", "minecraft:jungle_leaves", 6)
    return f


def marlon_ships():
    f = Fn("marlon_ships")
    Y = GROUND + 1
    f.ship(-32, 352, Y, "minecraft:blue_wool")
    f.ship(34, 360, Y, "minecraft:white_wool")
    f.ship(0, 372, Y, "minecraft:red_wool")
    f.ship(70, 388, Y, "minecraft:cyan_wool")
    f.ship(-68, 418, Y, "minecraft:red_wool")
    # лодки у пирса
    for (bx, bz) in ((-9, 330), (9, 334)):
        f.fill((bx - 1, Y, bz), (bx + 1, Y, bz + 2), "minecraft:oak_planks")
        f.fill((bx, Y, bz), (bx, Y + 1, bz + 1), "minecraft:oak_planks")
        f.set((bx, Y + 2, bz + 1), "minecraft:oak_fence")
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ЛАГЕРЬ КРАСНОЙ ЗАРИ
# ═══════════════════════════════════════════════════════════════════════════
def camp_main():
    f = Fn("camp_main")
    CX, CZ = -260, 40
    Y = GROUND
    y = Y + 1

    # ── дорога на восток ──────────────────────────────────────────────────
    f.fill((-255, Y, 37), (-60, Y, 43), "minecraft:grass_path")

    # ── красные скалы ─────────────────────────────────────────────────────
    for (bx, bz, h) in ((-300, 20, 16), (-292, 60, 20), (-322, 40, 24), (-282, 10, 11), (-274, 72, 13)):
        for i in range(h):
            k = max(0, (h - i) // 2)
            block = "minecraft:red_terracotta" if i % 4 else "minecraft:orange_terracotta"
            if i > h - 4:
                block = "minecraft:red_sand"
            f.fill((bx - k, y + i, bz - k), (bx + k, y + i, bz + k), block)
        f.set((bx, y + h, bz), "minecraft:granite")

    # ── лагерь ────────────────────────────────────────────────────────────
    f.fill((CX - 28, Y, CZ - 24), (CX + 28, Y, CZ + 24), "minecraft:coarse_dirt")
    f.fill((CX - 28, Y, CZ - 24), (CX - 24, Y, CZ + 24), "minecraft:red_sand")
    f.fill((CX + 24, Y, CZ - 24), (CX + 28, Y, CZ + 24), "minecraft:red_sand")

    # костёр
    f.fill((CX - 2, Y, CZ - 2), (CX + 2, Y, CZ + 2), "minecraft:cobblestone")
    f.set((CX, y, CZ), "minecraft:campfire[lit=true]")
    f.set((CX - 2, y, CZ), "minecraft:oak_log")
    f.set((CX + 2, y, CZ), "minecraft:oak_log")
    f.set((CX, y, CZ - 2), "minecraft:cauldron")

    # палатки с двускатной крышей
    for (tx, tz) in ((CX - 17, CZ - 12), (CX + 17, CZ - 12), (CX - 17, CZ + 12), (CX + 17, CZ + 12),
                     (CX, CZ - 20), (CX, CZ + 20)):
        f.fill((tx - 4, Y, tz - 3), (tx + 4, Y + 2, tz + 3), "minecraft:red_wool", "hollow")
        f.gable_roof(tx, tz, 5, 4, Y + 3, "minecraft:red_wool_stairs" if False else "minecraft:dark_oak_stairs",
                     ridge="minecraft:red_wool")
        f.fill((tx - 1, Y, tz + 3), (tx + 1, Y + 2, tz + 3), "minecraft:air")
        f.set((tx, Y + 4, tz), "minecraft:red_banner")
        f.set((tx + 3, Y + 2, tz), "minecraft:lantern")
        f.set((tx - 4, Y + 1, tz + 2), "minecraft:barrel")

    # навесы, столы, оружейные стойки
    for (sx, sz) in ((CX - 9, CZ), (CX + 9, CZ)):
        f.fill((sx - 3, Y + 3, sz - 2), (sx + 3, Y + 3, sz + 2), "minecraft:red_wool")
        for (dx, dz) in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
            f.fill((sx + dx, Y, sz + dz), (sx + dx, Y + 2, sz + dz), "minecraft:oak_fence")
        f.set((sx, Y + 1, sz), "minecraft:barrel")
        f.set((sx + 1, Y + 1, sz), "minecraft:lantern")
        f.set((sx - 1, Y + 1, sz), "minecraft:cartography_table")
    for (wx, wz) in ((CX - 6, CZ - 6), (CX + 6, CZ - 6)):
        f.fill((wx - 1, Y + 1, wz), (wx + 1, Y + 1, wz), "minecraft:oak_fence")
        f.fill((wx - 1, Y + 2, wz), (wx + 1, Y + 2, wz), "minecraft:iron_bars")
        f.set((wx, Y + 3, wz), "minecraft:lantern")

    # манекены для тренировок
    for (mx, mz) in ((CX - 6, CZ - 10), (CX - 6, CZ + 10), (CX + 6, CZ - 10), (CX + 6, CZ + 10)):
        f.set((mx, y, mz), "minecraft:hay_block")
        f.set((mx, y + 1, mz), "minecraft:hay_block")
        f.set((mx, y + 2, mz), "minecraft:carved_pumpkin")
        f.set((mx, y + 3, mz), "minecraft:target")
    # стражи лагеря
    f.guard_stand(CX + 22, y, CZ - 3, 270)
    f.guard_stand(CX + 22, y, CZ + 3, 270)
    f.guard_stand(CX - 22, y, CZ, 90)

    # частокол с воротами на восток
    for x in range(CX - 30, CX + 31, 3):
        f.fill((x, y, CZ - 25), (x, y + 2, CZ - 25), "minecraft:oak_log")
        f.fill((x, y, CZ + 25), (x, y + 2, CZ + 25), "minecraft:oak_log")
    for z in range(CZ - 25, CZ + 26, 3):
        f.fill((CX - 30, y, z), (CX - 30, y + 2, z), "minecraft:oak_log")
        if abs(z - CZ) > 4:
            f.fill((CX + 30, y, z), (CX + 30, y + 2, z), "minecraft:oak_log")
    f.fill((CX + 30, y, CZ - 5), (CX + 30, y + 4, CZ - 4), "minecraft:oak_log")
    f.fill((CX + 30, y, CZ + 4), (CX + 30, y + 4, CZ + 5), "minecraft:oak_log")
    f.fill((CX + 30, y + 4, CZ - 5), (CX + 30, y + 4, CZ + 5), "minecraft:oak_log")
    f.set((CX + 30, y + 3, CZ), "minecraft:lantern")
    f.sign_post(CX + 28, y, CZ, ["КРАСНАЯ", "ЗАРЯ"])

    # стяги по углам
    for (bx, bz) in ((CX - 26, CZ - 21), (CX + 26, CZ - 21), (CX - 26, CZ + 21), (CX + 26, CZ + 21)):
        f.banner(bx, y, bz, "red")
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ПРИРОДА МЕЖДУ ЛОКАЦИЯМИ
# ═══════════════════════════════════════════════════════════════════════════
PROTECTED = [
    (-60, -64, 60, 26),      # замок и плато
    (-63, 27, 63, 109),      # город
    (250, -60, 470, 152),    # Эльфегорт (лес уже вручную)
    (-125, 330, 125, 472),   # море Марлона
    (-335, -40, -215, 95),   # лагерь
    (-12, 100, 12, 300),     # южная дорога
    (-262, 30, -55, 50),     # западная дорога
    (52, 58, 300, 80),       # восточная дорога
]


def free(x, z):
    for (a, b, c, d) in PROTECTED:
        if a <= x <= c and b <= z <= d:
            return False
    return True


def wild(f, x1, z1, x2, z2, n_trees=40, n_hills=3, n_flowers=120, ponds=0):
    """Рощи, холмы, луговые пятна — так пейзаж выглядит живым, а не «посыпанным»."""
    Y = GROUND

    def one_tree(x, z):
        if not free(x, z):
            return
        r = random.random()
        if r < 0.45:
            f.tree(x, Y + 1, z, random.choice(["minecraft:oak_log", "minecraft:birch_log"]),
                   random.choice(["minecraft:oak_leaves", "minecraft:birch_leaves"]), random.randint(4, 7))
        elif r < 0.75:
            f.tree_big(x, Y + 1, z, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves", random.randint(6, 8))
        else:
            f.spruce(x, Y + 1, z, random.randint(7, 10))

    # рощи
    clusters = max(3, n_trees // 12)
    for _ in range(clusters):
        cx = random.randint(x1 + 8, max(x1 + 9, x2 - 8))
        cz = random.randint(z1 + 8, max(z1 + 9, z2 - 8))
        for _ in range(random.randint(6, 13)):
            one_tree(cx + random.randint(-9, 9), cz + random.randint(-9, 9))
    # одиночные деревья
    for _ in range(max(4, n_trees // 4)):
        one_tree(random.randint(x1, x2), random.randint(z1, z2))

    # холмы
    for _ in range(n_hills):
        hx = random.randint(x1 + 12, max(x1 + 13, x2 - 12))
        hz = random.randint(z1 + 12, max(z1 + 13, z2 - 12))
        if free(hx, hz):
            f.hill(hx, hz, random.randint(5, 9), random.randint(3, 6))

    # луговые пятна
    for _ in range(max(2, n_flowers // 40)):
        mx = random.randint(x1 + 6, max(x1 + 7, x2 - 6))
        mz = random.randint(z1 + 6, max(z1 + 7, z2 - 6))
        for _ in range(random.randint(20, 40)):
            x = mx + random.randint(-8, 8)
            z = mz + random.randint(-8, 8)
            f.set((x, Y + 1, z), random.choice(
                ["minecraft:grass", "minecraft:tall_grass", "minecraft:poppy", "minecraft:dandelion",
                 "minecraft:cornflower", "minecraft:oxeye_daisy", "minecraft:azure_bluet"]))

    # пруды
    for _ in range(ponds):
        px = random.randint(x1 + 15, max(x1 + 16, x2 - 15))
        pz = random.randint(z1 + 15, max(z1 + 16, z2 - 15))
        if free(px, pz):
            f.pond(px, pz, random.randint(6, 10))


def forceload_cmds(x1, z1, x2, z2, action):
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



# ═══════════════════════════════════════════════════════════════════════════
#  ОРИЕНТИРЫ ВДОЛЬ ДОРОГ
# ═══════════════════════════════════════════════════════════════════════════
def south_landmarks():
    f = Fn("south_landmarks")
    Y = GROUND
    y = Y + 1

    # ── ветряная мельница ─────────────────────────────────────────────────
    WX, WZ = 34, 152
    for i in range(13):
        f.disc(WX, WZ, 5, y + i, "minecraft:white_terracotta", 4)
    for yy in (y + 3, y + 8):
        f.disc(WX, WZ, 5, yy, "minecraft:dark_oak_planks", 4)
    f.disc(WX, WZ, 5, y + 13, "minecraft:dark_oak_planks", 4)
    f.spire(WX, WZ, 5, y + 14, "minecraft:bricks")
    # лопасти
    for (dx, dz) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        f.fill((WX + dx * 3, y + 11, WZ + dz * 3), (WX + dx * 7, y + 11, WZ + dz * 7),
               "minecraft:oak_planks")
        f.fill((WX + dx * 6, y + 10, WZ + dz * 6), (WX + dx * 6, y + 12, WZ + dz * 6),
               "minecraft:white_wool")
        f.fill((WX + dx * 7, y + 10, WZ + dz * 7), (WX + dx * 7, y + 12, WZ + dz * 7),
               "minecraft:white_wool")
    f.fill((WX - 1, y, WZ + 5), (WX + 1, y + 2, WZ + 5), "minecraft:air")
    f.set((WX, y, WZ + 5), "minecraft:oak_planks")
    f.sign_post(WX + 4, y, WZ + 5, ["МЕЛЬНИЦА"])
    f.lamp_post(WX - 6, WZ, y, 3)

    # ── придорожный трактир ───────────────────────────────────────────────
    IX, IZ = 16, 188
    f.house2(IX, IZ, 13, 11, y, wall="minecraft:stripped_oak_wood", roof="minecraft:spruce_stairs",
             awning="minecraft:yellow_wool")
    f.sign_post(IX + 5, y, IZ + 7, ["ТРАКТИР", "«СЕВЕРНЫЙ", "ВЕТЕР»"])
    for tz_off in (6, 8):
        for dx in (-5, 5):
            f.fill((IX + dx, y, IZ + tz_off), (IX + dx + 1, y, IZ + tz_off), "minecraft:oak_slab")
            f.set((IX + dx, y + 1, IZ + tz_off), "minecraft:oak_fence")
    f.fill((IX - 5, y, IZ + 8), (IX + 5, y + 4, IZ + 8), "minecraft:oak_fence")
    f.fill((IX - 1, y, IZ + 8), (IX + 1, y + 3, IZ + 8), "minecraft:air")
    for x in (IX - 5, IX + 5):
        f.set((x, y + 5, IZ + 8), "minecraft:lantern")
    # коновязь
    f.set((IX - 7, y, IZ + 4), "minecraft:oak_fence")
    f.set((IX - 7, y, IZ + 5), "minecraft:oak_fence")
    f.set((IX - 6, y + 1, IZ + 4), "minecraft:hay_block")

    # ── руины сторожевой башни ────────────────────────────────────────────
    TX, TZ = -38, 238
    for i in range(9):
        f.disc(TX, TZ, 4, y + i, "minecraft:mossy_cobblestone", 3)
    f.disc(TX, TZ, 4, y + 9, "minecraft:mossy_cobblestone", 3)
    # пролом
    f.fill((TX - 5, y + 5, TZ - 5), (TX - 3, y + 9, TZ - 3), "minecraft:air")
    f.fill((TX + 2, y + 7, TZ + 2), (TX + 5, y + 9, TZ + 5), "minecraft:air")
    f.banner(TX + 5, y, TZ, "red")
    # обломки
    for (rx, rz) in ((-8, 3), (-6, -6), (4, 7), (7, -4)):
        f.set((TX + rx, y, TZ + rz), "minecraft:mossy_cobblestone")
        f.set((TX + rx + 1, y, TZ + rz), "minecraft:gravel")
    f.sign_post(TX + 6, y, TZ - 2, ["РУИНЫ"])
    return f


def west_landmarks():
    f = Fn("west_landmarks")
    Y = GROUND
    y = Y + 1

    # ── триумфальная арка на дороге к лагерю ──────────────────────────────
    AX, AZ = -150, 40
    f.fill((AX, y, AZ - 7), (AX + 2, y + 8, AZ - 5), "minecraft:stone_bricks")
    f.fill((AX, y, AZ + 5), (AX + 2, y + 8, AZ + 7), "minecraft:stone_bricks")
    f.fill((AX, y + 8, AZ - 7), (AX + 2, y + 8, AZ + 7), "minecraft:stone_bricks")
    f.fill((AX, y + 7, AZ - 5), (AX + 2, y + 7, AZ + 5), "minecraft:stone_bricks")
    f.fill((AX, y + 9, AZ - 7), (AX + 2, y + 9, AZ - 5), CASTLE_TRIM)
    f.fill((AX, y + 9, AZ + 5), (AX + 2, y + 9, AZ + 7), CASTLE_TRIM)
    f.set((AX + 1, y + 10, AZ - 6), GOLD)
    f.set((AX + 1, y + 10, AZ + 6), GOLD)
    f.set((AX + 1, y + 6, AZ - 5), "minecraft:lantern")
    f.set((AX + 1, y + 6, AZ + 5), "minecraft:lantern")
    f.banner(AX + 1, y, AZ - 8, "red")
    f.banner(AX + 1, y, AZ + 8, "red")

    # ── заброшенная хижина у дороги ───────────────────────────────────────
    f.house2(-188, 22, 9, 9, y, wall="minecraft:spruce_planks", roof="minecraft:spruce_stairs")
    f.fill((-190, y + 1, 27), (-188, y + 2, 27), "minecraft:air")
    f.set((-186, y + 3, 27), "minecraft:web")
    f.sign_post(-186, y, 28, ["ХИЖИНА"])
    return f

REGIONS = [
    # (имя, x1, z1, x2, z2, деревья, холмы, цветы, пруды, строители)
    ("capital", -105, -70, 105, 112, 220, 3, 200, 2,
     [castle_walls, castle_keep, castle_garden, city_streets, city_houses, city_market]),
    ("south", -70, 112, 70, 292, 200, 4, 200, 2, [south_landmarks]),
    ("elphegort", 185, -70, 470, 152, 0, 0, 0, 0,
     [elph_forest, elph_village, elph_river]),
    ("marlon", -125, 150, 125, 565, 90, 2, 90, 0,
     [marlon_town, marlon_harbor, marlon_ships]),
    ("camp", -335, -40, -185, 95, 70, 3, 80, 0, [camp_main]),
    ("west", -270, 0, -55, 100, 170, 4, 160, 2, [west_landmarks]),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    # чистим старые файлы сборки
    for old in os.listdir(OUT):
        if old.endswith(".mcfunction"):
            os.remove(os.path.join(OUT, old))

    steps = []
    for (name, x1, z1, x2, z2, nt, nh, nf, npd, builders) in REGIONS:
        load = Fn(f"load_{name}")
        for c in forceload_cmds(x1, z1, x2, z2, "add"):
            load.cmd(c)
        steps.append(load.save())

        for b in builders:
            steps.append(b().save())

        w = Fn(f"wild_{name}")
        if nt or nh or nf or npd:
            wild(w, x1 + 4, z1 + 4, x2 - 4, z2 - 4, nt, nh, nf, npd)
            steps.append(w.save())

        un = Fn(f"unload_{name}")
        for c in forceload_cmds(x1, z1, x2, z2, "remove"):
            un.cmd(c)
        steps.append(un.save())

    with open(os.path.join(OUT, "step.mcfunction"), "w", encoding="utf-8") as fp:
        fp.write("# Пошаговая сборка мира: одна операция за тик\n")
        fp.write("scoreboard players add #bstep evil.tmp 1\n")
        delay = 0
        for ref in steps:
            delay += 1
            fp.write(f"execute if score #bstep evil.tmp matches {delay} run function {ref}\n")
            if ref.startswith("evil:build/load_"):
                delay += 5
        fp.write(f"execute if score #bstep evil.tmp matches {delay + 5} run function evil:build/finish\n")
    print(f"step.mcfunction: {len(steps)} шагов, финал на тике {delay + 5}")

    with open(os.path.join(OUT, "finish.mcfunction"), "w", encoding="utf-8") as fp:
        fp.write("# Мир собран\n")
        fp.write("scoreboard players set #built evil.tmp 1\n")
        fp.write('tellraw @a [{"text":"[Story of Evil] ","color":"gold"},'
                 '{"text":"Королевства построены. Добро пожаловать.","color":"white"}]\n')


if __name__ == "__main__":
    main()
