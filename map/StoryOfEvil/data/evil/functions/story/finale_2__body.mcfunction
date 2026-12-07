tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ты кладёшь письмо обратно в бутылку и бросаешь её дальше, чем видит глаз.","color":"gray","italic":true}]
tellraw @s [{"text":"","color":"white"}]
function evil:items/chalice
scoreboard players set @s evil.stage 13
tag @s remove evil_p
title @s times 20 100 40
title @s subtitle {"text":"Ты прошёл историю до конца","color":"gray","italic":true}
title @s title {"text":"КОНЕЦ ПЕРВОЙ ГЛАВЫ","color":"gold","bold":true}
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
schedule function evil:story/credits 120t
