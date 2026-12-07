execute at @s run summon minecraft:ravager ~ ~ ~-14 {Tags:["evil_foe"],CustomName:'{"text":"Капитан стражи Леонхарт","color":"gold"}',CustomNameVisible:1b,PersistenceRequired:1b,Health:220f,Attributes:[{Name:"generic.maxHealth",Base:220.0d},{Name:"generic.movementSpeed",Base:0.26d},{Name:"generic.attackDamage",Base:14.0d}],DeathLootTable:"minecraft:empty"}
execute at @s run summon minecraft:vindicator ~5 ~ ~-5 {Tags:["evil_foe"],CustomName:'{"text":"Гвардеец","color":"red"}',CustomNameVisible:1b,PersistenceRequired:1b,Health:30f,Attributes:[{Name:"generic.maxHealth",Base:30.0d}],HandItems:[{id:"minecraft:iron_axe",Count:1b},{}],HandDropChances:[0.0f,0.0f],DeathLootTable:"minecraft:empty"}
execute at @s run summon minecraft:vindicator ~-5 ~ ~-5 {Tags:["evil_foe"],CustomName:'{"text":"Гвардеец","color":"red"}',CustomNameVisible:1b,PersistenceRequired:1b,Health:30f,Attributes:[{Name:"generic.maxHealth",Base:30.0d}],HandItems:[{id:"minecraft:iron_axe",Count:1b},{}],HandDropChances:[0.0f,0.0f],DeathLootTable:"minecraft:empty"}
tellraw @s [{"text":"[Штурм] ","color":"red","bold":true},{"text":"Волна 3 из 3 — Капитан Леонхарт. Держись.","color":"gold"}]
title @s times 5 50 15
title @s subtitle {"text":"БОСС","color":"gold","bold":true}
title @s title {"text":"КАПИТАН ЛЕОНХАРТ","color":"dark_red","bold":true}
playsound minecraft:entity.ravager.roar master @s ~ ~ ~ 1.2 0.7
