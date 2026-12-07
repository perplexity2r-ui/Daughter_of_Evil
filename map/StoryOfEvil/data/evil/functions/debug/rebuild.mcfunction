# пересобрать мир с нуля: сбросить флаг сборки и перезапустить её
scoreboard players set #built evil.tmp 0
scoreboard players set #bstep evil.tmp 0
tellraw @a [{"text":"[Отладка] ", "color":"gray"},{"text":"Сборка мира перезапущена — стой на месте ~10 секунд.","color":"yellow"}]
