# Автогенерация: tools/gen_story.py -> mg/bells_fail.mcfunction
# не та нота
scoreboard players set @s evil.i 0
scoreboard players set @s evil.pz 1
execute in evil:elphegort run playsound minecraft:block.anvil.land master @s ~ ~ ~ 1.2 0.7
execute in evil:elphegort run particle minecraft:smoke ~ ~1 ~ 10 0.4 10 0.02 24
tellraw @s [{"text": "♪ ", "color": "red"}, {"text": "Не та нота. Слушай ещё раз.", "color": "red", "italic": true}]
schedule function evil:mg/bells_play 40t
