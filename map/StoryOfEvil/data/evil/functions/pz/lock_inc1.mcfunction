# Автогенерация: tools/gen_story.py -> pz/lock_inc1.mcfunction
# барабан 1: +1
scoreboard players set @s evil.t 8
scoreboard players add @s evil.d1 1
execute if score @s evil.d1 matches 10.. run scoreboard players set @s evil.d1 0
playsound minecraft:block.note_block.hat master @s ~ ~ ~ 0.8 1.4
execute if score @s evil.d1 matches 1 run playsound minecraft:block.note_block.bit master @s ~ ~ ~ 0.7 1.4
title @s actionbar [{"text": "Код: ", "color": "gray"}, {"text": "", "color": "white", "extra": [{"score": {"name": "@s", "objective": "evil.d1"}}]}, {"text": " · ", "color": "dark_gray"}, {"text": "", "color": "white", "extra": [{"score": {"name": "@s", "objective": "evil.d2"}}]}, {"text": " · ", "color": "dark_gray"}, {"text": "", "color": "white", "extra": [{"score": {"name": "@s", "objective": "evil.d3"}}]}]
