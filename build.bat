@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [*] Cai thu vien can thiet...
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :error
python build.py
if errorlevel 1 goto :error
echo.
echo File exe nam trong thu muc dist\
explorer dist
pause
exit /b 0
:error
echo [!] Co loi, xem thong bao o tren.
pause
exit /b 1
