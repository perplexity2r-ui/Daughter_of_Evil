# перейти к следующему акту (для теста)
kill @e[tag=evil_foe]
tag @s remove evil_p
tag @s remove evil_siege
tag @s remove cam
scoreboard players add @s evil.stage 1
scoreboard players set @s evil.wave 0
execute if score @s evil.stage matches 3..6 run execute in evil:lucifenia run tp @s 330 5 52 180 0
execute if score @s evil.stage matches 7..8 run execute in evil:lucifenia run tp @s 0 5 300 0 0
execute if score @s evil.stage matches 9 run execute in evil:lucifenia run tp @s -235 5 40 90 0
execute if score @s evil.stage matches 10..11 run execute in evil:lucifenia run tp @s 0 7 6 180 0
execute if score @s evil.stage matches 12..13 run execute in evil:lucifenia run tp @s 0 5 305 0 0
tellraw @s [{"text":"[Отладка] этап: ","color":"gray"},{"score":{"name":"@s","objective":"evil.stage"},"color":"yellow"}]
