# ─── АКТ I: аудиенция ────────────────────────────────────────
tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Тронный зал. Свечи, мрамор и запах страха.","color":"gray","italic":true}]
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"▍","color":"dark_red"},{"text":"Министр","color":"yellow","bold":true},{"text":" — Ваше Высочество, казна пуста. Народ ест кору.","color":"white"}]
tellraw @s [{"text":"▍","color":"dark_red"},{"text":"Министр","color":"yellow","bold":true},{"text":" — Дозвольте открыть зернохранилища. Это… разумно.","color":"white"}]
schedule function evil:story/a1_minister_2 80t

# атмосфера: утро в тронном зале
time set 6000
weather clear
