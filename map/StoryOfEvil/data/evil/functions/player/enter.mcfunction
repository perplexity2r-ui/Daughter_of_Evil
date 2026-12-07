# сборка мира завершена — начинаем историю
tag @s remove evil_wait
tag @s remove evil_seal
tag @s remove evil_bells
tag @s remove evil_lock
tag @s remove evil_tir
scoreboard players set @s evil.pz 0
scoreboard players set @s evil.mg 0
scoreboard players set @s evil.q 0
execute if score @s evil.stage matches 0 run function evil:items/book_start
execute if score @s evil.stage matches 0 run function evil:player/tp_city
execute if score @s evil.stage matches 1..13 run function evil:player/return
effect give @s minecraft:blindness 2 0 true
time set 6000
tellraw @s [{"text":"✓ ","color":"green"},{"text":"Карта запущена. Подсказка: ","color":"gray"},{"text":"/trigger evil.help","color":"yellow","clickEvent":{"action":"run_command","value":"trigger evil.help"}},{"text":" (клик).","color":"gray"}]
