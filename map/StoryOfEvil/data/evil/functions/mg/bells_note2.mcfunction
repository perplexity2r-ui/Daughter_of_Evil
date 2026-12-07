# Автогенерация: tools/gen_story.py -> mg/bells_note2.mcfunction
# нота 2: вспыхивает колокольчик x=12
execute in evil:elphegort run setblock 12 68 238 minecraft:glowstone
execute in evil:elphegort run playsound minecraft:block.note_block.bell master @a[tag=evil_bells] 12.5 67 241 2 1.30
execute in evil:elphegort run particle minecraft:crit 12.5 67.5 239 0.3 0.3 0.3 0.02 12
schedule function evil:mg/bells_off2 8t
