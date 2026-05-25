@echo off
echo === Building Translator App (PyInstaller) ===

python -m pip install -r requirements.txt
python -m pip install pyinstaller

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

python -m PyInstaller --onefile --windowed --name "TranslatorApp" --hidden-import pystray._win32 --hidden-import PIL._tkinter_finder main.py

echo.
echo ============================================
echo   Build complete! Output: dist\TranslatorApp.exe
echo   You may rename it to any name you like.
echo ============================================
pause
