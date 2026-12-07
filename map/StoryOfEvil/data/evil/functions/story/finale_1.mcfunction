# ─── ЭПИЛОГ ─────────────────────────────────────────────────
tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Море у Марлона. Тихо так, что слышно, как дышит песок.","color":"gray","italic":true}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"В волнах качается бутылка. Внутри — письмо.","color":"gray","italic":true}]
function evil:items/regret
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Если ты это читаешь, значит, я всё-таки успела.","color":"white"}]
execute if score @s evil.f2 matches 1 run tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Микаэла жива. Я знаю. Это единственное, за что мне не стыдно.","color":"white"}]
execute if score @s evil.f2 matches 2 run tellraw @s [{"text":"▍","color":"gold"},{"text":"Рилиан","color":"gold","bold":true},{"text":" — Микаэлы больше нет. Я буду сажать деревья, пока не кончится земля.","color":"white"}]
schedule function evil:story/finale_2 100t

# атмосфера: рассвет
time set 23000
weather clear
particle minecraft:end_rod ~ ~4 ~ 12 2 12 0.02 40
