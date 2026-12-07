# Автогенерация: tools/gen_story.py -> mg/bells_win.mcfunction
# все три раунда пройдены
tag @s remove evil_bells
scoreboard players set @s evil.pz 100
execute if score @s evil.stage matches 3 run scoreboard players set @s evil.stage 4
scoreboard players add @s evil.rp 15
function evil:items/bell
execute in evil:elphegort run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
execute in evil:elphegort run particle minecraft:totem_of_undying ~ ~1 ~ 30 1 30 0.3 40
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "▍", "color": "green"}, {"text": "Микаэла", "color": "green", "bold": true}, {"text": " — Ты слышишь. Значит, ты не глухой к чужим песням.", "color": "white"}]
tellraw @s [{"text": "▍", "color": "green"}, {"text": "Микаэла", "color": "green", "bold": true}, {"text": " — Держи колокольчик. Если станет совсем тихо — позвони.", "color": "white"}]
tellraw @s [{"text": "▍", "color": "white"}, {"text": "Клэрит", "color": "white", "bold": true}, {"text": " — И не думай, что это делает тебя хорошим. Пока — просто не глухим.", "color": "white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Она смотрит на дорогу за твоей спиной. Там уже поднимается пыль.", "color": "gray", "italic": true}]
title @s actionbar [{"text": "Мелодия сыграна", "color": "green"}]
