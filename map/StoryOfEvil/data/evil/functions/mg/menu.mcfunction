# Автогенерация: tools/gen_story.py -> mg/menu.mcfunction
# ─── Меню мини-игр ─────────────────────────────────────────
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "════ МИНИ-ИГРЫ ════", "color": "gold", "bold": true}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Можно играть в любой момент, кроме боя. Возврат в историю — /function evil:player/return", "color": "gray", "italic": true}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Тир — пять мишеней на 60 секунд", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/tir_start"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Стрельбище в лагере Красной зари", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Колокольчики — повтори мелодию", "color": "aqua", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/bells_menu"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Звонница в Эльфегорте", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Загадки шута — пять вопросов", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/riddles_start"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Площадь в столице", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Мои очки", "color": "yellow", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/score"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Сколько монет ты собрал", "color": "gray"}}}]
