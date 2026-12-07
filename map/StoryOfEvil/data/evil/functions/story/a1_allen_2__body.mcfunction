tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — В соседнем краю живёт девушка с зелёными волосами. Микаэла.","color":"white"}]
tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Король Кайл выбрал её. Меня — отверг письмом.","color":"white"}]
tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Поезжай в Эльфегорт. Сделай так, чтобы зелёного в этом мире стало меньше.","color":"dark_red"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Она протягивает указ. Печать ещё тёплая.","color":"gray","italic":true}]
function evil:items/decree
function evil:items/blade
tellraw @s [{"text":"▍","color":"aqua"},{"text":"Аллен","color":"aqua","bold":true},{"text":" — Возьмите мой клинок. И… возвращайтесь живым.","color":"white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Дорога на восток. Эльфегорт — страна зелени.","color":"gray","italic":true}]
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s 300 5 58 -90 0
scoreboard players set @s evil.stage 3
tag @s remove evil_p
title @s times 10 50 10
title @s subtitle {"text":"Акт второй","color":"gray","italic":true}
title @s title {"text":"ЗЕЛЁНЫЙ КРАЙ","color":"dark_green","bold":true}
