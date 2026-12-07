# Автогенерация: tools/gen_story.py -> mg/tir_tick.mcfunction
# ─── Мини-игра «Тир»: таймер и попадания (каждый тик) ──────
execute if score @s evil.t matches 1.. run scoreboard players remove @s evil.t 1
execute if score @s evil.t matches 0 run function evil:mg/tir_fail
execute if score @s evil.t matches 1.. run title @s actionbar [{"text": "⏱ ", "color": "gray"}, {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.t"}}], "color": "yellow"}, {"text": "  ·  мишени: ", "color": "gray"}, {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.hits"}}], "color": "green"}, {"text": " / 5", "color": "gray"}]
execute if score #t1 evil.mg matches 0 unless entity @e[type=minecraft:armor_stand,tag=mg_t1] run function evil:mg/tir_hit1
execute if score #t2 evil.mg matches 0 unless entity @e[type=minecraft:armor_stand,tag=mg_t2] run function evil:mg/tir_hit2
execute if score #t3 evil.mg matches 0 unless entity @e[type=minecraft:armor_stand,tag=mg_t3] run function evil:mg/tir_hit3
execute if score #t4 evil.mg matches 0 unless entity @e[type=minecraft:armor_stand,tag=mg_t4] run function evil:mg/tir_hit4
execute if score #t5 evil.mg matches 0 unless entity @e[type=minecraft:armor_stand,tag=mg_t5] run function evil:mg/tir_hit5
execute if score @s evil.hits matches 5 run function evil:mg/tir_win
