# Автогенерация: tools/gen_story.py -> mg/bells_listen.mcfunction
# теперь твой черёд
execute as @a[tag=evil_bells] run scoreboard players set @s evil.pz 2
execute as @a[tag=evil_bells] run scoreboard players set @s evil.i 0
execute as @a[tag=evil_bells] at @s run tellraw @s [{"text": "♪ ", "color": "green"}, {"text": "Повтори мелодию.", "color": "green", "italic": true}]
execute as @a[tag=evil_bells] at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1
