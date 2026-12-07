kill @e[tag=evil_foe]
scoreboard players set @s evil.stage 6
scoreboard players set @s evil.wave 0
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Тишина. Только огонь ест солому и яблоневый сад.","color":"gray","italic":true}]
function evil:fx/fire_ring
tag @s remove evil_p
