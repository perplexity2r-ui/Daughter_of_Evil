# ─── АКТ II: Эльфегорт ──────────────────────────────────────
tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Эльфегорт. Здесь пахнет травой, а не порохом.","color":"gray","italic":true}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Тысячелетнее древо стоит на холме, и его листья шепчут что-то на чужом языке.","color":"dark_green","italic":true}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"▍","color":"white"},{"text":"Девушка с белыми волосами","color":"white","bold":true},{"text":" — Ты не из наших.","color":"white"}]
tellraw @s [{"text":"▍","color":"white"},{"text":"Клэрит","color":"white","bold":true},{"text":" — У тебя глаза человека, который пришёл с приказом.","color":"white"}]
tellraw @s [{"text":"▍","color":"green"},{"text":"Зелёноволосая девушка","color":"green","bold":true},{"text":" — Не пугай гостя, Клэрит. Хочешь яблоко? Оно кислое. Как я.","color":"white"}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ты узнаёшь её сразу: Микаэла. Та, из-за которой горит приказ в кармане.","color":"gray","italic":true}]
playsound minecraft:entity.villager.ambient master @s ~ ~ ~ 0.6 1.3
scoreboard players set @s evil.stage 4
tag @s remove evil_p

# атмосфера: зелёный полдень
time set 3800
weather clear
particle minecraft:end_rod ~ ~6 ~ 14 5 14 0.02 80
particle minecraft:composter ~ ~1 ~ 10 1 10 0.02 40
