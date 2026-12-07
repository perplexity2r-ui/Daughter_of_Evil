# Автогенерация: tools/gen_story.py -> mg/bells_start.mcfunction
# ─── Мини-игра «Колокольчики»: старт ───────────────────────
tag @s add evil_bells
scoreboard players set @s evil.mg 1
scoreboard players set @s evil.i 0
scoreboard players set @s evil.t 0
scoreboard players set @s evil.pz 1
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text": "▍", "color": "green"}, {"text": "Микаэла", "color": "green", "bold": true}, {"text": " — Прежде чем говорить о деле… Клэрит, дай мне колокольчики.", "color": "white"}]
tellraw @s [{"text": "▍", "color": "white"}, {"text": "Клэрит", "color": "white", "bold": true}, {"text": " — Она проверяет всех. Не обижайся.", "color": "white"}]
tellraw @s [{"text": "◈ ", "color": "gray"}, {"text": "Четыре колокольчика вспыхивают по очереди. Повтори мелодию — нажимай кнопки под теми, что светились, в том же порядке.", "color": "gray", "italic": true}]
schedule function evil:mg/bells_play 40t
execute in evil:elphegort run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2
