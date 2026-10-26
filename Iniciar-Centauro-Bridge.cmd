@echo off
setlocal
cd /d "%~dp0"
echo ===========================================
echo           CENTAURO BRIDGE
echo        Inicio local en Windows
echo ===========================================
where wsl.exe >nul 2>&1
if errorlevel 1 (
  echo ERROR: WSL no esta instalado o no esta disponible.
  pause
  exit /b 2
)
if not defined LOCALAPPDATA (
  echo ERROR: No se pudo localizar LOCALAPPDATA.
  pause
  exit /b 2
)
echo El servidor usa Ubuntu-24.04 y conserva su estado local.
echo La app pide las conexiones en la pantalla Conexiones.
echo Cerrar esta ventana detiene el servidor, no elimina datos.
wsl.exe --distribution Ubuntu-24.04 --cd "%~dp0" --exec bash ./scripts/abrir_centauro_wsl.sh "%LOCALAPPDATA%"
set "CENTAURO_EXIT_CODE=%ERRORLEVEL%"
if not "%CENTAURO_EXIT_CODE%"=="0" (
  echo.
  echo El servidor no se inicio correctamente. Consulte el error anterior.
  pause
)
endlocal & exit /b %CENTAURO_EXIT_CODE%
