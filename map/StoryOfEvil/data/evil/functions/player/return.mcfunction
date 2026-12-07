# возврат игрока в нужную точку истории (после первого входа или смерти)
execute if score @s evil.stage matches 0..2 run execute in evil:lucifenia run tp @s 0 8 -4 180 0
execute if score @s evil.stage matches 3..6 run execute in evil:lucifenia run tp @s 330 5 52 180 0
execute if score @s evil.stage matches 7..8 run execute in evil:lucifenia run tp @s 0 5 300 0 0
execute if score @s evil.stage matches 9 run execute in evil:lucifenia run tp @s -235 5 40 90 0
execute if score @s evil.stage matches 10..11 run execute in evil:lucifenia run tp @s 0 7 14 180 0
execute if score @s evil.stage matches 12..13 run execute in evil:lucifenia run tp @s 0 5 305 0 0
tellraw @s [{"text":"[Летопись] ","color":"dark_gray"},{"text":"Ты возвращаешься в свой час истории.","color":"gray","italic":true}]
