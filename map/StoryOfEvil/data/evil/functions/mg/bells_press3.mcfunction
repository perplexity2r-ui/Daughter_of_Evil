# Автогенерация: tools/gen_story.py -> mg/bells_press3.mcfunction
# нажата кнопка 3
scoreboard players set @s evil.t 8
execute in evil:elphegort run playsound minecraft:block.note_block.bell master @s 14.5 66 240 1 1.55
execute if score @s evil.mg matches 1 if score @s evil.i matches 0 run function evil:mg/bells_fail
execute if score @s evil.mg matches 1 if score @s evil.i matches 1 run function evil:mg/bells_fail
execute if score @s evil.mg matches 2 if score @s evil.i matches 0 run function evil:mg/bells_ok
execute if score @s evil.mg matches 2 if score @s evil.i matches 1 run function evil:mg/bells_fail
execute if score @s evil.mg matches 2 if score @s evil.i matches 2 run function evil:mg/bells_fail
execute if score @s evil.mg matches 3 if score @s evil.i matches 0 run function evil:mg/bells_fail
execute if score @s evil.mg matches 3 if score @s evil.i matches 1 run function evil:mg/bells_fail
execute if score @s evil.mg matches 3 if score @s evil.i matches 2 run function evil:mg/bells_ok
execute if score @s evil.mg matches 3 if score @s evil.i matches 3 run function evil:mg/bells_fail
