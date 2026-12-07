#!/usr/bin/env bash
# Собирает готовый датапак в dist/
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
python3 - <<'PY'
import os, zipfile
src = "map/StoryOfEvil"
out = "dist/Story_of_Evil_1.16.5_datapack.zip"
if os.path.exists(out):
    os.remove(out)
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(src):
        for f in sorted(files):
            p = os.path.join(root, f)
            z.write(p, os.path.relpath(p, src))
            n += 1
print(f"{out}: {n} файлов, {os.path.getsize(out)//1024} КБ")
PY
python3 tools/make_world.py
