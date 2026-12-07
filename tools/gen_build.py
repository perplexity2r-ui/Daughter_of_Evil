#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор мира для сюжетной карты «Story of Evil: Дочь зла» (Minecraft 1.16.5).

Скрипт не требует Minecraft: он собирает .mcfunction-файлы с командами fill/setblock.
Датапак выполняет их пошагово при первом запуске мира
(см. data/evil/functions/build/step.mcfunction).

v3 — «три королевства»: три измерения по 20 500 × 20 500 блоков с настоящим
рельефом (шумовая генерация), универсальная планировка столицы — замок, город,
тюрьма, магазины, деревня, порт, поля — и своя палитра у каждого королевства.

Запуск:  python3 tools/gen_build.py
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "map", "StoryOfEvil", "data", "evil", "functions", "build")

MAX_VOL = 30000          # лимит /fill в 1.16.5 — 32768 блоков, берём с запасом
GROUND = 64              # уровень земли столичной платформы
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
# ═══════════════════════════════════════════════════════════════════════════
#  ПАЛИТРЫ КОРОЛЕВСТВ
# ═══════════════════════════════════════════════════════════════════════════
GOLD = "minecraft:gold_block"

PALETTES = {
    "lucifenia": dict(
        title="Люцифения", dim="evil:lucifenia", seed=1414,
        wall="minecraft:stone_bricks", trim="minecraft:polished_andesite",
        roof="minecraft:bricks", roof_stair="minecraft:brick_stairs",
        beam="minecraft:dark_oak_planks", plank="minecraft:oak_planks",
        plaster="minecraft:white_terracotta", floor="minecraft:polished_diorite",
        glass="minecraft:light_blue_stained_glass", pane="minecraft:light_blue_stained_glass_pane",
        banner="red", accent=GOLD, city="minecraft:cobblestone",
        road="minecraft:stone_bricks", road_edge="minecraft:andesite",
        stone="minecraft:stone_bricks", dark="minecraft:blackstone",
        awning=["minecraft:red_wool", "minecraft:white_wool"],
    ),
    "elphegort": dict(
        title="Эльфегорт", dim="evil:elphegort", seed=2727,
        wall="minecraft:stone_bricks", trim="minecraft:mossy_stone_bricks",
        roof="minecraft:spruce_planks", roof_stair="minecraft:spruce_stairs",
        beam="minecraft:oak_log", plank="minecraft:spruce_planks",
        plaster="minecraft:white_terracotta", floor="minecraft:stripped_oak_wood",
        glass="minecraft:green_stained_glass", pane="minecraft:green_stained_glass_pane",
        banner="green", accent="minecraft:emerald_block", city="minecraft:mossy_cobblestone",
        road="minecraft:grass_path", road_edge="minecraft:coarse_dirt",
        stone="minecraft:mossy_stone_bricks", dark="minecraft:blackstone",
        awning=["minecraft:green_wool", "minecraft:white_wool"],
    ),
    "marlon": dict(
        title="Марлон", dim="evil:marlon", seed=3535,
        wall="minecraft:quartz_block", trim="minecraft:prismarine_bricks",
        roof="minecraft:prismarine", roof_stair="minecraft:prismarine_stairs",
        beam="minecraft:stripped_oak_wood", plank="minecraft:birch_planks",
        plaster="minecraft:white_concrete", floor="minecraft:polished_diorite",
        glass="minecraft:light_blue_stained_glass", pane="minecraft:light_blue_stained_glass_pane",
        banner="blue", accent="minecraft:lapis_block", city="minecraft:stone_bricks",
        road="minecraft:stone_bricks", road_edge="minecraft:andesite",
        stone="minecraft:quartz_block", dark="minecraft:blackstone",
        awning=["minecraft:blue_wool", "minecraft:white_wool"],
    ),
}

# ── универсальная планировка столицы (одна на все королевства) ─────────────
CORE = (-260, -240, 260, 560)          # платформа столицы
PATCHES = [                            # (имя, x1, z1, x2, z2)
    ("farm", 186, 30, 326, 160),
    ("quarry", -330, -150, -196, -20),
    ("fort", -335, 250, -195, 390),
]
CAMP_PATCH = ("camp", -335, -20, -190, 115)

CASTLE_PLINTH = (-118, -150, 118, 46)
CASTLE_WALLS = (-104, -136, 104, 36)
CASTLE_KEEP = (-34, -74, 34, -2)

CITY = (-120, 60, 120, 190)
CITY_SQUARE = (-40, 92, 40, 132)
VILLAGE = (-100, 205, 100, 305)
PORT = (-140, 300, 140, 362)
QUAY_Z = 340
SEA_Z = 362


# ═══════════════════════════════════════════════════════════════════════════
#  БАЗОВЫЕ ПОСТРОЙКИ (методы дописываются в класс Fn)
# ═══════════════════════════════════════════════════════════════════════════
def pond(self, cx, cz, r):
    """Круглый пруд с песчаным берегом, камышом и кувшинками."""
    G = GROUND
    for dz in range(-r - 2, r + 3):
        half = int(math.sqrt(max(0.0, (r + 2) ** 2 - dz * dz)))
        self.fill((cx - half, G, cz + dz), (cx + half, G, cz + dz), "minecraft:sand")
    for dz in range(-r, r + 1):
        half = int(math.sqrt(max(0.0, r * r - dz * dz)))
        j = random.randint(-1, 1)
        self.fill((cx - half + abs(j), G - 2, cz + dz), (cx + half, G, cz + dz),
                  "minecraft:water[level=0]")
    for ang in range(0, 360, 20):
        x = cx + int(math.cos(math.radians(ang)) * (r - 1))
        z = cz + int(math.sin(math.radians(ang)) * (r - 1))
        if random.random() < 0.7:
            self.set((x, G, z), "minecraft:lily_pad")
        if random.random() < 0.4:
            self.set((x, G + 1, z), "minecraft:sugar_cane")


def gable_roof_z(self, cx, cz, hw, hd, y, stair, ridge="minecraft:dark_oak_slab"):
    """Двускатная крыша, конёк вдоль оси Z."""
    for i in range(hw):
        yy = y + i
        xe = cx + hw - i
        xw = cx - hw + i
        self.fill((xe, yy, cz - hd), (xe, yy, cz + hd), f"{stair}[facing=west]")
        self.fill((xw, yy, cz - hd), (xw, yy, cz + hd), f"{stair}[facing=east]")
    self.fill((cx, y + hw, cz - hd), (cx, y + hw, cz + hd), ridge)


def thatch_roof(self, cx, cz, r, y, h=3):
    """Соломенная крыша с гребнем и дымоходом."""
    for i in range(h):
        k = max(1, r - i)
        self.fill((cx - k, y + i, cz - k), (cx + k, y + i, cz + k), "minecraft:hay_block")
    self.fill((cx - 1, y + h, cz - 1), (cx + 1, y + h, cz + 1), "minecraft:hay_block")
    self.fill((cx - r, y + h - 1, cz), (cx + r, y + h - 1, cz), "minecraft:dark_oak_planks")
    self.set((cx + r - 1, y + h, cz + r - 1), "minecraft:cobblestone")


def rock(self, x, y, z, r=2):
    """Валун неправильной формы."""
    for dz in range(-r, r + 1):
        half = int(math.sqrt(max(0.0, r * r - dz * dz)))
        j = random.randint(-1, 1)
        self.fill((x - half + max(0, j), y, z + dz), (x + half, y, z + dz), "minecraft:stone")
        if half > 0:
            self.set((x - half, y + 1, z + dz), "minecraft:mossy_cobblestone")
            self.set((x + half, y + 1, z + dz), "minecraft:mossy_cobblestone")
    for _ in range(r * 2):
        self.set((x + random.randint(-r, r), y + 1, z + random.randint(-r, r)),
                 random.choice(["minecraft:mossy_cobblestone", "minecraft:stone",
                                "minecraft:grass_block"]))


def garden(self, x1, z1, x2, z2, y, wall="minecraft:oak_leaves"):
    """Садовый партер: изгородь, крестовые дорожки, клумбы, фонарь, скамейки."""
    cx, cz = (x1 + x2) // 2, (z1 + z2) // 2
    self.hedge(x1, z1, x2, z1, y + 1, wall)
    self.hedge(x1, z2, x2, z2, y + 1, wall)
    self.hedge(x1, z1, x1, z2, y + 1, wall)
    self.hedge(x2, z1, x2, z2, y + 1, wall)
    self.fill((x1 + 1, y, cz), (x2 - 1, y, cz), "minecraft:andesite")
    self.fill((cx, y, z1 + 1), (cx, y, z2 - 1), "minecraft:andesite")
    for (ax1, az1, ax2, az2) in ((x1 + 2, z1 + 2, cx - 2, cz - 2),
                                 (cx + 2, z1 + 2, x2 - 2, cz - 2),
                                 (x1 + 2, cz + 2, cx - 2, z2 - 2),
                                 (cx + 2, cz + 2, x2 - 2, z2 - 2)):
        if ax2 > ax1 and az2 > az1:
            self.flowerbed(ax1, az1, ax2, az2, y + 1)
    self.lamp_post(cx, cz, y, 3)
    self.set((cx - 1, y + 1, cz - 3), "minecraft:oak_stairs[facing=east,half=bottom,shape=straight]")
    self.set((cx + 1, y + 1, cz - 3), "minecraft:oak_stairs[facing=west,half=bottom,shape=straight]")


def cathedral(self, cx, cz, y, p, w=22, d=30, h=24):
    """Собор: неф, витражи, «роза», стрельчатый портал, две башни."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2
    self.fill((x1 - 1, y, z1 - 1), (x2 + 1, y, z2 + 1), p["stone"])
    self.fill((x1, y + 1, z1), (x2, y + h, z2), p["wall"], "hollow")
    self.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, y + h, p["trim"], 2)
    self.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, y + 8, p["trim"], 2)

    for z in range(z1 + 5, z2 - 3, 4):
        for x in (x1, x2):
            self.fill((x, y + 9, z), (x, y + 16, z), p["glass"])
            self.set((x, y + 17, z), "minecraft:white_stained_glass")
            self.set((x, y + 8, z), "minecraft:white_stained_glass")
    # «роза» над входом
    for (dy, half, block) in ((13, 4, p["glass"]), (14, 3, "minecraft:magenta_stained_glass"),
                              (15, 4, p["glass"]), (16, 3, "minecraft:magenta_stained_glass"),
                              (17, 2, p["glass"])):
        self.fill((cx - half, y + dy, z2), (cx + half, y + dy, z2), block)
    # портал
    self.fill((cx - 2, y + 1, z2), (cx + 2, y + 6, z2), "minecraft:air")
    self.fill((cx - 2, y + 1, z2 - 1), (cx + 2, y + 5, z2 - 1), "minecraft:air")
    self.fill((cx - 3, y + 1, z2), (cx - 3, y + 8, z2), "minecraft:chiseled_quartz_block")
    self.fill((cx + 3, y + 1, z2), (cx + 3, y + 8, z2), "minecraft:chiseled_quartz_block")
    for i in range(2):
        self.fill((cx - 2 + i, y + 7 + i, z2), (cx + 2 - i, y + 7 + i, z2), p["wall"])
    self.set((cx - 3, y + 8, z2 + 1), "minecraft:lantern")
    self.set((cx + 3, y + 8, z2 + 1), "minecraft:lantern")

    # крыша + башни
    self.gable_roof_z(cx, cz, w // 2 + 1, d // 2 + 1, y + h + 1, p["roof_stair"])
    self.set((cx, y + h + w // 2 + 2, cz), p["accent"])
    for tz in (z2 - 3, z1 + 3):
        for tx in (cx - w // 2 - 3, cx + w // 2 + 3):
            self.round_tower(tx, tz, 4, y + 1, h + 8, wall=p["wall"], band=p["trim"],
                             cone=p["roof"] if p["roof"] in ("minecraft:prismarine",) else p["roof"],
                             cap=p["accent"])
    self.set((cx, y + h + 3, z2 + 1), "minecraft:bell[attachment=ceiling]")


def warehouse(self, cx, cz, y, p, w=16, d=12):
    """Склад с воротами, ящиками и бочками."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2
    self.fill((x1, y, z1), (x2, y, z2), p["stone"])
    self.fill((x1, y + 1, z1), (x2, y + 7, z2), p["beam"], "hollow")
    self.fill((x1 - 1, y + 8, z1 - 1), (x2 + 1, y + 8, z2 + 1), p["beam"])
    self.gable_roof(cx, cz, w // 2 + 1, d // 2 + 1, y + 9, p["roof_stair"])
    self.fill((cx - 3, y + 1, z2), (cx + 3, y + 5, z2), "minecraft:air")
    self.set((cx, y + 6, z2), "minecraft:lantern")
    for dx in range(-w // 2 + 2, w // 2 - 1, 3):
        self.set((cx + dx, y + 1, z1 + 2), "minecraft:barrel")
        self.set((cx + dx, y + 2, z1 + 2), "minecraft:barrel")
        self.set((cx + dx, y + 1, z1 + 5), "minecraft:hay_block")
    self.sign((cx + w // 2 - 1, y + 5, z2), ["СКЛАД"])


def market_hall(self, cx, cz, y, p, w=22, d=14):
    """Крытый рынок с колоннами и прилавками."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2
    self.fill((x1, y, z1), (x2, y, z2), p["floor"])
    for x in range(x1, x2 + 1, 5):
        for z in (z1, z2):
            self.fill((x, y + 1, z), (x, y + 9, z), "minecraft:quartz_pillar")
            self.set((x, y + 10, z), "minecraft:chiseled_quartz_block")
    self.fill((x1 - 1, y + 11, z1 - 1), (x2 + 1, y + 11, z2 + 1), p["beam"])
    self.gable_roof(cx, cz, w // 2 + 1, d // 2 + 1, y + 12, p["roof_stair"])
    for x in range(x1 + 3, x2 - 1, 5):
        self.fill((x, y + 1, cz), (x + 2, y + 1, cz), "minecraft:oak_slab")
        self.set((x, y + 2, cz), "minecraft:barrel")
        self.set((x + 2, y + 2, cz), "minecraft:cartography_table")
        self.set((x + 1, y + 3, cz), "minecraft:lantern")
    self.sign((cx, y + 5, z2 + 1), ["РЫНОК"])


def watermill(self, cx, cz, y, p):
    """Водяная мельница с колесом и жёлобом."""
    self.fill((cx - 6, y, cz - 5), (cx + 6, y, cz + 5), "minecraft:cobblestone")
    self.fill((cx - 5, y + 1, cz - 4), (cx + 5, y + 6, cz + 4), p["plank"], "hollow")
    self.gable_roof(cx, cz, 6, 5, y + 7, p["roof_stair"])
    self.fill((cx - 1, y + 1, cz + 4), (cx + 1, y + 3, cz + 4), "minecraft:air")
    self.set((cx, y + 5, cz + 5), "minecraft:lantern")
    wx = cx + 7
    for dz in range(-4, 5):
        for dy in range(-4, 5):
            if abs(dz) == 4 or abs(dy) == 4 or (abs(dz) + abs(dy)) == 4:
                self.set((wx, y + 4 + dy, cz + dz), "minecraft:oak_planks")
    self.set((wx, y + 4, cz), "minecraft:oak_log")
    for dz in (-4, 0, 4):
        self.set((wx + 1, y + 4, cz + dz), "minecraft:oak_fence")
    self.fill((wx - 1, y + 9, cz - 1), (wx, y + 9, cz + 1), "minecraft:oak_planks")


def windmill(self, x, z, y, p):
    """Ветряная мельница: каменная башня и четыре крыла."""
    for i in range(16):
        self.disc(x, z, 6, y + i, p["plaster"], 4)
    for yy in (y + 4, y + 10):
        self.disc(x, z, 6, yy, p["beam"], 4)
    self.disc(x, z, 6, y + 16, p["beam"], 4)
    self.spire(x, z, 6, y + 17, p["roof"], cap=p["accent"])
    for (dx, dz) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        self.fill((x + dx * 4, y + 13, z + dz * 4), (x + dx * 9, y + 13, z + dz * 9),
                  "minecraft:oak_planks")
        self.fill((x + dx * 8, y + 12, z + dz * 8), (x + dx * 8, y + 14, z + dz * 8),
                  "minecraft:white_wool")
    self.fill((x - 1, y, z + 6), (x + 1, y + 2, z + 6), "minecraft:air")
    self.sign_post(x + 6, y, z + 6, ["МЕЛЬНИЦА"])


def watchtower(self, cx, cz, y, p, h=18):
    """Сторожевая башня."""
    self.fill((cx - 3, y, cz - 3), (cx + 3, y + 3, cz + 3), p["stone"])
    for (dx, dz) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        self.fill((cx + dx, y, cz + dz), (cx + dx, y + h, cz + dz), p["wall"])
    self.fill((cx - 3, y + h, cz - 3), (cx + 3, y + h, cz + 3), p["beam"])
    self.fill((cx - 3, y + h + 1, cz - 3), (cx + 3, y + h + 1, cz + 3), "minecraft:oak_fence")
    for (dx, dz) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        self.fill((cx + dx, y + h + 1, cz + dz), (cx + dx, y + h + 4, cz + dz), p["wall"])
    self.hip_roof(cx, cz, 4, 4, y + h + 5, p["roof_stair"])
    self.set((cx, y + h + 2, cz), "minecraft:lantern")
    self.fill((cx, y + 1, cz + 3), (cx, y + 2, cz + 3), "minecraft:air")
    self.fill((cx, y + 1, cz + 2), (cx, y + h, cz + 2), "minecraft:ladder[facing=south]")
    self.banner(cx, y, cz + 4, p["banner"])


def field(self, x1, z1, x2, z2, y, crop="minecraft:wheat[age=7]"):
    """Поле с грядками и оросительным каналом."""
    self.fill((x1, y - 1, z1), (x2, y - 1, z2), "minecraft:farmland[moisture=7]")
    for z in range(z1 - 1, z2 + 2):
        self.set((x1 - 1, y - 1, z), "minecraft:oak_fence")
        self.set((x2 + 1, y - 1, z), "minecraft:oak_fence")
    for z in range(z1, z2 + 1, 6):
        self.fill((x1, y - 1, z), (x2, y - 1, z), "minecraft:water[level=0]")
    for z in range(z1, z2 + 1):
        if (z - z1) % 6 == 0:
            continue
        self.fill((x1, y, z), (x2, y, z), crop)
    self.set((x1, y, z2 + 1), "minecraft:hay_block")
    self.set((x2, y, z1 - 1), "minecraft:hay_block")


def orchard(self, x1, z1, x2, z2, y, step=6, log="minecraft:oak_log",
            leaves="minecraft:oak_leaves"):
    """Фруктовый сад за оградой."""
    for x in range(x1, x2 + 1, step):
        for z in range(z1, z2 + 1, step):
            self.tree(x, y + 1, z, log, leaves, 4)
    for x in range(x1 - 1, x2 + 2):
        self.set((x, y + 1, z1 - 1), "minecraft:oak_fence")
        self.set((x, y + 1, z2 + 1), "minecraft:oak_fence")
    for z in range(z1 - 1, z2 + 2):
        self.set((x1 - 1, y + 1, z), "minecraft:oak_fence")
        self.set((x2 + 1, y + 1, z), "minecraft:oak_fence")


def laundry(self, x, y, z, length=5):
    """Верёвка с бельём."""
    self.fill((x, y, z), (x, y + 2, z), "minecraft:oak_fence")
    self.fill((x + length, y, z), (x + length, y + 2, z), "minecraft:oak_fence")
    self.fill((x, y + 3, z), (x + length, y + 3, z), "minecraft:oak_fence")
    for i in range(1, length):
        if i % 2:
            self.set((x + i, y + 2, z), "minecraft:white_wool")
        else:
            self.set((x + i, y + 1, z), "minecraft:red_wool")


def milestone(self, x, y, z, lines):
    """Верстовой столб."""
    self.set((x, y - 1, z), "minecraft:stone_bricks")
    self.sign_post(x, y, z, lines, wood="spruce", base="minecraft:stone_bricks")


def wagon(self, x, y, z):
    """Телега с сеном."""
    self.fill((x - 2, y, z), (x + 2, y, z + 1), "minecraft:oak_planks")
    self.fill((x - 2, y + 1, z), (x + 2, y + 1, z + 1), "minecraft:hay_block")
    self.set((x - 2, y, z - 1), "minecraft:oak_fence")
    self.set((x + 2, y, z - 1), "minecraft:oak_fence")
    self.set((x, y + 2, z), "minecraft:lantern")


def shop(self, cx, cz, y, p, kind, side="west"):
    """Магазин: витрина, навес, вывеска, товар по профилю."""
    x1, x2 = cx - 4, cx + 4
    z1, z2 = cz - 4, cz + 4
    self.fill((x1, y, z1), (x2, y, z2), p["stone"])
    self.fill((x1, y + 1, z1), (x2, y + 4, z2), p["plaster"], "hollow")
    for (bx, bz) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        self.fill((bx, y + 1, bz), (bx, y + 4, bz), p["beam"])
    self.fill((x1 - 1, y + 5, z1 - 1), (x2 + 1, y + 5, z2 + 1), p["beam"])
    self.gable_roof(cx, cz, 5, 5, y + 6, p["roof_stair"])

    # витрина со стороны улицы
    fx = x2 if side == "west" else x1
    dent = -1 if side == "west" else 1
    self.fill((fx, y + 1, z1 + 2), (fx, y + 3, z2 - 2), "minecraft:air")
    self.fill((fx, y + 4, z1 + 2), (fx, y + 4, z2 - 2), p["beam"])
    self.set((fx + dent, y + 5, z1 - 1), "minecraft:lantern")
    self.fill((fx + dent, y + 4, z1), (fx + dent, y + 4, z2), p["awning"][0])

    # прилавок и товар
    self.fill((fx + dent, y + 1, z1 + 2), (fx + dent, y + 1, z2 - 2), "minecraft:oak_slab")
    goods = {
        "bakery": ["minecraft:barrel", "minecraft:cake", "minecraft:hay_block"],
        "butcher": ["minecraft:smoker", "minecraft:barrel", "minecraft:campfire[lit=true]"],
        "books": ["minecraft:bookshelf", "minecraft:lectern[has_book=true]", "minecraft:barrel"],
        "potions": ["minecraft:brewing_stand", "minecraft:cauldron", "minecraft:barrel"],
        "smith": ["minecraft:anvil[facing=south]", "minecraft:grindstone[face=floor,facing=south]",
                  "minecraft:smithing_table"],
        "cloth": ["minecraft:loom", "minecraft:barrel", "minecraft:chest[facing=south]"],
        "fish": ["minecraft:barrel", "minecraft:cauldron", "minecraft:campfire[lit=true]"],
        "bread": ["minecraft:barrel", "minecraft:cartography_table", "minecraft:hay_block"],
    }[kind]
    for i, block in enumerate(goods):
        self.set((fx + dent, y + 2, z1 + 2 + i * 2), block)
    self.sign_post(fx + dent * 2, y, z2 + 1, [kind.upper()], wood="spruce")
    self.lamp_post(fx + dent * 2, z1 - 1, y, 3)
# ═══════════════════════════════════════════════════════════════════════════
#  ЗАМОК  (универсальная планировка: x −118…118, z −150…46)
# ═══════════════════════════════════════════════════════════════════════════
def k_castle_grounds(p, k):
    f = Fn(f"{k}_castle_grounds")
    top = GROUND + 2
    f.fill((CASTLE_PLINTH[0], GROUND, CASTLE_PLINTH[1]),
           (CASTLE_PLINTH[2], top, CASTLE_PLINTH[3]), p["stone"])
    f.fill((CASTLE_PLINTH[0], top, CASTLE_PLINTH[1]),
           (CASTLE_PLINTH[2], top, CASTLE_PLINTH[3]), "minecraft:grass_block")
    f.ring(CASTLE_PLINTH[0] - 1, CASTLE_PLINTH[1] - 1,
           CASTLE_PLINTH[2] + 1, CASTLE_PLINTH[3] + 1, top, p["trim"], 2)

    # ── ров с водой ───────────────────────────────────────────────────────
    f.fill((-108, GROUND - 1, 38), (108, GROUND + 1, 44), "minecraft:water[level=0]")
    f.fill((-108, top, 38), (108, top, 44), "minecraft:air")
    f.fill((-109, top, 37), (109, top, 37), p["trim"])
    f.fill((-109, top, 45), (109, top, 45), p["trim"])
    f.fill((-109, GROUND, 37), (109, GROUND, 45), p["stone"])
    for x in range(-104, 105, 12):
        f.set((x, GROUND, 41), "minecraft:seagrass")

    # ── мост через ров ────────────────────────────────────────────────────
    f.fill((-9, top, 36), (9, top, 46), p["stone"])
    f.fill((-10, top + 1, 36), (-10, top + 1, 46), "minecraft:stone_brick_wall")
    f.fill((10, top + 1, 36), (10, top + 1, 46), "minecraft:stone_brick_wall")
    for z in (37, 41, 45):
        f.set((-10, top + 2, z), "minecraft:lantern")
        f.set((10, top + 2, z), "minecraft:lantern")

    # ── лестница с платформы в город ──────────────────────────────────────
    for i in range(3):
        f.fill((-10, top - i, 47 + i), (10, top - i, 47 + i), p["stone"])
    f.fill((-12, GROUND, 46), (-11, GROUND + 3, 50), p["trim"])
    f.fill((11, GROUND, 46), (12, GROUND + 3, 50), p["trim"])

    # ── двор ──────────────────────────────────────────────────────────────
    f.fill((-102, top, -134), (102, top, 34), "minecraft:grass_block")
    f.fill((-5, top, 2), (5, top, 34), p["road"])
    f.fill((-5, top, -78), (5, top, -2), p["road"])
    f.fill((-100, top, -8), (-6, top, -4), p["road"])
    f.fill((6, top, -8), (100, top, -4), p["road"])
    f.ring(-103, -135, 103, 35, top, p["road_edge"], 1)
    return f


def k_castle_walls(p, k):
    f = Fn(f"{k}_castle_walls")
    top = GROUND + 2
    x1, z1, x2, z2 = CASTLE_WALLS
    h = 18

    for (a, b, c, d) in ((x1, z1, x2, z1 + 2), (x1, z2 - 2, x2, z2),
                         (x1, z1, x1 + 2, z2), (x2 - 2, z1, x2, z2)):
        f.fill((a, top + 1, b), (c, top + h, d), p["wall"])
    f.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, top + h + 1, p["trim"], 2)
    for x in range(x1, x2 + 1, 2):
        f.set((x, top + h + 2, z1), p["wall"])
        f.set((x, top + h + 2, z2), p["wall"])
    for z in range(z1, z2 + 1, 2):
        f.set((x1, top + h + 2, z), p["wall"])
        f.set((x2, top + h + 2, z), p["wall"])
    for x in range(x1 + 8, x2 - 6, 12):
        for y in (top + 6, top + 12):
            f.set((x, y, z2), "minecraft:black_stained_glass_pane")
            f.set((x, y, z1), "minecraft:black_stained_glass_pane")
    for z in range(z1 + 8, z2 - 6, 12):
        f.set((x1, top + 6, z), "minecraft:black_stained_glass_pane")
        f.set((x2, top + 6, z), "minecraft:black_stained_glass_pane")

    # ── главные ворота ────────────────────────────────────────────────────
    f.fill((-9, top + 1, z2 - 3), (9, top + 11, z2), "minecraft:air")
    for i in range(3):
        f.fill((-9 + i, top + 12 + i, z2 - 3), (9 - i, top + 12 + i, z2), p["wall"])
    f.fill((-10, top + 1, z2), (-10, top + 12, z2), p["trim"])
    f.fill((10, top + 1, z2), (10, top + 12, z2), p["trim"])
    f.fill((-8, top + 8, z2 - 1), (8, top + 8, z2 - 1), "minecraft:iron_bars")
    f.fill((-8, top + 4, z2 - 1), (8, top + 4, z2 - 1), "minecraft:iron_bars")
    f.fill((-9, top + 13, z2 - 3), (9, top + 13, z2), "minecraft:chiseled_stone_bricks")
    f.banner(-12, top + 1, z2 + 1, p["banner"])
    f.banner(12, top + 1, z2 + 1, p["banner"])
    f.guard_stand(-6, top + 1, z2 - 2, 180)
    f.guard_stand(6, top + 1, z2 - 2, 180)

    # ── башни ─────────────────────────────────────────────────────────────
    for (tx, tz) in ((x1 + 3, z1 + 3), (x2 - 3, z1 + 3), (x1 + 3, z2 - 3), (x2 - 3, z2 - 3)):
        f.round_tower(tx, tz, 7, top + 1, 26, wall=p["wall"], band=p["trim"],
                      cone=p["roof"], cap=p["accent"])
        f.banner(tx, top + 28, tz + 8, p["banner"])
    for (tx, tz) in ((0, z1 + 2), (x1 + 2, -50), (x2 - 2, -50), (-50, z2 - 2), (50, z2 - 2)):
        f.round_tower(tx, tz, 5, top + 1, 22, wall=p["wall"], band=p["trim"],
                      cone=p["roof"], cap=p["accent"])
    return f


def k_castle_keep(p, k):
    f = Fn(f"{k}_castle_keep")
    top = GROUND + 2
    KX1, KZ1, KX2, KZ2 = CASTLE_KEEP
    H = 38

    f.fill((KX1, top + 1, KZ1), (KX2, top + H, KZ2), p["wall"], "hollow")
    f.fill((KX1, top + H, KZ1), (KX2, top + H, KZ2), "minecraft:air")
    f.fill((KX1 - 1, top + 1, KZ1 - 1), (KX2 + 1, top + 1, KZ2 + 1), p["trim"])
    for y in range(top + 10, top + H - 1, 9):
        f.ring(KX1 - 1, KZ1 - 1, KX2 + 1, KZ2 + 1, y, "minecraft:chiseled_stone_bricks", 2)
    for z in range(KZ1 + 6, KZ2 - 2, 10):
        for x in (KX1, KX2):
            f.fill((x, top + 2, z), (x, top + 24, z), p["trim"])
    for (bx, bz) in ((KX1, KZ1), (KX2, KZ1), (KX1, KZ2), (KX2, KZ2)):
        f.fill((bx, top + 1, bz), (bx, top + H - 2, bz), p["trim"])

    # ── вход ──────────────────────────────────────────────────────────────
    f.fill((-5, top + 1, KZ2), (5, top + 9, KZ2), "minecraft:air")
    for i in range(2):
        f.fill((-5 + i, top + 10 + i, KZ2), (5 - i, top + 10 + i, KZ2), p["wall"])
    f.fill((-6, top + 1, KZ2), (-6, top + 10, KZ2), "minecraft:chiseled_quartz_block")
    f.fill((6, top + 1, KZ2), (6, top + 10, KZ2), "minecraft:chiseled_quartz_block")
    f.fill((-6, top, KZ2 + 1), (6, top, KZ2 + 4), "minecraft:quartz_block")
    f.set((-4, top + 10, KZ2 + 1), "minecraft:lantern")
    f.set((4, top + 10, KZ2 + 1), "minecraft:lantern")
    f.sign((7, top + 1, KZ2 + 1), ["ТРОННЫЙ ЗАЛ"])

    # ── окна и «роза» ─────────────────────────────────────────────────────
    for (wx, wz) in ((KX1, -62), (KX2, -62), (KX1, -46), (KX2, -46), (KX1, -30), (KX2, -30),
                     (KX1, -14), (KX2, -14)):
        f.fill((wx, top + 14, wz - 1), (wx, top + 24, wz + 1), p["glass"])
        f.fill((wx, top + 15, wz), (wx, top + 23, wz), "minecraft:white_stained_glass")
        f.set((wx, top + 25, wz), "minecraft:magenta_stained_glass")
    for (dy, half, block) in ((22, 5, p["glass"]), (23, 4, "minecraft:magenta_stained_glass"),
                              (24, 5, p["glass"]), (25, 4, "minecraft:magenta_stained_glass"),
                              (26, 2, p["glass"])):
        f.fill((-half, top + dy, KZ2), (half, top + dy, KZ2), block)

    # ── крыша: скаты, терраса, беседка ────────────────────────────────────
    cz0 = (KZ1 + KZ2) // 2
    f.ring(KX1 - 1, KZ1 - 1, KX2 + 1, KZ2 + 1, top + H, p["trim"], 2)
    for i in range(18):
        yy = top + H + 1 + i
        kx, kz = 34 - i, 36 - i
        if kx < 10 or kz < 10:
            break
        f.fill((-kx, yy, cz0 - kz), (kx, yy, cz0 - kz), f"{p['roof_stair']}[facing=south]")
        f.fill((-kx, yy, cz0 + kz), (kx, yy, cz0 + kz), f"{p['roof_stair']}[facing=north]")
        f.fill((-kx, yy, cz0 - kz + 1), (-kx, yy, cz0 + kz - 1), f"{p['roof_stair']}[facing=east]")
        f.fill((kx, yy, cz0 - kz + 1), (kx, yy, cz0 + kz - 1), f"{p['roof_stair']}[facing=west]")
    ty = top + H + 19
    f.fill((-10, ty, cz0 - 10), (10, ty, cz0 + 10), p["floor"])
    f.ring(-11, cz0 - 11, 11, cz0 + 11, ty + 1, p["wall"], 1)
    for (dx, dz) in ((-10, -10), (10, -10), (-10, 10), (10, 10)):
        f.fill((dx, ty + 2, cz0 + dz), (dx, ty + 4, cz0 + dz), p["wall"])
        f.set((dx, ty + 5, cz0 + dz), "minecraft:lantern")
    f.fill((-4, ty + 1, cz0 - 4), (4, ty + 7, cz0 + 4), p["wall"], "hollow")
    for (dx, dz) in ((0, 4), (0, -4), (4, 0), (-4, 0)):
        f.fill((dx, ty + 3, cz0 + dz), (dx, ty + 5, cz0 + dz), p["glass"])
    f.fill((-4, ty + 8, cz0 - 4), (4, ty + 8, cz0 + 4), "minecraft:chiseled_stone_bricks")
    f.hip_roof(0, cz0, 5, 5, ty + 9, p["roof_stair"])
    f.fill((0, ty + 14, cz0), (0, ty + 18, cz0), p["accent"])
    f.set((0, ty + 19, cz0), "minecraft:end_rod")
    f.fill((-3, ty + 2, cz0 - 3), (3, ty + 2, cz0 + 3), "minecraft:lava[level=0]")
    # угловые башенки
    for (dx, dz) in ((32, -72), (-32, -72), (32, -4), (-32, -4)):
        f.fill((dx, top + 39, dz), (dx, top + 46, dz), p["trim"])
        f.hip_roof(dx, dz, 3, 3, top + 47, p["roof_stair"], cap="minecraft:torch")
    return f


def k_castle_hall(p, k):
    f = Fn(f"{k}_castle_hall")
    top = GROUND + 2
    KX1, KZ1, KX2, KZ2 = CASTLE_KEEP

    f.fill((KX1 + 2, top + 1, KZ1 + 2), (KX2 - 2, top + 1, KZ2 - 2), p["floor"])
    f.fill((-6, top + 2, KZ1 + 4), (6, top + 2, KZ2 - 4), "minecraft:red_carpet")
    for cz in range(KZ1 + 6, KZ2 - 3, 7):
        for cx in (-22, 22):
            f.fill((cx, top + 2, cz), (cx, top + 34, cz), "minecraft:quartz_pillar")
            f.set((cx, top + 35, cz), "minecraft:chiseled_quartz_block")
            f.set((cx, top + 36, cz), "minecraft:lantern")
    # трон
    for i in range(4):
        f.fill((-9 + i, top + 2 + i, KZ1 + 2 + i), (9 - i, top + 2 + i, KZ1 + 6 + i),
               "minecraft:quartz_block")
    f.fill((-6, top + 6, KZ1 + 4), (6, top + 6, KZ1 + 10), "minecraft:red_carpet")
    f.fill((-4, top + 6, KZ1 + 5), (4, top + 6, KZ1 + 8), p["accent"])
    f.fill((0, top + 6, KZ1 + 2), (0, top + 16, KZ1 + 2), p["beam"])
    f.set((0, top + 17, KZ1 + 2), p["accent"])
    f.set((-7, top + 7, KZ1 + 6), "minecraft:lantern")
    f.set((7, top + 7, KZ1 + 6), "minecraft:lantern")
    for cz in range(KZ1 + 12, KZ2 - 4, 10):
        f.chandelier(0, top + 34, cz, 3)
        f.set((-30, top + 12, cz), f"minecraft:{p['banner']}_wall_banner[facing=east]")
        f.set((30, top + 12, cz), f"minecraft:{p['banner']}_wall_banner[facing=west]")
        f.set((-30, top + 22, cz), f"minecraft:{p['banner']}_wall_banner[facing=east]")
        f.set((30, top + 22, cz), f"minecraft:{p['banner']}_wall_banner[facing=west]")
    for x in range(-28, -8, 4):
        f.fill((x, top + 2, KZ1 + 1), (x + 2, top + 6, KZ1 + 1), "minecraft:bookshelf")
    for x in range(8, 29, 4):
        f.fill((x, top + 2, KZ1 + 1), (x + 2, top + 6, KZ1 + 1), "minecraft:bookshelf")
    f.set((-14, top + 2, KZ1 + 8), "minecraft:lectern[has_book=true]")
    f.set((14, top + 2, KZ1 + 8), "minecraft:brewing_stand")
    for (bx, bz) in ((-12, KZ2 - 8), (12, KZ2 - 8)):
        f.set((bx, top + 2, bz), p["trim"])
        f.set((bx, top + 3, bz), "minecraft:campfire[lit=true]")
    f.guard_stand(-10, top + 2, KZ2 - 3, 180)
    f.guard_stand(10, top + 2, KZ2 - 3, 180)
    f.guard_stand(-10, top + 2, KZ1 + 10, 0)
    f.guard_stand(10, top + 2, KZ1 + 10, 0)
    # покои принцессы
    f.fill((-28, top + 2, -32), (-12, top + 2, -16), p["beam"])
    for x in (-26, -24, -22):
        f.set((x, top + 2, -22), "minecraft:red_bed[facing=south,part=foot]")
        f.set((x, top + 2, -21), "minecraft:red_bed[facing=south,part=head]")
    f.set((-14, top + 2, -18), "minecraft:chest[facing=south]")
    f.sign((-28, top + 2, -16), ["ПОКОИ", "ПРИНЦЕССЫ"])
    return f


def k_castle_side(p, k):
    f = Fn(f"{k}_castle_side")
    top = GROUND + 2
    y = top + 1

    # ── собор ─────────────────────────────────────────────────────────────
    f.cathedral(-74, -108, y, p, w=24, d=34, h=24)
    f.sign_post(-74, y, -88, ["СОБОР", "СВЕТА"])

    # ── казармы ───────────────────────────────────────────────────────────
    f.fill((45, top, -122), (79, top, -94), p["stone"])
    f.fill((45, y, -122), (79, y + 7, -94), p["wall"], "hollow")
    f.ring(44, -123, 80, -93, y + 8, p["trim"], 2)
    f.gable_roof(62, -108, 18, 15, y + 9, p["roof_stair"])
    f.fill((57, y, -94), (67, y + 4, -94), "minecraft:air")
    for x in (48, 76):
        f.banner(x, y + 4, -93, p["banner"])
    for x in range(48, 77, 5):
        f.set((x, y, -118), "minecraft:red_bed[facing=south,part=foot]")
        f.set((x, y, -117), "minecraft:red_bed[facing=south,part=head]")
    for x in range(48, 77, 7):
        f.set((x, y, -98), "minecraft:smithing_table")
        f.set((x + 1, y, -98), "minecraft:barrel")
    f.guard_stand(60, y, -96, 0)
    f.guard_stand(66, y, -96, 0)
    f.sign_post(62, y, -92, ["КАЗАРМЫ"])

    # ── конюшня ───────────────────────────────────────────────────────────
    f.fill((51, top, -73), (81, top, -47), "minecraft:coarse_dirt")
    for (sx, sz) in ((52, -72), (80, -72), (52, -48), (80, -48), (66, -72), (66, -48)):
        f.fill((sx, y, sz), (sx, y + 8, sz), p["beam"])
    f.fill((51, y + 9, -73), (81, y + 9, -47), p["beam"])
    f.gable_roof(66, -60, 16, 14, y + 10, p["roof_stair"])
    f.fill((55, y + 10, -73), (77, y + 10, -73), "minecraft:hay_block")
    f.fill((55, y + 10, -47), (77, y + 10, -47), "minecraft:hay_block")
    f.fill((51, y, -48), (81, y + 4, -48), "minecraft:oak_fence")
    for x in range(53, 80, 4):
        f.set((x, y, -68), "minecraft:hay_block")
        f.set((x, y, -56), "minecraft:barrel")
    f.fill((60, y, -62), (64, y, -61), "minecraft:oak_planks")
    f.fill((60, y + 1, -62), (64, y + 1, -61), "minecraft:hay_block")
    f.set((66, y + 10, -60), "minecraft:lantern")
    f.sign_post(76, y, -50, ["КОНЮШНЯ"])
    for (hx, hz) in ((56, -66), (62, -66), (72, -60), (76, -66)):
        f.cmd(f"summon minecraft:horse {hx} {y + 1} {hz} "
              f'{{Tame:1b,SaddleItem:{{id:"minecraft:saddle",Count:1b}},'
              f'ChestedHorse:0b,PersistenceRequired:1b}}')

    # ── кузница ───────────────────────────────────────────────────────────
    f.fill((-91, top, -73), (-65, top, -47), "minecraft:cobblestone")
    f.fill((-91, y, -73), (-65, y + 7, -47), p["wall"], "hollow")
    f.ring(-92, -74, -64, -46, y + 8, p["trim"], 2)
    f.gable_roof(-78, -60, 14, 14, y + 9, p["roof_stair"])
    f.fill((-82, y, -47), (-74, y + 4, -47), "minecraft:air")
    for x in (-88, -70):
        f.set((x, y, -68), "minecraft:furnace[facing=south]")
        f.set((x + 1, y, -68), "minecraft:blast_furnace[facing=south]")
        f.set((x, y, -62), "minecraft:anvil[facing=south]")
    f.fill((-90, top, -72), (-88, top, -70), "minecraft:lava[level=0]")
    f.set((-84, y, -56), "minecraft:grindstone[face=floor,facing=south]")
    f.set((-78, y + 9, -70), "minecraft:campfire[lit=true]")
    f.sign_post(-88, y, -50, ["КУЗНИЦА"])

    # ── тюрьма замка ──────────────────────────────────────────────────────
    f.prison(-80, -14, y, p, w=22, d=16)
    return f


def k_castle_gardens(p, k):
    f = Fn(f"{k}_castle_gardens")
    top = GROUND + 2
    y = top + 1

    # парадный двор: два фонтана, партеры, статуи
    f.fill((-102, top, 2), (102, top, 34), "minecraft:grass_block")
    f.fill((-6, top, 2), (6, top, 34), p["road"])
    for fx in (-22, 22):
        f.fill((fx - 4, top, 10), (fx + 4, top, 18), p["stone"])
        f.fill((fx - 3, top, 11), (fx + 3, top, 17), "minecraft:water[level=0]")
        f.ring(fx - 4, 10, fx + 4, 18, top + 1, "minecraft:stone_brick_wall", 1)
        f.fill((fx, top + 1, 14), (fx, top + 5, 14), "minecraft:chiseled_stone_bricks")
        f.set((fx, top + 6, 14), p["accent"])
    for (px1, px2) in ((-98, -30), (30, 98)):
        f.garden(px1, 4, px2, 30, top)
        f.statue(px1 + 3, top, 8)
        f.statue(px2 - 3, top, 26)
    for x in (-70, -50, -30, 30, 50, 70):
        f.tree(x, top + 1, 32, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    for x in range(-96, 97, 16):
        f.lamp_post(x, 33, y, 3)

    # боковые сады у стен
    f.garden(-100, -40, -42, -12, top)
    f.garden(42, -40, 100, -12, top)
    f.garden(-40, -134, 40, -118, top)
    for z in (-100, -84, -68, -52, -36):
        f.tree(-38, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 5)
        f.tree(38, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 5)
    for (bx, bz) in ((-30, 34), (30, 34), (-60, 24), (60, 24)):
        f.set((bx, y, bz), "minecraft:barrel")
    f.wagon(46, y, 22)
    f.milestone(-14, y, 34, ["ЛЮЦИФЕНИЯ"])
    return f


def prison(self, cx, cz, y, p, w=22, d=16):
    """Тюрьма: глухой корпус с решётками, камеры, двор с виселицей."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2
    dark = p["dark"]

    self.fill((x1 - 1, y - 1, z1 - 1), (x2 + 1, y - 1, z2 + 1), "minecraft:stone_bricks")
    self.fill((x1, y, z1), (x2, y + 9, z2), dark, "hollow")
    self.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, y + 10, "minecraft:polished_blackstone_bricks", 2)
    self.fill((x1 - 1, y + 11, z1 - 1), (x2 + 1, y + 11, z2 + 1), "minecraft:polished_blackstone_bricks")
    for x in range(x1 + 2, x2 - 1, 4):
        self.set((x, y + 4, z2), "minecraft:iron_bars")
        self.set((x, y + 5, z2), "minecraft:iron_bars")
        self.set((x, y + 4, z1), "minecraft:iron_bars")
    # дверь
    self.fill((cx - 1, y, z2), (cx + 1, y + 3, z2), "minecraft:air")
    self.set((cx - 1, y + 1, z2), "minecraft:iron_door[facing=south,half=lower,hinge=left]")
    self.set((cx - 1, y + 2, z2), "minecraft:iron_door[facing=south,half=upper,hinge=left]")
    self.set((cx + 1, y + 1, z2), "minecraft:iron_door[facing=south,half=lower,hinge=right]")
    self.set((cx + 1, y + 2, z2), "minecraft:iron_door[facing=south,half=upper,hinge=right]")
    self.set((cx - 2, y + 3, z2 + 1), "minecraft:lantern")
    self.set((cx + 2, y + 3, z2 + 1), "minecraft:lantern")

    # камеры
    for i, cx0 in enumerate(range(x1 + 3, x2 - 2, 5)):
        self.fill((cx0 - 1, y, z1 + 1), (cx0 + 1, y + 2, z1 + 4), "minecraft:air")
        self.fill((cx0 - 1, y + 3, z1 + 1), (cx0 + 1, y + 3, z1 + 4), "minecraft:iron_bars")
        self.fill((cx0 - 1, y, z1 + 5), (cx0 + 1, y + 3, z1 + 5), "minecraft:iron_bars")
        self.set((cx0 - 1, y, z1 + 2), "minecraft:red_bed[facing=south,part=foot]")
        self.set((cx0 - 1, y, z1 + 3), "minecraft:red_bed[facing=south,part=head]")
        self.set((cx0 + 1, y, z1 + 2), "minecraft:cauldron")
    # стража и фонари
    self.guard_stand(cx, y, z2 + 1, 180)
    self.guard_stand(cx - 3, y, z2 + 1, 180)

    # двор с виселицей и частоколом
    self.fill((x1, y - 1, z2 + 3), (x2, y - 1, z2 + 12), "minecraft:coarse_dirt")
    for x in range(x1, x2 + 1, 2):
        self.set((x, y, z2 + 12), "minecraft:oak_fence")
    for z in range(z2 + 3, z2 + 13, 2):
        self.set((x1, y, z), "minecraft:oak_fence")
        self.set((x2, y, z), "minecraft:oak_fence")
    gx, gz = x2 - 5, z2 + 8
    self.fill((gx - 1, y, gz - 1), (gx + 1, y + 4, gz + 1), "minecraft:dark_oak_planks")
    self.fill((gx - 2, y + 5, gz), (gx + 2, y + 5, gz), "minecraft:dark_oak_planks")
    self.fill((gx, y + 2, gz), (gx, y + 4, gz), "minecraft:air")
    self.set((gx, y + 3, gz), "minecraft:chain")
    self.sign_post(cx, y, z2 + 11, ["ТЮРЬМА"])
    self.set((x1 + 1, y + 1, z2 + 4), "minecraft:barrel")
# ═══════════════════════════════════════════════════════════════════════════
#  ГОРОД  (x −120…120, z 60…190)
# ═══════════════════════════════════════════════════════════════════════════
def k_city_walls(p, k):
    f = Fn(f"{k}_city_walls")
    G = GROUND
    x1, z1, x2, z2 = CITY
    h = 13

    for (a, b, c, d) in ((x1, z1, x2, z1 + 2), (x1, z2 - 2, x2, z2),
                         (x1, z1, x1 + 2, z2), (x2 - 2, z1, x2, z2)):
        f.fill((a, G, b), (c, G + h, d), p["city"])
    f.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, G + h + 1, p["trim"], 2)
    for x in range(x1, x2 + 1, 2):
        f.set((x, G + h + 2, z1), p["city"])
        f.set((x, G + h + 2, z2), p["city"])
    for z in range(z1, z2 + 1, 2):
        f.set((x1, G + h + 2, z), p["city"])
        f.set((x2, G + h + 2, z), p["city"])

    # ── четверо ворот ─────────────────────────────────────────────────────
    for (gx, gz, side) in ((0, z1, "north"), (0, z2, "south"),
                           (x1, 125, "west"), (x2, 125, "east")):
        if side in ("north", "south"):
            f.fill((gx - 7, G, gz - 2), (gx + 7, G + 9, gz + 2), "minecraft:air")
            for i in range(2):
                f.fill((gx - 7 + i, G + 10 + i, gz - 2), (gx + 7 - i, G + 10 + i, gz + 2),
                       p["city"])
            f.fill((gx - 8, G, gz - 2), (gx - 8, G + 10, gz + 2), p["trim"])
            f.fill((gx + 8, G, gz - 2), (gx + 8, G + 10, gz + 2), p["trim"])
            for tx in (gx - 12, gx + 12):
                f.round_tower(tx, gz, 4, G, 16, wall=p["city"], band=p["trim"],
                              cone=p["roof"], cap=p["accent"])
            f.banner(gx - 9, G, gz + 3, p["banner"])
            f.banner(gx + 9, G, gz + 3, p["banner"])
        else:
            f.fill((gx - 2, G, gz - 7), (gx + 2, G + 9, gz + 7), "minecraft:air")
            for i in range(2):
                f.fill((gx - 2, G + 10 + i, gz - 7 + i), (gx + 2, G + 10 + i, gz + 7 - i),
                       p["city"])
            for tz in (gz - 12, gz + 12):
                f.round_tower(gx, tz, 4, G, 16, wall=p["city"], band=p["trim"],
                              cone=p["roof"], cap=p["accent"])
    for (tx, tz) in ((x1 + 3, z1 + 3), (x2 - 3, z1 + 3), (x1 + 3, z2 - 3), (x2 - 3, z2 - 3)):
        f.round_tower(tx, tz, 6, G, 20, wall=p["city"], band=p["trim"],
                      cone=p["roof"], cap=p["accent"])
        f.banner(tx, G + 22, tz + 7, p["banner"])

    # ── улицы ─────────────────────────────────────────────────────────────
    f.fill((-7, G, 46), (7, G, 300), p["road"])
    f.fill((-9, G, 46), (-8, G, 300), p["road_edge"])
    f.fill((8, G, 46), (9, G, 300), p["road_edge"])
    f.fill((x1, G, 121), (x2, G, 127), p["road"])
    f.fill((x1, G, 119), (x2, G, 120), p["road_edge"])
    f.fill((x1, G, 128), (x2, G, 129), p["road_edge"])
    # площадь
    SQ = CITY_SQUARE
    f.fill((SQ[0], G, SQ[1]), (SQ[2], G, SQ[3]), p["stone"])
    f.ring(SQ[0] - 1, SQ[1] - 1, SQ[2] + 1, SQ[3] + 1, G, p["road_edge"], 2)
    for i in range(SQ[0] + 2, SQ[2], 8):
        f.fill((i, G, SQ[1] + 2), (i, G, SQ[3] - 2), p["floor"])
    for j in range(SQ[1] + 2, SQ[3], 8):
        f.fill((SQ[0] + 2, G, j), (SQ[2] - 2, G, j), p["floor"])
    for ang in range(0, 360, 15):
        f.set((int(math.cos(math.radians(ang)) * 13), G,
               int(100 + math.sin(math.radians(ang)) * 13)), p["accent"])
    f.fill((SQ[0], G, 112), (SQ[2], G, 112), p["road"])

    # ── фонтан ────────────────────────────────────────────────────────────
    f.fill((-6, G, 94), (6, G, 106), p["stone"])
    f.fill((-5, G, 95), (5, G, 105), "minecraft:water[level=0]")
    f.ring(-6, 94, 6, 106, G + 1, "minecraft:stone_brick_wall", 1)
    f.fill((0, G + 1, 100), (0, G + 6, 100), "minecraft:chiseled_stone_bricks")
    f.set((0, G + 7, 100), p["accent"])
    for (dx, dz) in ((0, 3), (0, -3), (3, 0), (-3, 0)):
        f.fill((dx, G + 2, 100 + dz), (dx, G + 4, 100 + dz), "minecraft:stone_brick_wall")

    # ── эшафот ────────────────────────────────────────────────────────────
    f.fill((-5, G, 114), (5, G + 1, 120), "minecraft:dark_oak_planks")
    f.ring(-5, 114, 5, 120, G + 1, "minecraft:dark_oak_planks", 1)
    f.fill((-5, G, 114), (5, G + 1, 114), "minecraft:dark_oak_planks")
    for i in range(3):
        f.fill((-6 + i, G, 121 + i), (6 - i, G, 121 + i), "minecraft:dark_oak_stairs[facing=north]")
    f.fill((-3, G + 2, 116), (3, G + 2, 118), "minecraft:air")
    f.fill((0, G + 3, 117), (0, G + 6, 117), "minecraft:dark_oak_planks")
    f.set((0, G + 3, 117), "minecraft:chain")
    f.fill((-4, G + 2, 114), (4, G + 2, 114), "minecraft:iron_bars")
    f.guard_stand(-4, G + 2, 119, 180)
    f.guard_stand(4, G + 2, 119, 180)
    return f


def k_city_blocks(p, k):
    f = Fn(f"{k}_city_blocks")
    G = GROUND
    y = G + 1

    # ── торговые ряды вдоль главной улицы ─────────────────────────────────
    shop_rows = [
        (-16, 68, "bakery", "west"), (16, 68, "bread", "east"),
        (-16, 82, "cloth", "west"), (16, 82, "potions", "east"),
        (-16, 140, "smith", "west"), (16, 140, "books", "east"),
        (-16, 154, "fish", "west"), (16, 154, "butcher", "east"),
        (-16, 168, "bakery", "west"), (16, 168, "cloth", "east"),
        (-16, 182, "books", "west"), (16, 182, "smith", "east"),
    ]
    for (sx, sz, kind, side) in shop_rows:
        f.shop(sx, sz, y, p, kind, side=side)

    # ── жилые кварталы ────────────────────────────────────────────────────
    houses = [
        (-100, 70), (-82, 70), (-104, 86), (-86, 86),
        (76, 70), (96, 70), (80, 88), (100, 88),
        (-98, 106), (-80, 106), (76, 108), (96, 108),
        (-52, 148), (-52, 170), (74, 148), (96, 168),
        (-100, 150), (-100, 172),
    ]
    for i, (hx, hz) in enumerate(houses):
        wall = p["plaster"] if i % 3 else p["plank"]
        f.house2(hx, hz, 15, 12, y, wall=wall, roof=p["roof_stair"], beam=p["beam"],
                 floors=2, awning=p["awning"][i % 2] if i % 4 == 0 else None)
        f.flowerbed(hx - 5, hz + 6, hx + 5, hz + 7, y)
    f.laundry(-30, y, 74, length=6)
    f.laundry(30, y, 156, length=6)
    f.wagon(-24, y, 92)
    f.wagon(24, y, 134)

    # ── рынок на площади ──────────────────────────────────────────────────
    for i, (mx, mz) in enumerate(((-30, 96), (30, 96), (-30, 120), (30, 120),
                                  (-20, 88), (20, 88), (-20, 126), (20, 126))):
        f.market_stall(mx, mz, y, p["awning"][i % 2], p["awning"][(i + 1) % 2])
    for (bx, bz) in ((-36, 92), (36, 92), (-36, 130), (36, 130)):
        f.fill((bx - 2, y, bz), (bx + 2, y, bz), "minecraft:oak_slab")
        f.set((bx, y + 1, bz), "minecraft:barrel")
        f.set((bx + 2, y + 1, bz), "minecraft:cartography_table")

    # ── сады в пустых кварталах ───────────────────────────────────────────
    f.garden(-72, 96, -46, 116, G)
    f.garden(46, 96, 72, 116, G)
    f.garden(-64, 186, -40, 186, G)
    for (tx, tz) in ((-70, 88), (70, 90), (-66, 134), (66, 134), (0, 198), (-14, 66),
                     (14, 66), (-84, 122), (84, 122)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    f.laundry(46, y, 88, length=6)
    f.laundry(-52, y, 138, length=6)
    f.wagon(-40, y, 100)
    f.wagon(40, y, 130)

    # ── фонари и знамёна ──────────────────────────────────────────────────
    for z in range(50, 300, 12):
        if 90 <= z <= 132:
            continue
        f.lamp_post(-10, z, y, 3)
        f.lamp_post(10, z, y, 3)
    for x in range(-112, 113, 16):
        if abs(x) < 12:
            continue
        f.lamp_post(x, 118, y, 3)
        f.lamp_post(x, 130, y, 3)
        f.banner(x, y, 133, p["banner"])
    f.milestone(4, y, 60, [p["title"].upper()])
    return f


def k_city_landmarks(p, k):
    f = Fn(f"{k}_city_landmarks")
    G = GROUND
    y = G + 1

    # ── ратуша с часами ───────────────────────────────────────────────────
    f.clock_tower(-50, 72, G, 30, wall=p["wall"], roof=p["roof"])
    f.fill((-59, G, 64), (-41, G, 80), p["floor"])
    f.fill((-59, y, 64), (-41, y + 6, 70), p["plaster"], "hollow")
    f.gable_roof(-50, 67, 10, 4, y + 7, p["roof_stair"])
    for x in (-58, -42):
        f.set((x, y + 2, 64), "minecraft:lantern")
    f.sign_post(-50, y, 82, ["РАТУША"])
    f.statue(-58, G, 82, block=p["wall"], accent=p["accent"])

    # ── собор ─────────────────────────────────────────────────────────────
    f.cathedral(52, 160, y, p, w=24, d=34, h=24)
    f.sign_post(66, y, 176, ["СОБОР", p["title"].upper()])
    f.fill((40, G, 140), (66, G, 146), p["floor"])

    # ── казармы городской стражи ──────────────────────────────────────────
    f.fill((-67, G, 146), (-37, G, 174), "minecraft:stone_bricks")
    f.fill((-67, y, 146), (-37, y + 7, 174), p["wall"], "hollow")
    f.ring(-68, 145, -36, 175, y + 8, p["trim"], 2)
    f.gable_roof(-52, 160, 16, 15, y + 9, p["roof_stair"])
    f.fill((-58, y, 174), (-46, y + 4, 174), "minecraft:air")
    for x in (-64, -40):
        f.banner(x, y + 4, 175, p["banner"])
    for x in range(-64, -39, 5):
        f.set((x, y, 150), "minecraft:red_bed[facing=south,part=foot]")
        f.set((x, y, 151), "minecraft:red_bed[facing=south,part=head]")
    f.set((-52, y, 168), "minecraft:target")
    f.set((-48, y, 168), "minecraft:target")
    f.guard_stand(-56, y, 172, 0)
    f.guard_stand(-44, y, 172, 0)

    # ── острог ────────────────────────────────────────────────────────────
    f.prison(100, 140, y, p, w=22, d=20)

    # ── парк с прудом ─────────────────────────────────────────────────────
    f.fill((-114, G, 136), (-72, G, 186), "minecraft:grass_block")
    f.pond(-96, 156, 8)
    f.fill((-114, G, 160), (-72, G, 162), p["road"])
    f.fill((-94, G, 136), (-92, G, 186), p["road"])
    for (tx, tz) in ((-110, 142), (-76, 142), (-110, 180), (-76, 180), (-104, 170)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    for (bx, bz) in ((-106, 150), (-84, 168)):
        f.fill((bx - 2, y, bz), (bx + 2, y, bz), "minecraft:oak_slab")
        f.set((bx - 2, y + 1, bz + 1), "minecraft:oak_fence")
        f.set((bx + 2, y + 1, bz + 1), "minecraft:oak_fence")
    f.lamp_post(-92, 146, y, 3)
    f.lamp_post(-92, 176, y, 3)
    f.sign_post(-108, y, 134, ["ПАРК"])

    # ── ограды и мелочи ───────────────────────────────────────────────────
    for (bx, bz) in ((-74, 66), (66, 66), (-74, 132), (66, 132)):
        f.flowerbed(bx - 3, bz, bx + 3, bz + 2, y)
    f.sign_post(-4, y, 190, ["МАРЛОН", "10 миль"])
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ДЕРЕВНЯ-ПРИГОРОД  (x −100…100, z 205…305)
# ═══════════════════════════════════════════════════════════════════════════
def k_village(p, k):
    f = Fn(f"{k}_village")
    G = GROUND
    y = G + 1
    CX, CZ = 0, 255

    f.fill((CX - 18, G, CZ - 18), (CX + 18, G, CZ + 18), "minecraft:grass_path")
    f.ring(CX - 18, CZ - 18, CX + 18, CZ + 18, G, "minecraft:coarse_dirt", 1)
    for (ax1, az1, ax2, az2) in ((CX - 30, CZ - 30, CX - 22, CZ - 20),
                                 (CX + 22, CZ - 30, CX + 30, CZ - 20),
                                 (CX - 30, CZ + 20, CX - 22, CZ + 30),
                                 (CX + 22, CZ + 20, CX + 30, CZ + 30)):
        f.flowerbed(ax1, az1, ax2, az2, y)
        for x in range(ax1, ax2 + 1, 4):
            f.set((x, G, az1 - 1), "minecraft:oak_fence")
            f.set((x, G, az2 + 1), "minecraft:oak_fence")
    f.market_stall(CX - 24, CZ + 24, y, p["awning"][0], p["awning"][1])
    f.tree(CX - 26, y, CZ - 26, "minecraft:oak_log", "minecraft:oak_leaves", 7)
    f.tree(CX + 26, y, CZ + 26, "minecraft:oak_log", "minecraft:oak_leaves", 7)
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        for d in range(10, 40, 3):
            px = CX + int(math.cos(math.radians(ang)) * d)
            pz = CZ + int(math.sin(math.radians(ang)) * d)
            f.fill((px - 1, G, pz - 1), (px + 1, G, pz + 1), "minecraft:grass_path")

    # колодец
    f.fill((CX - 3, G, CZ - 3), (CX + 3, G, CZ + 3), "minecraft:mossy_cobblestone")
    f.fill((CX - 2, G, CZ - 2), (CX + 2, G, CZ + 2), "minecraft:water[level=0]")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        f.fill((CX + dx, G + 1, CZ + dz), (CX + dx, G + 3, CZ + dz), "minecraft:oak_fence")
    f.fill((CX - 3, G + 4, CZ - 3), (CX + 3, G + 4, CZ + 3), "minecraft:oak_slab")
    f.set((CX, G + 5, CZ), "minecraft:lantern")

    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        hx = int(CX + math.cos(math.radians(ang)) * 36)
        hz = int(CZ + math.sin(math.radians(ang)) * 32)
        f.fill((hx - 5, G, hz - 5), (hx + 5, G, hz + 5), "minecraft:coarse_dirt")
        f.fill((hx - 5, y, hz - 5), (hx + 5, y + 3, hz + 5), p["plank"], "hollow")
        f.fill((hx - 4, y + 3, hz - 4), (hx + 4, y + 3, hz + 4), p["beam"])
        if ang % 90 == 0:
            f.thatch_roof(hx, hz, 6, y + 4)
        else:
            f.hip_roof(hx, hz, 6, 6, y + 4, p["roof_stair"])
        dx = -1 if hx > CX else 1
        f.fill((hx + dx * 5, y, hz), (hx + dx * 5, y + 1, hz), "minecraft:air")
        f.set((hx + dx * 6, y + 2, hz), "minecraft:lantern")
        f.set((hx - 2, y + 1, hz + 5), "minecraft:glass_pane")
        f.fill((hx - 5, G, hz + 7), (hx + 5, G, hz + 9), "minecraft:farmland[moisture=7]")
        f.fill((hx - 5, y, hz + 7), (hx + 5, y, hz + 7), "minecraft:wheat[age=7]")
        f.fill((hx - 5, y, hz + 8), (hx + 5, y, hz + 8), "minecraft:carrots[age=7]")
        f.fill((hx - 5, y, hz + 9), (hx + 5, y, hz + 9), "minecraft:beetroots[age=3]")
        f.set((hx + 6, y, hz - 6), "minecraft:beehive")
        f.set((hx - 6, y, hz - 6), "minecraft:barrel")

    # амбар, мельница, рынок
    f.warehouse(-56, 250, y, p, w=26, d=18)
    f.sign_post(-56, y, 260, ["АМБАР"])
    f.windmill(56, 238, y, p)
    f.market_stall(-16, 272, y, p["awning"][0], p["awning"][1])
    f.market_stall(16, 272, y, p["awning"][1], p["awning"][0])
    f.sign_post(-4, y, 282, ["ДЕРЕВНЯ"])

    # поля и сад
    f.field(-96, 214, -70, 250, y)
    f.field(-96, 256, -70, 300, y, "minecraft:potatoes[age=7]")
    f.field(70, 268, 96, 300, y, "minecraft:carrots[age=7]")
    f.orchard(66, 210, 96, 246, y, step=8)
    for (tx, tz) in ((-30, 214), (30, 214), (-34, 292), (34, 292)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    # живность
    for (ax, az, kind) in ((-60, 240, "cow"), (-56, 244, "cow"), (-64, 246, "sheep"),
                           (20, 220, "chicken"), (24, 224, "chicken"), (28, 220, "pig"),
                           (-20, 240, "sheep"), (-24, 244, "sheep")):
        f.cmd(f"summon minecraft:{kind} {ax} {y} {az} {{PersistenceRequired:1b}}")
    return f
# ═══════════════════════════════════════════════════════════════════════════
#  ПОРТ  (городок z 300…340, набережная 340…362, море 362…500)
# ═══════════════════════════════════════════════════════════════════════════
def k_port(p, k):
    f = Fn(f"{k}_port")
    G = GROUND
    y = G + 1

    # ── море ──────────────────────────────────────────────────────────────
    f.fill((-180, G - 3, SEA_Z), (180, G, 500), "minecraft:water[level=0]")
    f.fill((-180, G + 1, SEA_Z), (180, G + 20, 500), "minecraft:air")
    # рваные края водоёма
    for x in range(-184, 185, 6):
        wob = int(math.sin(x * 0.05) * 18 + math.sin(x * 0.17) * 8)
        f.fill((x, G, 496 + min(0, wob)), (x + 5, G, 512), "minecraft:sand")
        f.fill((x, G + 1, 496 + min(0, wob)), (x + 5, G + 1, 512), "minecraft:grass_block")
    for z in range(SEA_Z, 501, 6):
        wob = int(math.sin(z * 0.06) * 16)
        for (xx, sgn) in ((176, 1), (-184, -1)):
            f.fill((xx + (0 if sgn > 0 else min(0, wob)), G, z),
                   (xx + (wob if sgn > 0 else 0), G + 1, z + 5), "minecraft:sand")
            f.fill((xx + (wob if sgn > 0 else 0) + (1 if sgn > 0 else -1), G - 1, z),
                   (xx + (wob if sgn > 0 else 0) + (6 if sgn > 0 else -6), G, z + 5),
                   "minecraft:water[level=0]")
    for _ in range(220):
        f.set((random.randint(-170, 170), G - 1, random.randint(SEA_Z + 4, 496)),
              "minecraft:kelp_plant")
    for _ in range(110):
        f.set((random.randint(-170, 170), G, random.randint(SEA_Z + 4, 496)),
              "minecraft:sea_pickle[waterlogged=true,pickles=3]")

    # ── пляж и изрезанная береговая линия ─────────────────────────────────
    for x in range(-180, 181, 6):
        wob = int(math.sin(x * 0.09) * 4 + math.sin(x * 0.27) * 2.5)
        z0 = SEA_Z + wob
        f.fill((x, G - 1, z0), (x + 5, G - 1, z0 + 10), "minecraft:sand")
        if wob > 0:
            f.fill((x, G - 2, z0), (x + 5, G, z0 + wob), "minecraft:water[level=0]")
        if abs(x) > 130 or x < -130:
            f.fill((x, G, z0 - 12), (x + 5, G, z0 - 1), "minecraft:sand")
            f.fill((x, G + 1, z0 - 4), (x + 5, G + 1, z0 - 1), "minecraft:sand")
            if random.random() < 0.5:
                f.rock(x + 2, G + 1, z0 - 8, 2)
            if random.random() < 0.4:
                f.set((x + 3, G + 1, z0 - 6), "minecraft:sugar_cane")
                f.set((x + 4, G + 2, z0 - 6), "minecraft:sugar_cane")

    # ── портовый городок ──────────────────────────────────────────────────
    f.fill((-120, G, 300), (120, G, 340), p["road"])
    f.fill((-120, G, 306), (120, G, 307), p["road_edge"])
    f.fill((-120, G, 330), (120, G, 331), p["road_edge"])
    for (hx, hz) in ((-96, 312), (-76, 312), (-56, 312), (56, 312), (76, 312), (96, 312),
                     (-96, 330), (-76, 330), (76, 330), (96, 330)):
        f.house2(hx, hz, 15, 12, y, wall=p["plaster"], roof=p["roof_stair"], beam=p["beam"],
                 awning=p["awning"][0] if (hx // 20) % 2 else p["awning"][1])
    # таверна
    f.house2(-32, 318, 18, 14, y, wall=p["plank"], roof=p["roof_stair"], beam=p["beam"],
             floors=2, awning=p["awning"][1])
    f.sign_post(-22, y, 326, ["ТАВЕРНА", "«СИНИЙ КИТ»"])
    f.house2(32, 318, 18, 14, y, wall=p["plaster"], roof=p["roof_stair"], beam=p["beam"],
             floors=2, awning=p["awning"][0])
    f.sign_post(42, y, 326, ["ПОРТОВАЯ", "КОНТОРА"])
    for (sx, sz) in ((-18, 334), (-8, 334), (8, 334), (18, 334)):
        f.market_stall(sx, sz, y, p["awning"][0], p["awning"][1])
    f.warehouse(-112, 332, y, p, w=18, d=14)
    f.warehouse(112, 332, y, p, w=18, d=14)

    # ── набережная ────────────────────────────────────────────────────────
    f.fill((-140, G, QUAY_Z), (140, G, SEA_Z - 1), p["stone"])
    f.fill((-140, G + 1, SEA_Z - 2), (140, G + 1, SEA_Z - 1), "minecraft:stone_brick_wall")
    f.fill((-140, G, 352), (140, G, 352), p["floor"])
    for x in range(-138, 139, 8):
        f.set((x, G + 1, SEA_Z - 2), "minecraft:lantern")
    for x in range(-132, 133, 24):
        f.fill((x, G + 1, QUAY_Z), (x, G + 3, QUAY_Z), "minecraft:stone_brick_wall")
        f.set((x, G + 4, QUAY_Z), "minecraft:lantern")

    # ── пирсы ─────────────────────────────────────────────────────────────
    for px in (-40, 0, 40):
        f.fill((px - 4, G + 1, 360), (px + 4, G + 1, 396), "minecraft:oak_planks")
        for side in (-4, 4):
            for z in range(362, 397, 6):
                f.fill((px + side, G - 1, z), (px + side, G + 1, z), "minecraft:oak_log")
        for z in range(364, 396, 6):
            f.set((px, G + 2, z), "minecraft:lantern")
        f.set((px - 3, G + 2, 394), "minecraft:barrel")
        f.set((px + 3, G + 2, 394), "minecraft:barrel")

    # ── краны, маяк, молы ─────────────────────────────────────────────────
    f.crane(-64, 356, G)
    f.crane(64, 356, G)
    f.crane(16, 358, G)

    LX, LZ = 108, 350
    for i in range(24):
        block = p["plaster"] if (i // 3) % 2 == 0 else p["trim"]
        f.disc(LX, LZ, 5, G + i, block, 3)
    f.disc(LX, LZ, 6, G + 24, "minecraft:stone_bricks", 4)
    f.fill((LX - 3, G + 25, LZ - 3), (LX + 3, G + 28, LZ + 3), "minecraft:glass")
    f.set((LX, G + 26, LZ), "minecraft:sea_lantern")
    f.fill((LX - 4, G + 29, LZ - 4), (LX + 4, G + 29, LZ + 4), p["roof"])
    for i in range(4):
        k2 = 4 - i
        f.fill((LX - k2, G + 30 + i, LZ - k2), (LX + k2, G + 30 + i, LZ + k2), p["roof"])
    f.fill((LX - 1, G, LZ - 1), (LX + 1, G + 4, LZ + 1), "minecraft:chiseled_stone_bricks")

    for mx in (-136, 128):
        f.fill((mx, G, SEA_Z - 4), (mx + 8, G + 1, SEA_Z + 30), "minecraft:stone_bricks")
        f.set((mx + 4, G + 2, SEA_Z + 28), "minecraft:lantern")

    # ── корабли ───────────────────────────────────────────────────────────
    ships = [(-40, 404, p["awning"][0]), (0, 410, "minecraft:white_wool"),
             (40, 404, "minecraft:red_wool")]
    if k == "marlon":
        ships += [(96, 430, "minecraft:cyan_wool"), (-102, 446, "minecraft:red_wool"),
                  (16, 466, "minecraft:white_wool")]
    for (sx, sz, sail) in ships:
        f.ship(sx, sz, G + 1, sail=sail, hull=p["beam"])
    for (bx, bz) in ((-10, 372), (10, 376), (46, 374)):
        f.fill((bx - 1, G, bz), (bx + 1, G, bz + 2), "minecraft:oak_planks")
        f.set((bx, G + 2, bz + 1), "minecraft:oak_fence")

    # ── острова ───────────────────────────────────────────────────────────
    for (ix, iz, r) in ((-120, 440, 10), (86, 420, 9), (-20, 470, 8), (120, 480, 7)):
        for dz in range(-r, r + 1):
            half = int(math.sqrt(max(0.0, r * r - dz * dz)))
            j = random.randint(-1, 1)
            f.fill((ix - half + abs(j), G - 2, iz + dz), (ix + half, G - 1, iz + dz),
                   "minecraft:stone")
            f.fill((ix - half + abs(j), G, iz + dz), (ix + half, G, iz + dz), "minecraft:sand")
            ih = int(math.sqrt(max(0.0, (r - 3) ** 2 - dz * dz)))
            if ih > 0:
                f.fill((ix - ih, G + 1, iz + dz), (ix + ih, G + 1, iz + dz),
                       "minecraft:grass_block")
        f.spruce(ix, G + 2, iz, 8)
        f.rock(ix + 2, G + 1, iz - 3, 2)

    for (bx, bz) in ((-116, 368), (124, 372), (-24, 366), (58, 368)):
        f.fill((bx - 2, G - 1, bz - 3), (bx + 2, G, bz + 3), "minecraft:oak_planks")
        f.fill((bx - 1, G, bz - 2), (bx + 1, G, bz + 2), "minecraft:air")
        f.set((bx, G, bz), "minecraft:barrel")
        f.set((bx + 2, G + 1, bz), "minecraft:oak_fence")
    f.sign_post(-8, G + 1, 342, ["ПОРТ", p["title"].upper()])
    f.milestone(4, y, 300, ["ПОРТ", "1 миля"])
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ОКРЕСТНОСТИ: ферма, каменоломня, крепость-тюрьма
# ═══════════════════════════════════════════════════════════════════════════
def k_farm(p, k):
    f = Fn(f"{k}_farm")
    G = GROUND
    y = G + 1
    f.fill((206, G, 44), (306, G, 146), "minecraft:grass_path")
    f.ring(200, 38, 312, 152, G, "minecraft:coarse_dirt", 1)
    f.house2(236, 70, 16, 13, y, wall=p["plaster"], roof=p["roof_stair"], beam=p["beam"],
             awning=p["awning"][0])
    f.sign_post(246, y, 76, ["ФЕРМА"])
    f.warehouse(288, 70, y, p, w=16, d=12)
    f.field(208, 92, 236, 140, y)
    f.field(242, 92, 268, 140, y, "minecraft:potatoes[age=7]")
    f.field(276, 92, 304, 140, y, "minecraft:carrots[age=7]")
    f.field(208, 50, 228, 86, y, "minecraft:beetroots[age=3]")
    f.orchard(268, 44, 304, 84, y, step=8)
    for (bx, bz) in ((232, 60), (240, 60), (248, 60)):
        f.set((bx, y, bz), "minecraft:beehive")
    f.watermill(292, 128, y, p)
    for (ax, az, kind) in ((250, 84, "cow"), (256, 84, "cow"), (262, 88, "sheep"),
                           (222, 46, "pig"), (226, 46, "pig"), (244, 96, "chicken")):
        f.cmd(f"summon minecraft:{kind} {ax} {y} {az} {{PersistenceRequired:1b}}")
    f.lamp_post(206, 60, y, 3)
    f.wagon(258, y, 66)
    return f


def k_quarry(p, k):
    f = Fn(f"{k}_quarry")
    G = GROUND
    y = G + 1
    # карьер ступенями
    for i in range(5):
        k2 = 34 - i * 6
        f.fill((-262 - k2, G - i, -85 - k2), (-262 + k2, G - i, -85 + k2),
               random.choice(["minecraft:stone", "minecraft:cobblestone", "minecraft:stone"]))
    f.fill((-262 - 10, G - 5, -85 - 10), (-262 + 10, G - 5, -85 + 10), "minecraft:water[level=0]")
    f.fill((-262 - 8, G - 4, -85 - 8), (-262 + 8, G - 4, -85 + 8), "minecraft:air")
    f.fill((-262 - 6, G - 5, -85 - 6), (-262 + 6, G - 5, -85 + 6), "minecraft:water[level=0]")
    for (bx, bz) in ((-330, -120), (-196, -120), (-330, -40), (-196, -40)):
        f.fill((bx - 3, G, bz - 3), (bx + 3, G + 4, bz + 3), "minecraft:cobblestone")
        f.fill((bx - 2, G + 5, bz - 2), (bx + 2, G + 5, bz + 2), "minecraft:oak_planks")
        f.set((bx, G + 6, bz), "minecraft:lantern")
    f.warehouse(-300, -60, y, p, w=18, d=14)
    f.sign_post(-300, y, -50, ["КАМЕНОЛОМНЯ"])
    f.crane(-230, -60, G)
    f.crane(-292, -110, G)
    for (tx, tz) in ((-320, -30), (-204, -30), (-320, -140), (-204, -140)):
        f.watchtower(tx, tz, G, p, 12)
    f.fill((-300, G, -20), (-224, G, -18), "minecraft:gravel")
    for i in range(6):
        f.wagon(-298 + i * 12, y, -19)
    return f


def k_fort(p, k):
    f = Fn(f"{k}_fort")
    G = GROUND
    y = G + 1
    # крепость-тюрьма: стены 100×100, донжон, камеры, двор
    f.fill((-320, G, 260), (-210, G, 370), "minecraft:coarse_dirt")
    f.fill((-318, G, 262), (-212, G, 368), "minecraft:stone_bricks")
    for (a, b, c, d) in ((-318, 262, -212, 265), (-318, 365, -212, 368),
                         (-318, 262, -315, 368), (-215, 262, -212, 368)):
        f.fill((a, G + 1, b), (c, G + 12, d), p["dark"])
    f.ring(-319, 261, -211, 369, G + 13, p["trim"], 2)
    for (tx, tz) in ((-315, 265), (-215, 265), (-315, 365), (-215, 365)):
        f.round_tower(tx, tz, 6, G + 1, 22, wall=p["dark"], band=p["trim"],
                      cone=p["roof"], cap="minecraft:iron_bars")
    # ворота
    f.fill((-273, G, 262), (-257, G + 8, 266), "minecraft:air")
    f.fill((-274, G + 1, 262), (-274, G + 8, 266), "minecraft:iron_bars")
    f.fill((-256, G + 1, 262), (-256, G + 8, 266), "minecraft:iron_bars")
    f.fill((-275, G + 9, 261), (-255, G + 9, 267), p["trim"])
    # донжон-тюрьма
    f.prison(-265, 330, y, p, w=34, d=24)
    # двор и бараки охраны
    f.fill((-310, G, 270), (-290, G, 320), p["floor"])
    f.fill((-292, G, 280), (-286, G, 300), "minecraft:iron_bars")
    for i in range(3):
        f.fill((-306, G, 276 + i * 12), (-296, G, 282 + i * 12), "minecraft:air")
        f.fill((-306, G, 276 + i * 12), (-296, G + 3, 282 + i * 12), "minecraft:air")
        f.fill((-307, G, 275 + i * 12), (-307, G + 4, 283 + i * 12), "minecraft:iron_bars")
        f.fill((-295, G, 275 + i * 12), (-295, G + 4, 283 + i * 12), "minecraft:iron_bars")
    f.warehouse(-240, 350, y, p, w=18, d=14)
    f.watchtower(-225, 285, y, p, 16)
    f.watchtower(-305, 345, y, p, 16)
    f.sign_post(-265, y, 272, ["КРЕПОСТЬ", "ТЮРЬМА"])
    f.guard_stand(-265, y, 268, 180)
    f.guard_stand(-260, y, 268, 180)
    return f


def k_camp(p, k):
    f = Fn(f"{k}_camp")
    G = GROUND
    y = G + 1
    CX, CZ = -260, 45
    f.fill((CX - 40, G, CZ - 40), (CX + 40, G, CZ + 40), "minecraft:coarse_dirt")
    f.ring(CX - 42, CZ - 42, CX + 42, CZ + 42, G, "minecraft:red_sand", 2)
    for (fx, fz) in ((CX, CZ), (CX - 22, CZ + 20), (CX + 20, CZ - 20)):
        f.fill((fx - 2, G, fz - 2), (fx + 2, G, fz + 2), "minecraft:cobblestone")
        f.set((fx, y, fz), "minecraft:campfire[lit=true]")
        f.set((fx - 2, y, fz), "minecraft:oak_log")
        f.set((fx + 2, y, fz), "minecraft:oak_log")
        f.set((fx, y, fz - 2), "minecraft:cauldron")
    for (tx, tz) in ((CX - 24, CZ - 20), (CX + 24, CZ - 20), (CX - 24, CZ + 20),
                     (CX + 24, CZ + 20), (CX, CZ - 26), (CX, CZ + 26)):
        f.fill((tx - 4, G, tz - 3), (tx + 4, G + 2, tz + 3), "minecraft:red_wool", "hollow")
        f.gable_roof(tx, tz, 5, 4, G + 3, p["roof_stair"], ridge="minecraft:red_wool")
        f.fill((tx - 1, G, tz + 3), (tx + 1, G + 2, tz + 3), "minecraft:air")
        f.set((tx, G + 6, tz), "minecraft:red_banner")
        f.set((tx + 3, G + 2, tz), "minecraft:lantern")
    f.fill((CX - 34, G, CZ - 34), (CX + 34, G, CZ - 32), "minecraft:oak_log")
    f.fill((CX - 34, G, CZ + 32), (CX + 34, G, CZ + 32), "minecraft:oak_log")
    for x in range(CX - 34, CX + 35, 4):
        f.fill((x, y, CZ - 34), (x, y + 2, CZ - 34), "minecraft:oak_log")
        f.fill((x, y, CZ + 32), (x, y + 2, CZ + 32), "minecraft:oak_log")
    for z in range(CZ - 34, CZ + 33, 4):
        f.fill((CX - 34, y, z), (CX - 34, y + 2, z), "minecraft:oak_log")
        if abs(z - CZ) > 6:
            f.fill((CX + 34, y, z), (CX + 34, y + 2, z), "minecraft:oak_log")
    f.fill((CX + 34, y, CZ - 6), (CX + 34, y + 6, CZ - 6), "minecraft:oak_log")
    f.fill((CX + 34, y, CZ + 6), (CX + 34, y + 6, CZ + 6), "minecraft:oak_log")
    f.fill((CX + 34, y + 6, CZ - 6), (CX + 34, y + 6, CZ + 6), "minecraft:oak_log")
    # ── стрельбище у частокола ────────────────────────────────────────────
    f.fill((-272, G + 1, 24), (-248, G + 2, 24), "minecraft:dark_oak_planks")
    f.fill((-272, G + 1, 25), (-248, G + 1, 25), "minecraft:stone_bricks")
    f.fill((-268, G, 36), (-252, G, 36), "minecraft:oak_planks")
    f.fill((-268, G + 1, 36), (-267, G + 1, 36), "minecraft:oak_fence")
    f.fill((-253, G + 1, 36), (-252, G + 1, 36), "minecraft:oak_fence")
    f.set((-246, G + 1, 23), "minecraft:barrel")
    f.set((-246, G + 1, 24), "minecraft:target")
    f.sign_post(-260, G + 1, 38, ["СТРЕЛЬБИЩЕ", "5 мишеней"], wood="spruce")
    for tx in (-270, -265, -260, -255, -250):
        f.set((tx, G + 2, 24), "minecraft:dark_oak_planks")
    f.sign_post(CX + 30, y, CZ, ["КРАСНАЯ", "ЗАРЯ"])
    # осадные машины
    f.fill((CX - 6, G, CZ - 36), (CX + 2, G, CZ - 30), "minecraft:oak_planks")
    f.siege_tower(CX - 2, y, CZ - 33)
    f.catapult(CX + 8, y, CZ - 30)
    f.catapult(CX + 14, y, CZ - 20)
    f.guard_stand(CX + 30, y, CZ - 4, 270)
    f.guard_stand(CX + 30, y, CZ + 4, 270)
    return f


def k_greenery(p, k):
    """Парки, рощи и дороги внутри платформы — чтобы столица не пустовала."""
    f = Fn(f"{k}_greenery")
    G = GROUND
    y = G + 1
    # дорога город → деревня → порт
    f.fill((-7, G, 190), (7, G, 300), p["road"])
    f.fill((-9, G, 190), (-8, G, 300), p["road_edge"])
    f.fill((8, G, 190), (9, G, 300), p["road_edge"])
    # зелёный пояс между городом и деревней
    for z in (196, 200):
        for x in range(-96, 97, 12):
            f.tree(x, y, z, "minecraft:oak_log", "minecraft:oak_leaves", 5)
    for (tx, tz) in ((-70, 196), (70, 196), (-40, 200), (40, 200)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    f.laundry(-30, y, 196, length=6)
    f.wagon(26, y, 197)
    # восточная и западная окраины платформы: рощи, поля, пруды
    f.pond(140, -40, 10)
    f.pond(-140, 180, 9)
    for _ in range(90):
        x = random.choice([random.randint(120, 176), random.randint(-176, -120)])
        z = random.randint(-150, 300)
        r = random.random()
        if r < 0.5:
            f.tree(x, y, z, "minecraft:oak_log", "minecraft:oak_leaves", random.randint(5, 7))
        elif r < 0.8:
            f.tree_big(x, y, z, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves", 7)
        else:
            f.spruce(x, y, z, random.randint(7, 10))
    f.field(128, 60, 160, 110, y)
    f.field(128, 150, 160, 200, y, "minecraft:potatoes[age=7]")
    f.field(-160, 100, -128, 150, y, "minecraft:carrots[age=7]")
    f.orchard(128, 230, 172, 280, y, step=10)
    for (bx, bz) in ((120, -120), (-120, -120), (120, 280), (-120, 280)):
        f.garden(bx - 8, bz - 6, bx + 8, bz + 6, G)
    f.milestone(8, y, 210, ["ПОРТ", "2 мили"])
    f.milestone(-8, y, 296, ["МАРЛОН", "1 миля"])
    return f
# ═══════════════════════════════════════════════════════════════════════════
#  ОСАДНЫЕ МАШИНЫ, КОЛОДЕЦ (дополнение к хелперам)
# ═══════════════════════════════════════════════════════════════════════════
def catapult(self, x, y, z):
    """Катапульта: рама, рычаг, ведро с камнем."""
    self.fill((x - 2, y, z - 1), (x + 2, y, z + 1), "minecraft:oak_planks")
    for (dx, dz) in ((-2, -1), (2, -1), (-2, 1), (2, 1)):
        self.set((x + dx, y - 1, z + dz), "minecraft:oak_log")
    self.fill((x - 1, y + 1, z), (x + 1, y + 3, z), "minecraft:oak_log")
    self.fill((x - 1, y + 1, z), (x - 1, y + 5, z), "minecraft:oak_fence")
    self.set((x - 1, y + 6, z), "minecraft:cobblestone")
    self.set((x + 2, y + 1, z), "minecraft:barrel")


def siege_tower(self, x, y, z):
    """Осадная башня на колёсах."""
    self.fill((x - 3, y, z - 3), (x + 3, y + 9, z + 3), "minecraft:dark_oak_planks", "hollow")
    self.fill((x - 4, y + 10, z - 4), (x + 4, y + 10, z + 4), "minecraft:dark_oak_planks")
    for (dx, dz) in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        self.fill((x + dx, y + 11, z + dz), (x + dx, y + 12, z + dz), "minecraft:dark_oak_fence")
    self.fill((x - 3, y + 10, z + 4), (x + 3, y + 12, z + 4), "minecraft:dark_oak_fence")
    for (dx, dz) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        self.set((x + dx, y - 1, z + dz), "minecraft:oak_planks")
    self.fill((x - 2, y, z + 4), (x + 2, y + 2, z + 4), "minecraft:air")
    self.set((x, y + 8, z), "minecraft:lantern")


def well(self, x, z, y):
    """Деревенский колодец."""
    self.fill((x - 3, y - 1, z - 3), (x + 3, y - 1, z + 3), "minecraft:mossy_cobblestone")
    self.ring(x - 3, z - 3, x + 3, z + 3, y, "minecraft:mossy_cobblestone", 1)
    self.fill((x - 2, y - 2, z - 2), (x + 2, y, z + 2), "minecraft:water[level=0]")
    self.ring(x - 3, z - 3, x + 3, z + 3, y, "minecraft:mossy_cobblestone", 1)
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        self.fill((x + dx, y + 1, z + dz), (x + dx, y + 3, z + dz), "minecraft:oak_fence")
    self.fill((x - 3, y + 4, z - 3), (x + 3, y + 4, z + 3), "minecraft:oak_slab")
    self.set((x, y + 5, z), "minecraft:lantern")


def massif(self, cx, cz, w, d, hpeak, snow=104, vert=False):
    """Горный массив: столбчатый профиль с рваными склонами (вдоль X или Z)."""
    for i in range(-w, w + 1):
        t = (i + w) / max(1.0, 2.0 * w)
        prof = math.sin(math.pi * t) ** 1.15
        if prof <= 0.03:
            continue
        jitter = 0.72 + 0.56 * random.random()
        h = max(1, int(hpeak * prof * jitter))
        half = int(d * prof ** 0.8 * (0.85 + 0.3 * random.random()))
        top = GROUND + h
        if h > 12:
            block = "minecraft:snow_block" if top >= snow else "minecraft:stone"
        elif h > 6:
            block = random.choice(["minecraft:stone", "minecraft:stone",
                                   "minecraft:grass_block", "minecraft:mossy_cobblestone"])
        else:
            block = "minecraft:grass_block"
        if vert:
            a, b, z = cx - half, cx + half, cz + i
            self.fill((a, GROUND + 1, z), (b, top - 1, z), "minecraft:stone")
            self.fill((a, top, z), (b, top, z), block)
            self.set((a, top, z), "minecraft:stone")
            self.set((b, top, z), "minecraft:stone")
            if h > 4:
                self.set((a + 1, top + 1, z), "minecraft:stone")
                self.set((b - 1, top + 1, z), "minecraft:stone")
        else:
            a, b, x = cz - half, cz + half, cx + i
            self.fill((x, GROUND + 1, a), (x, top - 1, b), "minecraft:stone")
            self.fill((x, top, a), (x, top, b), block)
            self.set((x, top, a), "minecraft:stone")
            self.set((x, top, b), "minecraft:stone")
            if h > 4:
                self.set((x, top + 1, a + 1), "minecraft:stone")
                self.set((x, top + 1, b - 1), "minecraft:stone")


# ═══════════════════════════════════════════════════════════════════════════
#  УСТРОЙСТВА ЗАГАДОК И МИНИ-ИГР
#  Координаты совпадают с tools/gen_story.py (там же вся логика).
# ═══════════════════════════════════════════════════════════════════════════
def k_puzzles(p, k):
    f = Fn(f"{k}_puzzles")
    G = GROUND
    FT = G + 3          # пол тронного зала

    # ── тронный зал: три печати-рычага ────────────────────────────────────
    for (x, label, color) in ((-14, "ОТЕЦ", p["wall"]),
                              (-6, "ДОЧЬ", p["accent"]),
                              (2, "КОРОНА", p["trim"])):
        f.fill((x - 1, FT + 1, -12), (x + 1, FT + 1, -12), color)
        f.fill((x, FT + 2, -12), (x, FT + 2, -12), "minecraft:chiseled_stone_bricks")
        f.cmd(f"setblock {x} {FT + 3} -12 minecraft:lever[face=floor,facing=east,powered=false]")
        f.set((x, FT + 1, -13), "minecraft:lantern")
        f.sign_post(x, FT + 1, -10, [label], wood="spruce")
    f.sign_post(6, FT + 1, -12, ["ПЕЧАТИ", "дочь", "отец", "корона"], wood="spruce")

    # ── малая сокровищница: ниша с решёткой ───────────────────────────────
    f.fill((29, FT + 1, -45), (33, FT + 4, -37), p["wall"], "hollow")
    f.ring(28, -46, 34, -36, FT + 5, p["trim"], 1)
    f.fill((29, FT + 1, -43), (29, FT + 3, -39), "minecraft:iron_bars")
    f.set((31, FT + 2, -41), 'minecraft:chest[facing=west,type=single]{LootTable:"minecraft:empty"}')
    f.set((29, FT + 4, -45), "minecraft:lantern")
    f.set((33, FT + 4, -45), "minecraft:lantern")
    f.sign_post(27, FT + 1, -41, ["СОКРОВИЩНИЦА"], wood="spruce")

    # ── звонница на площади деревни (колокольчики) ────────────────────────
    f.fill((9, G + 1, 238), (17, G + 1, 238), p["stone"])
    f.fill((9, G + 2, 238), (17, G + 2, 238), p["wall"])
    for x in (10, 12, 14, 16):
        f.cmd(f"setblock {x} {G + 2} 239 minecraft:oak_button[face=wall,facing=south,powered=false]")
        f.set((x, G + 3, 238), "minecraft:note_block[instrument=bell,note=6,powered=false]")
        f.set((x, G + 1, 238), p["accent"])
    f.fill((9, G + 1, 238), (17, G + 1, 238), p["stone"])
    f.sign_post(13, G + 1, 244, ["ЗВОННИЦА", "повтори мелодию"], wood="spruce")
    f.set((9, G + 1, 240), "minecraft:lantern")
    f.set((17, G + 1, 240), "minecraft:lantern")

    # ── таможенная стойка с кодовым замком (набережная) ───────────────────
    f.fill((-23, G + 1, 346), (-17, G + 1, 346), p["stone"])
    f.fill((-23, G + 1, 347), (-17, G + 3, 347), p["trim"])
    for x in (-22, -20, -18):
        f.cmd(f"setblock {x} {G + 2} 346 minecraft:stone_button[face=wall,facing=north,powered=false]")
    f.cmd(f"setblock -20 {G + 3} 346 minecraft:stone_button[face=wall,facing=north,powered=false]")
    f.set((-23, G + 2, 346), "minecraft:lantern")
    f.set((-17, G + 2, 346), "minecraft:lantern")
    f.sign_post(-20, G + 1, 344, ["ТАМОЖНЯ", "код на журнал"], wood="spruce")
    for x in (-22, -20, -18):
        f.set((x, G + 1, 347), p["dark"])
    return f


HELPERS = [massif, pond, gable_roof_z, thatch_roof, rock, garden, cathedral, warehouse,
           market_hall, watermill, windmill, watchtower, field, orchard, laundry, milestone,
           wagon, shop, prison, catapult, siege_tower, well]


def flatten(name, x1, z1, x2, z2, top=GROUND, grass="minecraft:grass_block"):
    """Выравнивает участок: 4 слоя земли + травяной верх."""
    f = Fn(name)
    f.fill((x1, top - 4, z1), (x2, top - 1, z2), "minecraft:dirt")
    f.fill((x1, top, z1), (x2, top, z2), grass)
    return f


def k_wild(p, k):
    """Окрестности столицы: горный венец, леса, озёра, хутора."""
    f = Fn(f"{k}_wild")
    G = GROUND
    y = G + 1
    yl = G          # уровень равнины вокруг платформы
    global WILD_RECTS
    BANDS = WILD_RECTS

    BLOCKED = [(-272, -252, 272, 572)] + [r[1:] for r in PATCHES] + [CAMP_PATCH[1:]]

    def inside(x, z):
        for (a, b, c, d) in BLOCKED:
            if a <= x <= c and b <= z <= d:
                return False
        for (a, b, c, d) in BANDS:
            if a <= x <= c and b <= z <= d:
                return True
        return False

    # ── горный венец по краю долины ───────────────────────────────────────
    for ang in range(0, 360, 7):
        r = 470 + random.randint(-30, 60)
        px = int(math.cos(math.radians(ang)) * r)
        pz = 170 + int(math.sin(math.radians(ang)) * (r + 90) / 1.12)
        if not inside(px, pz):
            continue
        f.massif(px, pz, random.randint(30, 44), random.randint(26, 42),
                 random.randint(22, 48), vert=random.random() < 0.5)
        for _ in range(12):
            tx = px + random.randint(-52, 52)
            tz = pz + random.randint(-44, 44)
            if inside(tx, tz):
                f.spruce(tx, yl, tz, random.randint(6, 11))
    # предгорья ближе к долине
    for ang in range(4, 364, 16):
        r = 370 + random.randint(-30, 40)
        px = int(math.cos(math.radians(ang)) * r)
        pz = 170 + int(math.sin(math.radians(ang)) * (r + 70) / 1.12)
        if not inside(px, pz):
            continue
        f.massif(px, pz, random.randint(18, 28), random.randint(16, 26),
                 random.randint(8, 16), vert=random.random() < 0.5)

    # проходы в горах
    for ang in (18, 96, 168, 252, 318):
        px = int(math.cos(math.radians(ang)) * 500)
        pz = 170 + int(math.sin(math.radians(ang)) * 480)
        f.fill((px - 9, G - 2, pz - 9), (px + 9, G + 30, pz + 9), "minecraft:air")
        f.fill((px - 9, G, pz - 9), (px + 9, G, pz + 9), "minecraft:gravel")
        f.fill((px - 10, G - 3, pz - 10), (px + 10, G - 3, pz + 10), "minecraft:stone")

    # ── пологие холмы в долине ────────────────────────────────────────────
    for ang in range(0, 360, 16):
        r = 300 + random.randint(-40, 60)
        px = int(math.cos(math.radians(ang)) * r)
        pz = 170 + int(math.sin(math.radians(ang)) * (r + 60) / 1.12)
        if not inside(px, pz):
            continue
        f.massif(px, pz, random.randint(18, 34), random.randint(16, 30),
                 random.randint(3, 9), vert=random.random() < 0.5)

    # ── леса ──────────────────────────────────────────────────────────────
    def plant(x, z):
        r = random.random()
        if r < 0.40:
            f.tree(x, yl, z, "minecraft:oak_log", "minecraft:oak_leaves", random.randint(4, 7))
        elif r < 0.68:
            f.tree_big(x, yl, z, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves",
                       random.randint(6, 9))
        elif r < 0.9:
            f.spruce(x, yl, z, random.randint(7, 11))
        else:
            f.tree(x, yl, z, "minecraft:birch_log", "minecraft:birch_leaves", 5)

    for _ in range(95):
        cx = random.randint(-510, 510)
        cz = random.randint(-550, 690)
        if not inside(cx, cz):
            continue
        rad = random.randint(6, 16)
        for _ in range(random.randint(10, 22)):
            tx = cx + random.randint(-rad, rad)
            tz = cz + random.randint(-rad, rad)
            if inside(tx, tz):
                plant(tx, tz)
    for _ in range(280):
        tx = random.randint(-510, 510)
        tz = random.randint(-550, 690)
        if inside(tx, tz):
            plant(tx, tz)

    # ── озёра и луга ──────────────────────────────────────────────────────
    for _ in range(12):
        lx = random.randint(-480, 480)
        lz = random.randint(-520, 660)
        if inside(lx, lz):
            f.pond(lx, lz, random.randint(7, 15))
    for _ in range(20):
        rx = random.randint(-500, 500)
        rz = random.randint(-540, 680)
        if inside(rx, rz):
            f.rock(rx, yl, rz, random.randint(1, 3))
    for _ in range(26):
        mx = random.randint(-500, 500)
        mz = random.randint(-540, 680)
        if not inside(mx, mz):
            continue
        for _ in range(random.randint(24, 40)):
            x = mx + random.randint(-9, 9)
            z = mz + random.randint(-9, 9)
            if inside(x, z):
                f.set((x, yl, z), random.choice(
                    ["minecraft:grass", "minecraft:tall_grass", "minecraft:poppy",
                     "minecraft:dandelion", "minecraft:cornflower", "minecraft:oxeye_daisy",
                     "minecraft:azure_bluet", "minecraft:allium", "minecraft:lily_of_the_valley"]))

    # ── хутора ────────────────────────────────────────────────────────────
    for (hx, hz) in ((360, -60), (-360, 250), (330, 430), (-330, 560)):
        if not inside(hx, hz):
            continue
        f.fill((hx - 16, G, hz - 16), (hx + 16, G, hz + 16), "minecraft:grass_path")
        f.house2(hx, hz - 6, 13, 11, yl, wall=p["plaster"], roof=p["roof_stair"],
                 beam=p["beam"], awning=p["awning"][0])
        f.well(hx + 10, hz + 6, yl)
        f.field(hx - 20, hz + 4, hx - 4, hz + 16, yl)
        f.field(hx + 6, hz + 10, hx + 20, hz + 20, yl, "minecraft:potatoes[age=7]")
        for (sx, sz, kind) in ((hx + 4, hz + 2, "cow"), (hx + 8, hz + 2, "sheep")):
            f.cmd(f"summon minecraft:{kind} {sx} {yl} {sz} {{PersistenceRequired:1b}}")
        f.lamp_post(hx - 8, hz + 2, yl, 3)
        f.sign_post(hx, yl, hz + 18, [p["title"].upper()])
    f.cmd("# окрестности готовы")
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  СБОРКА
# ═══════════════════════════════════════════════════════════════════════════
KINGDOMS = ["lucifenia", "elphegort", "marlon"]

# окрестности столицы: четыре полосы вокруг платформы (без пересечения с ней)
WILD_RECTS = [(-520, -560, 520, -246),
              (-520, 566, 520, 700),
              (266, -160, 520, 500),
              (-520, -160, -266, 500)]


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


def save_parts(fn, limit=2400):
    """Делит большую функцию на части, чтобы один тик не длился вечно."""
    if len(fn.lines) <= limit:
        return [fn.save()]
    refs = []
    for i in range(0, len(fn.lines), limit):
        part = Fn(f"{fn.name}_p{len(refs) + 1}")
        part.lines = fn.lines[i:i + limit]
        refs.append(part.save())
    return refs


def kingdom_plan(k):
    """Список (функция, область для forceload) для одного королевства."""
    p = PALETTES[k]
    plan = [
        (flatten(f"{k}_flatten_core", *CORE), CORE),
        (k_castle_grounds(p, k), CASTLE_PLINTH),
        (k_castle_walls(p, k), CASTLE_WALLS),
        (k_castle_keep(p, k), CASTLE_KEEP),
        (k_castle_hall(p, k), CASTLE_KEEP),
        (k_castle_side(p, k), (-118, -136, 118, 36)),
        (k_castle_gardens(p, k), (-118, -20, 118, 46)),
        (k_city_walls(p, k), CITY),
        (k_city_blocks(p, k), CITY),
        (k_city_landmarks(p, k), CITY),
        (k_greenery(p, k), CORE),
        (k_village(p, k), VILLAGE),
        (k_port(p, k), (-180, 296, 180, 500)),
        (flatten(f"{k}_flatten_farm", *PATCHES[0][1:]), PATCHES[0][1:]),
        (k_farm(p, k), PATCHES[0][1:]),
        (flatten(f"{k}_flatten_quarry", *PATCHES[1][1:]), PATCHES[1][1:]),
        (k_quarry(p, k), PATCHES[1][1:]),
        (flatten(f"{k}_flatten_fort", *PATCHES[2][1:]), PATCHES[2][1:]),
        (k_fort(p, k), PATCHES[2][1:]),
        (k_puzzles(p, k), CORE),
        (k_wild(p, k), "WILD"),
    ]
    if k == "lucifenia":
        plan.append((flatten(f"{k}_flatten_camp", *CAMP_PATCH[1:]), CAMP_PATCH[1:]))
        plan.append((k_camp(p, k), CAMP_PATCH[1:]))
    return plan


def main():
    os.makedirs(OUT, exist_ok=True)
    for h in HELPERS:
        setattr(Fn, h.__name__, h)

    for old in os.listdir(OUT):
        if old.endswith(".mcfunction"):
            os.remove(os.path.join(OUT, old))

    steps = []          # (индекс тика, ссылка на функцию, измерение)
    delay = 0
    for k in KINGDOMS:
        dim = PALETTES[k]["dim"]
        plan = kingdom_plan(k)

        load = Fn(f"{k}_load")
        seen = set()
        for (_, rect) in plan:
            for rr in (WILD_RECTS if rect == "WILD" else [rect]):
                for c in forceload_cmds(*rr, "add"):
                    if c in seen:
                        continue
                    seen.add(c)
                    load.cmd(c)
        delay += 1
        steps.append((delay, load.save(), dim))
        delay += 8

        for (fn, _rect) in plan:
            for ref in save_parts(fn):
                delay += 1
                steps.append((delay, ref, dim))

        un = Fn(f"{k}_unload")
        seen = set()
        for (_, rect) in plan:
            for rr in (WILD_RECTS if rect == "WILD" else [rect]):
                for c in forceload_cmds(*rr, "remove"):
                    if c in seen:
                        continue
                    seen.add(c)
                    un.cmd(c)
        delay += 1
        steps.append((delay, un.save(), dim))
        delay += 4

    with open(os.path.join(OUT, "step.mcfunction"), "w", encoding="utf-8") as fp:
        fp.write("# Пошаговая сборка трёх королевств: одна операция за тик\n")
        fp.write("scoreboard players add #bstep evil.tmp 1\n")
        for (tick, ref, dim) in steps:
            fp.write(f"execute if score #bstep evil.tmp matches {tick} "
                     f"run execute in {dim} run function {ref}\n")
        fp.write(f"execute if score #bstep evil.tmp matches {delay + 8} "
                 f"run function evil:build/finish\n")
    print(f"step.mcfunction: {len(steps)} шагов, финал на тике {delay + 8}")

    with open(os.path.join(OUT, "finish.mcfunction"), "w", encoding="utf-8") as fp:
        fp.write("# Мир собран\n")
        fp.write("scoreboard players set #built evil.tmp 1\n")
        fp.write('tellraw @a [{"text":"[Story of Evil] ","color":"gold"},'
                 '{"text":"Три королевства построены. Добро пожаловать.","color":"white"}]\n')


if __name__ == "__main__":
    main()
