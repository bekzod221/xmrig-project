# PowerShell build script for GPOfishmacro8.exe
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Building GPOfishmacro8.exe" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Install/upgrade PyInstaller
Write-Host "Installing/upgrading PyInstaller..." -ForegroundColor Yellow
python -m pip install --upgrade pyinstaller --quiet

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
python -m pip install -r requirements.txt --quiet

# Check if settings file exists
$settingsFile = "GPOsettings8.json"
$addDataArg = ""
if (Test-Path $settingsFile) {
    $addDataArg = "--add-data `"$settingsFile;.`""
    Write-Host "Found settings file, will include in build" -ForegroundColor Green
} else {
    Write-Host "Settings file not found (will be created on first run)" -ForegroundColor Yellow
}

# Build the executable
Write-Host ""
Write-Host "Building executable..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Gray

$buildArgs = @(
    "--onefile",
    "--windowed",
    "--name", "GPOfishmacro8",
    "--hidden-import=win32timezone",
    "--hidden-import=win32api",
    "--hidden-import=win32con",
    "--hidden-import=win32gui",
    "--hidden-import=winreg",
    "--hidden-import=pynput.mouse",
    "--hidden-import=pynput.keyboard",
    "--hidden-import=keyboard",
    "--hidden-import=mss",
    "--hidden-import=numpy",
    "--hidden-import=pyautogui",
    "--hidden-import=tkinter",
    "--hidden-import=tkinter.ttk",
    "--hidden-import=tkinter.messagebox",
    "--collect-all", "keyboard",
    "--collect-all", "mss",
    "--collect-all", "numpy",
    "--collect-all", "pyautogui",
    "--collect-all", "pynput",
    "GPOfishmacro8.py"
)

if ($addDataArg) {
    $buildArgs = $buildArgs + $addDataArg.Split(" ")
}

& pyinstaller @buildArgs

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Build failed!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Build successful!" -ForegroundColor Green
Write-Host "Executable location: dist\GPOfishmacro8.exe" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Read-Host "Press Enter to exit"

