tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Толпа расходится. Ты остаёшься у эшафота — и замечаешь, что лицо у казнённой чужое.","color":"gray","italic":true}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Не чужое. Просто второе из двух одинаковых.","color":"gray","italic":true}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"▍","color":"aqua"},{"text":"Аллен","color":"aqua","bold":true},{"text":" — Я слуга зла. И я служил ей до конца.","color":"white"}]
tellraw @s [{"text":"◈ ","color":"dark_red"},{"text":"Последние слова слуги, которого звали так же, как её тень.","color":"dark_red","italic":true}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"...","color":"gray"}]
tag @s remove cam
gamemode adventure @s
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s 0 5 305 0 0
scoreboard players set @s evil.stage 12
tag @s remove evil_p
