# ─── АКТ IV: лагерь революции ───────────────────────────────
tag @s add evil_p
tellraw @s [{"text":"","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Красный лагерь. Здесь спят на земле, но просыпаются с именем.","color":"gray","italic":true}]
tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Красная заря. Так мы себя называем. Пафосно, зато честно.","color":"white"}]
tellraw @s [{"text":"▍","color":"red"},{"text":"Жермен","color":"red","bold":true},{"text":" — Я знаю, с чьим указом ты ходишь. Ткань видно из-под плаща.","color":"white"}]
schedule function evil:story/a4_camp_2 80t

# атмосфера: дождь и красный закат
time set 15000
weather rain 900
particle minecraft:campfire_signal_smoke ~ ~2 ~ 12 2 12 0.01 30
