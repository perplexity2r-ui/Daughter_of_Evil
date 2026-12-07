scoreboard players add @s evil.wave 1
execute if score @s evil.wave matches 1 run function evil:story/a2_spawn_1
execute if score @s evil.wave matches 2 run function evil:story/a2_spawn_2
execute if score @s evil.wave matches 3 run function evil:story/a2_spawn_3
execute if score @s evil.wave matches 4 run function evil:story/a2_win
