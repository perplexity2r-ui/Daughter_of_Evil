# Автогенерация: tools/gen_story.py -> mg/score.mcfunction
tellraw @s [{"text": "¤ ", "color": "gold"}, {"text": "Очки: ", "color": "gray"}, {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.rp"}}], "color": "gold"}, {"text": "   ·   этап: ", "color": "gray"}, {"text": "", "extra": [{"score": {"name": "@s", "objective": "evil.stage"}}], "color": "yellow"}]
playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.3
