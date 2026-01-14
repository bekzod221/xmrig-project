@echo off
echo ========================================
echo Building GPOfishmacro8.exe
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Install/upgrade PyInstaller
echo Installing PyInstaller...
python -m pip install --upgrade pyinstaller

REM Install dependencies
echo Installing dependencies...
python -m pip install -r requirements.txt

REM Build the executable
echo.
echo Building executable...
pyinstaller --onefile ^
    --windowed ^
    --name "GPOfishmacro8" ^
    --icon=NONE ^
    --add-data "GPOsettings8.json;." 2>nul ^
    --hidden-import=win32timezone ^
    --hidden-import=win32api ^
    --hidden-import=win32con ^
    --hidden-import=win32gui ^
    --hidden-import=winreg ^
    --hidden-import=pynput.mouse ^
    --hidden-import=pynput.keyboard ^
    --hidden-import=keyboard ^
    --hidden-import=mss ^
    --hidden-import=numpy ^
    --hidden-import=pyautogui ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.messagebox ^
    --collect-all keyboard ^
    --collect-all mss ^
    --collect-all numpy ^
    --collect-all pyautogui ^
    --collect-all pynput ^
    GPOfishmacro8.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build successful!
echo Executable location: dist\GPOfishmacro8.exe
echo ========================================
pause

