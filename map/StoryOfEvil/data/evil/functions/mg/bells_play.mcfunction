# Автогенерация: tools/gen_story.py -> mg/bells_play.mcfunction
# проигрывание мелодии текущего раунда (глобально)
execute as @a[tag=evil_bells] run scoreboard players set @s evil.pz 1
execute if entity @a[tag=evil_bells,scores={evil.mg=1}] run function evil:mg/bells_seq1
execute if entity @a[tag=evil_bells,scores={evil.mg=2}] run function evil:mg/bells_seq2
execute if entity @a[tag=evil_bells,scores={evil.mg=3}] run function evil:mg/bells_seq3
