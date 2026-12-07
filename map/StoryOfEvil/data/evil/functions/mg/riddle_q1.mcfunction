# Автогенерация: tools/gen_story.py -> mg/riddle_q1.mcfunction
# загадка 1
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "Вопрос 1/5. ", "color": "yellow", "bold": true}, {"text": "Я есть у всех, но никто не может меня увидеть. Меня дают, но не берут. Чем больше отдаёшь — тем больше остаётся. Что это?", "color": "white"}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Слово»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_ok"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Слово» — потому что сказанное не отнять.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Тень»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Слово» — потому что сказанное не отнять.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Время»", "color": "aqua", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Слово» — потому что сказанное не отнять.", "color": "gray"}}}]
