# Автогенерация: tools/gen_story.py -> mg/riddles_start.mcfunction
# ─── «Загадки шута»: старт ─────────────────────────────────
scoreboard players set @s evil.q 1
scoreboard players set @s evil.rid 0
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "На площади сидит шут. Он не смеётся — он экзаменует.", "color": "gray", "italic": true}]
tellraw @s [{"text": "▍", "color": "yellow"}, {"text": "Шут", "color": "yellow", "bold": true}, {"text": " — Пять вопросов, странник. Ответишь — получишь монету и уважение. Нет — получишь мой смех, а он хуже плети.", "color": "white"}]
schedule function evil:mg/riddles_ask 40t
