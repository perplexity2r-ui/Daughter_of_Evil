tag @s add evil_p
execute if score @s evil.f2 matches 1 run tellraw @s [{"text":"▍","color":"green"},{"text":"Микаэла","color":"green","bold":true},{"text":" — Ты сказал мне бежать. Значит, ты не один из них.","color":"white"}]
execute if score @s evil.f2 matches 1 run tellraw @s [{"text":"◈ ","color":"gray"},{"text":" Она жива. Деревня — нет.","color":"gray","italic":true}]
execute if score @s evil.f2 matches 2 run tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Микаэлу нашли у колодца. Ты стоял в десяти шагах.","color":"dark_red","italic":true}]
execute if score @s evil.f2 matches 2 run tellraw @s [{"text":"▍","color":"white"},{"text":"Клэрит","color":"white","bold":true},{"text":" — Ты мог промолчать. Ты и промолчал.","color":"white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"▍","color":"aqua"},{"text":"Аллен","color":"aqua","bold":true},{"text":" — Приказ исполнен. Королева ждёт тебя на западе, у моря.","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ты уходишь с зелёной слезой в кармане и с чем-то тяжёлым под рёбрами.","color":"gray","italic":true}]
function evil:items/tear
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s 0 5 300 0 0
scoreboard players set @s evil.stage 7
tag @s remove evil_p
title @s times 10 50 10
title @s subtitle {"text":"Акт третий","color":"gray","italic":true}
title @s title {"text":"СИНИЙ ЧЕЛОВЕК","color":"dark_blue","bold":true}
playsound minecraft:entity.villager.ambient master @s ~ ~ ~ 0.5 0.8
