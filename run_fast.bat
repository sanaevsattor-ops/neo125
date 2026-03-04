@echo off
chcp 65001 > nul
title PRENATAL SKRINING - TEZKOR
color 0B

echo ================================================================================
echo                    🚀 PRENATAL SKRINING - TEZKOR ISHGA TUSHIRISH
echo                    👶 Навоий вилоят перинатал маркази
echo ================================================================================
echo.

:: Виртуал муҳитни текшириш
if not exist venv (
    echo ⚠️ Виртуал муҳит топилмади!
    echo 🔧 Илтимос, аввал fix_and_run.bat ни ишга туширинг
    echo.
    pause
    exit /b 1
)

:: Виртуал муҳитни фаоллаштириш
call venv\Scripts\activate.bat

:: Асосий файлни аниқлаш
set "MAIN_FILE="
if exist main.py set "MAIN_FILE=main.py"
if exist app.py set "MAIN_FILE=app.py"

if "%MAIN_FILE%"=="" (
    echo ❌ main.py ёки app.py топилмади!
    echo.
    echo Қуйидаги файллар мавжуд:
    dir *.py /b
    echo.
    pause
    exit /b 1
)

echo ✅ Асосий файл: %MAIN_FILE%
echo.
echo 🚀 Дастур ишга туширилмоқда...
echo.
echo 🌐 http://localhost:8501
echo.
echo ⚡ Оптималлаштирилган параметрлар билан:
echo    - Кеш тозаланди
echo    - Максимал юклаш: 10 MB
echo    - Лог даражаси: error
echo.

:: Streamlit серверини оптималлаштирилган параметрлар билан ишга тушириш
streamlit run %MAIN_FILE% --server.maxUploadSize 10 --server.maxMessageSize 100 --logger.level error --browser.gatherUsageStats false

pause