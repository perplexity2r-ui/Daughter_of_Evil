# Автогенерация: tools/gen_story.py -> mg/riddle_q4.mcfunction
# загадка 4
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "Вопрос 4/5. ", "color": "yellow", "bold": true}, {"text": "У отца моего сын, у матери моей сын, а мне он не брат. Кто он?", "color": "white"}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Я сам»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_ok"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Я сам» — это загадка про тебя.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Дядя»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Я сам» — это загадка про тебя.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Сосед»", "color": "aqua", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Я сам» — это загадка про тебя.", "color": "gray"}}}]
