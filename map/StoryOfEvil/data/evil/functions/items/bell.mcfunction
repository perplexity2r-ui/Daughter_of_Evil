# Автогенерация: tools/gen_story.py -> items/bell.mcfunction
# «Серебряный колокольчик» — награда за мелодию
give @s minecraft:bell{CustomModelData:207,display:{Name:'{"text":"Серебряный колокольчик","color":"aqua","italic":false}',Lore:['{"text":"Если станет совсем тихо — позвони.","color":"gray","italic":true}','{"text":"Микаэла, Эльфегорт","color":"dark_gray","italic":true}']}}
tellraw @s [{"text": "♫ ", "color": "aqua"}, {"text": "Колокольчик — в инвентаре.", "color": "gray", "italic": true}]
