# ============================================================
#  Story of Evil — Дочь зла. Инициализация (запускается при загрузке мира)
# ============================================================

# --- счётчики ------------------------------------------------
scoreboard objectives add evil.stage dummy "Этап истории"
scoreboard objectives add evil.flag dummy "Выбор игрока"
scoreboard objectives add evil.f2 dummy "Выбор игрока II"
scoreboard objectives add evil.wave dummy "Волна боя"
scoreboard objectives add evil.tmp dummy
scoreboard objectives add evil.kills dummy "Побеждено"
scoreboard objectives add evil.pz dummy "Загадки"
scoreboard objectives add evil.mg dummy "Мини-игры"
scoreboard objectives add evil.i dummy
scoreboard objectives add evil.t dummy
scoreboard objectives add evil.hits dummy
scoreboard objectives add evil.q dummy
scoreboard objectives add evil.rid dummy
scoreboard objectives add evil.d1 dummy
scoreboard objectives add evil.d2 dummy
scoreboard objectives add evil.d3 dummy
scoreboard objectives add evil.rp dummy "Очки"

# --- правила мира --------------------------------------------
gamerule doMobSpawning false
gamerule doDaylightCycle false
gamerule doWeatherCycle false
gamerule keepInventory true
gamerule mobGriefing false
gamerule doFireTick false
gamerule doImmediateRespawn true
gamerule announceAdvancements false
gamerule naturalRegeneration true
gamerule randomTickSpeed 3
gamerule commandBlockOutput false
gamerule logAdminCommands false
gamerule sendCommandFeedback false
gamerule showDeathMessages true
# --- границы королевств: 20 500 × 20 500 блоков -----------------
worldborder center 0 0
worldborder set 20500
worldborder damage amount 0.4
worldborder warning distance 40

difficulty normal
time set 6000
weather clear 1000000

# --- сборка мира (пошагово, см. evil:tick -> evil:build/step) ----
execute unless score #built evil.tmp matches 1 run scoreboard players set #bstep evil.tmp 0

# --- команды-помощники --------------------------------------
scoreboard objectives add evil.help trigger

tellraw @a {"text":"[Story of Evil] Мир загружен. Добро пожаловать в Люцифению.","color":"gold"}
