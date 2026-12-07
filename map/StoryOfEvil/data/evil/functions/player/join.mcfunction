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
