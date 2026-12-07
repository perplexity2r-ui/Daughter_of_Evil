# Автогенерация: tools/gen_story.py -> mg/riddle_ok.mcfunction
scoreboard players add @s evil.rid 1
scoreboard players add @s evil.q 1
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.6
particle minecraft:happy_villager ~ ~1 ~ 10 0.5 10 0.02 8
tellraw @s [{"text": "✓ ", "color": "green"}, {"text": "Верно.", "color": "green", "bold": true}]
execute if score @s evil.q matches 6 run function evil:mg/riddles_win
execute if score @s evil.q matches 2..5 run function evil:mg/riddles_show
