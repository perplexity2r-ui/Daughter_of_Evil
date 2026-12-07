# Автогенерация: tools/gen_story.py -> anim/sunrise.mcfunction
# ─── Анимация: рассвет (три такта) ─────────────────────────
time set 22500
weather clear 1000000
particle minecraft:end_rod ~ ~6 ~ 20 4 20 0.02 60
schedule function evil:anim/sunrise_b 60t
