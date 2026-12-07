# ─── АКТ V: пленение ────────────────────────────────────────
tag @s add evil_p
tag @s add cam
gamemode spectator @s
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Тронный зал. Свечи догорели. Кто-то уже снял знамёна.","color":"gray","italic":true}]
execute in evil:lucifenia run function evil:cam/c1
