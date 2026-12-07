# Автогенерация: tools/gen_story.py -> anim/finale_fireworks_b.mcfunction
execute as @a[tag=evil_p] at @s run summon minecraft:firework_rocket ~ ~2 ~ {LifeTime:20,FireworksItem:{id:"minecraft:firework_rocket",Count:1b,tag:{Fireworks:{Flight:1b,Explosions:[{Type:1b,Colors:[I;11743532,15435844],Flicker:1b,Trail:1b}]}}}}
execute as @a[tag=evil_p] at @s run playsound minecraft:entity.firework_rocket.blast master @a ~ ~ ~ 2 1
