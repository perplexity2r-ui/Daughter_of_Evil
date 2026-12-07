# перейти к следующему акту (для теста)
kill @e[tag=evil_foe]
tag @s remove evil_p
tag @s remove evil_seal
tag @s remove evil_bells
tag @s remove evil_lock
tag @s remove evil_tir
scoreboard players set @s evil.pz 0
scoreboard players set @s evil.mg 0
scoreboard players set @s evil.q 0
tag @s remove evil_siege
tag @s remove cam
scoreboard players add @s evil.stage 1
scoreboard players set @s evil.wave 0
execute if score @s evil.stage matches 3..6 run function evil:player/tp_elph_village
execute if score @s evil.stage matches 7..8 run function evil:player/tp_marlon_port
execute if score @s evil.stage matches 9 run function evil:player/tp_camp
execute if score @s evil.stage matches 10..11 run function evil:player/tp_court
execute if score @s evil.stage matches 12..13 run function evil:player/tp_marlon_quay
tellraw @s [{"text":"[Отладка] этап: ","color":"gray"},{"score":{"name":"@s","objective":"evil.stage"},"color":"yellow"}]
