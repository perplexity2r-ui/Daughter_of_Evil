# Автогенерация: tools/gen_story.py -> pz/lock_open.mcfunction
# код верный
scoreboard players set @s evil.pz 100
tag @s remove evil_lock
scoreboard players add @s evil.rp 10
playsound minecraft:block.iron_door.open master @s ~ ~ ~ 2 1.1
playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1.4 1.5
particle minecraft:end_rod ~ ~1 ~ 24 1 24 0.05 60
function evil:items/logbook
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Замок щёлкает. Внутри — судовой журнал: шесть кораблей, три пирса, и одна запись, сделанная не рукой писца.", "color": "gray", "italic": true}]
tellraw @s [{"text": "▍", "color": "blue"}, {"text": "Кайл", "color": "blue", "bold": true}, {"text": " — Видишь? Я не торгую людьми. Я их перевожу. Иногда — в один конец.", "color": "white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Он забирает журнал и смотрит на запад, где над скалами стоит красная пыль.", "color": "gray", "italic": true}]
function evil:story/a3_marlon_2__body
