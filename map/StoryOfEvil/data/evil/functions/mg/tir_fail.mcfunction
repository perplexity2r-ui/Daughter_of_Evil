# Автогенерация: tools/gen_story.py -> mg/tir_fail.mcfunction
# время вышло
tag @s remove evil_tir
scoreboard players set @s evil.pz 0
execute in evil:lucifenia run playsound minecraft:entity.villager.no master @s ~ ~ ~ 1 0.8
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "▍", "color": "red"}, {"text": "Жермен", "color": "red", "bold": true}, {"text": " — Не беда. Лук — не единственное оружие. Пошли, нас ждут.", "color": "white"}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Попробовать ещё раз", "color": "green", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/tir_start"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Мишени обновятся", "color": "gray"}}}]
tellraw @s [{"text": "  ▸ ", "color": "dark_gray"}, {"text": "Идти на штурм", "color": "yellow", "bold": true, "clickEvent": {"action": "run_command", "value": "function evil:mg/tir_skip"}, "hoverEvent": {"action": "show_text", "contents": {"text": "Без зачёта — но сюжет продолжится", "color": "gray"}}}]
