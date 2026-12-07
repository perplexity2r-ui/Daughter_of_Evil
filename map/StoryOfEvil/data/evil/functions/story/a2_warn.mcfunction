scoreboard players set @s evil.f2 1
tellraw @s [{"text":"▍","color":"green"},{"text":"Микаэла","color":"green","bold":true},{"text":" — Бежать? От кого?.. — и вдруг понимает. — Ах. От неё.","color":"white"}]
tellraw @s [{"text":"▍","color":"white"},{"text":"Клэрит","color":"white","bold":true},{"text":" — Я её спрячу. А ты… не иди за нами.","color":"white"}]
tellraw @s [{"text":"◈ ","color":"gray"},{"text":"Они уходят в лес. Через минуту на деревню падает тень знамён.","color":"gray","italic":true}]
schedule function evil:story/a2_fight_start 60t
