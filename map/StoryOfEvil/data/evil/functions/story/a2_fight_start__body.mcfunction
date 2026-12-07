tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"red"},{"text":"Зелёная охота началась. Егерей больше, чем яблок в саду.","color":"red","italic":true}]
title @s times 5 40 10
title @s subtitle {"text":"Отрази три волны","color":"red"}
title @s title {"text":"ЗЕЛЁНАЯ ОХОТА","color":"dark_red","bold":true}
playsound minecraft:entity.ravager.roar master @s ~ ~ ~ 1 1.2
scoreboard players set @s evil.wave 0
scoreboard players set @s evil.stage 5
tag @s remove evil_p

time set 4600
