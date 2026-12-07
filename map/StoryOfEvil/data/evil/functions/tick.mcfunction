# ============================================================
#  Тик-роутер. Порядок важен:
#   1) пошаговая сборка мира
#   2) подключение новых игроков и ожидание сборки
#   3) возврат игроков в измерение истории
#   4) запуск сцен
# ============================================================

# 1. сборка мира (пока #built != 1)
execute if score #built evil.tmp matches 0 run function evil:build/step
execute if score #built evil.tmp matches 0 run title @a actionbar [{"text":"сборка королевств: ","color":"gray"},{"score":{"name":"#bstep","objective":"evil.tmp"},"color":"yellow"},{"text":" / 192","color":"dark_gray"}]
execute as @a[tag=evil_wait] at @s if score #built evil.tmp matches 1 run function evil:player/enter

# 2. новый игрок
execute as @a[tag=!evil_ready] run function evil:player/join

# 3. возврат в измерение истории (после смерти игрок оказывается в оверворлде)
execute in minecraft:overworld as @a[tag=evil_ready,tag=!evil_wait] if score #built evil.tmp matches 1 run function evil:player/return

# 3.5 подсказка через /trigger
execute as @a[scores={evil.help=1..}] run function evil:player/help

# 4. сцены — в каждом королевстве своё измерение
execute in evil:lucifenia as @a[tag=evil_ready,tag=!evil_wait,gamemode=adventure] at @s run function evil:story/router
execute in evil:elphegort as @a[tag=evil_ready,tag=!evil_wait,gamemode=adventure] at @s run function evil:story/router
execute in evil:marlon as @a[tag=evil_ready,tag=!evil_wait,gamemode=adventure] at @s run function evil:story/router

# 5. загадки и мини-игры (опрос кнопок и рычагов)
execute in evil:lucifenia as @a[tag=evil_seal] at @s run function evil:pz/seal_tick
execute in evil:elphegort as @a[tag=evil_bells] at @s run function evil:mg/bells_tick
execute in evil:marlon as @a[tag=evil_lock] at @s run function evil:pz/lock_tick
execute in evil:lucifenia as @a[tag=evil_tir] at @s run function evil:mg/tir_tick
