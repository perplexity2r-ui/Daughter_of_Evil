# Автогенерация: tools/gen_story.py -> pz/seal_tick.mcfunction
# ─── Загадка «Три печати»: опрос рычагов (каждый тик) ──────
execute if block -14 70 -12 minecraft:lever[powered=true] run function evil:pz/seal_pull1
execute if block -6 70 -12 minecraft:lever[powered=true] run function evil:pz/seal_pull2
execute if block 2 70 -12 minecraft:lever[powered=true] run function evil:pz/seal_pull3
execute if block -14 70 -12 minecraft:lever[powered=true] run setblock -14 70 -12 minecraft:lever[face=floor,facing=east,powered=false]
execute if block -6 70 -12 minecraft:lever[powered=true] run setblock -6 70 -12 minecraft:lever[face=floor,facing=east,powered=false]
execute if block 2 70 -12 minecraft:lever[powered=true] run setblock 2 70 -12 minecraft:lever[face=floor,facing=east,powered=false]
