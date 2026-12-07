kill @e[tag=evil_foe]
tag @s remove evil_p
tag @s remove evil_siege
tag @s remove cam
tag @s remove evil_twist
scoreboard players set @s evil.stage 1
scoreboard players set @s evil.wave 0
scoreboard players set @s evil.flag 0
scoreboard players set @s evil.f2 0
gamemode adventure @s
effect clear @s
execute in evil:lucifenia run tp @s 0 8 -4 180 0
title @s times 10 50 10
title @s subtitle {"text":"глава перезапущена","color":"gray"}
title @s title {"text":"СБРОС","color":"red","bold":true}
