# Автогенерация: tools/gen_story.py -> mg/riddles_win.mcfunction
# все пять загадок
scoreboard players add @s evil.rp 25
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "▍", "color": "yellow"}, {"text": "Шут", "color": "yellow", "bold": true}, {"text": " — Пять из пяти. Знаешь, что самое страшное? Ты отвечал без пауз.", "color": "white"}]
tellraw @s [{"text": "▍", "color": "yellow"}, {"text": "Шут", "color": "yellow", "bold": true}, {"text": " — Держи. И не спрашивай, откуда у шута золото.", "color": "white"}]
give @s minecraft:gold_ingot 5
tellraw @s [{"text": "¤ ", "color": "gold"}, {"text": "Очки: ", "color": "gray"}, {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.rp"}}], "color": "gold"}]
