# Автогенерация: tools/gen_story.py -> mg/bells_next.mcfunction
execute if score @s evil.mg matches 3 run function evil:mg/bells_win
execute if score @s evil.mg matches 1..2 run function evil:mg/bells_advance
