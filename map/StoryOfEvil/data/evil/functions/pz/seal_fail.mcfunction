# Автогенерация: tools/gen_story.py -> pz/seal_fail.mcfunction
# неверный порядок — печати гаснут
scoreboard players set @s evil.pz 1
playsound minecraft:block.redstone_torch.burnout master @s ~ ~ ~ 2 0.6
playsound minecraft:entity.blaze.hurt master @s ~ ~ ~ 1 0.7
particle minecraft:smoke ~ ~1 ~ 26 1 26 0.03 60
particle minecraft:lava ~ ~ ~ 8 0.5 8 0.02 10
effect give @s minecraft:blindness 2 0 true
effect give @s minecraft:slowness 3 1 true
scoreboard players add #fails evil.tmp 1
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "⚡ ", "color": "red"}, {"text": "Печати гаснут. Порядок сбит — начни сначала.", "color": "red", "italic": true}]
title @s actionbar [{"text": "Сброс", "color": "red"}]
