# Quick Build Guide for GPOfishmacro8.exe

## ⚡ Fastest Way to Build

### On Windows:

1. **Open Command Prompt or PowerShell** in this folder
2. **Run one of these:**

   **Option A - Automated (Recommended):**
   ```batch
   build_exe.bat
   ```

   **Option B - PowerShell:**
   ```powershell
   .\build_exe.ps1
   ```

   **Option C - Simple:**
   ```batch
   build_simple.bat
   ```

3. **Wait for build to complete** (2-5 minutes)
4. **Find your .exe** in: `dist\GPOfishmacro8.exe`

## 📋 What Gets Built

- ✅ Single-file executable (no installation needed)
- ✅ All dependencies bundled
- ✅ Windowed mode (no console window)
- ✅ Ready to distribute

## ⚠️ Important Notes

- **File size:** ~50-100MB (normal for PyInstaller)
- **First run:** May be slower (extracts to temp folder)
- **Antivirus:** May flag as false positive (common for automation tools)
- **Settings:** `GPOsettings8.json` created automatically on first run

## 🐛 Troubleshooting

### "Python not found"
- Install Python 3.8+ from python.org
- Make sure "Add Python to PATH" is checked during installation

### "Module not found" errors
```batch
pip install -r requirements.txt
```

### Build fails
- Make sure you're on Windows
- Run as Administrator if needed
- Check that all dependencies installed correctly

### Antivirus blocks the .exe
- Add exception for the dist folder
- This is normal for PyInstaller executables

## 📦 Dependencies Required

All dependencies are listed in `requirements.txt`:
- keyboard
- mss
- numpy
- pyautogui
- pywin32
- pynput

These will be installed automatically by the build script.

