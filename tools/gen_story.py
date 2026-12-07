#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор интерактивных механик «Story of Evil» (v1.4).

Создаёт .mcfunction-файлы для:
  • загадок  — «Три печати» (рычаги в тронном зале), «Кодовый замок» (порт);
  • мини-игр — «Колокольчики» (мелодия-эхо), «Тир» (пять мишеней), «Загадки шута»;
  • анимаций — печати, рассвет, гроза, финальный салют;
  • меню мини-игр и предметов-наград.

Запуск:  python3 tools/gen_story.py
Координаты устройств совпадают с tools/gen_build.py (k_puzzles / k_camp).
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "map", "StoryOfEvil", "data", "evil", "functions")

# ── координаты устройств ───────────────────────────────────────────────────
# тронный зал: три рычага на постаментах (печати)
LEVER = {"father": (-14, 70, -12), "daughter": (-6, 70, -12), "crown": (2, 70, -12)}
VAULT = (29, 68, -43, 29, 70, -39)      # решётка малой сокровищницы
# звонница на площади деревни
BELL_X = [10, 12, 14, 16]
BELL_BTN_Y, BELL_BTN_Z = 66, 239
BELL_LAMP_Y, BELL_LAMP_Z = 68, 238
# кодовый замок на набережной
LOCK = {"p1": (-22, 66, 346), "p2": (-20, 66, 346), "p3": (-18, 66, 346),
        "ok": (-20, 67, 346)}
LOCK_CODE = (4, 3, 6)
# стрельбище в лагере
TARGETS = [(-270, 66, 25), (-265, 66, 25), (-260, 66, 25), (-255, 66, 25), (-250, 66, 25)]
RANGE_LINE = (-260, 65, 36)

FILES = {}


# ── помощники для чата ─────────────────────────────────────────────────────
def J(obj):
    return json.dumps(obj, ensure_ascii=False)


def txt(s, color="white", bold=False, italic=False, click=None, hover=None):
    d = {"text": s, "color": color}
    if bold:
        d["bold"] = True
    if italic:
        d["italic"] = True
    if click:
        d["clickEvent"] = {"action": "run_command", "value": click}
    if hover:
        d["hoverEvent"] = {"action": "show_text", "contents": {"text": hover, "color": "gray"}}
    return d


def say(name, color, line):
    line = line.lstrip()
    if line.startswith("— "):
        line = line[2:]
    return "tellraw @s " + J([txt("▍", color), txt(name, color, bold=True), txt(" — " + line)])


def narr(line, color="gray"):
    return "tellraw @s " + J([txt("◈ ", "gray"), txt(line, color, italic=True)])


def blank():
    return 'tellraw @s [{"text":"","color":"white"}]'


def choice(label, func, hint, color="green"):
    return "tellraw @s " + J([txt("  ▸ ", "dark_gray"),
                              txt(label, color, bold=True, click=func, hover=hint)])


def title_block(title, sub, color="gold"):
    return ["title @s times 10 50 10",
            "title @s subtitle " + J(txt(sub, "gray", italic=True)),
            "title @s title " + J(txt(title, color, bold=True))]


def bar(parts):
    return "title @s actionbar " + J(parts)


def add(name, lines):
    FILES[name] = lines


def save_all():
    n = 0
    for name, lines in sorted(FILES.items()):
        path = os.path.join(OUT, name + ".mcfunction")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(f"# Автогенерация: tools/gen_story.py -> {name}.mcfunction\n")
            fp.write("\n".join(lines) + "\n")
        n += 1
    print(f"gen_story: {n} файлов в {os.path.relpath(OUT, ROOT)}")



EFFECT_PREFIX = ("playsound ", "particle ", "setblock ", "fill ", "time ", "weather ", "summon ", "kill @e")


def add_scoped(name, lines, dim):
    """Как add(), но эффекты со звуком/частицами/координатами привязаны к измерению."""
    out = []
    for line in lines:
        if line.startswith(EFFECT_PREFIX) and not line.startswith("execute in "):
            line = f"execute in {dim} run " + line
        out.append(line)
    add(name, out)


# ═══════════════════════════════════════════════════════════════════════════
#  ЗАГАДКА 1 — «ТРИ ПЕЧАТИ» (тронный зал, Люцифения)
# ═══════════════════════════════════════════════════════════════════════════
def gen_seal():
    add("pz/seal_start", [
        "# ─── Загадка «Три печати»: включение ───────────────────────",
        "scoreboard players set @s evil.pz 1",
        "tag @s add evil_seal",
        blank(),
        narr("На подлокотнике трона — три медные печати. Пока они не сомкнутся, "
             "дверь малой сокровищницы не откроется."),
        say("Рилиан", "gold", "Печати помнят порядок: сперва та, что ещё не правила, потом та, что уже не правит, и лишь последней — та, что правит всегда. Не перепутай — они кусаются."),
        blank(),
        narr("Три рычага за троном: левый — печать отца, средний — печать дочери, "
             "правый — печать королевства."),
        choice("Подойти к рычагам", "function evil:pz/seal_hint", "Повторить загадку"),
        "playsound minecraft:block.stone_button.click_on master @s ~ ~ ~ 1.2 1",
    ])

    add("pz/seal_hint", [
        "# подсказка к загадке печатей",
        blank(),
        narr("«Сперва — дитя, что ещё не правила. Потом — отец, что уже не правит. "
             "Последней — корона, что правит всегда»."),
        bar([txt("Порядок: дочь → отец → корона", "gold")]),
        "playsound minecraft:block.note_block.bell master @s ~ ~ ~ 0.8 1.6",
    ])

    add("pz/seal_tick", [
        "# ─── Загадка «Три печати»: опрос рычагов (каждый тик) ──────",
    ] + [
        f"execute if block {x} {y} {z} minecraft:lever[powered=true] "
        f"run function evil:pz/seal_pull{i}"
        for i, (x, y, z) in enumerate([LEVER["father"], LEVER["daughter"], LEVER["crown"]], 1)
    ] + [
        f"execute if block {x} {y} {z} minecraft:lever[powered=true] "
        f"run setblock {x} {y} {z} minecraft:lever[face=floor,facing=east,powered=false]"
        for (x, y, z) in [LEVER["father"], LEVER["daughter"], LEVER["crown"]]
    ])

    # рычаг отца — второй по порядку
    add("pz/seal_pull1", [
        "# рычаг «печать отца» (x −14): ждём вторым",
        "execute if score @s evil.pz matches 1 run function evil:pz/seal_fail",
        "execute if score @s evil.pz matches 3 run function evil:pz/seal_fail",
        "execute if score @s evil.pz matches 2 run function evil:pz/seal_step2",
    ])
    # рычаг дочери — первый
    add("pz/seal_pull2", [
        "# рычаг «печать дочери» (x −6): ждём первым",
        "execute if score @s evil.pz matches 2 run function evil:pz/seal_fail",
        "execute if score @s evil.pz matches 3 run function evil:pz/seal_fail",
        "execute if score @s evil.pz matches 1 run function evil:pz/seal_step1",
    ])
    # рычаг короны — третий
    add("pz/seal_pull3", [
        "# рычаг «печать королевства» (x 2): ждём третьим",
        "execute if score @s evil.pz matches 1 run function evil:pz/seal_fail",
        "execute if score @s evil.pz matches 2 run function evil:pz/seal_fail",
        "execute if score @s evil.pz matches 3 run function evil:pz/seal_solve",
    ])

    add("pz/seal_step1", [
        "scoreboard players set @s evil.pz 2",
        "playsound minecraft:block.lever.click master @s ~ ~ ~ 1.5 1.1",
        "particle minecraft:enchant ~ ~1 ~ 12 1 12 0.4 20",
        bar([txt("Печати: 1 / 3", "gold")]),
    ])
    add("pz/seal_step2", [
        "scoreboard players set @s evil.pz 3",
        "playsound minecraft:block.lever.click master @s ~ ~ ~ 1.5 0.9",
        "particle minecraft:enchant ~ ~1 ~ 14 1 14 0.5 20",
        bar([txt("Печати: 2 / 3", "gold")]),
    ])

    add("pz/seal_fail", [
        "# неверный порядок — печати гаснут",
        "scoreboard players set @s evil.pz 1",
        "playsound minecraft:block.redstone_torch.burnout master @s ~ ~ ~ 2 0.6",
        "playsound minecraft:entity.blaze.hurt master @s ~ ~ ~ 1 0.7",
        "particle minecraft:smoke ~ ~1 ~ 26 1 26 0.03 60",
        "particle minecraft:lava ~ ~ ~ 8 0.5 8 0.02 10",
        "effect give @s minecraft:blindness 2 0 true",
        "effect give @s minecraft:slowness 3 1 true",
        "damage_sound_placeholder" if False else "scoreboard players add #fails evil.tmp 1",
        blank(),
        "tellraw @s " + J([txt("⚡ ", "red"), txt("Печати гаснут. Порядок сбит — начни сначала.", "red", italic=True)]),
        bar([txt("Сброс", "red")]),
    ])

    add("pz/seal_solve", [
        "# все три печати сомкнулись",
        "scoreboard players set @s evil.pz 100",
        "tag @s remove evil_seal",
        f"fill {VAULT[0]} {VAULT[1]} {VAULT[2]} {VAULT[3]} {VAULT[4]} {VAULT[5]} minecraft:air",
        "function evil:anim/seal_break",
        "playsound minecraft:block.iron_door.open master @s ~ ~ ~ 2 0.7",
        "playsound minecraft:block.end_portal.spawn master @s ~ ~ ~ 1 1.4",
        "function evil:items/seal",
        "scoreboard players add @s evil.rp 10",
        blank(),
        narr("Решётка уходит вверх. В нише лежит тяжёлая золотая печать Совета — та, "
             "которой скрепляли указы до неё."),
        say("Рилиан", "gold", " — Забери. Мне она больше не нужна: теперь я подписываю кровью."),
        blank(),
        narr("Скрип колёс за спиной — Аллен уже в дверях."),
        bar([txt("Печати сомкнулись", "green")]),
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  ЗАГАДКА 2 — «КОДОВЫЙ ЗАМОК» (набережная Марлона)
# ═══════════════════════════════════════════════════════════════════════════
def gen_lock():
    add("pz/lock_start", [
        "# ─── Загадка «Кодовый замок»: включение ────────────────────",
        "scoreboard players set @s evil.pz 1",
        "scoreboard players set @s evil.d1 0",
        "scoreboard players set @s evil.d2 0",
        "scoreboard players set @s evil.d3 0",
        "scoreboard players set @s evil.t 0",
        "tag @s add evil_lock",
        blank(),
        narr("Портовая контора. На стойке — три медных барабана и кнопка «проверить». "
             "Внутри заперт судовой журнал."),
        say("Кайл", "blue", " — Журнал под кодом. Я его забыл — а ты считай, у тебя глаза свежие."),
        say("Кайл", "blue", " — Ворот в городе — четыре. Пирсов — три. Кораблей у причала — шесть."),
        blank(),
        narr("На каждом барабане кнопка «+1» — она гонит цифру по кругу. Под барабанами — кнопка «✓»."),
        choice("Запомнил. Иду к стойке", "function evil:pz/lock_hint", "Повторить подсказку"),
        "playsound minecraft:block.metal_pressure_plate.click_on master @s ~ ~ ~ 1 1.2",
    ])

    add("pz/lock_hint", [
        blank(),
        narr("«Четыре ворот, три пирса, шесть кораблей» — значит, код 4-3-6. "
             "Барабаны считают по кругу: после девяти снова ноль."),
        bar([txt("Код: 4 · 3 · 6", "gold")]),
    ])

    add("pz/lock_tick", [
        "# ─── Загадка «Кодовый замок»: опрос кнопок (каждый тик) ────",
        "execute if score @s evil.t matches 1.. run scoreboard players remove @s evil.t 1",
    ] + [
        f"execute if score @s evil.t matches ..0 if block {x} {y} {z} minecraft:stone_button[powered=true] "
        f"run function evil:pz/lock_inc{i}"
        for i, (x, y, z) in enumerate([LOCK["p1"], LOCK["p2"], LOCK["p3"]], 1)
    ] + [
        f"execute if score @s evil.t matches ..0 if block {x} {y} {z} minecraft:stone_button[powered=true] "
        f"run function evil:pz/lock_check"
        for (x, y, z) in [LOCK["ok"]]
    ])

    for i in (1, 2, 3):
        add(f"pz/lock_inc{i}", [
            f"# барабан {i}: +1",
            "scoreboard players set @s evil.t 8",
            f"scoreboard players add @s evil.d{i} 1",
            f"execute if score @s evil.d{i} matches 10.. run scoreboard players set @s evil.d{i} 0",
            "playsound minecraft:block.note_block.hat master @s ~ ~ ~ 0.8 1.4",
            f'execute if score @s evil.d{i} matches 1 run playsound minecraft:block.note_block.bit master @s ~ ~ ~ 0.7 {1.6 - i * 0.2:.1f}',
            bar([txt("Код: ", "gray"),
                 {"text": "", "color": "white", "extra": [{"score": {"name": "@s", "objective": "evil.d1"}}]},
                 txt(" · ", "dark_gray"),
                 {"text": "", "color": "white", "extra": [{"score": {"name": "@s", "objective": "evil.d2"}}]},
                 txt(" · ", "dark_gray"),
                 {"text": "", "color": "white", "extra": [{"score": {"name": "@s", "objective": "evil.d3"}}]}]),
        ])

    add("pz/lock_check", [
        "# кнопка «проверить»",
        "scoreboard players set @s evil.t 10",
        "playsound minecraft:block.iron_trapdoor.close master @s ~ ~ ~ 1.4 0.8",
        "# ровно один исход: либо замок открыт, либо барабаны сброшены",
        f"execute if score @s evil.d1 matches {LOCK_CODE[0]} if score @s evil.d2 matches {LOCK_CODE[1]} "
        f"if score @s evil.d3 matches {LOCK_CODE[2]} run function evil:pz/lock_open",
        f"execute unless score @s evil.d1 matches {LOCK_CODE[0]} run function evil:pz/lock_fail",
        f"execute if score @s evil.d1 matches {LOCK_CODE[0]} unless score @s evil.d2 matches {LOCK_CODE[1]} "
        f"run function evil:pz/lock_fail",
        f"execute if score @s evil.d1 matches {LOCK_CODE[0]} if score @s evil.d2 matches {LOCK_CODE[1]} "
        f"unless score @s evil.d3 matches {LOCK_CODE[2]} run function evil:pz/lock_fail",
    ])

    add("pz/lock_fail", [
        "# код не подошёл",
        "playsound minecraft:block.anvil.land master @s ~ ~ ~ 1.2 0.6",
        "particle minecraft:smoke ~ ~1 ~ 12 0.5 12 0.02 30",
        "scoreboard players set @s evil.d1 0",
        "scoreboard players set @s evil.d2 0",
        "scoreboard players set @s evil.d3 0",
        blank(),
        "tellraw @s " + J([txt("⚙ ", "red"), txt("Замок не поддался. Барабаны сброшены на ноль.", "red", italic=True)]),
        bar([txt("Код: 0 · 0 · 0", "red")]),
    ])

    add("pz/lock_open", [
        "# код верный",
        "scoreboard players set @s evil.pz 100",
        "tag @s remove evil_lock",
        "scoreboard players add @s evil.rp 10",
        "playsound minecraft:block.iron_door.open master @s ~ ~ ~ 2 1.1",
        "playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1.4 1.5",
        "particle minecraft:end_rod ~ ~1 ~ 24 1 24 0.05 60",
        "function evil:items/logbook",
        blank(),
        narr("Замок щёлкает. Внутри — судовой журнал: шесть кораблей, три пирса, "
             "и одна запись, сделанная не рукой писца."),
        say("Кайл", "blue", " — Видишь? Я не торгую людьми. Я их перевожу. Иногда — в один конец."),
        blank(),
        narr("Он забирает журнал и смотрит на запад, где над скалами стоит красная пыль."),
        "function evil:story/a3_marlon_2__body",
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  МИНИ-ИГРА 1 — «КОЛОКОЛЬЧИКИ» (звонница в деревне)
# ═══════════════════════════════════════════════════════════════════════════
BELL_SEQ = {1: [2, 4], 2: [3, 1, 2], 3: [4, 2, 3, 1]}


def gen_bells():
    add("mg/bells_start", [
        "# ─── Мини-игра «Колокольчики»: старт ───────────────────────",
        "tag @s add evil_bells",
        "scoreboard players set @s evil.mg 1",
        "scoreboard players set @s evil.i 0",
        "scoreboard players set @s evil.t 0",
        "scoreboard players set @s evil.pz 1",
        blank(),
        say("Микаэла", "green", " — Прежде чем говорить о деле… Клэрит, дай мне колокольчики."),
        say("Клэрит", "white", " — Она проверяет всех. Не обижайся."),
        narr("Четыре колокольчика вспыхивают по очереди. Повтори мелодию — "
             "нажимай кнопки под теми, что светились, в том же порядке."),
        "schedule function evil:mg/bells_play 40t",
        "playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2",
    ])

    add("mg/bells_play", [
        "# проигрывание мелодии текущего раунда (глобально)",
        "execute as @a[tag=evil_bells] run scoreboard players set @s evil.pz 1",
        "execute if entity @a[tag=evil_bells,scores={evil.mg=1}] run function evil:mg/bells_seq1",
        "execute if entity @a[tag=evil_bells,scores={evil.mg=2}] run function evil:mg/bells_seq2",
        "execute if entity @a[tag=evil_bells,scores={evil.mg=3}] run function evil:mg/bells_seq3",
    ])

    for r, seq in BELL_SEQ.items():
        for pos, note in enumerate(seq):
            name = f"mg/bells_seq{r}_{pos + 1}"
            nxt = (f"schedule function evil:mg/bells_seq{r}_{pos + 2} 12t"
                   if pos + 1 < len(seq) else "schedule function evil:mg/bells_listen 14t")
            add(name, [f"# раунд {r}, нота {pos + 1}/{len(seq)}",
                       f"function evil:mg/bells_note{note}", nxt])
        add(f"mg/bells_seq{r}", [f"function evil:mg/bells_seq{r}_1"])

    add("mg/bells_listen", [
        "# теперь твой черёд",
        "execute as @a[tag=evil_bells] run scoreboard players set @s evil.pz 2",
        "execute as @a[tag=evil_bells] run scoreboard players set @s evil.i 0",
        "execute as @a[tag=evil_bells] at @s run tellraw @s "
        + J([txt("♪ ", "green"), txt("Повтори мелодию.", "green", italic=True)]),
        "execute as @a[tag=evil_bells] at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1",
    ])

    for k, x in enumerate(BELL_X, 1):
        add(f"mg/bells_note{k}", [
            f"# нота {k}: вспыхивает колокольчик x={x}",
            f"setblock {x} {BELL_LAMP_Y} {BELL_LAMP_Z} minecraft:glowstone",
            f"playsound minecraft:block.note_block.bell master @a[tag=evil_bells] {x}.5 67 {BELL_LAMP_Z + 3} 2 {0.8 + k * 0.25:.2f}",
            f"particle minecraft:crit {x}.5 67.5 {BELL_LAMP_Z + 1} 0.3 0.3 0.3 0.02 12",
            f"schedule function evil:mg/bells_off{k} 8t",
        ])
        add(f"mg/bells_off{k}", [
            f"setblock {x} {BELL_LAMP_Y} {BELL_LAMP_Z} minecraft:air",
        ])

    add("mg/bells_tick", [
        "# ─── Мини-игра «Колокольчики»: ввод (каждый тик) ───────────",
        "execute if score @s evil.t matches 1.. run scoreboard players remove @s evil.t 1",
        "execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 "
        f"if block {BELL_X[0]} {BELL_BTN_Y} {BELL_BTN_Z} minecraft:oak_button[powered=true] "
        "run function evil:mg/bells_press1",
        "execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 "
        f"if block {BELL_X[1]} {BELL_BTN_Y} {BELL_BTN_Z} minecraft:oak_button[powered=true] "
        "run function evil:mg/bells_press2",
        "execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 "
        f"if block {BELL_X[2]} {BELL_BTN_Y} {BELL_BTN_Z} minecraft:oak_button[powered=true] "
        "run function evil:mg/bells_press3",
        "execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 "
        f"if block {BELL_X[3]} {BELL_BTN_Y} {BELL_BTN_Z} minecraft:oak_button[powered=true] "
        "run function evil:mg/bells_press4",
    ])

    # обработчики нажатий: сравнение с ожидаемой нотой
    for k in (1, 2, 3, 4):
        lines = [f"# нажата кнопка {k}"]
        lines.append("scoreboard players set @s evil.t 8")
        lines.append(f"playsound minecraft:block.note_block.bell master @s {BELL_X[k - 1]}.5 66 {BELL_BTN_Z + 1} 1 {0.8 + k * 0.25:.2f}")
        for r, seq in BELL_SEQ.items():
            for pos, note in enumerate(seq):
                ok = (note == k)
                fn = "evil:mg/bells_ok" if ok else "evil:mg/bells_fail"
                lines.append(f"execute if score @s evil.mg matches {r} if score @s evil.i matches {pos} "
                             f"run function {fn}")
        add(f"mg/bells_press{k}", lines)

    add("mg/bells_ok", [
        "scoreboard players add @s evil.i 1",
        "playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.6",
        "particle minecraft:happy_villager ~ ~1 ~ 6 0.5 6 0.02 6",
        "execute if score @s evil.mg matches 1 if score @s evil.i matches 2 run function evil:mg/bells_next",
        "execute if score @s evil.mg matches 2 if score @s evil.i matches 3 run function evil:mg/bells_next",
        "execute if score @s evil.mg matches 3 if score @s evil.i matches 4 run function evil:mg/bells_next",
    ])

    add("mg/bells_fail", [
        "# не та нота",
        "scoreboard players set @s evil.i 0",
        "scoreboard players set @s evil.pz 1",
        "playsound minecraft:block.anvil.land master @s ~ ~ ~ 1.2 0.7",
        "particle minecraft:smoke ~ ~1 ~ 10 0.4 10 0.02 24",
        "tellraw @s " + J([txt("♪ ", "red"), txt("Не та нота. Слушай ещё раз.", "red", italic=True)]),
        "schedule function evil:mg/bells_play 40t",
    ])

    add("mg/bells_next", [
        "execute if score @s evil.mg matches 3 run function evil:mg/bells_win",
        "execute if score @s evil.mg matches 1..2 run function evil:mg/bells_advance",
    ])

    add("mg/bells_advance", [
        "scoreboard players add @s evil.mg 1",
        "scoreboard players set @s evil.i 0",
        "scoreboard players set @s evil.pz 1",
        "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.4",
        blank(),
        "tellraw @s " + J([txt("♪ ", "gold"), txt("Верно! Следующая мелодия — длиннее.", "gold", italic=True)]),
        "schedule function evil:mg/bells_play 40t",
    ])

    add("mg/bells_win", [
        "# все три раунда пройдены",
        "tag @s remove evil_bells",
        "scoreboard players set @s evil.pz 100",
        "execute if score @s evil.stage matches 3 run scoreboard players set @s evil.stage 4",
        "scoreboard players add @s evil.rp 15",
        "function evil:items/bell",
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
        "particle minecraft:totem_of_undying ~ ~1 ~ 30 1 30 0.3 40",
        blank(),
        say("Микаэла", "green", " — Ты слышишь. Значит, ты не глухой к чужим песням."),
        say("Микаэла", "green", " — Держи колокольчик. Если станет совсем тихо — позвони."),
        say("Клэрит", "white", " — И не думай, что это делает тебя хорошим. Пока — просто не глухим."),
        blank(),
        narr("Она смотрит на дорогу за твоей спиной. Там уже поднимается пыль."),
        bar([txt("Мелодия сыграна", "green")]),
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  МИНИ-ИГРА 2 — «ТИР» (стрельбище в лагере)
# ═══════════════════════════════════════════════════════════════════════════
def gen_tir():
    add("mg/tir_start", [
        "# ─── Мини-игра «Тир»: старт ────────────────────────────────",
        "tag @s add evil_tir",
        "scoreboard players set @s evil.pz 1",
        "scoreboard players set @s evil.hits 0",
        "scoreboard players set @s evil.t 1200",
        "function evil:mg/tir_reset",
        f"execute in evil:lucifenia run tp @s {RANGE_LINE[0]} {RANGE_LINE[1]} {RANGE_LINE[2]} 180 0",
        "give @s minecraft:bow",
        "give @s minecraft:arrow 16",
        blank(),
        say("Жермен", "red", " — На замок пойдём с луками. Покажи, что попадаешь не только в чужие надежды."),
        narr("Пять мишеней на валу. Шестнадцать стрел. Шестьдесят секунд."),
        bar([txt("Стреляй!", "red")]),
        "playsound minecraft:entity.arrow.shoot master @s ~ ~ ~ 1 1",
    ])

    add("mg/tir_reset", [
        "# сброс мишеней",
    ] + [f"kill @e[type=minecraft:armor_stand,tag=mg_t{i}]" for i in range(1, 6)]
      + [f"scoreboard players set #t{i} evil.mg 0" for i in range(1, 6)]
      + [f"summon minecraft:armor_stand {x} {y} {z} "
         f'{{Tags:["mg_t{i}"],NoBasePlate:1b,PersistenceRequired:1b,'
         f'Invisible:0b,Small:0b,Rotation:[180f,0f]}}'
         for i, (x, y, z) in enumerate(TARGETS, 1)])

    add("mg/tir_tick", [
        "# ─── Мини-игра «Тир»: таймер и попадания (каждый тик) ──────",
        "execute if score @s evil.t matches 1.. run scoreboard players remove @s evil.t 1",
        "execute if score @s evil.t matches 0 run function evil:mg/tir_fail",
        "execute if score @s evil.t matches 1.. run title @s actionbar "
        + J([txt("⏱ ", "gray"), {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.t"}}], "color": "yellow"},
             txt("  ·  мишени: ", "gray"), {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.hits"}}], "color": "green"},
             txt(" / 5", "gray")]),
    ] + [
        f"execute if score #t{i} evil.mg matches 0 unless entity @e[type=minecraft:armor_stand,tag=mg_t{i}] "
        f"run function evil:mg/tir_hit{i}"
        for i in range(1, 6)
    ] + [
        "execute if score @s evil.hits matches 5 run function evil:mg/tir_win",
    ])

    for i, (x, y, z) in enumerate(TARGETS, 1):
        add(f"mg/tir_hit{i}", [
            f"# сбита мишень {i}",
            f"scoreboard players set #t{i} evil.mg 1",
            "scoreboard players add @s evil.hits 1",
            f"particle minecraft:crit {x} {y + 1} {z} 0.4 0.6 0.4 0.4 12",
            f"particle minecraft:poof {x} {y + 1} {z} 0.4 0.6 0.4 0.05 10",
            "playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 1.9",
            "tellraw @s " + J([txt("✖ ", "red"), txt("Мишень поражена.", "gray", italic=True)]),
        ])

    add("mg/tir_win", [
        "# пять из пяти — победа",
        "scoreboard players set @s evil.pz 100",
        "tag @s remove evil_tir",
        "scoreboard players add @s evil.rp 20",
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
        "particle minecraft:firework ~ ~2 ~ 20 1 20 0.2 30",
        "give @s minecraft:arrow 24",
        blank(),
        say("Жермен", "red", " — Пять из пяти. Возьми ещё стрел — на стенах их понадобится много."),
        narr("Он поднимает руку. Лагерь начинает двигаться: штурмовые лестницы, "
             "катапульты, красные шарфы."),
        blank(),
        "execute if score @s evil.stage matches 8 run function evil:mg/tir_to_siege",
    ])

    add("mg/tir_to_siege", [
        "# переход к штурму замка",
        "tag @s remove evil_p",
        "function evil:player/tp_court",
        "scoreboard players set @s evil.stage 9",
        "tag @s remove evil_siege",
        "scoreboard players set @s evil.wave 0",
    ] + title_block("ШТУРМ", "Акт пятый") + [
        "playsound minecraft:entity.raid.horn master @s ~ ~ ~ 2 0.8",
        "function evil:anim/storm",
    ])

    add("mg/tir_fail", [
        "# время вышло",
        "tag @s remove evil_tir",
        "scoreboard players set @s evil.pz 0",
        "playsound minecraft:entity.villager.no master @s ~ ~ ~ 1 0.8",
        blank(),
        say("Жермен", "red", " — Не беда. Лук — не единственное оружие. Пошли, нас ждут."),
        choice("Попробовать ещё раз", "function evil:mg/tir_start", "Мишени обновятся"),
        choice("Идти на штурм", "function evil:mg/tir_skip", "Без зачёта — но сюжет продолжится", "yellow"),
    ])

    add("mg/tir_skip", [
        "scoreboard players set @s evil.pz 0",
        "execute if score @s evil.stage matches 8 run function evil:mg/tir_to_siege",
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  ЗАГАДКИ ШУТА (пять вопросов, кликабельные ответы)
# ═══════════════════════════════════════════════════════════════════════════
RIDDLES = [
    ("Я есть у всех, но никто не может меня увидеть. Меня дают, но не берут. "
     "Чем больше отдаёшь — тем больше остаётся. Что это?",
     ["Слово", "Тень", "Время"], 0,
     "«Слово» — потому что сказанное не отнять."),
    ("Чем больше из меня берут, тем больше я становлюсь. Что это?",
     ["Яма", "Долг", "Огонь"], 0,
     "«Яма» — копай глубже, она всё больше."),
    ("Я иду, но у меня нет ног. Я возвращаюсь, но не туда, где был. Что это?",
     ["Ветер", "Река", "Память"], 2,
     "«Память» — возвращается сама."),
    ("У отца моего сын, у матери моей сын, а мне он не брат. Кто он?",
     ["Я сам", "Дядя", "Сосед"], 0,
     "«Я сам» — это загадка про тебя."),
    ("Корона — не золото. Трон — не дерево. Принцесса — не имя. А что тогда?",
     ["Должность", "Приговор", "Сказка"], 1,
     "«Приговор» — потому что корона и есть приговор."),
]

RIDDLE_COLORS = ["gold", "green", "aqua"]


def gen_riddles():
    add("mg/riddles_start", [
        "# ─── «Загадки шута»: старт ─────────────────────────────────",
        "scoreboard players set @s evil.q 1",
        "scoreboard players set @s evil.rid 0",
        blank(),
        narr("На площади сидит шут. Он не смеётся — он экзаменует."),
        say("Шут", "yellow", " — Пять вопросов, странник. Ответишь — получишь монету и уважение. "
                              "Нет — получишь мой смех, а он хуже плети."),
        "schedule function evil:mg/riddles_ask 40t",
    ])
    add("mg/riddles_ask", [
        "execute as @a[scores={evil.q=1..5}] at @s run function evil:mg/riddles_show",
    ])
    add("mg/riddles_show", [
        "execute if score @s evil.q matches 1 run function evil:mg/riddle_q1",
        "execute if score @s evil.q matches 2 run function evil:mg/riddle_q2",
        "execute if score @s evil.q matches 3 run function evil:mg/riddle_q3",
        "execute if score @s evil.q matches 4 run function evil:mg/riddle_q4",
        "execute if score @s evil.q matches 5 run function evil:mg/riddle_q5",
    ])
    for i, (q, opts, right, note) in enumerate(RIDDLES, 1):
        lines = [f"# загадка {i}",
                 blank(),
                 "tellraw @s " + J([txt(f"Вопрос {i}/5. ", "yellow", bold=True), txt(q, "white")])]
        for j, opt in enumerate(opts):
            ok = (j == right)
            fn = "function evil:mg/riddle_ok" if ok else "function evil:mg/riddle_no"
            lines.append(choice(f"«{opt}»", fn, note, RIDDLE_COLORS[j] if not ok else "green"))
        add(f"mg/riddle_q{i}", lines)

    add("mg/riddle_ok", [
        "scoreboard players add @s evil.rid 1",
        "scoreboard players add @s evil.q 1",
        "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.6",
        "particle minecraft:happy_villager ~ ~1 ~ 10 0.5 10 0.02 8",
        "tellraw @s " + J([txt("✓ ", "green"), txt("Верно.", "green", bold=True)]),
        "execute if score @s evil.q matches 6 run function evil:mg/riddles_win",
        "execute if score @s evil.q matches 2..5 run function evil:mg/riddles_show",
    ])
    add("mg/riddle_no", [
        "playsound minecraft:entity.villager.no master @s ~ ~ ~ 1 0.9",
        "particle minecraft:smoke ~ ~1 ~ 8 0.4 8 0.02 16",
        "tellraw @s " + J([txt("✗ ", "red"), txt("Шут смеётся. Попробуй другой ответ.", "red", italic=True)]),
    ])
    add("mg/riddles_win", [
        "# все пять загадок",
        "scoreboard players add @s evil.rp 25",
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
        blank(),
        say("Шут", "yellow", " — Пять из пяти. Знаешь, что самое страшное? Ты отвечал без пауз."),
        say("Шут", "yellow", " — Держи. И не спрашивай, откуда у шута золото."),
        "give @s minecraft:gold_ingot 5",
        "tellraw @s " + J([txt("¤ ", "gold"), txt("Очки: ", "gray"),
                            {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.rp"}}], "color": "gold"}]),
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  МЕНЮ МИНИ-ИГР
# ═══════════════════════════════════════════════════════════════════════════
def gen_menu():
    add("mg/menu", [
        "# ─── Меню мини-игр ─────────────────────────────────────────",
        blank(),
        "tellraw @s " + J([txt("════ МИНИ-ИГРЫ ════", "gold", bold=True)]),
        narr("Можно играть в любой момент, кроме боя. Возврат в историю — "
             "/function evil:player/return"),
        choice("Тир — пять мишеней на 60 секунд", "function evil:mg/tir_start", "Стрельбище в лагере Красной зари"),
        choice("Колокольчики — повтори мелодию", "function evil:mg/bells_menu", "Звонница в Эльфегорте", "aqua"),
        choice("Загадки шута — пять вопросов", "function evil:mg/riddles_start", "Площадь в столице"),
        choice("Мои очки", "function evil:mg/score", "Сколько монет ты собрал", "yellow"),
    ])
    add("mg/bells_menu", [
        "tag @s add evil_bells",
        "scoreboard players set @s evil.mg 1",
        "scoreboard players set @s evil.i 0",
        "scoreboard players set @s evil.pz 1",
        "execute in evil:elphegort run tp @s 13 66 242 180 0",
        "schedule function evil:mg/bells_play 40t",
    ])
    add("mg/score", [
        "tellraw @s " + J([txt("¤ ", "gold"), txt("Очки: ", "gray"),
                            {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.rp"}}], "color": "gold"},
                            txt("   ·   этап: ", "gray"),
                            {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.stage"}}], "color": "yellow"}]),
        "playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.3",
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  АНИМАЦИИ
# ═══════════════════════════════════════════════════════════════════════════
def gen_anim():
    add("anim/seal_break", [
        "# ─── Анимация: печати смыкаются ────────────────────────────",
        f"particle minecraft:enchant {VAULT[0]} {VAULT[1] + 1} {VAULT[2] + 2} 0.4 1 1.6 0.6 80",
        f"particle minecraft:crit {VAULT[0]} {VAULT[1] + 1} {VAULT[2] + 2} 0.4 1 1.6 0.3 40",
        f"particle minecraft:end_rod {VAULT[0]} {VAULT[1] + 1} {VAULT[2] + 2} 0.7 1 2 0.05 30",
        "playsound minecraft:block.beacon.activate master @a ~ ~ ~ 1.6 1.4",
        "playsound minecraft:block.respawn_anchor.deplete master @a ~ ~ ~ 1 1.2",
    ])
    add("anim/storm", [
        "# ─── Анимация: гроза над замком ────────────────────────────",
        "time set 15000",
        "weather thunder 600",
        "playsound minecraft:entity.lightning_bolt.thunder master @a ~ ~ ~ 3 0.7",
        "particle minecraft:campfire_signal_smoke ~ ~8 ~ 24 4 24 0.02 40",
    ])
    add("anim/sunrise", [
        "# ─── Анимация: рассвет (три такта) ─────────────────────────",
        "time set 22500",
        "weather clear 1000000",
        "particle minecraft:end_rod ~ ~6 ~ 20 4 20 0.02 60",
        "schedule function evil:anim/sunrise_b 60t",
    ])
    add("anim/sunrise_b", [
        "execute at @a[tag=evil_p] run time set 23000",
        "execute as @a[tag=evil_p] at @s run particle minecraft:end_rod ~ ~6 ~ 26 5 26 0.02 80",
        "schedule function evil:anim/sunrise_c 60t",
    ])
    add("anim/sunrise_c", [
        "execute at @a[tag=evil_p] run time set 0",
        "execute as @a[tag=evil_p] at @s run playsound minecraft:block.beacon.activate master @a ~ ~ ~ 1.2 1.6",
        "execute as @a[tag=evil_p] at @s run particle minecraft:totem_of_undying ~ ~3 ~ 30 3 30 0.4 40",
    ])
    add("anim/finale_fireworks", [
        "# ─── Анимация: салют в финале ──────────────────────────────",
        "playsound minecraft:entity.firework_rocket.launch master @a ~ ~ ~ 2 1",
        "schedule function evil:anim/finale_fireworks_b 20t",
    ])
    add("anim/finale_fireworks_b", [
        "execute as @a[tag=evil_p] at @s run summon minecraft:firework_rocket ~ ~2 ~ {LifeTime:20,"
        "FireworksItem:{id:\"minecraft:firework_rocket\",Count:1b,tag:{Fireworks:{Flight:1b,"
        "Explosions:[{Type:1b,Colors:[I;11743532,15435844],Flicker:1b,Trail:1b}]}}}}",
        "execute as @a[tag=evil_p] at @s run playsound minecraft:entity.firework_rocket.blast master @a ~ ~ ~ 2 1",
    ])


# ═══════════════════════════════════════════════════════════════════════════
#  ПРЕДМЕТЫ-НАГРАДЫ
# ═══════════════════════════════════════════════════════════════════════════
def gen_items():
    add("items/seal", [
        "# «Печать Совета» — награда за загадку трёх печатей",
        "give @s minecraft:gold_nugget{CustomModelData:206,Enchantments:[{id:\"minecraft:vanishing_curse\",lvl:1}],"
        "display:{Name:'{\"text\":\"Печать Совета\",\"color\":\"gold\",\"italic\":false}',"
        "Lore:['{\"text\":\"Ею скрепляли указы до неё. Пахнет воском и гарью.\",\"color\":\"gray\",\"italic\":true}',"
        "'{\"text\":\"Три печати: дочь, отец, корона.\",\"color\":\"dark_gray\",\"italic\":true}']}}",
        "tellraw @s " + J([txt("★ ", "gold"), txt("Печать Совета — в инвентаре.", "gray", italic=True)]),
    ])
    add("items/logbook", [
        "# «Судовой журнал Марлона» — награда за кодовый замок",
        "give @s minecraft:written_book{title:\"Судовой журнал\",author:\"Кайл Марлонский\",pages:"
        "['{\"text\":\"Журнал порта Марлона.\\n\\nКорабли: шесть.\\nПирсы: три.\\nВорота города: четыре.\"}',"
        "'{\"text\":\"Запись без подписи:\\n\\n«Груз — не перец. Груз — люди. Плата — молчание.»\"}',"
        "'{\"text\":\"Ниже — другой почерк:\\n\\n«Если это прочтут — значит, я уже не капитан.»\"}']}",
        "tellraw @s " + J([txt("▤ ", "gold"), txt("Судовой журнал — в инвентаре.", "gray", italic=True)]),
    ])
    add("items/bell", [
        "# «Серебряный колокольчик» — награда за мелодию",
        "give @s minecraft:bell{CustomModelData:207,display:{Name:'{\"text\":\"Серебряный колокольчик\",\"color\":\"aqua\",\"italic\":false}',"
        "Lore:['{\"text\":\"Если станет совсем тихо — позвони.\",\"color\":\"gray\",\"italic\":true}',"
        "'{\"text\":\"Микаэла, Эльфегорт\",\"color\":\"dark_gray\",\"italic\":true}']}}",
        "tellraw @s " + J([txt("♫ ", "aqua"), txt("Колокольчик — в инвентаре.", "gray", italic=True)]),
    ])


def scope_files(prefix, dim):
    """Все эффекты файлов с данным префиксом выполняем в нужном измерении."""
    for name in list(FILES):
        if not name.startswith(prefix):
            continue
        out = []
        for line in FILES[name]:
            if line.startswith(EFFECT_PREFIX) and not line.startswith("execute in "):
                line = f"execute in {dim} run " + line
            out.append(line)
        FILES[name] = out


def main():
    gen_seal()
    gen_lock()
    gen_bells()
    scope_files("mg/bells", "evil:elphegort")
    gen_tir()
    scope_files("mg/tir", "evil:lucifenia")
    gen_riddles()
    gen_menu()
    gen_anim()
    gen_items()
    save_all()


if __name__ == "__main__":
    main()
