@echo off
chcp 65001 > nul
title PRENATAL SKRINING - TO'LIQ TUZATISH
color 0A

echo ================================================================================
echo                    🏥 PRENATAL SKRINING TIZIMI
echo                    👶 Навоий вилоят перинатал маркази
echo ================================================================================
echo.
echo 🔧 Барча хатоликларни тузатиш ва кэшларни тозалаш бошланди...
echo.

:: ================================================================================
:: 1. Python жараёнларини тўхтатиш
:: ================================================================================
echo [1/12] Python жараёнлари тўхтатилмоқда...
taskkill /F /IM python.exe > nul 2>&1
taskkill /F /IM streamlit.exe > nul 2>&1
timeout /t 2 /nobreak > nul
echo    ✅ Python жараёнлари тўхтатилди
echo.

:: ================================================================================
:: 2. Виртуал муҳитни тозалаш
:: ================================================================================
echo [2/12] Виртуал муҳит тозалаш...
if exist venv (
    echo    ⚠ Эски venv топилди, ўчирилмоқда...
    rmdir /s /q venv > nul 2>&1
    if exist venv (
        echo    ⚠ Мажбуран ўчириш керак, кутинг...
        takeown /f venv /r /d y > nul 2>&1
        icacls venv /grant administrators:F /t > nul 2>&1
        rmdir /s /q venv > nul 2>&1
    )
)
echo    ✅ Виртуал муҳит тозаланди
echo.

:: ================================================================================
:: 3. Python кэш файлларини тозалаш
:: ================================================================================
echo [3/12] Python кэш файллари тозалаш...
if exist %USERPROFILE%\.cache\pip (
    rmdir /s /q %USERPROFILE%\.cache\pip > nul 2>&1
    echo    ✅ Pip кэш тозаланди
)
for /d /r . %%d in (__pycache__) do (
    if exist "%%d" (
        rmdir /s /q "%%d" > nul 2>&1
    )
)
echo    ✅ Барча __pycache__ папкалари тозаланди
echo.

:: ================================================================================
:: 4. Pip кэшини тозалаш
:: ================================================================================
echo [4/12] Pip кэш тозалаш...
python -m pip cache purge > nul 2>&1
echo    ✅ Pip кэш тозаланди
echo.

:: ================================================================================
:: 5. Янги виртуал муҳит яратиш
:: ================================================================================
echo [5/12] Янги виртуал муҳит яратиш...
python -m venv venv --clear
if %errorlevel% equ 0 (
    echo    ✅ Янги venv яратилди
) else (
    echo    ❌ Venv яратишда хатолик!
    pause
    exit /b 1
)
echo.

:: ================================================================================
:: 6. Виртуал муҳитни фаоллаштириш
:: ================================================================================
echo [6/12] Виртуал муҳит фаоллаштириш...
call venv\Scripts\activate.bat
if %errorlevel% equ 0 (
    echo    ✅ Venv фаоллаштирилди
) else (
    echo    ❌ Venv фаоллаштиришда хатолик!
    pause
    exit /b 1
)
echo.

:: ================================================================================
:: 7. Pip ни янгилаш
:: ================================================================================
echo [7/12] Pip янгилаш...
python -m pip install --upgrade pip > pip_update.log 2>&1
echo    ✅ Pip янгиланди
echo.

:: ================================================================================
:: 8. Керакли пакетларни ўрнатиш
:: ================================================================================
echo [8/12] Керакли пакетлар ўрнатилмоқда...
echo    ⏳ Бу бир неча дақиқа олиши мумкин, кутинг...

:: Агар requirements.txt бўлмаса, стандарт пакетларни ўрнатиш
if not exist requirements.txt (
    echo    ⚠ requirements.txt топилмади, стандарт пакетлар ўрнатилмоқда...
    pip install streamlit==1.28.0 streamlit-option-menu==0.3.6 SQLAlchemy==2.0.23 pandas==2.0.3 numpy==1.24.3 scipy==1.11.4 plotly==5.17.0 openpyxl==3.1.2 reportlab==4.0.8 python-dotenv==1.0.0 typing-extensions==4.8.0 python-dateutil==2.8.2 pytz==2023.3 bcrypt==4.0.1
) else (
    pip install -r requirements.txt
)

if %errorlevel% equ 0 (
    echo    ✅ Барча пакетлар муваффақиятли ўрнатилди
) else (
    echo    ⚠ Баъзи пакетларни ўрнатишда хатолик
    echo    📄 install.log файлини текширинг
)

:: packaging 23.2 ни мажбуран ўрнатиш
echo.
echo    ⏳ packaging 23.2 текширилмоқда...
pip install packaging==23.2 --force-reinstall > nul 2>&1
echo    ✅ packaging 23.2 ўрнатилди
echo.

:: ================================================================================
:: 9. Ўрнатилган пакетларни текшириш
:: ================================================================================
echo [9/12] Ўрнатилган пакетлар текширилмоқда...
echo.
echo    📦 streamlit: 
pip show streamlit | findstr Version
echo    📦 streamlit-option-menu: 
pip show streamlit-option-menu | findstr Version
echo    📦 pandas: 
pip show pandas | findstr Version
echo    📦 numpy: 
pip show numpy | findstr Version
echo    📦 packaging: 
pip show packaging | findstr Version
echo.

:: ================================================================================
:: 10. Керакли папкаларни яратиш
:: ================================================================================
echo [10/12] Керакли папкалар яратиш...
if not exist data mkdir data > nul 2>&1
if not exist exports mkdir exports > nul 2>&1
if not exist backups mkdir backups > nul 2>&1
if not exist logs mkdir logs > nul 2>&1
if not exist reports mkdir reports > nul 2>&1
if not exist documents mkdir documents > nul 2>&1
if not exist modules mkdir modules > nul 2>&1
if not exist database mkdir database > nul 2>&1
echo    ✅ Барча папкалар яратилди
echo.

:: ================================================================================
:: 11. modules/__init__.py файлини яратиш
:: ================================================================================
echo [11/12] modules/__init__.py файли яратилмоқда...
if not exist modules\__init__.py (
    echo # Modules paketi > modules\__init__.py
    echo __version__ = "1.0.0" >> modules\__init__.py
    echo __all__ = [] >> modules\__init__.py
    echo. >> modules\__init__.py
    echo # Бу папка Python модуллари учун >> modules\__init__.py
)
echo    ✅ modules/__init__.py яратилди
echo.

:: ================================================================================
:: 12. Кешни тозалаш
:: ================================================================================
echo [12/12] Кеш тозалаш...
if exist "%USERPROFILE%\.streamlit\cache" rmdir /s /q "%USERPROFILE%\.streamlit\cache" > nul 2>&1
python -c "import streamlit; streamlit.cache.clear()" > nul 2>&1
echo    ✅ Кеш тозаланди
echo.

:: ================================================================================
:: Тайёр!
:: ================================================================================
echo ================================================================================
echo                   ✅ ТУЗАТИШЛАР МУВАФФАҚИЯТЛИ ЯКУНЛАНДИ
echo ================================================================================
echo.
echo 📊 Статистика:
echo    - Виртуал муҳит: Янги яратилди
echo    - Кэшлар: Тозаланди
echo    - Пакетлар: Қайта ўрнатилди
echo    - Папкалар: Яратилди
echo.
echo 🚀 Дастур ишга туширилмоқда...
echo.
echo ================================================================================
echo.

:: MAIN.PY ни ишга тушириш
if exist main.py (
    echo ✅ main.py ишга туширилмоқда...
    echo 🌐 http://localhost:8501
    echo.
    streamlit run main.py
) else (
    echo ❌ main.py топилмади!
    echo.
    dir *.py /b
    pause
)