@echo off
cd /d %~dp0
rmdir /s /q build dist 2>nul
if not exist .venv\Scripts\python.exe (
    py -3.12 -m venv .venv 2>nul || py -3 -m venv .venv || goto err
)
set PY=.venv\Scripts\python.exe
%PY% -m pip install -r requirements.txt pyinstaller || goto err
%PY% -c "import PySide6.QtWebEngineWidgets" || goto err
%PY% -m PyInstaller --noconfirm --noconsole --onedir --name MapGenieMini --icon resources\icons\app.ico --add-data "resources;resources" main.py || goto err
echo.
echo Done: dist\MapGenieMini\MapGenieMini.exe
pause
exit /b 0
:err
echo.
echo Build failed. If PySide6 would not install, install Python 3.12 from python.org and run this again.
pause
exit /b 1