@rem FIDAT - Programmer: Amirreza Nemati Mansour
@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
for %%V in (3.12) do (
    py -%%V -c "import sys; assert sys.maxsize > 2**32" >nul 2>&1
    if not errorlevel 1 (
        echo Creating the FIDAT environment with Python %%V...
        py -%%V -m venv .venv
        if errorlevel 1 goto failed
        goto install
    )
)
echo No supported 64-bit Python was found by the py launcher.
goto failed
:install
set "PY=.venv\Scripts\python.exe"
"%PY%" --version
"%PY%" -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,15) and sys.maxsize > 2**32" || goto failed
"%PY%" -m pip install --upgrade pip || goto failed
"%PY%" -m pip install --only-binary=:all: -r requirements.txt || goto failed
"%PY%" -m pip check || goto failed
"%PY%" -c "import main_gui, openpyxl, xlrd" || goto failed
echo Installation complete. Use RUN_FIDAT.bat to open FIDAT.
echo To open FIDAT, run RUN_FIDAT.bat.
pause
exit /b 0
:failed
echo Setup failed. Check standard 64-bit Python 3.12, the py launcher and your internet connection.
echo To change Python versions, extract FIDAT into a new folder first.
pause
exit /b 1
