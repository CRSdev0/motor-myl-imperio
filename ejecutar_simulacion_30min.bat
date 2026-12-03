@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================================
echo   MARATON DE PRUEBAS 30 MINUTOS - EDICION LIBERTADORES 256 cartas
echo   10 workers en paralelo - timeout estricto 45s por partida
echo   Log  : Documentacion\jugabilidad\SIMULACION_LIBERTADORES_30M.log
echo   JSON : Documentacion\jugabilidad\SIMULACION_LIBERTADORES_30M_RESULTADO.json
echo   Puedes pulsar Ctrl+C en cualquier momento y guardara el resumen.
echo ======================================================================
echo.
python -B tools\simular_libertadores.py --duracion-min 30 --desde 300000 --workers 10 --timeout 45 --salida Documentacion\jugabilidad\SIMULACION_LIBERTADORES_30M_RESULTADO.json --log Documentacion\jugabilidad\SIMULACION_LIBERTADORES_30M.log
echo.
echo ======================================================================
echo   Maraton de 30 minutos finalizada - codigo de salida: %ERRORLEVEL%
echo   Ya puedes avisarle al agente para que revise el log y el JSON.
echo ======================================================================
pause
