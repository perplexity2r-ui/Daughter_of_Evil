scoreboard players set @s evil.flag 2
tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — На рассвете. И пригласите детей посмотреть.","color":"light_purple"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ты запомнишь этот звук. Колокол делает его длиннее.","color":"dark_red","italic":true}]
playsound minecraft:block.bell.use master @s ~ ~ ~ 2 0.6
scoreboard players set @s evil.stage 2
tag @s remove evil_p
function evil:pz/seal_start
