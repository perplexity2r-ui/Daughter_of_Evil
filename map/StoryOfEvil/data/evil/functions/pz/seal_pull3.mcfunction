# Автогенерация: tools/gen_story.py -> pz/seal_pull3.mcfunction
# рычаг «печать королевства» (x 2): ждём третьим
execute if score @s evil.pz matches 1 run function evil:pz/seal_fail
execute if score @s evil.pz matches 2 run function evil:pz/seal_fail
execute if score @s evil.pz matches 3 run function evil:pz/seal_solve
