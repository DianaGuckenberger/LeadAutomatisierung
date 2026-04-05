@echo off
REM Lead-Automatisierung Batch Script
REM Startet das Python-Script zur Lead-Verarbeitung

echo ========================================
echo    Lead-Automatisierung System
echo ========================================
echo.

REM Aktiviere virtuelle Umgebung
echo Aktiviere virtuelle Umgebung...
call "%~dp0.venv\Scripts\activate.bat"
if errorlevel 1 (
    echo FEHLER: Konnte virtuelle Umgebung nicht aktivieren!
    echo Stelle sicher, dass die virtuelle Umgebung existiert: .venv
    pause
    exit /b 1
)

echo.

REM Starte Lead-Verarbeitung
echo Starte Lead-Verarbeitung...
python run.py
if errorlevel 1 (
    echo FEHLER: Konnte Lead-Verarbeitung nicht ausführen!
    pause
    exit /b 1
)

echo.
echo ========================================
echo    Verarbeitung erfolgreich abgeschlossen!
echo ========================================
echo.
echo Die Emails wurden verarbeitet und die Leads
echo wurden in die Access-Datenbank eingetragen.
echo.

pause