# Автогенерация: tools/gen_story.py -> pz/lock_tick.mcfunction
# ─── Загадка «Кодовый замок»: опрос кнопок (каждый тик) ────
execute if score @s evil.t matches 1.. run scoreboard players remove @s evil.t 1
execute if score @s evil.t matches ..0 if block -22 66 346 minecraft:stone_button[powered=true] run function evil:pz/lock_inc1
execute if score @s evil.t matches ..0 if block -20 66 346 minecraft:stone_button[powered=true] run function evil:pz/lock_inc2
execute if score @s evil.t matches ..0 if block -18 66 346 minecraft:stone_button[powered=true] run function evil:pz/lock_inc3
execute if score @s evil.t matches ..0 if block -20 67 346 minecraft:stone_button[powered=true] run function evil:pz/lock_check
