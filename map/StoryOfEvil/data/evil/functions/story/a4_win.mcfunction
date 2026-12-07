kill @e[tag=evil_foe]
scoreboard players set @s evil.wave 0
tag @s remove evil_siege
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Капитан падает. Последним движением он снимает шлем — и ты видишь усталого старика.","color":"gray","italic":true}]
tellraw @s [{"text":"▍","color":"white"},{"text":"Леонхарт","color":"white","bold":true},{"text":" — Мальчик мой… она ведь не всегда была такой…","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Где-то наверху, в донжоне, звенит разбитое стекло.","color":"gray","italic":true}]
playsound minecraft:block.glass.break master @s ~ ~ ~ 1 0.8
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s 0 8 -4 180 0
scoreboard players set @s evil.stage 10
tag @s remove evil_p
