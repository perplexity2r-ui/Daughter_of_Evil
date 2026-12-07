# Автогенерация: tools/gen_story.py -> mg/tir_win.mcfunction
# пять из пяти — победа
scoreboard players set @s evil.pz 100
tag @s remove evil_tir
scoreboard players add @s evil.rp 20
execute in evil:lucifenia run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
execute in evil:lucifenia run particle minecraft:firework ~ ~2 ~ 20 1 20 0.2 30
give @s minecraft:arrow 24
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "▍", "color": "red"}, {"text": "Жермен", "color": "red", "bold": true}, {"text": " — Пять из пяти. Возьми ещё стрел — на стенах их понадобится много.", "color": "white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Он поднимает руку. Лагерь начинает двигаться: штурмовые лестницы, катапульты, красные шарфы.", "color": "gray", "italic": true}]
tellraw @s [{"text":"","color":"white"}]
execute if score @s evil.stage matches 8 run function evil:mg/tir_to_siege
