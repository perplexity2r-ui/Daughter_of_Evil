# Автогенерация: tools/gen_story.py -> mg/riddle_q5.mcfunction
# загадка 5
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "Вопрос 5/5. ", "color": "yellow", "bold": true}, {"text": "Корона — не золото. Трон — не дерево. Принцесса — не имя. А что тогда?", "color": "white"}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Должность»", "color": "gold", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Приговор» — потому что корона и есть приговор.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Приговор»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_ok"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Приговор» — потому что корона и есть приговор.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Сказка»", "color": "aqua", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Приговор» — потому что корона и есть приговор.", "color": "gray"}}}]
