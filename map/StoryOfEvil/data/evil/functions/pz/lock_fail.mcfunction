# Автогенерация: tools/gen_story.py -> pz/lock_fail.mcfunction
# код не подошёл
playsound minecraft:block.anvil.land master @s ~ ~ ~ 1.2 0.6
particle minecraft:smoke ~ ~1 ~ 12 0.5 12 0.02 30
scoreboard players set @s evil.d1 0
scoreboard players set @s evil.d2 0
scoreboard players set @s evil.d3 0
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "⚙ ", "color": "red"}, {"text": "Замок не поддался. Барабаны сброшены на ноль.", "color": "red", "italic": true}]
title @s actionbar [{"text": "Код: 0 · 0 · 0", "color": "red"}]
