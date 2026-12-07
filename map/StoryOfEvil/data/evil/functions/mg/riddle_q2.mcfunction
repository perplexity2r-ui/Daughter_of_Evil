# Автогенерация: tools/gen_story.py -> mg/riddle_q2.mcfunction
# загадка 2
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "Вопрос 2/5. ", "color": "yellow", "bold": true}, {"text": "Чем больше из меня берут, тем больше я становлюсь. Что это?", "color": "white"}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Яма»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_ok"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Яма» — копай глубже, она всё больше.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Долг»", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Яма» — копай глубже, она всё больше.", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "«Огонь»", "color": "aqua", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddle_no"}, "hoverEvent": {"action": "show_text", "contents": {"text": "«Яма» — копай глубже, она всё больше.", "color": "gray"}}}]
