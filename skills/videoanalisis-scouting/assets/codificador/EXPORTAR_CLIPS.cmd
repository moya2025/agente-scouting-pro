@echo off
rem Doble clic: elige el CSV y el video con el explorador. Tambien acepta argumentos: -Csv ... -Video ...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0EXPORTAR_CLIPS.ps1" %*
echo.
pause
