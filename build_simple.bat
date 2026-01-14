@echo off
REM Simple build script for GPOfishmacro8.exe
echo Building GPOfishmacro8.exe...
pyinstaller --onefile --windowed --name "GPOfishmacro8" GPOfishmacro8.py
echo Done! Check dist\GPOfishmacro8.exe

