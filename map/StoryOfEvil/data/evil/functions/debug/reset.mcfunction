# начать главу заново (+ сброс всех загадок и мини-игр)
kill @e[tag=evil_foe]
tag @s remove evil_p
tag @s remove evil_siege
tag @s remove cam
tag @s remove evil_twist
tag @s remove evil_seal
tag @s remove evil_bells
tag @s remove evil_lock
tag @s remove evil_tir
scoreboard players set @s evil.pz 0
scoreboard players set @s evil.mg 0
scoreboard players set @s evil.i 0
scoreboard players set @s evil.t 0
scoreboard players set @s evil.hits 0
scoreboard players set @s evil.q 0
scoreboard players set @s evil.rid 0
scoreboard players set @s evil.d1 0
scoreboard players set @s evil.d2 0
scoreboard players set @s evil.d3 0
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t1]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t2]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t3]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t4]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t5]
scoreboard players set @s evil.stage 1
scoreboard players set @s evil.wave 0
scoreboard players set @s evil.flag 0
scoreboard players set @s evil.f2 0
gamemode adventure @s
effect clear @s
clear @s
function evil:items/book_start
function evil:player/tp_throne
title @s times 10 50 10
title @s subtitle {"text":"глава перезапущена","color":"gray"}
title @s title {"text":"СБРОС","color":"red","bold":true}
