@echo off
setlocal

REM Check if Python is installed
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo Python is not installed. Please install Python and try again.
    pause
    exit /b 1
)

REM Upgrade pip to ensure the latest version is used
python -m pip install --upgrade pip

REM Install required Python packages for File_Blender
REM (PyQt5 for the GUI, PyInstaller if you want to build an EXE; keep the other packages if you still need them)
python -m pip install --upgrade pyqt5 pyinstaller requests fake_useragent termcolor tqdm

REM Check if the installation was successful
IF %ERRORLEVEL% NEQ 0 (
    echo Failed to install required packages. Please check your network connection and try again.
    pause
    exit /b 1
)

REM Launch File_Blender.py (must be in the same folder as this .bat)
IF EXIST "File_Blender.py" (
    REM Use start so the GUI opens in its own process/window
    start "" python "File_Blender.py"
) ELSE (
    echo File_Blender.py not found in %CD%
    pause
    exit /b 1
)

exit /b 0
