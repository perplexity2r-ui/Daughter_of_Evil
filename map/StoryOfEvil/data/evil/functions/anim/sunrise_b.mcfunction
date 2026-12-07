# Автогенерация: tools/gen_story.py -> anim/sunrise_b.mcfunction
execute at @a[tag=evil_p] run time set 23000
execute as @a[tag=evil_p] at @s run particle minecraft:end_rod ~ ~6 ~ 26 5 26 0.02 80
schedule function evil:anim/sunrise_c 60t
