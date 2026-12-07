# Автогенерация: tools/gen_story.py -> items/seal.mcfunction
# «Печать Совета» — награда за загадку трёх печатей
give @s minecraft:gold_nugget{CustomModelData:206,Enchantments:[{id:"minecraft:vanishing_curse",lvl:1}],display:{Name:'{"text":"Печать Совета","color":"gold","italic":false}',Lore:['{"text":"Ею скрепляли указы до неё. Пахнет воском и гарью.","color":"gray","italic":true}','{"text":"Три печати: дочь, отец, корона.","color":"dark_gray","italic":true}']}}
tellraw @s [{"text": "★ ", "color": "gold"}, {"text": "Печать Совета — в инвентаре.", "color": "gray", "italic": true}]
