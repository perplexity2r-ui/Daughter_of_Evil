# ============================================================
#  Роутер сцен. Вызывается каждый тик из evil:tick.
#  tag evil_p = сцена уже запущена (замок от повторного запуска)
# ============================================================

execute as @a[scores={evil.stage=0},tag=!evil_p] run function evil:story/prologue_1
execute as @a[scores={evil.stage=1},tag=!evil_p] run function evil:story/a1_minister_1
execute as @a[scores={evil.stage=2},tag=!evil_p,tag=!evil_seal] run function evil:story/a1_allen_1

execute as @a[scores={evil.stage=3},tag=!evil_p,tag=!evil_bells] run function evil:story/a2_arrive_1
execute as @a[scores={evil.stage=4},tag=!evil_p] run function evil:story/a2_village_1
execute as @a[scores={evil.stage=5}] run function evil:story/a2_combat_tick
execute as @a[scores={evil.stage=6},tag=!evil_p] run function evil:story/a2_aftermath_1

execute as @a[scores={evil.stage=7},tag=!evil_p,tag=!evil_lock] run function evil:story/a3_marlon_1

execute as @a[scores={evil.stage=8},tag=!evil_p] run function evil:story/a4_camp_1
execute as @a[scores={evil.stage=9},tag=!evil_p,tag=!evil_siege] run function evil:story/a4_siege_1
execute as @a[scores={evil.stage=9},tag=evil_siege] run function evil:story/a4_combat_tick

execute as @a[scores={evil.stage=10},tag=!evil_p] run function evil:story/a5_capture_1
execute as @a[scores={evil.stage=11},tag=!evil_p] run function evil:story/a5_execution_1

execute as @a[scores={evil.stage=12},tag=!evil_p] run function evil:story/finale_1
