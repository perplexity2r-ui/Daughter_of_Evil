# Автогенерация: tools/gen_story.py -> pz/seal_pull2.mcfunction
# рычаг «печать дочери» (x −6): ждём первым
execute if score @s evil.pz matches 2 run function evil:pz/seal_fail
execute if score @s evil.pz matches 3 run function evil:pz/seal_fail
execute if score @s evil.pz matches 1 run function evil:pz/seal_step1
