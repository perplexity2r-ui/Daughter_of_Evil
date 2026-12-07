# Автогенерация: tools/gen_story.py -> mg/tir_skip.mcfunction
scoreboard players set @s evil.pz 0
execute if score @s evil.stage matches 8 run function evil:mg/tir_to_siege
