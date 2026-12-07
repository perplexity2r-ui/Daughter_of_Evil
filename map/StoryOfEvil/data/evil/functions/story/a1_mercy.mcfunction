scoreboard players set @s evil.flag 1
tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Отпустить? — пауза. — Забавно. Я сегодня добрая.","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Министр выдыхает так, будто ему вернули жизнь.","color":"gray","italic":true}]
playsound minecraft:entity.villager.yes master @s ~ ~ ~ 1 1
scoreboard players set @s evil.stage 2
tag @s remove evil_p
function evil:pz/seal_start
