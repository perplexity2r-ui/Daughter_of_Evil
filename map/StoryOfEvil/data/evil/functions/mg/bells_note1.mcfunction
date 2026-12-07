# Автогенерация: tools/gen_story.py -> mg/bells_note1.mcfunction
# нота 1: вспыхивает колокольчик x=10
execute in evil:elphegort run setblock 10 68 238 minecraft:glowstone
execute in evil:elphegort run playsound minecraft:block.note_block.bell master @a[tag=evil_bells] 10.5 67 241 2 1.05
execute in evil:elphegort run particle minecraft:crit 10.5 67.5 239 0.3 0.3 0.3 0.02 12
schedule function evil:mg/bells_off1 8t
