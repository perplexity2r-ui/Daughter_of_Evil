# Автогенерация: tools/gen_story.py -> mg/bells_tick.mcfunction
# ─── Мини-игра «Колокольчики»: ввод (каждый тик) ───────────
execute if score @s evil.t matches 1.. run scoreboard players remove @s evil.t 1
execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 if block 10 66 239 minecraft:oak_button[powered=true] run function evil:mg/bells_press1
execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 if block 12 66 239 minecraft:oak_button[powered=true] run function evil:mg/bells_press2
execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 if block 14 66 239 minecraft:oak_button[powered=true] run function evil:mg/bells_press3
execute if score @s evil.pz matches 2 if score @s evil.t matches ..0 if block 16 66 239 minecraft:oak_button[powered=true] run function evil:mg/bells_press4
