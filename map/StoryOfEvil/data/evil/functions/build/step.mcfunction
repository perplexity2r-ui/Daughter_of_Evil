# Пошаговая сборка мира: одна операция за тик
scoreboard players add #bstep evil.tmp 1
execute if score #bstep evil.tmp matches 1 run function evil:build/load_capital
execute if score #bstep evil.tmp matches 7 run function evil:build/castle
execute if score #bstep evil.tmp matches 8 run function evil:build/city
execute if score #bstep evil.tmp matches 9 run function evil:build/wild_capital
execute if score #bstep evil.tmp matches 10 run function evil:build/unload_capital
execute if score #bstep evil.tmp matches 11 run function evil:build/load_south
execute if score #bstep evil.tmp matches 17 run function evil:build/wild_south
execute if score #bstep evil.tmp matches 18 run function evil:build/unload_south
execute if score #bstep evil.tmp matches 19 run function evil:build/load_elphegort
execute if score #bstep evil.tmp matches 25 run function evil:build/elphegort
execute if score #bstep evil.tmp matches 26 run function evil:build/unload_elphegort
execute if score #bstep evil.tmp matches 27 run function evil:build/load_marlon
execute if score #bstep evil.tmp matches 33 run function evil:build/marlon
execute if score #bstep evil.tmp matches 34 run function evil:build/wild_marlon
execute if score #bstep evil.tmp matches 35 run function evil:build/unload_marlon
execute if score #bstep evil.tmp matches 36 run function evil:build/load_camp
execute if score #bstep evil.tmp matches 42 run function evil:build/camp
execute if score #bstep evil.tmp matches 43 run function evil:build/wild_camp
execute if score #bstep evil.tmp matches 44 run function evil:build/unload_camp
execute if score #bstep evil.tmp matches 45 run function evil:build/load_west
execute if score #bstep evil.tmp matches 51 run function evil:build/wild_west
execute if score #bstep evil.tmp matches 52 run function evil:build/unload_west
execute if score #bstep evil.tmp matches 57 run function evil:build/finish
