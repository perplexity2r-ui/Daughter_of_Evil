# Автогенерация: tools/gen_story.py -> pz/lock_check.mcfunction
# кнопка «проверить»
scoreboard players set @s evil.t 10
playsound minecraft:block.iron_trapdoor.close master @s ~ ~ ~ 1.4 0.8
# ровно один исход: либо замок открыт, либо барабаны сброшены
execute if score @s evil.d1 matches 4 if score @s evil.d2 matches 3 if score @s evil.d3 matches 6 run function evil:pz/lock_open
execute unless score @s evil.d1 matches 4 run function evil:pz/lock_fail
execute if score @s evil.d1 matches 4 unless score @s evil.d2 matches 3 run function evil:pz/lock_fail
execute if score @s evil.d1 matches 4 if score @s evil.d2 matches 3 unless score @s evil.d3 matches 6 run function evil:pz/lock_fail
