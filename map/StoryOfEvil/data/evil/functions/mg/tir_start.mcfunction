# Автогенерация: tools/gen_story.py -> mg/tir_start.mcfunction
# ─── Мини-игра «Тир»: старт ────────────────────────────────
tag @s add evil_tir
scoreboard players set @s evil.pz 1
scoreboard players set @s evil.hits 0
scoreboard players set @s evil.t 1200
function evil:mg/tir_reset
execute in evil:lucifenia run tp @s -260 65 36 180 0
give @s minecraft:bow
give @s minecraft:arrow 16
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "▍", "color": "red"}, {"text": "Жермен", "color": "red", "bold": true}, {"text": " — На замок пойдём с луками. Покажи, что попадаешь не только в чужие надежды.", "color": "white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Пять мишеней на валу. Шестнадцать стрел. Шестьдесят секунд.", "color": "gray", "italic": true}]
title @s actionbar [{"text": "Стреляй!", "color": "red"}]
execute in evil:lucifenia run playsound minecraft:entity.arrow.shoot master @s ~ ~ ~ 1 1
