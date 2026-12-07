# ─── ПРОЛОГ: облёт королевства ───────────────────────────────
tag @s add evil_p
tag @s add cam
gamemode spectator @s
title @s times 20 80 20
title @s subtitle {"text":"Люцифения, год 500-й","color":"gray","italic":true}
title @s title {"text":"ДАВНЫМ-ДАВНО…","color":"dark_red","bold":true}
playsound minecraft:block.bell.use master @s ~ ~ ~ 2 0.7
execute in evil:lucifenia run function evil:cam/p1

# атмосфера: сумерки над королевством
time set 13000
weather clear
