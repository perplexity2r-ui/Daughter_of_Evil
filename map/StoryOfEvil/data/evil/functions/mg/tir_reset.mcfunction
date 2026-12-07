# Автогенерация: tools/gen_story.py -> mg/tir_reset.mcfunction
# сброс мишеней
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t1]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t2]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t3]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t4]
execute in evil:lucifenia run kill @e[type=minecraft:armor_stand,tag=mg_t5]
scoreboard players set #t1 evil.mg 0
scoreboard players set #t2 evil.mg 0
scoreboard players set #t3 evil.mg 0
scoreboard players set #t4 evil.mg 0
scoreboard players set #t5 evil.mg 0
execute in evil:lucifenia run summon minecraft:armor_stand -270 66 25 {Tags:["mg_t1"],NoBasePlate:1b,PersistenceRequired:1b,Invisible:0b,Small:0b,Rotation:[180f,0f]}
execute in evil:lucifenia run summon minecraft:armor_stand -265 66 25 {Tags:["mg_t2"],NoBasePlate:1b,PersistenceRequired:1b,Invisible:0b,Small:0b,Rotation:[180f,0f]}
execute in evil:lucifenia run summon minecraft:armor_stand -260 66 25 {Tags:["mg_t3"],NoBasePlate:1b,PersistenceRequired:1b,Invisible:0b,Small:0b,Rotation:[180f,0f]}
execute in evil:lucifenia run summon minecraft:armor_stand -255 66 25 {Tags:["mg_t4"],NoBasePlate:1b,PersistenceRequired:1b,Invisible:0b,Small:0b,Rotation:[180f,0f]}
execute in evil:lucifenia run summon minecraft:armor_stand -250 66 25 {Tags:["mg_t5"],NoBasePlate:1b,PersistenceRequired:1b,Invisible:0b,Small:0b,Rotation:[180f,0f]}
