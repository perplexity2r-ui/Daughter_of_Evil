# Автогенерация: tools/gen_story.py -> pz/seal_solve.mcfunction
# все три печати сомкнулись
scoreboard players set @s evil.pz 100
tag @s remove evil_seal
fill 29 68 -43 29 70 -39 minecraft:air
function evil:anim/seal_break
playsound minecraft:block.iron_door.open master @s ~ ~ ~ 2 0.7
playsound minecraft:block.end_portal.spawn master @s ~ ~ ~ 1 1.4
function evil:items/seal
scoreboard players add @s evil.rp 10
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Решётка уходит вверх. В нише лежит тяжёлая золотая печать Совета — та, которой скрепляли указы до неё.", "color": "gray", "italic": true}]
tellraw @s [{"text": "▍", "color": "gold"}, {"text": "Рилиан", "color": "gold", "bold": true}, {"text": " — Забери. Мне она больше не нужна: теперь я подписываю кровью.", "color": "white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Скрип колёс за спиной — Аллен уже в дверях.", "color": "gray", "italic": true}]
title @s actionbar [{"text": "Печати сомкнулись", "color": "green"}]
