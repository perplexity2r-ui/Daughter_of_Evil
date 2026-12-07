scoreboard players set @s evil.f2 2
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Ты молчишь. Молчание — тоже приказ, просто без печати.","color":"dark_red","italic":true}]
tellraw @s [{"text":"▍","color":"green"},{"text":"Микаэла","color":"green","bold":true},{"text":" — Почему ты так смотришь?..","color":"white"}]
schedule function evil:story/a2_fight_start 60t
