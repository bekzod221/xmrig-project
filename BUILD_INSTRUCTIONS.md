# Building GPOfishmacro8.exe

## Prerequisites

1. **Windows 10/11** (required for building Windows executables)
2. **Python 3.8+** installed
3. **pip** (comes with Python)

## Quick Build (Recommended)

1. Open Command Prompt or PowerShell in this directory
2. Run the build script:
   ```
   build_exe.bat
   ```

The script will:
- Install PyInstaller
- Install all dependencies
- Build the executable
- Output: `dist\GPOfishmacro8.exe`

## Manual Build

If you prefer to build manually:

1. Install dependencies:
   ```
   pip install -r requirements.txt
   pip install pyinstaller
   ```

2. Build using the spec file:
   ```
   pyinstaller GPOfishmacro8.spec
   ```

   Or build with command line:
   ```
   pyinstaller --onefile --windowed --name "GPOfishmacro8" GPOfishmacro8.py
   ```

## Alternative: Using the Spec File

```
pyinstaller GPOfishmacro8.spec
```

## Output Location

The compiled executable will be in the `dist` folder:
- `dist\GPOfishmacro8.exe`

## Notes

- The executable is built in **windowed mode** (no console window)
- All dependencies are bundled into a single .exe file
- First run may be slower as files are extracted to temp directory
- Settings file (`GPOsettings8.json`) will be created in the same directory as the .exe

## Troubleshooting

### "Module not found" errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Try adding `--collect-all <module_name>` for problematic modules

### Antivirus false positives
- Some antivirus software may flag PyInstaller executables
- This is normal for automation tools
- You may need to add an exception

### Large file size
- The .exe includes Python runtime and all dependencies
- File size is typically 50-100MB (normal for PyInstaller)

