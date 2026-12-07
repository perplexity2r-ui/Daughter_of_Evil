# Автогенерация: tools/gen_story.py -> mg/tir_to_siege.mcfunction
# переход к штурму замка
tag @s remove evil_p
function evil:player/tp_court
scoreboard players set @s evil.stage 9
tag @s remove evil_siege
scoreboard players set @s evil.wave 0
title @s times 10 50 10
title @s subtitle {"text": "Акт пятый", "color": "gray", "italic": true}
title @s title {"text": "ШТУРМ", "color": "gold", "bold": true}
execute in evil:lucifenia run playsound minecraft:entity.raid.horn master @s ~ ~ ~ 2 0.8
function evil:anim/storm
