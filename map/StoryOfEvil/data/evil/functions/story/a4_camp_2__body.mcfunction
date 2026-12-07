tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Но у тебя руки не палача. Палачи не сжимают кулаки, когда молчат.","color":"white"}]
execute if score @s evil.flag matches 1 run tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Ты отпустил того вора. Полдеревни слышало.","color":"white"}]
execute if score @s evil.flag matches 2 run tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Ты приказал казнить за хлеб. У нас за это не прощают. Но и не убивают.","color":"white"}]
tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Сегодня мы идём на Люцифению. Надень красное — или уходи.","color":"white"}]
function evil:items/scarf
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ты надеваешь красный шарф. Он пахнет дымом и надеждой.","color":"gray","italic":true}]
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s 0 7 14 180 0
scoreboard players set @s evil.stage 9
tag @s remove evil_p
