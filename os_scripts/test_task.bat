@echo off
cd /d "%~dp0.."
echo Task: Y[i] = ror(X[i], S[i]) for vectors of length 10
echo   X: 400-409, S: 410-419, Y: 420-429

for %%t in (task1 task2 task3) do (
    echo.
    echo ===== programs\%%t.json =====
    python src\main.py asm programs\%%t.json out\%%t.bin
    python src\main.py run out\%%t.bin out\%%t.xml --range 400-429
)
