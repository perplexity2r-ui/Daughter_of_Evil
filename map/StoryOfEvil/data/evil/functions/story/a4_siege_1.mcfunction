tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Двор замка. Ворота дрожат от тарана. Над крышей — красное знамя.","color":"gray","italic":true}]
tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Держи двор! Я пойду за ней в донжон!","color":"white"}]
title @s times 5 40 10
title @s subtitle {"text":"Не пропусти стражу к трону","color":"red"}
title @s title {"text":"ШТУРМ","color":"dark_red","bold":true}
playsound minecraft:entity.ravager.roar master @s ~ ~ ~ 1 1
scoreboard players set @s evil.wave 0
tag @s add evil_siege
tag @s remove evil_p

weather rain 600
particle minecraft:large_smoke ~ ~2 ~ 10 2 10 0.02 40
