tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"════ УПРАВЛЕНИЕ ════","color":"gold","bold":true}]
tellraw @s [{"text":"• ","color":"gray"},{"text":"WASD — идти, ПРОБЕЛ — прыжок, ЛКМ — удар.","color":"white"}]
tellraw @s [{"text":"• ","color":"gray"},{"text":"ПКМ по земле клинком — блок (в бою не нужно).","color":"white"}]
tellraw @s [{"text":"• ","color":"gray"},{"text":"Варианты ответа — ","color":"white"},{"text":"кликабельные строки в чате","color":"green"},{"text":" (наведи и нажми).","color":"white"}]
tellraw @s [{"text":"• ","color":"gray"},{"text":"Если застрял: ","color":"white"},{"text":"/function evil:player/return","color":"yellow","clickEvent":{"action":"run_command","value":"function evil:player/return"}}]
tellraw @s [{"text":"• ","color":"gray"},{"text":"Пропустить диалог нельзя — это карта-история.","color":"white"}]
tellraw @s [{"text":"════ ЭТАП: ","color":"gold","bold":true},{"score":{"name":"@s","objective":"evil.stage"},"color":"yellow","bold":true},{"text":" ════","color":"gold","bold":true}]
scoreboard players enable @s evil.help
