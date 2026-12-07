# Автогенерация: tools/gen_story.py -> mg/riddle_q3.mcfunction
# загадка 3
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "Вопрос 3/5. ", "color": "yellow", "bold": true}, {"text": "Я иду, но у меня нет ног. Я возвращаюсь, но не туда, где был. Что это?", "color": "white"}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Ветер»", "color": "gold", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Память» — возвращается сама.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Река»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Память» — возвращается сама.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Память»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_ok"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Память» — возвращается сама.", "color": "gray"}}}]
