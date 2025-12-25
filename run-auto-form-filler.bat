@echo off
REM Проверяем наличие Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo Python не установлен или не найден. Установите Python или добавьте его в PATH
    pause
    exit
)

REM Запускаем Python-скрипт
python auto-form-filler.py

REM Ждем нажатия клавиши
pause
