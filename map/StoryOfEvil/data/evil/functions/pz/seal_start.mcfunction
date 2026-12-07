# Автогенерация: tools/gen_story.py -> pz/seal_start.mcfunction
# ─── Загадка «Три печати»: включение ───────────────────────
scoreboard players set @s evil.pz 1
tag @s add evil_seal
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "На подлокотнике трона — три медные печати. Пока они не сомкнутся, дверь малой сокровищницы не откроется.", "color": "gray", "italic": true}]
tellraw @s [{"text": "▍", "color": "gold"}, {"text": "Рилиан", "color": "gold", "bold": true}, {"text": " — Печати помнят порядок: сперва та, что ещё не правила, потом та, что уже не правит, и лишь последней — та, что правит всегда. Не перепутай — они кусаются.", "color": "white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Три рычага за троном: левый — печать отца, средний — печать дочери, правый — печать королевства.", "color": "gray", "italic": true}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Подойти к рычагам", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:pz/seal_hint"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Повторить загадку", "color": "gray"}}}]
playsound minecraft:block.stone_button.click_on master @s ~ ~ ~ 1.2 1
