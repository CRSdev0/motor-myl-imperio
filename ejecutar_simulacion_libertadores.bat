@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================================
echo   SIMULACION MASIVA - EDICION LIBERTADORES (256 cartas)
echo   600 partidas completas en paralelo (8 workers, timeout 45s/partida)
echo   Log  : Documentacion\jugabilidad\SIMULACION_LIBERTADORES.log
echo   JSON : Documentacion\jugabilidad\SIMULACION_LIBERTADORES_RESULTADO.json
echo ======================================================================
echo.
python -B tools\simular_libertadores.py --partidas 600 --workers 8 --timeout 45
echo.
echo ======================================================================
echo   Simulacion finalizada (codigo de salida: %ERRORLEVEL%).
echo   Ya puedes avisarle al agente para que revise el log y el JSON.
echo ======================================================================
pause
