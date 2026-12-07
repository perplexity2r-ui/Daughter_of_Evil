# ─── АКТ III: Марлон, порт ──────────────────────────────────
tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Порт Марлона. Соль, чайки и корабли, которым нечего терять.","color":"gray","italic":true}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"На пирсе стоит человек в синем плаще. Он смотрит на воду, а не на тебя.","color":"gray","italic":true}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"▍","color":"blue"},{"text":"Кайл","color":"blue","bold":true},{"text":" — Ты от неё. У тебя её почерк даже в том, как ты стоишь.","color":"white"}]
schedule function evil:story/a3_marlon_2 70t

# атмосфера: закат над морем
time set 12400
weather clear
particle minecraft:end_rod ~ ~8 ~ 16 4 16 0.02 60
