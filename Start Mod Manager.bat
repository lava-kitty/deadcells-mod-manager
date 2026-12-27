@echo off
rem Dead Cells v1.0 Mod Manager - opens the graphical mod manager (Windows).
rem Uses the bundled "python" folder if there is one, otherwise an installed Python.
title Dead Cells Mod Manager
cd /d "%~dp0"
if not exist "deadcells_mod_gui.py" (
    echo.
    echo  The mod manager's other files are not here.
    echo  You probably started it from inside the zip. Right-click the zip, pick "Extract All",
    echo  then start "Start Mod Manager.bat" from the extracted folder.
    echo.
    pause
    exit /b 1
)
if exist "python\python.exe" (
    "python\python.exe" deadcells_mod_gui.py %*
    goto done
)
where py >nul 2>nul
if not errorlevel 1 (
    py -3 deadcells_mod_gui.py %*
    goto done
)
where python >nul 2>nul
if not errorlevel 1 (
    python deadcells_mod_gui.py %*
    goto done
)
echo.
echo  Python was not found.
echo  Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"),
echo  or use the Windows download of this pack, which has Python included.
echo.
pause
exit /b 1
:done
if errorlevel 1 pause
