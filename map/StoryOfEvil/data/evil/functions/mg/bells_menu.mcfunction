# Автогенерация: tools/gen_story.py -> mg/bells_menu.mcfunction
tag @s add evil_bells
scoreboard players set @s evil.mg 1
scoreboard players set @s evil.i 0
scoreboard players set @s evil.pz 1
execute in evil:elphegort run tp @s 13 66 242 180 0
schedule function evil:mg/bells_play 40t
