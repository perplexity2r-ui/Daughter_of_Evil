# Автогенерация: tools/gen_story.py -> anim/sunrise_c.mcfunction
execute at @a[tag=evil_p] run time set 0
execute as @a[tag=evil_p] at @s run playsound minecraft:block.beacon.activate master @a ~ ~ ~ 1.2 1.6
execute as @a[tag=evil_p] at @s run particle minecraft:totem_of_undying ~ ~3 ~ 30 3 30 0.4 40
