@echo off
cd /d "%~dp0.."

echo ===== 1. Copy array 200-209 to 210-219 (write) =====
python src\main.py asm programs\copy.json out\copy.bin
python src\main.py run out\copy.bin out\copy.xml --range 200-219

echo ===== 2. Copy through pointers (read) =====
python src\main.py asm programs\copy_read.json out\copy_read.bin
python src\main.py run out\copy_read.bin out\copy_read.xml --range 200-224

echo ===== 3. Errors =====
python src\main.py run out\copy.bin out\error.xml --range 20-10
python src\main.py run out\copy.bin out\error.xml --range 1-99999
python src\main.py run out\nope.bin out\error.xml --range 1-2
