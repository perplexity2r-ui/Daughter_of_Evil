tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Принцесса сидит на полу у трона. Платье изорвано, корона — в руке.","color":"gray","italic":true}]
tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Ты… тот, кто отпустил вора? Или тот, кто смотрел?","color":"white"}]
execute if score @s evil.flag matches 1 run tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Значит, в моём королевстве был хотя бы один человек.","color":"white"}]
execute if score @s evil.flag matches 2 run tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Значит, ты такой же, как я. Только честнее.","color":"white"}]
tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Суд состоится завтра. Приговор известен заранее. Так всегда.","color":"white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ночью кто-то стучит в твою дверь. Это Аллен. Он держит два платья.","color":"gray","italic":true}]
tellraw @s [{"text":"▍","color":"aqua"},{"text":"Аллен","color":"aqua","bold":true},{"text":" — Не говорите ей. Пусть думает, что мир ещё умеет прощать.","color":"white"}]
tag @s add evil_twist
tag @s remove cam
gamemode adventure @s
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s 0 8 -4 180 0
scoreboard players set @s evil.stage 11
tag @s remove evil_p
