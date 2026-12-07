tellraw @s [{"text":"▍","color":"blue"},{"text":"Кайл","color":"blue","bold":true},{"text":" — Я не люблю её. Не могу любить ту, кто считает людей сорняками.","color":"white"}]
tellraw @s [{"text":"▍","color":"blue"},{"text":"Кайл","color":"blue","bold":true},{"text":" — А Микаэла… она смеялась над моими шутками. Просто смеялась.","color":"white"}]
execute if score @s evil.f2 matches 1 run tellraw @s [{"text":"▍","color":"blue"},{"text":"Кайл","color":"blue","bold":true},{"text":" — Ты сказал ей бежать. Значит, ты ещё человек. Спасибо.","color":"white"}]
execute if score @s evil.f2 matches 2 run tellraw @s [{"text":"▍","color":"blue"},{"text":"Кайл","color":"blue","bold":true},{"text":" — Говорят, ты стоял и смотрел. Запомни это лицо. Оно теперь твоё.","color":"white"}]
tellraw @s [{"text":"▍","color":"blue"},{"text":"Кайл","color":"blue","bold":true},{"text":" — Передай ей письмо. И скажи: пусть больше не ищет меня.","color":"white"}]
function evil:items/letter
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Он уходит на корабле. А на западе, в красных скалах, уже точат мечи.","color":"gray","italic":true}]
effect give @s minecraft:blindness 1 0 true
execute in evil:lucifenia run tp @s -235 5 40 90 0
scoreboard players set @s evil.stage 8
tag @s remove evil_p
title @s times 10 50 10
title @s subtitle {"text":"Акт четвёртый","color":"gray","italic":true}
title @s title {"text":"КРАСНАЯ ЗАРЯ","color":"red","bold":true}
playsound minecraft:entity.villager.ambient master @s ~ ~ ~ 0.5 1
