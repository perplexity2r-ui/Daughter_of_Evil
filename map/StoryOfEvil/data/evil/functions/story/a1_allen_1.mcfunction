# ─── АКТ I: слуга с лицом принцессы ─────────────────────────
tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Из тени колонн выходит слуга. У него то же лицо, что у принцессы.","color":"gray","italic":true}]
tellraw @s [{"text":"▍","color":"aqua"},{"text":"Аллен","color":"aqua","bold":true},{"text":" — Простите. Я всего лишь слуга. Меня зовут Аллен.","color":"white"}]
tellraw @s [{"text":"▍","color":"aqua"},{"text":"Аллен","color":"aqua","bold":true},{"text":" — Вам поручили дело, о котором потом не рассказывают.","color":"white"}]
schedule function evil:story/a1_allen_2 70t
