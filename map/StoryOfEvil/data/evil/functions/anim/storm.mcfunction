# Автогенерация: tools/gen_story.py -> anim/storm.mcfunction
# ─── Анимация: гроза над замком ────────────────────────────
time set 15000
weather thunder 600
playsound minecraft:entity.lightning_bolt.thunder master @a ~ ~ ~ 3 0.7
particle minecraft:campfire_signal_smoke ~ ~8 ~ 24 4 24 0.02 40
