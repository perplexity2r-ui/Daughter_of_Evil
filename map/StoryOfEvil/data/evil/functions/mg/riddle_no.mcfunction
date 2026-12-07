# Автогенерация: tools/gen_story.py -> mg/riddle_no.mcfunction
playsound minecraft:entity.villager.no master @s ~ ~ ~ 1 0.9
particle minecraft:smoke ~ ~1 ~ 8 0.4 8 0.02 16
tellraw @s [{"text": "✗ ", "color": "red"}, {"text": "Шут смеётся. Попробуй другой ответ.", "color": "red", "italic": true}]
