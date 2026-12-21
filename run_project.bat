@echo off
title Poll Results Visualizer - Developed by Mohammad Tashfeen
echo =================================================================
echo   Poll Results Visualizer - Windows Launcher (Python 3.12)
echo   Developed by Mohammad Tashfeen
echo =================================================================
echo.

where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set PY_CMD=py -3.12
    %PY_CMD% --version >nul 2>&1
    if %ERRORLEVEL% NEQ 0 (
        set PY_CMD=py
    )
) else (
    set PY_CMD=python
)

echo Using Python: %PY_CMD%
%PY_CMD% --version
echo.

if not exist "data\processed\poll_responses_clean_wide.csv" (
    echo Running initial data generation, cleaning, charts and reports pipeline...
    %PY_CMD% scripts\run_pipeline.py
    echo.
)

echo Launching Streamlit Dashboard at http://localhost:8501 ...
echo Press Ctrl+C in this window to stop the server.
echo.
%PY_CMD% -m streamlit run app\main.py
pause
