# возврат игрока в нужную точку истории (после первого входа или смерти)
execute if score @s evil.stage matches 0..2 run function evil:player/tp_throne
execute if score @s evil.stage matches 3..6 run function evil:player/tp_elph_village
execute if score @s evil.stage matches 7..8 run function evil:player/tp_marlon_port
execute if score @s evil.stage matches 9 run function evil:player/tp_camp
execute if score @s evil.stage matches 10..11 run function evil:player/tp_court
execute if score @s evil.stage matches 12..13 run function evil:player/tp_marlon_quay
tellraw @s [{"text":"[Летопись] ","color":"dark_gray"},{"text":"Ты возвращаешься в свой час истории.","color":"gray","italic":true}]
