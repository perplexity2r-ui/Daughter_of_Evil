# Автогенерация: tools/gen_story.py -> pz/seal_pull1.mcfunction
# рычаг «печать отца» (x −14): ждём вторым
execute if score @s evil.pz matches 1 run function evil:pz/seal_fail
execute if score @s evil.pz matches 3 run function evil:pz/seal_fail
execute if score @s evil.pz matches 2 run function evil:pz/seal_step2
