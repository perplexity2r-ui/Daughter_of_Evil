# вход игрока (первый или повторный)
tag @s add evil_ready
tag @s add evil_wait
execute unless score @s evil.stage matches 1..13 run scoreboard players set @s evil.stage 0
execute if score @s evil.stage matches 0 run scoreboard players set @s evil.flag 0
execute if score @s evil.stage matches 0 run scoreboard players set @s evil.f2 0
scoreboard players set @s evil.wave 0
scoreboard players enable @s evil.help
gamemode adventure @s
execute if score @s evil.stage matches 0 run clear @s
title @s times 10 60 10
title @s subtitle {"text":"идёт сборка королевств…","color":"gray","italic":true}
title @s title {"text":"STORY OF EVIL","color":"dark_red","bold":true}
tellraw @s [{"text":"[Story of Evil] ","color":"gold"},{"text":"Загружаем королевства…","color":"gray","italic":true}]
# проверка, что измерения королевств вообще существуют (в 1.16.5 нет /execute if dimension)
scoreboard players set #diml evil.tmp 0
execute store success score #diml evil.tmp run execute in evil:lucifenia run time query daytime
execute if score #diml evil.tmp matches 1 run tellraw @s [{"text":"[Story of Evil] ","color":"gold"},{"text":"измерения королевств на месте, строю (~10 сек)","color":"green"}]
execute unless score #diml evil.tmp matches 1 run tellraw @s [{"text":"[Story of Evil] ","color":"gold"},{"text":"ОШИБКА: измерения evil:* не созданы. Нужен клиент ровно 1.16.5 и датапак в этом мире — см. /function evil:debug/check","color":"red"}]
