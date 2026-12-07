# Автогенерация: tools/gen_story.py -> mg/tir_hit2.mcfunction
# сбита мишень 2
scoreboard players set #t2 evil.mg 1
scoreboard players add @s evil.hits 1
execute in evil:lucifenia run particle minecraft:crit -265 67 25 0.4 0.6 0.4 0.4 12
execute in evil:lucifenia run particle minecraft:poof -265 67 25 0.4 0.6 0.4 0.05 10
execute in evil:lucifenia run playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 1.9
tellraw @s [{"text": "✖ ", "color": "red"}, {"text": "Мишень поражена.", "color": "gray", "italic": true}]
