@echo off
chcp 65001 > nul
title PRENATAL SKRINING TIZIMI
color 0A

echo ================================================================================
echo                    👶 PRENATAL SKRINING TIZIMI
echo                    🏥 Навоий вилоят перинатал маркази
echo ================================================================================
echo.
echo 📅 Сана: %date%
echo 🕒 Вақт: %time%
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

:: Кешни тозалаш (ихтиёрий)
echo 🧹 Кеш тозаланяпти...
if exist "%USERPROFILE%\.streamlit\cache" (
    rmdir /s /q "%USERPROFILE%\.streamlit\cache" 2>nul
)

:: Дастурни ишга тушириш
echo.
echo 🚀 Дастур ишга туширилмоқда...
echo.
echo 🌐 http://localhost:8501
echo.

if exist main.py (
    streamlit run main.py --server.maxUploadSize 10 --server.maxMessageSize 100 --logger.level error
) else (
    if exist app.py (
        streamlit run app.py --server.maxUploadSize 10 --server.maxMessageSize 100 --logger.level error
    ) else (
        echo ❌ main.py ёки app.py топилмади!
        echo.
        echo Қуйидаги файллар мавжуд:
        dir *.py /b
        echo.
        pause
        exit /b 1
    )
)

pause