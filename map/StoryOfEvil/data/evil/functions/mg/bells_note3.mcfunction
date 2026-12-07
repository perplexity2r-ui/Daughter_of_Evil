# Автогенерация: tools/gen_story.py -> mg/bells_note3.mcfunction
# нота 3: вспыхивает колокольчик x=14
execute in evil:elphegort run setblock 14 68 238 minecraft:glowstone
execute in evil:elphegort run playsound minecraft:block.note_block.bell master @a[tag=evil_bells] 14.5 67 241 2 1.55
execute in evil:elphegort run particle minecraft:crit 14.5 67.5 239 0.3 0.3 0.3 0.02 12
schedule function evil:mg/bells_off3 8t
