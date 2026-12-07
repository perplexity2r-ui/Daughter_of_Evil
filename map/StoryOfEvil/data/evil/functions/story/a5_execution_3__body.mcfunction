tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"dark_red"},{"text":"Колокол. Один удар.","color":"dark_red","italic":true}]
playsound minecraft:block.bell.use master @s ~ ~ ~ 3 0.4
function evil:fx/execution
schedule function evil:story/a5_twist 60t
