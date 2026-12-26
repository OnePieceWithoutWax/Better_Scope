@echo off
rem Thin wrapper - all logic lives in new-task.ps1.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0new-task.ps1" %*
IF ERRORLEVEL 1 pause
