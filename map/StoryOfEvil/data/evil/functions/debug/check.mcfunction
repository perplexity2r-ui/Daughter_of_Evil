# диагностика: загрузился ли датапак, есть ли измерения, собрался ли мир
# (execute if dimension появился только в 1.19.4 — для 1.16.5 проверяем успехом команды)
scoreboard players set #dim1 evil.tmp 0
scoreboard players set #dim2 evil.tmp 0
scoreboard players set #dim3 evil.tmp 0
execute store success score #dim1 evil.tmp run execute in evil:lucifenia run time query daytime
execute store success score #dim2 evil.tmp run execute in evil:elphegort run time query daytime
execute store success score #dim3 evil.tmp run execute in evil:marlon run time query daytime
tellraw @s [{"text":"[Story of Evil] ","color":"gold"},{"text":"датапак загружен и работает.","color":"green"}]
tellraw @s [{"text":"  этап: ","color":"gray"},{"score":{"name":"@s","objective":"evil.stage"},"color":"yellow"},{"text":"   сборка мира: ","color":"gray"},{"score":{"name":"#built","objective":"evil.tmp"},"color":"yellow"},{"text":" (1 = готово)","color":"dark_gray"}]
execute if score #dim1 evil.tmp matches 1 run tellraw @s [{"text":"  ✓ ","color":"green"},{"text":"evil:lucifenia","color":"white"}]
execute unless score #dim1 evil.tmp matches 1 run tellraw @s [{"text":"  ✗ ","color":"red"},{"text":"evil:lucifenia НЕ создано — нужен клиент ровно 1.16.5","color":"red"}]
execute if score #dim2 evil.tmp matches 1 run tellraw @s [{"text":"  ✓ ","color":"green"},{"text":"evil:elphegort","color":"white"}]
execute unless score #dim2 evil.tmp matches 1 run tellraw @s [{"text":"  ✗ ","color":"red"},{"text":"evil:elphegort НЕ создано","color":"red"}]
execute if score #dim3 evil.tmp matches 1 run tellraw @s [{"text":"  ✓ ","color":"green"},{"text":"evil:marlon","color":"white"}]
execute unless score #dim3 evil.tmp matches 1 run tellraw @s [{"text":"  ✗ ","color":"red"},{"text":"evil:marlon НЕ создано","color":"red"}]
tellraw @s [{"text":"  если сборка стоит на 0, а измерений нет — это версия игры. ","color":"gray"},{"text":"/function evil:debug/rebuild","color":"yellow","clickEvent":{"action":"run_command","value":"function evil:debug/rebuild"}}]
scoreboard players reset #dim1 evil.tmp
scoreboard players reset #dim2 evil.tmp
scoreboard players reset #dim3 evil.tmp
