# Автогенерация: tools/gen_story.py -> pz/seal_hint.mcfunction
# подсказка к загадке печатей
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "«Сперва — дитя, что ещё не правила. Потом — отец, что уже не правит. Последней — корона, что правит всегда».", "color": "gray", "italic": true}]
title @s actionbar [{"text": "Порядок: дочь → отец → корона", "color": "gold"}]
playsound minecraft:block.note_block.bell master @s ~ ~ ~ 0.8 1.6
