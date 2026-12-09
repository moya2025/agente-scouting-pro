@echo off
rem Arrastra una carpeta de videos sobre este archivo, o ejecutalo y escribe la ruta.
set RUTA=%~1
if "%RUTA%"=="" set /p RUTA=Carpeta o video a transcribir: 
python -m pip install --quiet faster-whisper
python "%~dp0transcribir.py" "%RUTA%" --modelo small --idioma es
pause
