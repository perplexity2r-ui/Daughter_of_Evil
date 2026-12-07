# Автогенерация: tools/gen_story.py -> mg/bells_ok.mcfunction
scoreboard players add @s evil.i 1
execute in evil:elphegort run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.6
execute in evil:elphegort run particle minecraft:happy_villager ~ ~1 ~ 6 0.5 6 0.02 6
execute if score @s evil.mg matches 1 if score @s evil.i matches 2 run function evil:mg/bells_next
execute if score @s evil.mg matches 2 if score @s evil.i matches 3 run function evil:mg/bells_next
execute if score @s evil.mg matches 3 if score @s evil.i matches 4 run function evil:mg/bells_next
