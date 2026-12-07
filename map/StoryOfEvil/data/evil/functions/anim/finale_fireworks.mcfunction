# Автогенерация: tools/gen_story.py -> anim/finale_fireworks.mcfunction
# ─── Анимация: салют в финале ──────────────────────────────
playsound minecraft:entity.firework_rocket.launch master @a ~ ~ ~ 2 1
schedule function evil:anim/finale_fireworks_b 20t
