tag @s add evil_p
tag @s add cam
gamemode spectator @s
title @s times 20 60 20
title @s subtitle {"text":"Три часа дня","color":"gray","italic":true}
title @s title {"text":"ЧАС ПОЛДНИКА","color":"gold","bold":true}
playsound minecraft:block.bell.use master @s ~ ~ ~ 3 0.5
execute in evil:lucifenia run function evil:cam/e1

# атмосфера: день казни
time set 8000
weather clear
