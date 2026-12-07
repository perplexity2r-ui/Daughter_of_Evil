tag @s remove cam
tag @s remove evil_p
gamemode adventure @s
execute in evil:lucifenia run tp @s 0 8 -4 180 0
scoreboard players set @s evil.stage 1
title @s times 10 60 10
title @s subtitle {"text":"Акт первый","color":"gray","italic":true}
title @s title {"text":"ДОЧЬ ЗЛА","color":"dark_red","bold":true}
playsound minecraft:block.bell.use master @s ~ ~ ~ 1.5 1.2
