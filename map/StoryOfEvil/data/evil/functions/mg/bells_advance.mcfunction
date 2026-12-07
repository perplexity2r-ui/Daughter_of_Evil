# Автогенерация: tools/gen_story.py -> mg/bells_advance.mcfunction
scoreboard players add @s evil.mg 1
scoreboard players set @s evil.i 0
scoreboard players set @s evil.pz 1
execute in evil:elphegort run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.4
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "♪ ", "color": "gold"}, {"text": "Верно! Следующая мелодия — длиннее.", "color": "gold", "italic": true}]
schedule function evil:mg/bells_play 40t
