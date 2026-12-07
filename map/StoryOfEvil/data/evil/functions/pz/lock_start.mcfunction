# Автогенерация: tools/gen_story.py -> pz/lock_start.mcfunction
# ─── Загадка «Кодовый замок»: включение ────────────────────
scoreboard players set @s evil.pz 1
scoreboard players set @s evil.d1 0
scoreboard players set @s evil.d2 0
scoreboard players set @s evil.d3 0
scoreboard players set @s evil.t 0
tag @s add evil_lock
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Портовая контора. На стойке — три медных барабана и кнопка «проверить». Внутри заперт судовой журнал.", "color": "gray", "italic": true}]
tellraw @s [{"text": "▍", "color": "blue"}, {"text": "Кайл", "color": "blue", "bold": true}, {"text": " — Журнал под кодом. Я его забыл — а ты считай, у тебя глаза свежие.", "color": "white"}]
tellraw @s [{"text": "▍", "color": "blue"}, {"text": "Кайл", "color": "blue", "bold": true}, {"text": " — Ворот в городе — четыре. Пирсов — три. Кораблей у причала — шесть.", "color": "white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "На каждом барабане кнопка «+1» — она гонит цифру по кругу. Под барабанами — кнопка «✓».", "color": "gray", "italic": true}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Запомнил. Иду к стойке", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:pz/lock_hint"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Повторить подсказку", "color": "gray"}}}]
playsound minecraft:block.metal_pressure_plate.click_on master @s ~ ~ ~ 1 1.2
