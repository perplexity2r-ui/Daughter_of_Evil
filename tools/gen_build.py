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
#  ОБЩИЕ ПОСТРОЙКИ (используются во всех королевствах)
# ═══════════════════════════════════════════════════════════════════════════
def pond(self, cx, cz, r):
    """Круглый пруд с песчаным берегом, камышом и кувшинками."""
    G = GROUND
    for dz in range(-r - 2, r + 3):
        half = int(math.sqrt(max(0.0, (r + 2) ** 2 - dz * dz)))
        self.fill((cx - half, G, cz + dz), (cx + half, G, cz + dz), "minecraft:sand")
        self.fill((cx - half, G, cz + dz), (cx + half, G, cz + dz), "minecraft:sand")
    for dz in range(-r, r + 1):
        half = int(math.sqrt(max(0.0, r * r - dz * dz)))
        j = random.randint(-1, 1)
        self.fill((cx - half + abs(j), G - 1, cz + dz), (cx + half, G - 1, cz + dz),
                  "minecraft:water[level=0]")
        self.fill((cx - half + abs(j), G, cz + dz), (cx + half, G, cz + dz),
                  "minecraft:water[level=0]")
    for ang in range(0, 360, 20):
        x = cx + int(math.cos(math.radians(ang)) * (r - 1))
        z = cz + int(math.sin(math.radians(ang)) * (r - 1))
        if random.random() < 0.7:
            self.set((x, G, z), "minecraft:lily_pad")
        if random.random() < 0.4:
            self.set((x, G + 1, z), "minecraft:sugar_cane")


def gable_roof_z(self, cx, cz, hw, hd, y, stair, ridge="minecraft:dark_oak_slab"):
    """Двускатная крыша, конёк вдоль оси Z (скаты на восток и запад)."""
    for i in range(hw):
        yy = y + i
        xe = cx + hw - i
        xw = cx - hw + i
        self.fill((xe, yy, cz - hd), (xe, yy, cz + hd), f"{stair}[facing=west]")
        self.fill((xw, yy, cz - hd), (xw, yy, cz + hd), f"{stair}[facing=east]")
    self.fill((cx, y + hw, cz - hd), (cx, y + hw, cz + hd), ridge)


def thatch_roof(self, cx, cz, r, y, h=3):
    """Плоская соломенная крыша с гребнем и дымоходом (деревенские хижины)."""
    for i in range(h):
        k = max(1, r - i)
        self.fill((cx - k, y + i, cz - k), (cx + k, y + i, cz + k), "minecraft:hay_block")
    self.fill((cx - 1, y + h, cz - 1), (cx + 1, y + h, cz + 1), "minecraft:hay_block")
    self.fill((cx - r, y + h - 1, cz), (cx + r, y + h - 1, cz), "minecraft:dark_oak_planks")
    self.set((cx + r - 1, y + h, cz + r - 1), "minecraft:cobblestone")


def rock(self, x, y, z, r=2):
    """Валун неправильной формы: каменное ядро, мох, трава на вершине."""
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


def cathedral(self, cx, cz, y, w=18, d=26, h=20, wall=CASTLE_WALL, roof=CASTLE_ROOF,
              glass="minecraft:purple_stained_glass"):
    """Собор: неф с витражами, стрельчатый вход, башни со шпилями."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2

    self.fill((x1 - 1, y, z1 - 1), (x2 + 1, y, z2 + 1), "minecraft:stone_bricks")
    self.fill((x1, y + 1, z1), (x2, y + h, z2), wall, "hollow")
    self.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, y + h, CASTLE_TRIM, 2)
    self.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, y + 7, "minecraft:chiseled_stone_bricks", 2)

    # витражи по бокам нефа
    for z in range(z1 + 5, z2 - 3, 4):
        for x in (x1, x2):
            self.fill((x, y + 8, z), (x, y + 14, z), glass)
            self.set((x, y + 15, z), "minecraft:white_stained_glass")
            self.set((x, y + 7, z), "minecraft:white_stained_glass")
    # «роза» над входом
    self.fill((cx - 3, y + 12, z2), (cx + 3, y + 12, z2), "minecraft:magenta_stained_glass")
    self.fill((cx - 2, y + 13, z2), (cx + 2, y + 13, z2), glass)
    self.fill((cx - 1, y + 14, z2), (cx + 1, y + 14, z2), "minecraft:white_stained_glass")
    self.fill((cx - 3, y + 11, z2), (cx + 3, y + 11, z2), "minecraft:magenta_stained_glass")

    # стрельчатый портал
    self.fill((cx - 2, y + 1, z2), (cx + 2, y + 5, z2), "minecraft:air")
    self.fill((cx - 2, y + 1, z2 - 1), (cx + 2, y + 5, z2 - 1), "minecraft:air")
    self.fill((cx - 3, y + 1, z2), (cx - 3, y + 7, z2), "minecraft:chiseled_quartz_block")
    self.fill((cx + 3, y + 1, z2), (cx + 3, y + 7, z2), "minecraft:chiseled_quartz_block")
    for i in range(2):
        self.fill((cx - 2 + i, y + 6 + i, z2), (cx + 2 - i, y + 6 + i, z2), wall)
    self.set((cx - 3, y + 7, z2 + 1), "minecraft:lantern")
    self.set((cx + 3, y + 7, z2 + 1), "minecraft:lantern")

    # крыша
    self.gable_roof_z(cx, cz, w // 2 + 1, d // 2 + 1, y + h + 1, roof)
    self.set((cx, y + h + w // 2 + 2, cz), GOLD)

    # башни у входа
    for tz in (z2 - 2, z1 + 2):
        for tx in (cx - w // 2 - 2, cx + w // 2 + 2):
            self.round_tower(tx, tz, 3, y + 1, h + 5, wall=wall, band=CASTLE_TRIM,
                             cone=roof, cap=GOLD)
    self.set((cx, y + h + 3, z2 + 1), "minecraft:bell[attachment=ceiling]")


def warehouse(self, cx, cz, y, w=14, d=12, wall="minecraft:spruce_planks",
              roof="minecraft:dark_oak_stairs"):
    """Склад: высокий сарай с воротами, ящиками и бочками."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2
    self.fill((x1, y, z1), (x2, y, z2), "minecraft:stone_bricks")
    self.fill((x1, y + 1, z1), (x2, y + 6, z2), wall, "hollow")
    self.fill((x1 - 1, y + 7, z1 - 1), (x2 + 1, y + 7, z2 + 1), "minecraft:dark_oak_planks")
    self.gable_roof(cx, cz, w // 2 + 1, d // 2 + 1, y + 8, roof)
    self.fill((cx - 3, y + 1, z2), (cx + 3, y + 5, z2), "minecraft:air")
    self.set((cx, y + 6, z2), "minecraft:lantern")
    for dx in range(-w // 2 + 2, w // 2 - 1, 3):
        self.set((cx + dx, y + 1, z1 + 2), "minecraft:barrel")
        self.set((cx + dx, y + 2, z1 + 2), "minecraft:barrel")
        self.set((cx + dx, y + 1, z1 + 5), "minecraft:hay_block")
    self.sign((cx + w // 2 - 1, y + 4, z2), ["СКЛАД"])


def market_hall(self, cx, cz, y, w=20, d=14, wood="minecraft:dark_oak"):
    """Крытый рынок с колоннами и прилавками."""
    x1, x2 = cx - w // 2, cx + w // 2
    z1, z2 = cz - d // 2, cz + d // 2
    self.fill((x1, y, z1), (x2, y, z2), "minecraft:polished_andesite")
    for x in range(x1, x2 + 1, 5):
        for z in (z1, z2):
            self.fill((x, y + 1, z), (x, y + 8, z), "minecraft:quartz_pillar")
            self.set((x, y + 9, z), "minecraft:chiseled_quartz_block")
    self.fill((x1 - 1, y + 10, z1 - 1), (x2 + 1, y + 10, z2 + 1), f"{wood}_planks")
    self.gable_roof(cx, cz, w // 2 + 1, d // 2 + 1, y + 11, f"{wood}_stairs")
    for x in range(x1 + 3, x2 - 1, 5):
        self.fill((x, y + 1, cz), (x + 2, y + 1, cz), "minecraft:oak_slab")
        self.set((x, y + 2, cz), "minecraft:barrel")
        self.set((x + 2, y + 2, cz), "minecraft:cartography_table")
        self.set((x + 1, y + 3, cz), "minecraft:lantern")
    self.sign((cx, y + 4, z2 + 1), ["РЫНОК"])


def watermill(self, cx, cz, y):
    """Водяная мельница: колесо из досок, жёлоб, дом мельника."""
    self.fill((cx - 6, y, cz - 5), (cx + 6, y, cz + 5), "minecraft:cobblestone")
    self.fill((cx - 5, y + 1, cz - 4), (cx + 5, y + 5, cz + 4), "minecraft:spruce_planks", "hollow")
    self.gable_roof(cx, cz, 6, 5, y + 6, "minecraft:spruce_stairs")
    self.fill((cx - 1, y + 1, cz + 4), (cx + 1, y + 3, cz + 4), "minecraft:air")
    self.set((cx, y + 4, cz + 5), "minecraft:lantern")
    # колесо
    wx = cx + 7
    for dz in range(-4, 5):
        for dy in range(-4, 5):
            if abs(dz) == 4 or abs(dy) == 4 or (abs(dz) + abs(dy)) == 4:
                self.set((wx, y + 4 + dy, cz + dz), "minecraft:oak_planks")
    self.set((wx, y + 4, cz), "minecraft:oak_log")
    for dz in (-4, 0, 4):
        self.set((wx + 1, y + 4, cz + dz), "minecraft:oak_fence")
    self.fill((wx - 1, y + 8, cz - 1), (wx, y + 8, cz + 1), "minecraft:oak_planks")
    self.set((wx + 6, y + 4, cz), "minecraft:oak_log")


def watchtower(self, cx, cz, y, h=16, wall="minecraft:oak_log", roof="minecraft:spruce_stairs"):
    """Деревянная сторожевая вышка."""
    self.fill((cx - 2, y, cz - 2), (cx + 2, y + 2, cz + 2), "minecraft:cobblestone")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        self.fill((cx + dx, y, cz + dz), (cx + dx, y + h, cz + dz), wall)
    self.fill((cx - 2, y + h, cz - 2), (cx + 2, y + h, cz + 2), "minecraft:oak_planks")
    self.fill((cx - 2, y + h + 1, cz - 2), (cx + 2, y + h + 1, cz + 2), "minecraft:oak_fence")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        self.fill((cx + dx, y + h + 1, cz + dz), (cx + dx, y + h + 3, cz + dz), wall)
    self.hip_roof(cx, cz, 3, 3, y + h + 4, roof, cap="minecraft:dark_oak_slab")
    self.set((cx, y + h + 2, cz), "minecraft:lantern")
    self.fill((cx, y, cz + 2), (cx, y + 2, cz + 2), "minecraft:air")
    self.fill((cx, y + 1, cz + 1), (cx, y + h - 1, cz + 1), "minecraft:ladder[facing=south]")


def catapult(self, x, y, z):
    """Осадная катапульта (декор)."""
    self.fill((x - 2, y, z - 1), (x + 2, y, z + 1), "minecraft:oak_planks")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        self.set((x + dx, y + 1, z + dz), "minecraft:oak_log")
    self.fill((x - 1, y + 1, z), (x + 1, y + 1, z), "minecraft:oak_log")
    self.fill((x, y + 2, z), (x, y + 4, z - 3), "minecraft:oak_log")
    self.set((x, y + 5, z - 4), "minecraft:cobblestone")
    self.set((x, y + 6, z - 4), "minecraft:cobblestone")
    self.fill((x - 2, y + 2, z + 1), (x + 2, y + 2, z + 1), "minecraft:iron_bars")
    self.set((x + 2, y + 2, z), "minecraft:barrel")


def siege_tower(self, x, y, z):
    """Штурмовая башня на колёсах."""
    self.fill((x - 3, y, z - 3), (x + 3, y + 12, z + 3), "minecraft:spruce_planks", "hollow")
    for (dx, dz) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        self.fill((x + dx, y, z + dz), (x + dx, y + 13, z + dz), "minecraft:dark_oak_log")
    self.fill((x - 4, y + 13, z - 4), (x + 4, y + 13, z + 4), "minecraft:spruce_planks")
    self.fill((x - 4, y + 14, z - 4), (x + 4, y + 14, z + 4), "minecraft:oak_fence")
    self.fill((x - 4, y + 1, z + 4), (x + 4, y + 2, z + 4), "minecraft:oak_fence")
    for dx in (-3, 3):
        self.set((x + dx, y, z + 4), "minecraft:oak_log")
    self.fill((x, y + 1, z + 3), (x, y + 12, z + 3), "minecraft:ladder[facing=south]")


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


def orchard(self, x1, z1, x2, z2, y, step=6, log="minecraft:oak_log", leaves="minecraft:oak_leaves"):
    """Фруктовый сад — сетка деревьев за оградой."""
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
    """Верёвка с бельём между столбами."""
    self.fill((x, y, z), (x, y + 2, z), "minecraft:oak_fence")
    self.fill((x + length, y, z), (x + length, y + 2, z), "minecraft:oak_fence")
    self.fill((x, y + 3, z), (x + length, y + 3, z), "minecraft:oak_fence")
    for i in range(1, length):
        if i % 2:
            self.set((x + i, y + 2, z), "minecraft:white_wool")
        else:
            self.set((x + i, y + 1, z), "minecraft:red_wool")


def milestone(self, x, y, z, lines):
    """Верстовой столб у дороги."""
    self.set((x, y - 1, z), "minecraft:stone_bricks")
    self.sign_post(x, y, z, lines, wood="spruce", base="minecraft:stone_bricks")


def wagon(self, x, y, z):
    """Телега с сеном."""
    self.fill((x - 2, y, z), (x + 2, y, z + 1), "minecraft:oak_planks")
    self.fill((x - 2, y + 1, z), (x + 2, y + 1, z + 1), "minecraft:hay_block")
    self.set((x - 2, y, z - 1), "minecraft:oak_fence")
    self.set((x + 2, y, z - 1), "minecraft:oak_fence")
    self.set((x, y + 2, z), "minecraft:lantern")


def garden(self, x1, z1, x2, z2, y, wall="minecraft:oak_leaves"):
    """Садовый партер: живая изгородь, крестовые дорожки, четыре клумбы, фонарь."""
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


HELPERS = [pond, gable_roof_z, thatch_roof, garden, cathedral, warehouse, market_hall, watermill, watchtower,
           catapult, siege_tower, field, orchard, rock, laundry, milestone, wagon]


def east_farm():
    """Ферма у восточной дороги: дом, амбар, поля, пасека."""
    f = Fn("east_farm")
    Y = GROUND
    y = Y + 1

    f.fill((104, Y, 60), (132, Y, 86), "minecraft:grass_path")
    f.fill((104, Y, 60), (132, Y, 61), "minecraft:coarse_dirt")
    f.house2(112, 70, 13, 11, y, wall="minecraft:white_terracotta",
             roof="minecraft:dark_oak_stairs", awning="minecraft:green_wool")
    f.sign_post(119, y, 76, ["ФЕРМА", "ТИЛЬДА"])
    f.warehouse(126, 82, y, w=12, d=9, wall="minecraft:spruce_planks")
    f.field(96, 66, 106, 84, y)
    f.field(96, 88, 108, 100, y, "minecraft:potatoes[age=7]")
    f.field(118, 88, 130, 100, y, "minecraft:carrots[age=7]")
    for (tx, tz) in ((112, 94), (110, 102), (128, 102)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 5)
    for (bx, bz) in ((110, 66), (110, 68), (116, 66)):
        f.set((bx, y, bz), "minecraft:beehive")
    for (bx, bz) in ((108, 84), (116, 84)):
        f.set((bx, y, bz), "minecraft:hay_block")
        f.set((bx + 1, y, bz), "minecraft:hay_block")
    f.wagon(120, y, 64)
    f.lamp_post(104, 64, y, 3)
    f.milestone(101, y, 62, ["МАРЛОН", "3 мили"])
    f.garden(122, 62, 132, 70, Y)
    return f


def north_ridge():
    """Скалистая гряда к северу от столицы — естественная граница мира."""
    f = Fn("north_ridge")
    Y = GROUND
    for x in range(-118, 122, 4):
        h = 6 + int(5 * math.sin(x / 17.0) + 3 * math.sin(x / 6.0)) + random.randint(0, 3)
        h = max(4, h)
        for i in range(h):
            k = max(0, (h - i) // 2)
            j = random.randint(-1, 1)
            block = "minecraft:stone" if i < h - 3 else "minecraft:grass_block"
            if i < 2:
                block = "minecraft:mossy_cobblestone"
            f.fill((x - k + j, Y + 1 + i, -118 - k), (x + k, Y + 1 + i, -118 + k), block)
        if h > 8:
            f.set((x, Y + 2 + h, -118), "minecraft:stone")
    for x in range(-112, 116, 9):
        f.tree(x, Y + 1, -112, "minecraft:spruce_log", "minecraft:spruce_leaves", 7)
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  СТОЛИЦА: ЗАМОК  (плато -80..80 x, -100..36 z, верх y=6)
# ═══════════════════════════════════════════════════════════════════════════
def castle_grounds():
    f = Fn("castle_grounds")
    Y = GROUND
    top = Y + 2                      # 6 — уровень плато

    # ── плато ─────────────────────────────────────────────────────────────
    f.fill((-80, Y, -100), (80, top, 36), "minecraft:stone_bricks")
    f.ring(-81, -101, 81, 37, top, CASTLE_TRIM, 2)
    # подпорная стена южного края
    f.fill((-80, Y, 36), (80, Y + 1, 36), CASTLE_TRIM)

    # ── ров ───────────────────────────────────────────────────────────────
    f.fill((-70, Y, 24), (70, Y, 30), "minecraft:water[level=0]")
    f.fill((-70, top, 24), (70, top, 30), "minecraft:air")
    f.fill((-71, top, 23), (71, top, 23), CASTLE_TRIM)
    f.fill((-71, top, 31), (71, top, 31), CASTLE_TRIM)
    f.fill((-71, Y, 23), (71, Y, 23), "minecraft:stone_bricks")
    f.fill((-71, Y, 31), (71, Y, 31), "minecraft:stone_bricks")
    for x in range(-70, 71, 10):
        f.set((x, Y - 1, 27), "minecraft:seagrass")

    # ── мост через ров ────────────────────────────────────────────────────
    f.fill((-7, top, 22), (7, top, 33), "minecraft:stone_bricks")
    f.fill((-8, top + 1, 22), (-8, top + 1, 33), "minecraft:stone_brick_wall")
    f.fill((8, top + 1, 22), (8, top + 1, 33), "minecraft:stone_brick_wall")
    for z in (23, 27, 31):
        f.set((-8, top + 2, z), "minecraft:lantern")
        f.set((8, top + 2, z), "minecraft:lantern")
    for x in (-6, 6):
        f.fill((x, Y, 25), (x, top - 1, 29), "minecraft:stone_bricks")

    # ── лестница с плато в город ──────────────────────────────────────────
    f.fill((-9, top, 34), (9, top, 34), "minecraft:stone_bricks")
    f.fill((-9, top - 1, 35), (9, top - 1, 35),
           "minecraft:stone_brick_stairs[facing=south,half=bottom,shape=straight]")
    f.fill((-9, top - 2, 36), (9, top - 2, 36),
           "minecraft:stone_brick_stairs[facing=south,half=bottom,shape=straight]")
    f.fill((-9, Y, 37), (9, Y, 39), "minecraft:stone_bricks")
    f.fill((-11, Y, 33), (-10, Y + 3, 38), "minecraft:stone_brick_wall")
    f.fill((10, Y, 33), (11, Y + 3, 38), "minecraft:stone_brick_wall")
    f.set((-11, Y + 4, 33), "minecraft:lantern")
    f.set((11, Y + 4, 33), "minecraft:lantern")

    # ── газон двора, аллеи ────────────────────────────────────────────────
    f.fill((-66, top, -85), (66, top, 21), "minecraft:grass_block")
    f.fill((-4, top, 2), (4, top, 21), "minecraft:andesite")
    f.fill((-4, top, -34), (4, top, -2), "minecraft:andesite")
    f.fill((-62, top, -6), (-5, top, -4), "minecraft:andesite")
    f.fill((5, top, -6), (62, top, -4), "minecraft:andesite")
    f.ring(-67, -86, 67, 22, top, "minecraft:andesite", 1)

    # газон по краю плато снаружи стен
    f.fill((-80, top, -100), (-68, top, 34), "minecraft:grass_block")
    f.fill((68, top, -100), (80, top, 34), "minecraft:grass_block")
    f.fill((-67, top, -100), (67, top, -88), "minecraft:grass_block")
    for x in range(-76, 77, 12):
        f.tree(x, top + 1, -95, "minecraft:spruce_log", "minecraft:spruce_leaves", 7)
    for z in range(-80, 30, 14):
        f.tree(-75, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 6)
        f.tree(75, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    return f


def castle_walls():
    f = Fn("castle_walls")
    Y = GROUND
    top = Y + 2
    x1, x2, z1, z2 = -66, 66, -86, 20
    h = 16

    for seg in ((x1, z1, x2, z1 + 2), (x1, z2 - 2, x2, z2),
                (x1, z1, x1 + 2, z2), (x2 - 2, z1, x2, z2)):
        f.fill((seg[0], top + 1, seg[1]), (seg[2], top + h, seg[3]), CASTLE_WALL)
    f.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, top + h + 1, CASTLE_TRIM, 2)
    for x in range(x1, x2 + 1, 2):
        f.set((x, top + h + 2, z1), CASTLE_WALL)
        f.set((x, top + h + 2, z2), CASTLE_WALL)
    for z in range(z1, z2 + 1, 2):
        f.set((x1, top + h + 2, z), CASTLE_WALL)
        f.set((x2, top + h + 2, z), CASTLE_WALL)
    for x in range(x1 + 8, x2 - 6, 12):
        for y in (top + 5, top + 10):
            f.set((x, y, z2), "minecraft:black_stained_glass_pane")
            f.set((x, y, z1), "minecraft:black_stained_glass_pane")
    for z in range(z1 + 8, z2 - 6, 12):
        f.set((x1, top + 5, z), "minecraft:black_stained_glass_pane")
        f.set((x2, top + 5, z), "minecraft:black_stained_glass_pane")

    # ── ворота ────────────────────────────────────────────────────────────
    f.fill((-7, top + 1, z2 - 3), (7, top + 9, z2), "minecraft:air")
    for i in range(3):
        f.fill((-7 + i, top + 10 + i, z2 - 3), (7 - i, top + 10 + i, z2), CASTLE_WALL)
    f.fill((-8, top + 1, z2), (-8, top + 10, z2), CASTLE_TRIM)
    f.fill((8, top + 1, z2), (8, top + 10, z2), CASTLE_TRIM)
    f.fill((-6, top + 7, z2 - 1), (6, top + 7, z2 - 1), "minecraft:iron_bars")
    f.fill((-6, top + 3, z2 - 1), (6, top + 3, z2 - 1), "minecraft:iron_bars")
    f.fill((-7, top + 11, z2 - 3), (7, top + 11, z2), "minecraft:chiseled_stone_bricks")
    f.guard_stand(-5, top + 1, z2 - 2, 180)
    f.guard_stand(5, top + 1, z2 - 2, 180)
    f.banner(-9, top + 1, z2 + 1, "red")
    f.banner(9, top + 1, z2 + 1, "red")

    # ── башни ─────────────────────────────────────────────────────────────
    for (tx, tz) in ((-62, -82), (62, -82), (-62, 16), (62, 16)):
        f.round_tower(tx, tz, 6, top + 1, 22)
        f.banner(tx, top + 25, tz + 7, "red")
    for (tx, tz) in ((-12, 18), (12, 18)):
        f.round_tower(tx, tz, 4, top + 1, 18, cone="minecraft:bricks",
                      cap="minecraft:lantern")
    return f


def castle_keep():
    f = Fn("castle_keep")
    Y = GROUND
    top = Y + 2
    KX1, KZ1, KX2, KZ2 = -26, -46, 26, 2

    f.fill((KX1, top + 1, KZ1), (KX2, top + 32, KZ2), CASTLE_WALL, "hollow")
    f.fill((KX1, top + 32, KZ1), (KX2, top + 32, KZ2), "minecraft:air")
    f.fill((KX1 - 1, top + 1, KZ1 - 1), (KX2 + 1, top + 1, KZ2 + 1), CASTLE_TRIM)
    for y in range(top + 9, top + 31, 8):
        f.ring(KX1 - 1, KZ1 - 1, KX2 + 1, KZ2 + 1, y, "minecraft:chiseled_stone_bricks", 2)
    for z in range(KZ1 + 5, KZ2 - 2, 8):
        for x in (KX1, KX2):
            f.fill((x, top + 2, z), (x, top + 20, z), CASTLE_TRIM)
    for (bx, bz) in ((KX1, KZ1), (KX2, KZ1), (KX1, KZ2), (KX2, KZ2)):
        f.fill((bx, top + 1, bz), (bx, top + 34, bz), CASTLE_TRIM)

    # вход
    f.fill((-4, top + 1, KZ2), (4, top + 8, KZ2), "minecraft:air")
    for i in range(2):
        f.fill((-4 + i, top + 9 + i, KZ2), (4 - i, top + 9 + i, KZ2), CASTLE_WALL)
    f.fill((-5, top + 1, KZ2), (-5, top + 9, KZ2), "minecraft:chiseled_quartz_block")
    f.fill((5, top + 1, KZ2), (5, top + 9, KZ2), "minecraft:chiseled_quartz_block")
    f.fill((-5, top, 3), (5, top, 6), "minecraft:quartz_block")
    f.set((-3, top + 9, KZ2 + 1), "minecraft:lantern")
    f.set((3, top + 9, KZ2 + 1), "minecraft:lantern")
    f.sign((6, top + 1, KZ2 + 1), ["ТРОННЫЙ ЗАЛ"])

    # витражи
    for (wx, wz) in ((KX1, -38), (KX2, -38), (KX1, -26), (KX2, -26), (KX1, -14), (KX2, -14)):
        f.fill((wx, top + 12, wz - 1), (wx, top + 20, wz + 1), "minecraft:light_blue_stained_glass")
        f.fill((wx, top + 13, wz), (wx, top + 19, wz), "minecraft:white_stained_glass")
        f.set((wx, top + 21, wz), "minecraft:purple_stained_glass")
        f.set((wx, top + 11, wz), "minecraft:purple_stained_glass")
    # «роза» на южном фасаде
    for (dy, half, block) in ((18, 4, "minecraft:purple_stained_glass"),
                              (19, 3, "minecraft:magenta_stained_glass"),
                              (20, 4, "minecraft:purple_stained_glass"),
                              (21, 3, "minecraft:magenta_stained_glass"),
                              (22, 2, "minecraft:purple_stained_glass")):
        f.fill((-half, top + dy, KZ2), (half, top + dy, KZ2), block)

    # скаты-крыша: 10 поясов, затем каменная терраса с беседкой
    f.ring(KX1 - 1, KZ1 - 1, KX2 + 1, KZ2 + 1, top + 32, CASTLE_TRIM, 2)
    cz0 = (KZ1 + KZ2) // 2
    for i in range(18):
        yy = top + 33 + i
        kx, kz = 26 - i, 24 - i
        f.fill((-kx, yy, cz0 - kz), (kx, yy, cz0 - kz), f"{CASTLE_ROOF}_stairs[facing=south]")
        f.fill((-kx, yy, cz0 + kz), (kx, yy, cz0 + kz), f"{CASTLE_ROOF}_stairs[facing=north]")
        f.fill((-kx, yy, cz0 - kz + 1), (-kx, yy, cz0 + kz - 1), f"{CASTLE_ROOF}_stairs[facing=east]")
        f.fill((kx, yy, cz0 - kz + 1), (kx, yy, cz0 + kz - 1), f"{CASTLE_ROOF}_stairs[facing=west]")
    # терраса-смотровая площадка
    f.fill((-9, top + 51, cz0 - 8), (9, top + 51, cz0 + 8), "minecraft:polished_andesite")
    f.ring(-10, cz0 - 9, 10, cz0 + 9, top + 52, CASTLE_WALL, 1)
    for (dx, dz) in ((-9, -8), (9, -8), (-9, 8), (9, 8)):
        f.fill((dx, top + 53, cz0 + dz), (dx, top + 54, cz0 + dz), "minecraft:stone_bricks")
        f.set((dx, top + 55, cz0 + dz), "minecraft:lantern")
    # беседка-фонарь
    f.fill((-4, top + 52, cz0 - 4), (4, top + 58, cz0 + 4), "minecraft:stone_bricks", "hollow")
    for (dx, dz) in ((0, 4), (0, -4), (4, 0), (-4, 0)):
        f.fill((dx, top + 54, cz0 + dz), (dx, top + 56, cz0 + dz), "minecraft:glass")
    f.fill((-4, top + 59, cz0 - 4), (4, top + 59, cz0 + 4), "minecraft:chiseled_stone_bricks")
    f.hip_roof(0, cz0, 5, 5, top + 60, CASTLE_ROOF)
    f.fill((0, top + 65, cz0), (0, top + 68, cz0), "minecraft:gold_block")
    f.set((0, top + 69, cz0), "minecraft:end_rod")
    f.fill((-4, top + 53, cz0 - 4), (4, top + 53, cz0 + 4), "minecraft:lava[level=0]")
    # люкарны на скатах
    for (dx, dz) in ((10, -18), (-10, -18), (0, -6)):
        f.fill((dx - 1, top + 34, cz0 + dz), (dx + 1, top + 36, cz0 + dz), CASTLE_WALL)
        f.set((dx, top + 35, cz0 + dz + 1), "minecraft:lantern")
    # малые башенки по углам
    for (dx, dz) in ((25, -45), (-25, -45), (25, 1), (-25, 1)):
        f.fill((dx, top + 33, dz), (dx, top + 38, dz), CASTLE_TRIM)
        f.hip_roof(dx, dz, 2, 2, top + 39, CASTLE_ROOF, cap="minecraft:torch")
    return f


def castle_hall():
    f = Fn("castle_hall")
    Y = GROUND
    top = Y + 2

    f.fill((-24, top + 1, -44), (24, top + 1, 0), "minecraft:polished_diorite")
    f.fill((-4, top + 2, -40), (4, top + 2, -2), "minecraft:red_carpet")

    for cz in range(-40, -3, 6):
        for cx in (-18, 18):
            f.fill((cx, top + 2, cz), (cx, top + 30, cz), "minecraft:quartz_pillar")
            f.set((cx, top + 30, cz), "minecraft:chiseled_quartz_block")
            f.set((cx, top + 1, cz), "minecraft:chiseled_quartz_block")
            f.set((cx, top + 31, cz), "minecraft:lantern")

    # постамент и трон
    for i in range(4):
        f.fill((-7 + i, top + 2 + i, -44 + i), (7 - i, top + 2 + i, -40 + i), "minecraft:quartz_block")
    f.fill((-5, top + 6, -42), (5, top + 6, -38), "minecraft:red_carpet")
    f.fill((-3, top + 6, -41), (3, top + 6, -39), "minecraft:gold_block")
    f.fill((0, top + 6, -44), (0, top + 14, -44), "minecraft:dark_oak_planks")
    f.set((0, top + 15, -44), GOLD)
    f.set((-1, top + 7, -43), "minecraft:red_carpet")
    f.set((1, top + 7, -43), "minecraft:red_carpet")
    f.set((-6, top + 7, -40), "minecraft:lantern")
    f.set((6, top + 7, -40), "minecraft:lantern")

    for cz in (-34, -24, -14, -6):
        f.chandelier(0, top + 30, cz, 3)
        f.set((-23, top + 10, cz), "minecraft:red_wall_banner[facing=east]")
        f.set((23, top + 10, cz), "minecraft:red_wall_banner[facing=west]")
        f.set((-23, top + 18, cz), "minecraft:red_wall_banner[facing=east]")
        f.set((23, top + 18, cz), "minecraft:red_wall_banner[facing=west]")

    for x in range(-20, -6, 3):
        f.fill((x, top + 2, -45), (x + 1, top + 5, -45), "minecraft:bookshelf")
    for x in range(6, 21, 3):
        f.fill((x, top + 2, -46), (x + 1, top + 5, -46), "minecraft:bookshelf")
    f.set((-12, top + 2, -42), "minecraft:lectern[has_book=true]")
    f.set((12, top + 2, -42), "minecraft:brewing_stand")

    for (bx, bz) in ((-10, -6), (10, -6)):
        f.set((bx, top + 2, bz), "minecraft:polished_andesite")
        f.set((bx, top + 3, bz), "minecraft:campfire[lit=true]")
    f.guard_stand(-6, top + 2, -1, 180)
    f.guard_stand(6, top + 2, -1, 180)
    f.guard_stand(-6, top + 2, -41, 0)
    f.guard_stand(6, top + 2, -41, 0)

    # покои принцессы (западная часть донжона)
    f.fill((-22, top + 2, -22), (-8, top + 2, -8), "minecraft:dark_oak_planks")
    for x in (-21, -19, -17):
        f.set((x, top + 2, -13), "minecraft:red_bed[facing=south,part=foot]")
        f.set((x, top + 2, -12), "minecraft:red_bed[facing=south,part=head]")
    f.set((-10, top + 2, -10), "minecraft:chest[facing=south]")
    f.set((-9, top + 2, -10), "minecraft:barrel")
    f.set((-12, top + 2, -20), "minecraft:lantern")
    f.set((-14, top + 2, -16), "minecraft:flower_pot")
    f.sign((-22, top + 2, -8), ["ПОКОИ", "ПРИНЦЕССЫ"])
    return f


def castle_wings():
    f = Fn("castle_wings")
    Y = GROUND
    top = Y + 2
    y = top + 1

    # ── собор в северо-западном углу двора ────────────────────────────────
    f.cathedral(-50, -70, y, w=18, d=24, h=20)
    f.sign_post(-50, y, -54, ["СОБОР", "СВЕТА"])
    for z in range(-80, -56, 6):
        f.lamp_post(-38, z, y, 3)

    # ── казармы (северо-восток) ───────────────────────────────────────────
    f.fill((36, top, -80), (64, top, -54), "minecraft:stone_bricks")
    f.fill((36, y, -80), (64, y + 7, -54), "minecraft:stone_bricks", "hollow")
    f.ring(35, -81, 65, -53, y + 8, CASTLE_TRIM, 2)
    f.gable_roof(50, -67, 15, 14, y + 9, "minecraft:dark_oak_stairs")
    f.fill((46, y, -54), (54, y + 4, -54), "minecraft:air")
    for x in (40, 60):
        f.set((x, y + 4, -53), "minecraft:lantern")
        f.banner(x, y + 4, -52, "red")
    for x in range(39, 62, 4):
        f.set((x, y, -77), "minecraft:red_bed[facing=south,part=foot]")
        f.set((x, y, -76), "minecraft:red_bed[facing=south,part=head]")
    for x in range(39, 62, 6):
        f.set((x, y, -58), "minecraft:smithing_table")
        f.set((x + 1, y, -58), "minecraft:barrel")
    f.guard_stand(45, y, -56, 0)
    f.guard_stand(55, y, -56, 0)

    # ── конюшня (восток) ──────────────────────────────────────────────────
    f.fill((36, top, -40), (64, top, -14), "minecraft:coarse_dirt")
    for (sx, sz) in ((37, -39), (63, -39), (37, -15), (63, -15), (50, -39), (50, -15)):
        f.fill((sx, y, sz), (sx, y + 6, sz), "minecraft:oak_log")
    f.fill((36, y + 7, -40), (64, y + 7, -14), "minecraft:hay_block")
    f.fill((36, y, -15), (64, y + 4, -15), "minecraft:oak_fence")
    for x in range(38, 63, 4):
        f.set((x, y, -36), "minecraft:hay_block")
        f.set((x, y, -24), "minecraft:barrel")
    f.fill((44, y, -32), (48, y, -31), "minecraft:oak_planks")
    f.fill((44, y + 1, -32), (48, y + 1, -31), "minecraft:hay_block")
    f.set((50, y + 8, -27), "minecraft:lantern")
    f.sign_post(60, y, -17, ["КОНЮШНЯ"])

    # ── кузница (запад) ───────────────────────────────────────────────────
    f.fill((-64, top, -40), (-44, top, -14), "minecraft:cobblestone")
    f.fill((-64, y, -40), (-44, y + 6, -14), "minecraft:stone_bricks", "hollow")
    f.ring(-65, -41, -43, -13, y + 7, CASTLE_TRIM, 2)
    f.gable_roof(-54, -27, 11, 13, y + 8, "minecraft:dark_prismarine_stairs")
    f.fill((-56, y, -14), (-52, y + 4, -14), "minecraft:air")
    for x in (-60, -48):
        f.set((x, y, -34), "minecraft:furnace[facing=south]")
        f.set((x + 1, y, -34), "minecraft:blast_furnace[facing=south]")
        f.set((x, y, -30), "minecraft:anvil[facing=south]")
    f.fill((-62, Y, -38), (-60, Y, -36), "minecraft:lava[level=0]")
    f.set((-58, y, -24), "minecraft:grindstone[face=floor,facing=south]")
    f.set((-54, y + 7, -36), "minecraft:campfire[lit=true]")
    f.sign_post(-62, y, -16, ["КУЗНИЦА"])

    # ── парадный двор перед донжоном ──────────────────────────────────────
    f.fill((-66, top, 2), (66, top, 20), "minecraft:grass_block")
    f.fill((-4, top, 2), (4, top, 20), "minecraft:andesite")
    # фонтан (сдвинут с главной оси, чтобы проход к воротам был свободен)
    for fx in (-16, 16):
        f.fill((fx - 3, top, 9), (fx + 3, top, 15), "minecraft:stone_bricks")
        f.fill((fx - 2, top, 10), (fx + 2, top, 14), "minecraft:water[level=0]")
        f.ring(fx - 3, 9, fx + 3, 15, top + 1, "minecraft:stone_brick_wall", 1)
        f.fill((fx, top + 1, 12), (fx, top + 4, 12), "minecraft:chiseled_stone_bricks")
        f.set((fx, top + 5, 12), GOLD)
    # партеры
    for (px1, px2) in ((-34, -10), (10, 34)):
        f.hedge(px1, 4, px2, 4, top + 1)
        f.hedge(px1, 18, px2, 18, top + 1)
        f.hedge(px1, 4, px1, 18, top + 1)
        f.hedge(px2, 4, px2, 18, top + 1)
        f.flowerbed(px1 + 2, 7, px2 - 2, 10, top + 1)
        f.flowerbed(px1 + 2, 13, px2 - 2, 16, top + 1)
        f.statue(px1 + 3 if px1 < 0 else px2 - 3, top, 6)
        f.lamp_post(px1 + 3 if px1 < 0 else px2 - 3, 16, top + 1, 3)
    for x in (-44, 44):
        f.tree(x, top + 1, 6, "minecraft:oak_log", "minecraft:oak_leaves", 6)
        f.tree(x, top + 1, 16, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    for x in range(-60, 61, 20):
        if x:
            f.lamp_post(x, 19, top + 1, 3)
    f.wagon(26, top + 1, 17)
    for (bx, bz) in ((-30, 18), (-27, 18), (27, 18), (30, 18)):
        f.set((bx, top + 1, bz), "minecraft:barrel")
    for (bx, bz) in ((-24, 3), (24, 3)):
        f.set((bx, top + 1, bz), "minecraft:chest[facing=south]")
    f.milestone(-9, top + 1, 21, ["ЛЮЦИФЕНИЯ"])

    # ── парадный плац между собором и казармами ───────────────────────────
    f.fill((-32, top, -84), (32, top, -52), "minecraft:polished_andesite")
    f.ring(-32, -84, 32, -52, top, "minecraft:andesite", 1)
    for x in (-28, -14, 14, 28):
        f.fill((x, y, -84), (x, y + 8, -84), "minecraft:spruce_fence")
        f.set((x, y + 9, -84), "minecraft:red_banner")
    f.fill((-5, top, -72), (5, top, -62), "minecraft:stone_bricks")
    f.fill((-4, top, -71), (4, top, -63), "minecraft:water[level=0]")
    f.ring(-5, -72, 5, -62, top + 1, "minecraft:stone_brick_wall", 1)
    f.fill((0, top + 1, -67), (0, top + 5, -67), "minecraft:chiseled_stone_bricks")
    f.set((0, top + 6, -67), GOLD)
    f.statue(0, top, -80, block="minecraft:quartz_block", accent=GOLD)
    f.fill((-10, top, -84), (10, top, -82), "minecraft:andesite")
    for (px, pz) in ((-18, -78), (18, -78), (-18, -58), (18, -58)):
        f.fill((px - 2, top, pz - 2), (px + 2, top, pz + 2), "minecraft:grass_block")
        f.ring(px - 2, pz - 2, px + 2, pz + 2, top + 1, "minecraft:oak_leaves", 1)
        f.set((px, top + 1, pz), "minecraft:oak_fence")
        f.set((px, top + 2, pz), "minecraft:lantern")
    for x in (-20, 20):
        f.lamp_post(x, -56, y, 3)
    f.guard_stand(-4, y, -70, 0)
    f.guard_stand(4, y, -70, 0)

    # ── сады в свободных полосах двора ────────────────────────────────────
    f.garden(-64, -12, -30, 0, top)
    f.garden(30, -12, 64, 0, top)
    f.garden(-42, -46, -30, -16, top)
    # живые изгороди и деревья вдоль внутренних стен
    for z in range(-78, -50, 8):
        f.tree(-34, top + 1, z, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    for z in range(-76, -56, 8):
        f.tree(32, top + 1, z, "minecraft:birch_log", "minecraft:birch_leaves", 6)
    for x in (-24, -16, 16, 24):
        f.tree(x, top + 1, -50, "minecraft:oak_log", "minecraft:oak_leaves", 5)
    for z in range(-84, -50, 6):
        f.flowerbed(2, z, 6, z + 2, top + 1)
        f.flowerbed(-6, z, -2, z + 2, top + 1)
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  СТОЛИЦА: ГОРОД  (стены -90..90 x, 40..140 z)
# ═══════════════════════════════════════════════════════════════════════════
def city_walls():
    f = Fn("city_walls")
    Y = GROUND
    x1, x2, z1, z2 = -90, 90, 40, 140
    h = 10

    for seg in ((x1, z1, x2, z1 + 2), (x1, z2 - 2, x2, z2),
                (x1, z1, x1 + 2, z2), (x2 - 2, z1, x2, z2)):
        f.fill((seg[0], Y, seg[1]), (seg[2], Y + h, seg[3]), "minecraft:cobblestone")
    f.ring(x1 - 1, z1 - 1, x2 + 1, z2 + 1, Y + h + 1, CASTLE_TRIM, 2)
    for x in range(x1, x2 + 1, 2):
        f.set((x, Y + h + 2, z1), "minecraft:mossy_cobblestone")
        f.set((x, Y + h + 2, z2), "minecraft:mossy_cobblestone")
    for z in range(z1, z2 + 1, 2):
        f.set((x1, Y + h + 2, z), "minecraft:mossy_cobblestone")
        f.set((x2, Y + h + 2, z), "minecraft:mossy_cobblestone")

    # ── четверо ворот с башнями ───────────────────────────────────────────
    for (gx, gz), side in (((0, z1), "north"), ((0, z2), "south"),
                           ((x1, 90), "west"), ((x2, 90), "east")):
        if side in ("north", "south"):
            f.fill((gx - 6, Y, gz - 2), (gx + 6, Y + 7, gz + 2), "minecraft:air")
            for i in range(2):
                f.fill((gx - 6 + i, Y + 8 + i, gz - 2), (gx + 6 - i, Y + 8 + i, gz + 2),
                       "minecraft:cobblestone")
            for tx in (gx - 9, gx + 9):
                f.round_tower(tx, gz, 3, Y, 13, wall="minecraft:cobblestone", band=CASTLE_TRIM,
                              cone="minecraft:bricks", cap="minecraft:lantern")
        else:
            f.fill((gx - 2, Y, gz - 6), (gx + 2, Y + 7, gz + 6), "minecraft:air")
            for i in range(2):
                f.fill((gx - 2, Y + 8 + i, gz - 6 + i), (gx + 2, Y + 8 + i, gz + 6 - i),
                       "minecraft:cobblestone")
            for tz in (gz - 9, gz + 9):
                f.round_tower(gx, tz, 3, Y, 13, wall="minecraft:cobblestone", band=CASTLE_TRIM,
                              cone="minecraft:bricks", cap="minecraft:lantern")
    for (tx, tz) in ((-87, 43), (87, 43), (-87, 137), (87, 137)):
        f.round_tower(tx, tz, 5, Y, 15, wall="minecraft:cobblestone", band=CASTLE_TRIM,
                      cone="minecraft:bricks", cap="minecraft:lantern")

    # ── улицы и площадь ───────────────────────────────────────────────────
    f.fill((-7, Y, 30), (7, Y, 146), "minecraft:stone_bricks")
    f.fill((-9, Y, 30), (-8, Y, 146), "minecraft:andesite")
    f.fill((8, Y, 30), (9, Y, 146), "minecraft:andesite")
    f.fill((-90, Y, 86), (90, Y, 94), "minecraft:stone_bricks")
    f.fill((-90, Y, 84), (90, Y, 85), "minecraft:andesite")
    f.fill((-90, Y, 95), (90, Y, 96), "minecraft:andesite")
    f.fill((-34, Y, 60), (34, Y, 92), "minecraft:polished_andesite")
    for i in range(-34, 35, 6):
        f.fill((i, Y, 60), (i, Y, 92), "minecraft:stone_bricks")
    f.fill((-34, Y, 76), (34, Y, 76), "minecraft:stone_bricks")

    # ── фонтан в центре площади ───────────────────────────────────────────
    f.fill((-7, Y, 69), (7, Y, 83), "minecraft:stone_bricks")
    f.fill((-5, Y, 71), (5, Y, 81), "minecraft:water[level=0]")
    f.ring(-6, 70, 6, 82, Y + 1, "minecraft:stone_brick_wall", 1)
    f.fill((0, Y + 1, 76), (0, Y + 6, 76), "minecraft:chiseled_stone_bricks")
    f.set((0, Y + 7, 76), GOLD)
    for (dx, dz) in ((0, 3), (0, -3), (3, 0), (-3, 0)):
        f.fill((dx, Y + 2, 76 + dz), (dx, Y + 3, 76 + dz), "minecraft:stone_brick_wall")
    for (bx, bz) in ((-12, 72), (12, 72), (-12, 80), (12, 80)):
        f.fill((bx - 2, Y + 1, bz), (bx + 2, Y + 1, bz), "minecraft:oak_slab")
        f.set((bx - 2, Y + 1, bz + 1), "minecraft:oak_fence")
        f.set((bx + 2, Y + 1, bz + 1), "minecraft:oak_fence")

    # ── ратуша с часами ───────────────────────────────────────────────────
    f.clock_tower(28, 58, Y, 26)
    f.sign_post(28, Y + 1, 62, ["РАТУША"])

    # ── фонари, знамёна, клумбы ───────────────────────────────────────────
    for z in range(34, 146, 10):
        f.lamp_post(-10, z, Y + 1, 3)
        f.lamp_post(10, z, Y + 1, 3)
    for x in range(-86, 87, 14):
        f.lamp_post(x, 88, Y + 1, 3)
        f.banner(x, Y + 1, 97, "red")
    for z in range(64, 88, 6):
        f.flowerbed(-36, z, -35, z + 2, Y + 1, )
        f.flowerbed(35, z, 36, z + 2, Y + 1)
    return f


def city_north():
    f = Fn("city_north")
    Y = GROUND
    y = Y + 1
    styles = [
        ("minecraft:oak_planks", "minecraft:oak_stairs", "minecraft:red_wool"),
        ("minecraft:white_terracotta", "minecraft:dark_oak_stairs", "minecraft:blue_wool"),
        ("minecraft:birch_planks", "minecraft:spruce_stairs", "minecraft:green_wool"),
        ("minecraft:cobblestone", "minecraft:brick_stairs", "minecraft:yellow_wool"),
        ("minecraft:stripped_oak_wood", "minecraft:dark_oak_stairs", "minecraft:cyan_wool"),
        ("minecraft:white_concrete", "minecraft:spruce_stairs", "minecraft:orange_wool"),
    ]
    i = 0
    for cz in (48, 62, 76):
        for cx in (-36, 36):
            wall, roof, awn = styles[i % len(styles)]
            f.house2(cx, cz, 12, 9, y, wall=wall, roof=roof,
                     awning=awn if i % 2 == 0 else None)
            i += 1
    for cz in (44, 64, 82):
        for cx in (-58, 58):
            wall, roof, _ = styles[i % len(styles)]
            f.house2(cx, cz, 11, 9, y, wall=wall, roof=roof)
            i += 1
    f.house2(-50, 44, 16, 12, y, wall="minecraft:stone_bricks",
             roof="minecraft:dark_prismarine_stairs", floors=2)
    f.sign_post(-44, y, 51, ["ГИЛЬДИЯ", "КУЗНЕЦОВ"])
    f.market_hall(56, 46, y, w=22, d=14)
    f.laundry(-30, y, 55, length=5)
    f.laundry(28, y, 68, length=5)
    return f


def city_plaza():
    f = Fn("city_plaza")
    Y = GROUND
    y = Y + 1
    colors = [("minecraft:red_wool", "minecraft:white_wool"),
              ("minecraft:blue_wool", "minecraft:white_wool"),
              ("minecraft:green_wool", "minecraft:yellow_wool"),
              ("minecraft:orange_wool", "minecraft:white_wool"),
              ("minecraft:cyan_wool", "minecraft:white_wool")]
    for i, (sx, sz) in enumerate([(-22, 64), (22, 64), (-22, 88), (22, 88), (-24, 76), (24, 76)]):
        a, b = colors[i % len(colors)]
        f.market_stall(sx, sz, y, a, b)
    for (tx, tz) in ((-31, 62), (31, 62), (-31, 90), (31, 90)):
        f.fill((tx - 1, Y, tz - 1), (tx + 1, Y, tz + 1), "minecraft:grass_block")
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 5)
    f.wagon(-14, y, 94)
    f.wagon(14, y, 94)
    for (bx, bz) in ((-30, 70), (30, 70), (-30, 82), (30, 82)):
        f.set((bx, y, bz), "minecraft:barrel")
        f.set((bx, y + 1, bz), "minecraft:barrel")
    f.sign_post(-24, y, 60, ["РЫНОК"])
    f.milestone(0, y, 98, ["ЛЮЦИФЕНИЯ", "центр"])
    f.guard_stand(-7, y, 96, 0)
    f.guard_stand(7, y, 96, 0)
    return f


def city_south():
    f = Fn("city_south")
    Y = GROUND
    y = Y + 1

    # ── городской собор ───────────────────────────────────────────────────
    f.cathedral(0, 120, y, w=20, d=30, h=22, glass="minecraft:light_blue_stained_glass")
    f.sign_post(12, y, 134, ["СОБОР", "ЛЮЦИФЕНИИ"])
    f.fill((-18, Y, 100), (18, Y, 105), "minecraft:polished_andesite")
    f.ring(-18, 100, 18, 105, Y, "minecraft:andesite", 1)
    for x in range(-16, 17, 4):
        f.lamp_post(x, 101, y, 3)

    # ── парк ──────────────────────────────────────────────────────────────
    f.fill((-80, Y, 105), (-42, Y, 136), "minecraft:grass_block")
    f.fill((-66, Y - 1, 112), (-50, Y - 1, 130), "minecraft:sand")
    f.fill((-64, Y - 1, 114), (-52, Y - 1, 128), "minecraft:water[level=0]")
    f.fill((-66, Y, 112), (-66, Y, 130), "minecraft:oak_fence")
    f.fill((-50, Y, 112), (-50, Y, 130), "minecraft:oak_fence")
    f.bridge(-70, 120, -46, 122, y, "minecraft:oak_planks", "minecraft:oak_fence")
    for (tx, tz) in ((-75, 110), (-68, 132), (-46, 108), (-44, 130)):
        f.tree(tx, y, tz, "minecraft:oak_log", "minecraft:oak_leaves", 6)
    for (bx, bz) in ((-58, 108), (-58, 133)):
        f.fill((bx - 2, y, bz), (bx + 2, y, bz), "minecraft:oak_slab")
        f.set((bx - 2, y + 1, bz + 1), "minecraft:oak_fence")
        f.set((bx + 2, y + 1, bz + 1), "minecraft:oak_fence")
    f.lamp_post(-70, 116, y, 3)
    f.lamp_post(-44, 116, y, 3)
    f.sign_post(-72, y, 104, ["ПАРК"])

    # ── казармы городской стражи ──────────────────────────────────────────
    f.fill((44, Y, 106), (78, Y, 136), "minecraft:polished_andesite")
    f.fill((44, y, 106), (78, y + 7, 136), "minecraft:stone_bricks", "hollow")
    f.ring(43, 105, 79, 137, y + 8, CASTLE_TRIM, 2)
    f.gable_roof(61, 121, 18, 16, y + 9, "minecraft:dark_oak_stairs")
    f.fill((56, y, 136), (66, y + 4, 136), "minecraft:air")
    for x in (48, 74):
        f.banner(x, y + 4, 137, "red")
    for x in range(47, 76, 5):
        f.set((x, y, 110), "minecraft:red_bed[facing=south,part=foot]")
        f.set((x, y, 111), "minecraft:red_bed[facing=south,part=head]")
    f.guard_stand(52, y, 134, 0)
    f.guard_stand(70, y, 134, 0)
    for x in range(46, 77, 6):
        f.set((x, y, 132), "minecraft:target")

    # ── дома южного квартала ──────────────────────────────────────────────
    i = 0
    styles = [("minecraft:oak_planks", "minecraft:oak_stairs"),
              ("minecraft:white_concrete", "minecraft:spruce_stairs"),
              ("minecraft:cobblestone", "minecraft:brick_stairs"),
              ("minecraft:birch_planks", "minecraft:dark_oak_stairs")]
    for cz in (104, 118, 132):
        for cx in (-32, 32):
            wall, roof = styles[i % len(styles)]
            f.house2(cx, cz, 11, 9, y, wall=wall, roof=roof)
            i += 1
    f.laundry(-24, y, 112, length=5)
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ЭЛЬФЕГОРТ  (деревня 322, 40;  река x=380)
# ═══════════════════════════════════════════════════════════════════════════
def elph_forest():
    f = Fn("elph_forest")
    CX, CZ = 322, 40
    Y = GROUND + 1

    f.fill((90, GROUND, 88), (250, GROUND, 94), "minecraft:grass_path")
    f.fill((248, GROUND, 52), (252, GROUND, 94), "minecraft:grass_path")
    f.fill((248, GROUND, 55), (300, GROUND, 61), "minecraft:grass_path")
    for x in range(100, 300, 24):
        f.lamp_post(x, 84, GROUND + 1, 3)
        f.lamp_post(x, 98, GROUND + 1, 3)
        f.milestone(x + 10, Y, 96, ["ЭЛЬФЕГОРТ", f"{x} миль"])

    for _ in range(330):
        ang = random.uniform(0, math.tau)
        dist = random.uniform(55, 170)
        x = int(CX + math.cos(ang) * dist)
        z = int(CZ + math.sin(ang) * dist * 0.8)
        if abs(z - CZ) < 26 and abs(x - CX) < 70:
            continue
        if abs(z - 58) < 8 and x < CX:
            continue
        if abs(x - 250) < 6 and 50 < z < 96:
            continue
        if abs(x - 380) < 12:
            continue
        r = random.random()
        if r < 0.42:
            f.tree_big(x, Y, z, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves",
                       random.randint(7, 9))
        elif r < 0.75:
            f.tree(x, Y, z, "minecraft:oak_log", "minecraft:oak_leaves", random.randint(5, 7))
        else:
            f.spruce(x, Y, z, random.randint(8, 11))

    for _ in range(420):
        x = CX + random.randint(-95, 95)
        z = CZ + random.randint(-70, 70)
        f.set((x, Y, z), random.choice(
            ["minecraft:grass", "minecraft:tall_grass", "minecraft:fern", "minecraft:poppy",
             "minecraft:oxeye_daisy", "minecraft:cornflower", "minecraft:azure_bluet",
             "minecraft:lily_of_the_valley", "minecraft:brown_mushroom", "minecraft:red_mushroom"]))
    for _ in range(60):
        f.set((CX + random.randint(-90, 90), Y, CZ + random.randint(-60, 60)),
              "minecraft:sweet_berry_bush[age=3]")
    for _ in range(26):
        f.rock(CX + random.randint(-100, 100), Y, CZ + random.randint(-70, 70), random.randint(1, 3))
    return f


def elph_village():
    f = Fn("elph_village")
    CX, CZ = 322, 40
    Y = GROUND + 1
    G = GROUND

    f.fill((CX - 20, G, CZ - 20), (CX + 20, G, CZ + 20), "minecraft:grass_path")
    f.ring(CX - 20, CZ - 20, CX + 20, CZ + 20, G, "minecraft:coarse_dirt", 1)
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        for d in range(8, 32, 3):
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

    # хижины
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        hx = int(CX + math.cos(math.radians(ang)) * 32)
        hz = int(CZ + math.sin(math.radians(ang)) * 28)
        f.fill((hx - 5, G, hz - 5), (hx + 5, G, hz + 5), "minecraft:coarse_dirt")
        f.fill((hx - 5, Y, hz - 5), (hx + 5, Y + 3, hz + 5), "minecraft:spruce_planks", "hollow")
        f.fill((hx - 4, Y + 3, hz - 4), (hx + 4, Y + 3, hz + 4), "minecraft:oak_planks")
        roof = random.choice(["minecraft:spruce_stairs", "minecraft:birch_stairs",
                              "minecraft:dark_oak_stairs", "minecraft:spruce_stairs"])
        f.gable_roof(hx, hz, 6, 6, Y + 4, roof)
        f.set((hx + 4, Y + 5, hz + 4), "minecraft:cobblestone")
        f.set((hx + 4, Y + 6, hz + 4), "minecraft:cobblestone")
        f.set((hx + 4, Y + 7, hz + 4), "minecraft:cobblestone")
        f.fill((hx - 1, Y + 5, hz), (hx + 1, Y + 5, hz), "minecraft:hay_block")
        dx = -1 if hx > CX else 1
        f.fill((hx + dx * 5, Y, hz), (hx + dx * 5, Y + 1, hz), "minecraft:air")
        f.set((hx + dx * 6, Y + 2, hz), "minecraft:lantern")
        f.set((hx - 2, Y + 1, hz + 5), "minecraft:glass_pane")
        f.set((hx + 2, Y + 1, hz + 5), "minecraft:glass_pane")
        # огород
        f.fill((hx - 5, G, hz + 7), (hx + 5, G, hz + 9), "minecraft:farmland[moisture=7]")
        f.fill((hx - 5, Y, hz + 7), (hx + 5, Y, hz + 7), "minecraft:wheat[age=7]")
        f.fill((hx - 5, Y, hz + 8), (hx + 5, Y, hz + 8), "minecraft:carrots[age=7]")
        f.fill((hx - 5, Y, hz + 9), (hx + 5, Y, hz + 9), "minecraft:beetroots[age=3]")
        f.set((hx + 6, Y, hz - 6), "minecraft:beehive")
        f.set((hx - 6, Y, hz - 6), "minecraft:barrel")
        f.set((hx + 6, Y, hz + 6), "minecraft:composter")

    f.warehouse(CX - 20, CZ - 24, Y, w=14, d=12)
    f.sign_post(CX - 13, Y, CZ - 17, ["АМБАР"])
    f.market_stall(CX - 14, CZ + 12, Y, "minecraft:green_wool", "minecraft:white_wool")
    f.market_stall(CX + 14, CZ + 12, Y, "minecraft:yellow_wool", "minecraft:brown_wool")
    f.sign_post(CX - 4, Y, CZ + 26, ["ЭЛЬФЕГОРТ", "страна зелени"])

    for _ in range(90):
        x = CX + random.randint(-24, 24)
        z = CZ + random.randint(-24, 24)
        if abs(x - CX) < 7 and abs(z - CZ) < 7:
            continue
        f.set((x, G, z), "minecraft:grass_block")
        if random.random() < 0.55:
            f.set((x, Y, z), random.choice(["minecraft:grass", "minecraft:poppy",
                                            "minecraft:oxeye_daisy", "minecraft:dandelion"]))
    for (bx, bz) in ((-20, -20), (20, -20), (-20, 20), (20, 20)):
        f.lamp_post(CX + bx, CZ + bz, Y, 3)

    f.field(266, 14, 288, 38, Y)
    f.field(396, 14, 418, 40, Y, "minecraft:carrots[age=7]")
    f.orchard(278, 62, 306, 84, Y, step=6)
    return f


def elph_river():
    f = Fn("elph_river")
    CZ = 40
    RX = 380
    Y = GROUND

    # ── река ──────────────────────────────────────────────────────────────
    for z in range(-60, 176, 2):
        off = int(6 * math.sin(z / 26.0) + 3 * math.sin(z / 9.0))
        w = 7 + (1 if z % 14 < 7 else 0)
        xc = RX + off
        f.fill((xc - w, Y - 3, z), (xc + w, Y, z + 1), "minecraft:water[level=0]")
        f.fill((xc - w - 2, Y, z), (xc - w - 1, Y, z + 1), "minecraft:sand")
        f.fill((xc + w + 1, Y, z), (xc + w + 2, Y, z + 1), "minecraft:sand")
        if z % 6 == 0:
            f.set((xc - w - 1, Y + 1, z), "minecraft:grass")
            f.set((xc + w + 1, Y + 1, z), "minecraft:tall_grass")
        if z % 10 == 0:
            f.set((xc + random.randint(-w + 2, w - 2), Y, z), "minecraft:lily_pad")
            f.set((xc - w + 1, Y, z), "minecraft:sugar_cane")
            f.set((xc + w - 1, Y, z), "minecraft:sea_pickle[waterlogged=true,pickles=2]")

    # ── два моста ─────────────────────────────────────────────────────────
    for bz in (CZ, 120):
        f.fill((RX - 12, Y + 1, bz - 4), (RX + 12, Y + 1, bz + 4), "minecraft:stone_bricks")
        f.fill((RX - 12, Y + 1, bz), (RX + 12, Y + 1, bz), "minecraft:oak_planks")
        f.fill((RX - 12, Y + 2, bz - 5), (RX + 12, Y + 2, bz - 5), "minecraft:oak_fence")
        f.fill((RX - 12, Y + 2, bz + 5), (RX + 12, Y + 2, bz + 5), "minecraft:oak_fence")
        for x in range(RX - 12, RX + 13, 4):
            f.set((x, Y + 3, bz - 5), "minecraft:lantern")
    f.sign_post(RX - 11, Y + 2, CZ - 3, ["МОСТ"])

    # ── водопад ───────────────────────────────────────────────────────────
    for x in range(RX - 16, RX + 17):
        h = 11 + int(3 * math.sin(x / 3.0)) + random.randint(0, 2)
        if abs(x - RX) <= 2:
            h = 3
        f.fill((x, Y, -72), (x, Y + h, -61), "minecraft:stone")
        f.fill((x, Y + h, -72), (x, Y + h, -61),
               random.choice(["minecraft:mossy_stone_bricks", "minecraft:stone",
                              "minecraft:mossy_cobblestone"]))
        if h > 6:
            f.set((x, Y + h + 1, -71), "minecraft:grass_block")
            f.set((x, Y + h + 1, -68), "minecraft:grass_block")
    # прорезь водопада и чаша под ним
    f.fill((RX - 1, Y, -66), (RX + 1, Y + 12, -61), "minecraft:water[level=0]")
    f.fill((RX - 4, Y, -60), (RX + 4, Y, -56), "minecraft:water[level=0]")
    f.fill((RX - 5, Y, -60), (RX + 5, Y, -55), "minecraft:sand")
    f.fill((RX - 4, Y, -60), (RX + 4, Y, -56), "minecraft:water[level=0]")
    for (rx, rz) in ((-7, -58), (6, -62), (-6, -64), (7, -57)):
        f.rock(RX + rx, Y + 1, rz, 2)

    # ── озеро с островом ──────────────────────────────────────────────────
    LX, LZ, LR = 236, 122, 20
    f.fill((LX - LR - 2, Y - 2, LZ - LR - 2), (LX + LR + 2, Y, LZ + LR + 2), "minecraft:grass_block")
    f.pond(LX, LZ, LR)
    f.fill((LX - 5, Y, LZ - 5), (LX + 5, Y, LZ + 5), "minecraft:grass_block")
    f.fill((LX - 4, Y, LZ - 4), (LX + 4, Y, LZ + 4), "minecraft:grass_block")
    f.tree_big(LX, Y + 1, LZ, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves", 9)
    f.rock(LX + 8, Y + 1, LZ - 7, 2)
    f.rock(LX - 9, Y + 1, LZ + 6, 2)
    f.fill((LX - 8, Y, LZ + 8), (LX - 5, Y, LZ + 11), "minecraft:oak_planks")
    for _ in range(30):
        f.set((LX + random.randint(-LR + 4, LR - 4), Y, LZ + random.randint(-LR + 4, LR - 4)),
              "minecraft:lily_pad")
    for _ in range(16):
        f.set((LX - LR + 2, Y + 1, LZ + random.randint(-LR, LR)), "minecraft:oak_fence")
        f.set((LX + LR - 2, Y + 1, LZ + random.randint(-LR, LR)), "minecraft:oak_fence")

    # ── рыбацкая хижина и причал на озере ─────────────────────────────────
    f.house2(LX - 22, LZ - 6, 9, 8, Y + 1, wall="minecraft:spruce_planks",
             roof="minecraft:spruce_stairs")
    f.fill((LX - 18, Y, LZ + 2), (LX - 12, Y, LZ + 3), "minecraft:oak_planks")
    f.fill((LX - 18, Y + 1, LZ + 2), (LX - 16, Y + 1, LZ + 2), "minecraft:oak_fence")
    f.fill((LX - 8, Y, LZ + 6), (LX - 5, Y, LZ + 9), "minecraft:oak_planks")
    for _ in range(26):
        f.set((LX + random.randint(-LR + 3, LR - 3), Y, LZ + random.randint(-LR + 3, LR - 3)),
              random.choice(["minecraft:lily_pad", "minecraft:sugar_cane", "minecraft:seagrass"]))
    f.sign_post(LX - 14, Y + 1, LZ + 4, ["РЫБАК"])

    # ── водяная мельница ──────────────────────────────────────────────────
    f.watermill(RX + 12, 120, Y + 1)
    f.sign_post(RX + 14, Y + 1, 112, ["МЕЛЬНИЦА"])

    # ── каменный круг ─────────────────────────────────────────────────────
    SCX, SCZ = 300, 88
    for ang in range(0, 360, 30):
        x = int(SCX + math.cos(math.radians(ang)) * 12)
        z = int(SCZ + math.sin(math.radians(ang)) * 12)
        f.fill((x, Y + 1, z), (x, Y + 3, z), "minecraft:mossy_stone_bricks")
        f.set((x, Y + 4, z), "minecraft:mossy_stone_brick_wall")
    f.fill((SCX - 2, Y, SCZ - 2), (SCX + 2, Y, SCZ + 2), "minecraft:mossy_stone_bricks")
    f.set((SCX, Y + 1, SCZ), "minecraft:lantern")

    f.pond(430, 96, 12)
    return f


def elph_shrine():
    f = Fn("elph_shrine")
    CX, CZ = 322, 40
    Y = GROUND + 1
    TX, TZ = CX - 18, CZ - 42

    f.fill((TX - 2, Y, TZ - 2), (TX + 2, Y + 30, TZ + 2), "minecraft:dark_oak_log")
    f.fill((TX - 4, Y, TZ - 4), (TX + 4, Y + 4, TZ + 4), "minecraft:dark_oak_log")
    for (dx, dz) in ((-6, 0), (6, 0), (0, -6), (0, 6), (-5, -5), (5, 5), (-5, 5), (5, -5),
                     (-8, 2), (8, -2), (2, 8), (-2, -8)):
        f.fill((TX + dx, Y, TZ + dz), (TX + dx, Y + 1, TZ + dz), "minecraft:dark_oak_log")
    for i in range(17):
        r = int(14 * math.sqrt(max(0.0, 1 - (i / 17.0) ** 2))) + 1
        jx = random.randint(-1, 1)
        jz = random.randint(-1, 1)
        f.fill((TX - r + jx, Y + 20 + i, TZ - r + jz), (TX + r + jx, Y + 20 + i, TZ + r + jz),
               "minecraft:oak_leaves", "replace air")
        if i % 3 == 0:
            f.set((TX - r + jx - 1, Y + 20 + i, TZ + random.randint(-r, r)),
                  "minecraft:oak_leaves")
            f.set((TX + r + jx + 1, Y + 20 + i, TZ + random.randint(-r, r)),
                  "minecraft:oak_leaves")
    for (dx, dz) in ((-8, 0), (8, 0), (0, -8), (0, 8)):
        f.fill((TX + dx, Y + 18, TZ + dz), (TX + dx, Y + 13, TZ + dz), "minecraft:chain")
        f.set((TX + dx, Y + 12, TZ + dz), "minecraft:lantern")

    f.fill((TX - 6, Y, TZ + 8), (TX + 6, Y, TZ + 16), "minecraft:mossy_stone_bricks")
    f.fill((TX - 5, Y + 1, TZ + 9), (TX + 5, Y + 1, TZ + 15), "minecraft:mossy_stone_bricks")
    for (dx, dz) in ((-5, 9), (5, 9), (-5, 15), (5, 15)):
        f.fill((TX + dx, Y + 2, TZ + dz), (TX + dx, Y + 4, TZ + dz),
               "minecraft:mossy_stone_brick_wall")
    f.fill((TX - 6, Y + 5, TZ + 8), (TX + 6, Y + 5, TZ + 16), "minecraft:dark_oak_slab")
    f.set((TX, Y + 2, TZ + 12), "minecraft:lectern[has_book=true]")
    f.set((TX - 2, Y + 2, TZ + 12), "minecraft:lantern")
    f.set((TX + 2, Y + 2, TZ + 12), "minecraft:lantern")
    f.sign_post(TX + 7, Y, TZ + 12, ["ДРЕВО", "ТЫСЯЧЕЛЕТИЙ"])
    for _ in range(40):
        x = TX + random.randint(-12, 12)
        z = TZ + random.randint(-8, 18)
        f.set((x, Y, z), random.choice(["minecraft:brown_mushroom", "minecraft:red_mushroom",
                                        "minecraft:grass", "minecraft:fern"]))
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  МАРЛОН  (город 282..306, порт 300..320, море 320..600)
# ═══════════════════════════════════════════════════════════════════════════
def marlon_town():
    f = Fn("marlon_town")
    Y = GROUND
    y = Y + 1

    f.fill((-4, Y, 140), (4, Y, 282), "minecraft:grass_path")
    f.fill((-6, Y, 140), (-5, Y, 282), "minecraft:gravel")
    f.fill((5, Y, 140), (6, Y, 282), "minecraft:gravel")
    for z in range(150, 282, 22):
        f.lamp_post(-7, z, y, 3)
        f.lamp_post(7, z, y, 3)
        f.milestone(0, y, z, ["МАРЛОН", f"{282 - z} миль"])

    f.fill((-80, Y, 282), (80, Y, 306), "minecraft:stone_bricks")
    f.fill((-80, Y, 288), (80, Y, 289), "minecraft:andesite")
    f.fill((-80, Y, 300), (80, Y, 301), "minecraft:andesite")

    spots = [(-30, 292, "minecraft:white_terracotta"), (-46, 296, "minecraft:white_concrete"),
             (-62, 290, "minecraft:quartz_block"), (30, 292, "minecraft:white_concrete"),
             (46, 296, "minecraft:white_terracotta"), (62, 288, "minecraft:quartz_block"),
             (-14, 296, "minecraft:white_terracotta"), (14, 296, "minecraft:white_concrete")]
    for (hx, hz, wall) in spots:
        f.house2(hx, hz, 11, 9, y, wall=wall, roof="minecraft:dark_oak_stairs")
        f.flowerbed(hx - 4, hz + 5, hx + 4, hz + 6, y,
                    ["minecraft:cornflower", "minecraft:oxeye_daisy", "minecraft:azure_bluet"])

    f.house2(0, 284, 16, 12, y, wall="minecraft:stripped_oak_wood",
             roof="minecraft:dark_oak_stairs", awning="minecraft:blue_wool", floors=2)
    f.sign_post(6, y, 292, ["ТАВЕРНА", "«СИНИЙ КИТ»"])
    for (tx, tz) in ((-8, 298), (0, 300), (8, 298)):
        f.fill((tx, y, tz), (tx + 1, y, tz + 1), "minecraft:oak_slab")
        f.set((tx, y + 1, tz), "minecraft:oak_fence")
        f.set((tx, y + 2, tz), "minecraft:lantern")

    for (wx, wz) in ((-70, 288), (70, 288), (-56, 290)):
        f.warehouse(wx, wz, y, w=14, d=10)
    for (sx, sz) in ((-20, 298), (-10, 298), (20, 298), (10, 298)):
        f.market_stall(sx, sz, y, "minecraft:light_blue_wool", "minecraft:white_wool")
    f.sign_post(-40, y, 306, ["МАРЛОН"])
    f.laundry(-36, y, 298, length=6)
    return f


def marlon_harbor():
    f = Fn("marlon_harbor")
    Y = GROUND
    y = Y + 1

    # ── море и пляж ───────────────────────────────────────────────────────
    for x in range(-172, 173, 2):
        if abs(x) <= 96:
            coast = 322
        else:
            coast = 328 + int(11 * math.sin(x / 38.0)) + random.randint(-2, 2)
        f.fill((x, Y - 3, coast), (x + 1, Y, 604), "minecraft:water[level=0]")
        f.fill((x, Y, coast - 3), (x + 1, Y, coast - 1), "minecraft:sand")
        if abs(x) > 96:
            f.set((x, Y + 1, coast - 3),
                  random.choice(["minecraft:grass", "minecraft:sand", "minecraft:dead_bush"]))
    # неровные западный и восточный края моря
    for z in range(324, 606, 3):
        lw = int(16 * math.sin(z / 41.0) + 7 * math.sin(z / 12.0))
        f.fill((-160 + lw, Y, z), (-152 + lw, Y, z + 2), "minecraft:sand")
        f.fill((-160 + lw, Y - 3, z), (-152 + lw, Y - 1, z + 2), "minecraft:sand")
        ew = int(14 * math.sin(z / 37.0 + 2.0) + 6 * math.sin(z / 15.0))
        f.fill((152 + ew, Y, z), (160 + ew, Y, z + 2), "minecraft:sand")
        f.fill((152 + ew, Y - 3, z), (160 + ew, Y - 1, z + 2), "minecraft:sand")
    # южный берег с дюнами
    for x in range(-172, 173, 2):
        b = 600 + int(14 * math.sin(x / 31.0 + 1.0)) + random.randint(-3, 3)
        f.fill((x, Y, 600), (x + 1, Y, b + 10), "minecraft:sand")
        f.fill((x, Y + 1, 640), (x + 1, Y + 1, 702), "minecraft:grass_block")
        f.fill((x, Y, b + 11), (x + 1, Y, 704), "minecraft:grass_block")
    for _ in range(240):
        f.set((random.randint(-160, 160), Y - 1, random.randint(336, 596)), "minecraft:kelp_plant")
    for _ in range(120):
        f.set((random.randint(-160, 160), Y, random.randint(336, 596)),
              "minecraft:sea_pickle[waterlogged=true,pickles=3]")

    # ── набережная ────────────────────────────────────────────────────────
    f.fill((-90, Y, 300), (90, Y, 320), "minecraft:stone_bricks")
    f.fill((-90, Y + 1, 318), (90, Y + 1, 320), "minecraft:stone_brick_wall")
    f.fill((-90, Y, 312), (90, Y, 312), "minecraft:polished_andesite")
    for x in range(-88, 89, 8):
        f.set((x, Y + 1, 318), "minecraft:lantern")
    for x in range(-88, 89, 16):
        f.fill((x, Y + 1, 300), (x, Y + 2, 300), "minecraft:stone_brick_wall")
        f.set((x, Y + 3, 300), "minecraft:lantern")

    # ── три пирса ─────────────────────────────────────────────────────────
    for px in (-28, 0, 28):
        f.fill((px - 4, Y + 1, 318), (px + 4, Y + 1, 352), "minecraft:oak_planks")
        for side in (-4, 4):
            for z in range(320, 353, 6):
                f.fill((px + side, Y - 1, z), (px + side, Y + 1, z), "minecraft:oak_log")
        for z in range(322, 352, 6):
            f.set((px, Y + 2, z), "minecraft:lantern")
        f.set((px - 3, Y + 2, 350), "minecraft:barrel")
        f.set((px + 3, Y + 2, 350), "minecraft:barrel")

    f.crane(-44, 316, Y)
    f.crane(44, 316, Y)
    f.crane(12, 320, Y)

    # ── маяк ──────────────────────────────────────────────────────────────
    LX, LZ = 74, 314
    for i in range(22):
        block = "minecraft:white_concrete" if (i // 3) % 2 == 0 else "minecraft:blue_concrete"
        f.disc(LX, LZ, 5, Y + i, block, 3)
    f.disc(LX, LZ, 6, Y + 23, "minecraft:stone_bricks", 4)
    f.fill((LX - 3, Y + 24, LZ - 3), (LX + 3, Y + 27, LZ + 3), "minecraft:glass")
    f.set((LX, Y + 25, LZ), "minecraft:sea_lantern")
    f.fill((LX - 4, Y + 28, LZ - 4), (LX + 4, Y + 28, LZ + 4), "minecraft:blue_concrete")
    for i in range(4):
        k = 4 - i
        f.fill((LX - k, Y + 29 + i, LZ - k), (LX + k, Y + 29 + i, LZ + k), "minecraft:blue_concrete")
    f.fill((LX - 1, Y, LZ - 1), (LX + 1, Y + 4, LZ + 1), "minecraft:chiseled_stone_bricks")

    # ── верфь ─────────────────────────────────────────────────────────────
    SX, SZ = -62, 340
    f.fill((SX - 10, Y + 1, SZ - 6), (SX + 10, Y + 1, SZ + 10), "minecraft:oak_planks")
    for (bx, bz) in ((SX - 9, SZ - 5), (SX + 9, SZ - 5), (SX - 9, SZ + 9), (SX + 9, SZ + 9)):
        f.fill((bx, Y + 1, bz), (bx, Y + 8, bz), "minecraft:oak_log")
    f.fill((SX - 9, Y + 9, SZ - 5), (SX + 9, Y + 9, SZ + 9), "minecraft:spruce_planks")
    f.fill((SX - 1, Y + 2, SZ - 2), (SX + 1, Y + 2, SZ + 7), "minecraft:dark_oak_planks")
    for z in range(SZ, SZ + 7, 2):
        f.fill((SX - 3, Y + 2, z), (SX + 3, Y + 5, z), "minecraft:dark_oak_planks")
        f.set((SX - 3, Y + 6, z), "minecraft:dark_oak_planks")
        f.set((SX + 3, Y + 6, z), "minecraft:dark_oak_planks")
    f.fill((SX, Y + 3, SZ + 2), (SX, Y + 12, SZ + 2), "minecraft:oak_log")
    f.sign_post(SX + 6, Y + 2, SZ + 10, ["ВЕРФЬ"])

    # ── острова ───────────────────────────────────────────────────────────
    for (ix, iz, r) in ((-96, 400, 11), (86, 430, 9), (10, 470, 7), (-40, 500, 13),
                        (60, 540, 8), (-6, 545, 6)):
        for dz in range(-r, r + 1):
            half = int(math.sqrt(max(0.0, r * r - dz * dz)))
            j = random.randint(-1, 1)
            f.fill((ix - half + abs(j), Y - 2, iz + dz), (ix + half, Y - 1, iz + dz),
                   "minecraft:stone")
            f.fill((ix - half + abs(j), Y, iz + dz), (ix + half, Y, iz + dz), "minecraft:sand")
            ih = int(math.sqrt(max(0.0, (r - 3) ** 2 - dz * dz)))
            if ih > 0:
                f.fill((ix - ih, Y + 1, iz + dz), (ix + ih, Y + 1, iz + dz),
                       "minecraft:grass_block")
        f.spruce(ix, Y + 2, iz, 8)
        f.tree(ix + 3, Y + 2, iz - 2, "minecraft:jungle_log", "minecraft:jungle_leaves", 5)
        f.rock(ix + 1, Y + 1, iz + 3, 2)
        f.set((ix - 2, Y + 2, iz + 2), "minecraft:sea_pickle[waterlogged=true,pickles=2]")

    # молы и буи у входа в гавань
    for mx in (-96, 88):
        f.fill((mx, Y, 306), (mx + 7, Y + 1, 336), "minecraft:stone_bricks")
        f.fill((mx + 1, Y + 1, 310), (mx + 6, Y + 1, 332), "minecraft:oak_planks")
        f.set((mx + 3, Y + 2, 334), "minecraft:lantern")
    for (bx, bz) in ((-60, 372), (44, 386), (0, 430), (100, 456)):
        f.set((bx, Y, bz), "minecraft:oak_fence")
        f.set((bx, Y + 1, bz), "minecraft:lantern")

    # ── дюны и роща на пляже ──────────────────────────────────────────────
    for (dx, dz) in ((-110, 610), (-60, 620), (0, 612), (60, 622), (110, 608)):
        for i in range(5):
            k = 5 - i
            f.fill((dx - k, Y + i, dz - k), (dx + k, Y + i, dz + k), "minecraft:sand")
    for _ in range(40):
        f.set((random.randint(-160, 160), Y + 1, random.randint(644, 690)),
              random.choice(["minecraft:grass", "minecraft:tall_grass", "minecraft:dead_bush"]))
    for (tx, tz) in ((-90, 660), (-40, 672), (10, 664), (70, 676), (120, 656)):
        f.tree(tx, Y + 1, tz, "minecraft:jungle_log", "minecraft:jungle_leaves", 7)
    return f


def marlon_ships():
    f = Fn("marlon_ships")
    Y = GROUND + 1
    f.ship(-28, 366, Y, "minecraft:blue_wool")
    f.ship(0, 372, Y, "minecraft:white_wool")
    f.ship(28, 368, Y, "minecraft:red_wool")
    f.ship(96, 392, Y, "minecraft:cyan_wool")
    f.ship(-102, 420, Y, "minecraft:red_wool")
    f.ship(18, 470, Y, "minecraft:white_wool")
    for (bx, bz) in ((-9, 340), (9, 344), (37, 342)):
        f.fill((bx - 1, Y, bz), (bx + 1, Y, bz + 2), "minecraft:oak_planks")
        f.fill((bx, Y, bz), (bx, Y + 1, bz + 1), "minecraft:oak_planks")
        f.set((bx, Y + 2, bz + 1), "minecraft:oak_fence")
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ЛАГЕРЬ КРАСНОЙ ЗАРИ  (-260, 40)
# ═══════════════════════════════════════════════════════════════════════════
def camp_main():
    f = Fn("camp_main")
    CX, CZ = -260, 40
    Y = GROUND
    y = Y + 1

    # дорога от столицы и подъезд к воротам
    f.fill((-252, Y, 87), (-94, Y, 93), "minecraft:grass_path")
    f.fill((-228, Y, 46), (-220, Y, 93), "minecraft:grass_path")

    # скалы вокруг
    for (bx, bz, h) in ((-310, 10, 18), (-302, 70, 22), (-330, 40, 26), (-286, -4, 12),
                        (-276, 84, 14), (-330, 88, 16), (-306, 112, 14)):
        # гребень мезы: высота и ширина меняются по x — «рваный» силуэт вместо конуса
        for x in range(bx - h, bx + h + 1):
            dx = abs(x - bx) / float(max(1, h))
            if dx > 1.0:
                continue
            hh = int(h * math.sqrt(max(0.0, 1 - dx * dx)) * (0.7 + 0.3 * random.random()))
            halfz = int(h * math.sqrt(max(0.0, 1 - dx * dx)) * (0.65 + 0.35 * random.random()))
            if hh < 1 or halfz < 1:
                continue
            f.fill((x, y + 1, bz - halfz), (x, y + hh, bz + halfz),
                   random.choice(["minecraft:red_terracotta", "minecraft:orange_terracotta"]))
            f.fill((x, y + max(1, hh - 2), bz - halfz + 1), (x, y + hh, bz + halfz - 1),
                   "minecraft:red_sand")
        for _ in range(5):
            f.rock(bx + random.randint(-h, h), y + 1, bz + random.randint(-h, h),
                   random.randint(1, 2))

    # лагерь
    f.fill((CX - 34, Y, CZ - 30), (CX + 34, Y, CZ + 30), "minecraft:coarse_dirt")
    f.fill((CX - 34, Y, CZ - 30), (CX - 30, Y, CZ + 30), "minecraft:red_sand")
    f.fill((CX + 30, Y, CZ - 30), (CX + 34, Y, CZ + 30), "minecraft:red_sand")
    f.fill((CX - 4, Y, CZ - 30), (CX + 4, Y, CZ + 30), "minecraft:coarse_dirt")

    for (fx, fz) in ((CX, CZ), (CX - 20, CZ + 16), (CX + 18, CZ - 18)):
        f.fill((fx - 2, Y, fz - 2), (fx + 2, Y, fz + 2), "minecraft:cobblestone")
        f.set((fx, y, fz), "minecraft:campfire[lit=true]")
        f.set((fx - 2, y, fz), "minecraft:oak_log")
        f.set((fx + 2, y, fz), "minecraft:oak_log")
        f.set((fx, y, fz - 2), "minecraft:cauldron")

    for (tx, tz) in ((CX - 22, CZ - 18), (CX + 22, CZ - 18), (CX - 22, CZ + 18),
                     (CX + 22, CZ + 18), (CX, CZ - 24), (CX, CZ + 24),
                     (CX - 14, CZ), (CX + 14, CZ)):
        f.fill((tx - 4, Y, tz - 3), (tx + 4, Y + 2, tz + 3), "minecraft:red_wool", "hollow")
        f.gable_roof(tx, tz, 5, 4, Y + 3, "minecraft:dark_oak_stairs", ridge="minecraft:red_wool")
        f.fill((tx - 1, Y, tz + 3), (tx + 1, Y + 2, tz + 3), "minecraft:air")
        f.set((tx, Y + 6, tz), "minecraft:red_banner")
        f.set((tx + 3, Y + 2, tz), "minecraft:lantern")
        f.set((tx - 4, Y + 1, tz + 2), "minecraft:barrel")

    # кузница лагеря
    f.fill((CX - 30, Y, CZ - 8), (CX - 22, Y, CZ + 8), "minecraft:cobblestone")
    f.fill((CX - 30, y, CZ - 8), (CX - 22, y + 4, CZ + 8), "minecraft:stone_bricks", "hollow")
    f.fill((CX - 31, y + 5, CZ - 9), (CX - 21, y + 5, CZ + 9), "minecraft:dark_oak_planks")
    f.set((CX - 26, y, CZ - 4), "minecraft:anvil[facing=south]")
    f.set((CX - 26, y, CZ), "minecraft:blast_furnace[facing=south]")
    f.fill((CX - 28, Y, CZ + 5), (CX - 26, Y, CZ + 7), "minecraft:lava[level=0]")

    for (sx, sz) in ((CX, CZ - 12), (CX, CZ + 12)):
        f.fill((sx - 3, Y + 3, sz - 2), (sx + 3, Y + 3, sz + 2), "minecraft:red_wool")
        for (dx, dz) in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
            f.fill((sx + dx, Y, sz + dz), (sx + dx, Y + 2, sz + dz), "minecraft:oak_fence")
        f.set((sx, y, sz), "minecraft:barrel")
        f.set((sx + 1, y, sz), "minecraft:lantern")
        f.set((sx - 1, y, sz), "minecraft:cartography_table")

    for (mx, mz) in ((CX - 8, CZ - 8), (CX - 8, CZ + 8), (CX + 8, CZ - 8), (CX + 8, CZ + 8)):
        f.set((mx, y, mz), "minecraft:hay_block")
        f.set((mx, y + 1, mz), "minecraft:hay_block")
        f.set((mx, y + 2, mz), "minecraft:carved_pumpkin")
        f.set((mx, y + 3, mz), "minecraft:target")
    for (wx, wz) in ((CX - 12, CZ - 12), (CX + 12, CZ - 12)):
        f.fill((wx - 1, y, wz), (wx + 1, y, wz), "minecraft:oak_fence")
        f.fill((wx - 1, y + 1, wz), (wx + 1, y + 1, wz), "minecraft:iron_bars")
        f.set((wx, y + 2, wz), "minecraft:lantern")

    # частокол
    for x in range(CX - 36, CX + 37, 3):
        f.fill((x, y, CZ - 32), (x, y + 2, CZ - 32), "minecraft:oak_log")
        f.fill((x, y, CZ + 32), (x, y + 2, CZ + 32), "minecraft:oak_log")
    for z in range(CZ - 32, CZ + 33, 3):
        f.fill((CX - 36, y, z), (CX - 36, y + 2, z), "minecraft:oak_log")
        if abs(z - CZ) > 5:
            f.fill((CX + 36, y, z), (CX + 36, y + 2, z), "minecraft:oak_log")
    for (gx, gz) in ((CX + 36, CZ - 6), (CX + 36, CZ + 6)):
        f.fill((gx, y, gz), (gx, y + 5, gz), "minecraft:oak_log")
    f.fill((CX + 36, y + 5, CZ - 6), (CX + 36, y + 5, CZ + 6), "minecraft:oak_log")
    f.set((CX + 36, y + 4, CZ), "minecraft:lantern")
    f.sign_post(CX + 33, y, CZ, ["КРАСНАЯ", "ЗАРЯ"])
    for (bx, bz) in ((CX - 32, CZ - 27), (CX + 32, CZ - 27), (CX - 32, CZ + 27), (CX + 32, CZ + 27)):
        f.banner(bx, y, bz, "red")
    f.guard_stand(CX + 30, y, CZ - 3, 270)
    f.guard_stand(CX + 30, y, CZ + 3, 270)
    return f


def camp_siege():
    f = Fn("camp_siege")
    CX, CZ = -260, 40
    Y = GROUND
    y = Y + 1

    # осадный двор к северу от лагеря
    f.fill((CX - 55, Y, CZ - 56), (CX - 10, Y, CZ - 26), "minecraft:coarse_dirt")
    f.siege_tower(CX - 46, y, CZ - 44)
    f.siege_tower(CX - 30, y, CZ - 50)
    f.catapult(CX - 20, y, CZ - 38)
    f.catapult(CX - 44, y, CZ - 32)
    f.catapult(CX - 30, y, CZ - 30)
    for x in range(CX - 54, CX - 9, 8):
        f.set((x, y, CZ - 56), "minecraft:oak_fence")

    # стрельбище на западе
    f.fill((CX - 78, Y, CZ + 44), (CX - 50, Y, CZ + 60), "minecraft:coarse_dirt")
    for z in range(CZ + 46, CZ + 60, 4):
        f.set((CX - 50, y, z), "minecraft:target")
        f.set((CX - 52, y, z), "minecraft:hay_block")
    for x in range(CX - 78, CX - 49, 4):
        f.set((x, y, CZ + 44), "minecraft:oak_fence")
        f.set((x, y, CZ + 60), "minecraft:oak_fence")

    # сторожевые вышки по углам лагеря
    for (tx, tz) in ((CX - 34, CZ - 34), (CX + 34, CZ + 34), (CX + 34, CZ - 34),
                     (CX - 34, CZ + 34)):
        f.watchtower(tx, tz, Y)

    # обоз
    f.wagon(CX - 8, y, CZ + 35)
    f.wagon(CX - 2, y, CZ + 37)
    for x in range(CX - 14, CX + 2, 3):
        f.set((x, y, CZ + 31), "minecraft:barrel")
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ОРИЕНТИРЫ ВДОЛЬ ДОРОГ
# ═══════════════════════════════════════════════════════════════════════════
def south_landmarks():
    f = Fn("south_landmarks")
    Y = GROUND
    y = Y + 1

    # ── ветряная мельница ─────────────────────────────────────────────────
    WX, WZ = 40, 172
    for i in range(15):
        f.disc(WX, WZ, 6, y + i, "minecraft:white_terracotta", 5)
    for yy in (y + 4, y + 10):
        f.disc(WX, WZ, 6, yy, "minecraft:dark_oak_planks", 5)
    f.fill((WX - 5, y, WZ - 5), (WX + 5, y, WZ + 5), "minecraft:dark_oak_planks")
    f.disc(WX, WZ, 6, y + 15, "minecraft:dark_oak_planks", 5)
    f.spire(WX, WZ, 6, y + 16, "minecraft:bricks", cap=GOLD)
    for (dx, dz) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        f.fill((WX + dx * 4, y + 12, WZ + dz * 4), (WX + dx * 9, y + 12, WZ + dz * 9),
               "minecraft:oak_planks")
        f.fill((WX + dx * 8, y + 11, WZ + dz * 8), (WX + dx * 8, y + 13, WZ + dz * 8),
               "minecraft:white_wool")
    f.fill((WX - 1, y, WZ + 6), (WX + 1, y + 2, WZ + 6), "minecraft:air")
    f.sign_post(WX + 6, y, WZ + 6, ["МЕЛЬНИЦА"])
    f.milestone(WX - 7, y, WZ + 10, ["ЛЮЦИФЕНИЯ", "12 миль"])

    # ── трактир ───────────────────────────────────────────────────────────
    IX, IZ = 20, 214
    f.house2(IX, IZ, 15, 12, y, wall="minecraft:stripped_oak_wood", roof="minecraft:spruce_stairs",
             awning="minecraft:yellow_wool", floors=2)
    f.sign_post(IX + 6, y, IZ + 8, ["ТРАКТИР", "«СЕВЕРНЫЙ", "ВЕТЕР»"])
    f.fill((IX - 7, y, IZ + 9), (IX + 7, y + 4, IZ + 9), "minecraft:oak_fence")
    f.fill((IX - 1, y, IZ + 9), (IX + 1, y + 3, IZ + 9), "minecraft:air")
    for x in (IX - 7, IX + 7):
        f.set((x, y + 5, IZ + 9), "minecraft:lantern")
    for (tx, tz) in ((IX - 5, IZ + 10), (IX + 5, IZ + 10)):
        f.fill((tx, y, tz), (tx + 1, y, tz + 1), "minecraft:oak_slab")
        f.set((tx, y + 1, tz), "minecraft:oak_fence")
    f.wagon(IX - 8, y, IZ + 12)
    f.orchard(IX - 24, IZ - 8, IX - 12, IZ + 6, Y, step=6, log="minecraft:birch_log",
              leaves="minecraft:birch_leaves")

    # ── руины ─────────────────────────────────────────────────────────────
    TX, TZ = -44, 246
    for i in range(11):
        f.disc(TX, TZ, 5, y + i, "minecraft:mossy_cobblestone", 4)
    f.disc(TX, TZ, 5, y + 11, "minecraft:mossy_cobblestone", 4)
    f.fill((TX - 6, y + 6, TZ - 6), (TX - 3, y + 11, TZ - 3), "minecraft:air")
    f.fill((TX + 2, y + 8, TZ + 2), (TX + 6, y + 11, TZ + 6), "minecraft:air")
    f.banner(TX + 6, y, TZ, "red")
    for (rx, rz) in ((-9, 4), (-7, -7), (5, 8), (8, -5)):
        f.set((TX + rx, y, TZ + rz), "minecraft:mossy_cobblestone")
        f.set((TX + rx + 1, y, TZ + rz), "minecraft:gravel")
    f.sign_post(TX + 7, y, TZ - 3, ["РУИНЫ"])
    f.fill((TX + 2, y, TZ + 2), (TX + 4, y, TZ + 4), "minecraft:water[level=0]")
    return f


def west_landmarks():
    f = Fn("west_landmarks")
    Y = GROUND
    y = Y + 1

    # ── арка над дорогой (дорога z 87..93) ────────────────────────────────
    AX, AZ = -150, 90
    for (pz1, pz2) in ((AZ - 8, AZ - 6), (AZ + 6, AZ + 8)):
        f.fill((AX - 1, y, pz1), (AX + 3, y + 9, pz2), "minecraft:stone_bricks")
        f.fill((AX - 1, y + 10, pz1), (AX + 3, y + 10, pz2), CASTLE_TRIM)
        f.set((AX + 1, y + 11, pz1), GOLD)
        f.set((AX + 1, y + 11, pz2), GOLD)
    f.fill((AX - 1, y + 9, AZ - 6), (AX + 3, y + 10, AZ + 6), "minecraft:stone_bricks")
    f.fill((AX, y + 8, AZ - 6), (AX + 2, y + 8, AZ + 6), "minecraft:chiseled_stone_bricks")
    f.set((AX + 1, y + 7, AZ), "minecraft:lantern")
    f.banner(AX + 1, y, AZ - 9, "red")
    f.banner(AX + 1, y, AZ + 9, "red")

    # ── хижина у дороги ───────────────────────────────────────────────────
    f.house2(-196, 74, 9, 9, y, wall="minecraft:spruce_planks", roof="minecraft:spruce_stairs")
    f.fill((-198, y + 1, 79), (-196, y + 2, 79), "minecraft:air")
    f.set((-194, y + 3, 79), "minecraft:web")
    f.sign_post(-194, y, 80, ["ХИЖИНА"])
    f.orchard(-212, 62, -202, 74, Y, step=5, log="minecraft:oak_log",
              leaves="minecraft:oak_leaves")

    f.watchtower(-210, 100, Y)
    f.milestone(-128, y, 94, ["КРАСНАЯ ЗАРЯ", "8 миль"])
    return f


# ═══════════════════════════════════════════════════════════════════════════
#  ПРИРОДА
# ═══════════════════════════════════════════════════════════════════════════
PROTECTED = [
    (-84, -104, 84, 40),      # замок и плато
    (-125, -130, 125, -102),  # северная гряда
    (92, 56, 136, 104),       # ферма у восточной дороги
    (-94, 36, 94, 144),       # город
    (250, -60, 470, 180),     # Эльфегорт
    (-170, 318, 170, 600),    # море Марлона
    (-105, 268, 105, 318),    # порт и город Марлона
    (-300, 2, -218, 78),      # лагерь
    (-318, -20, -240, 10),    # осадный двор
    (-345, 80, -300, 110),    # стрельбище
    (-12, 130, 12, 545),      # тракт на юг
    (-256, 82, -92, 98),      # западная дорога
    (88, 82, 300, 100),       # восточная дорога
    (32, 164, 48, 180),       # мельница
    (8, 204, 32, 226),        # трактир
    (-56, 236, -32, 258),     # руины
    (-215, 68, -186, 104),    # арка и хижина
]


def free(x, z):
    for (a, b, c, d) in PROTECTED:
        if a <= x <= c and b <= z <= d:
            return False
    return True


def wild(f, x1, z1, x2, z2, n_trees=40, n_hills=3, n_flowers=120, ponds=0):
    Y = GROUND

    def one_tree(x, z):
        if not free(x, z):
            return
        r = random.random()
        if r < 0.45:
            f.tree(x, Y + 1, z, random.choice(["minecraft:oak_log", "minecraft:birch_log"]),
                   random.choice(["minecraft:oak_leaves", "minecraft:birch_leaves"]),
                   random.randint(4, 7))
        elif r < 0.75:
            f.tree_big(x, Y + 1, z, "minecraft:dark_oak_log", "minecraft:dark_oak_leaves",
                       random.randint(6, 8))
        else:
            f.spruce(x, Y + 1, z, random.randint(7, 10))

    clusters = max(3, n_trees // 12)
    for _ in range(clusters):
        cx = random.randint(x1 + 8, max(x1 + 9, x2 - 8))
        cz = random.randint(z1 + 8, max(z1 + 9, z2 - 8))
        for _ in range(random.randint(6, 13)):
            one_tree(cx + random.randint(-9, 9), cz + random.randint(-9, 9))
    for _ in range(max(4, n_trees // 4)):
        one_tree(random.randint(x1, x2), random.randint(z1, z2))

    for _ in range(n_hills):
        hx = random.randint(x1 + 12, max(x1 + 13, x2 - 12))
        hz = random.randint(z1 + 12, max(z1 + 13, z2 - 12))
        if free(hx, hz):
            f.hill(hx, hz, random.randint(5, 9), random.randint(3, 6))

    for _ in range(max(2, n_flowers // 40)):
        mx = random.randint(x1 + 6, max(x1 + 7, x2 - 6))
        mz = random.randint(z1 + 6, max(z1 + 7, z2 - 6))
        for _ in range(random.randint(20, 40)):
            x = mx + random.randint(-8, 8)
            z = mz + random.randint(-8, 8)
            if free(x, z):
                f.set((x, Y + 1, z), random.choice(
                    ["minecraft:grass", "minecraft:tall_grass", "minecraft:poppy",
                     "minecraft:dandelion", "minecraft:cornflower", "minecraft:oxeye_daisy",
                     "minecraft:azure_bluet"]))

    for _ in range(ponds):
        px = random.randint(x1 + 15, max(x1 + 16, x2 - 15))
        pz = random.randint(z1 + 15, max(z1 + 16, z2 - 15))
        if free(px, pz):
            f.pond(px, pz, random.randint(6, 10))

    for _ in range(max(2, n_trees // 25)):
        rx = random.randint(x1, x2)
        rz = random.randint(z1, z2)
        if free(rx, rz):
            f.rock(rx, Y + 1, rz, random.randint(1, 3))

    # поля и огороды вперемешку с лесом
    for _ in range(max(1, n_trees // 70)):
        fx = random.randint(x1 + 12, max(x1 + 13, x2 - 12))
        fz = random.randint(z1 + 12, max(z1 + 13, z2 - 12))
        if not free(fx, fz) or not free(fx + 8, fz + 7):
            continue
        crop = random.choice(["minecraft:wheat[age=7]", "minecraft:carrots[age=7]",
                              "minecraft:potatoes[age=7]", "minecraft:beetroots[age=3]"])
        f.field(fx, fz, fx + 8, fz + 7, Y + 1, crop)
        f.set((fx + 9, Y + 1, fz + 8), "minecraft:scarecrow" if False else "minecraft:hay_block")

    # придорожные лесополосы
    for _ in range(n_trees // 4):
        side = random.choice((-1, 1))
        rx = x1 + 4 + random.randint(0, 8) if side < 0 else x2 - 12 + random.randint(0, 8)
        rz = random.randint(z1 + 6, max(z1 + 7, z2 - 6))
        if free(rx, rz):
            f.tree(rx, Y + 1, rz, "minecraft:oak_log", "minecraft:oak_leaves", 6)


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


REGIONS = [
    # (имя, x1, z1, x2, z2, деревья, холмы, цветы, пруды, строители)
    ("capital", -120, -124, 120, 150, 1500, 5, 260, 2,
     [north_ridge, castle_grounds, castle_walls, castle_keep, castle_hall, castle_wings,
      city_walls, city_north, city_plaza, city_south, east_farm]),
    ("south", -120, 150, 120, 270, 1300, 4, 240, 3, [south_landmarks]),
    ("marlon", -175, 270, 175, 710, 1100, 3, 160, 0,
     [marlon_town, marlon_harbor, marlon_ships]),
    ("elphegort", 140, -90, 500, 190, 0, 0, 0, 0,
     [elph_forest, elph_village, elph_river, elph_shrine]),
    ("camp", -345, -70, -215, 140, 450, 4, 120, 0, [camp_main, camp_siege]),
    ("west", -215, 0, -125, 140, 900, 6, 200, 3, [west_landmarks]),
    # окраины мира: леса и холмы за пределами королевств
    ("out_e", 180, 300, 520, 720, 900, 5, 120, 3, []),
    ("out_w", -520, -120, -350, 320, 700, 6, 110, 2, []),
    ("out_s", -350, 300, -180, 720, 650, 5, 100, 2, []),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for h in HELPERS:
        setattr(Fn, h.__name__, h)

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

        if nt or nh or nf or npd:
            xm = (x1 + x2) // 2
            zm = (z1 + z2) // 2
            quads = ((x1, z1, xm, zm), (xm, z1, x2, zm),
                     (x1, zm, xm, z2), (xm, zm, x2, z2))
            for qi, (qx1, qz1, qx2, qz2) in enumerate(quads, 1):
                w = Fn(f"wild_{name}_{qi}")
                wild(w, qx1 + 4, qz1 + 4, qx2 - 4, qz2 - 4,
                     nt // 4, max(1, nh // 4), nf // 4, (npd + 3) // 4)
                steps.append(w.save())

        un = Fn(f"unload_{name}")
        for c in forceload_cmds(x1, z1, x2, z2, "remove"):
            un.cmd(c)
        steps.append(un.save())

    total = sum(1 for _ in steps)
    with open(os.path.join(OUT, "step.mcfunction"), "w", encoding="utf-8") as fp:
        fp.write("# Пошаговая сборка мира: одна операция за тик\n")
        fp.write("scoreboard players add #bstep evil.tmp 1\n")
        delay = 0
        for ref in steps:
            delay += 1
            fp.write(f"execute if score #bstep evil.tmp matches {delay} run function {ref}\n")
            if ref.startswith("evil:build/load_"):
                delay += 8
        fp.write(f"execute if score #bstep evil.tmp matches {delay + 8} run function evil:build/finish\n")
    print(f"step.mcfunction: {total} шагов, финал на тике {delay + 8}")

    with open(os.path.join(OUT, "finish.mcfunction"), "w", encoding="utf-8") as fp:
        fp.write("# Мир собран\n")
        fp.write("scoreboard players set #built evil.tmp 1\n")
        fp.write('tellraw @a [{"text":"[Story of Evil] ","color":"gold"},'
                 '{"text":"Королевства построены. Добро пожаловать.","color":"white"}]\n')


if __name__ == "__main__":
    main()
