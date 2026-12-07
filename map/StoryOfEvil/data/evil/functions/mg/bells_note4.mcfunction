# Автогенерация: tools/gen_story.py -> mg/bells_note4.mcfunction
# нота 4: вспыхивает колокольчик x=16
execute in evil:elphegort run setblock 16 68 238 minecraft:glowstone
execute in evil:elphegort run playsound minecraft:block.note_block.bell master @a[tag=evil_bells] 16.5 67 241 2 1.80
execute in evil:elphegort run particle minecraft:crit 16.5 67.5 239 0.3 0.3 0.3 0.02 12
schedule function evil:mg/bells_off4 8t
