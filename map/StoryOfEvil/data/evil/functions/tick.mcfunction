# ============================================================
#  Тик-роутер. Порядок важен:
#   1) пошаговая сборка мира
#   2) подключение новых игроков и ожидание сборки
#   3) возврат игроков в измерение истории
#   4) запуск сцен
# ============================================================

# 1. сборка мира (пока #built != 1)
execute if score #built evil.tmp matches 0 run function evil:build/step
execute as @a[tag=evil_wait] at @s if score #built evil.tmp matches 1 run function evil:player/enter

# 2. новый игрок
execute as @a[tag=!evil_ready] run function evil:player/join

# 3. возврат в измерение истории (первый вход и смерть)
execute as @a[tag=evil_ready,tag=!evil_wait,y=56,dy=200] at @s if score #built evil.tmp matches 1 run function evil:player/return

# 3.5 подсказка через /trigger
execute as @a[scores={evil.help=1..}] run function evil:player/help

# 4. сцены
execute as @a[tag=evil_ready,tag=!evil_wait,gamemode=adventure,x=-400,y=-10,z=-120,dx=900,dy=70,dz=700] at @s run function evil:story/router
