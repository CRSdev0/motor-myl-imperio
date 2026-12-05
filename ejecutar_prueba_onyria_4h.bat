@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] No se encontro Python en el PATH.
    pause
    exit /b 1
)

echo ======================================================================
echo   MARATON DE PRUEBAS HASTA 4 HORAS - ONYRIA 100%% (384/384) + L4
echo   Fase 0: Manifiesto Onyria + matriz CP-NNN
echo   Fase 1: L4 completo (tests/run_all.py --perfil completo --jobs 8)
echo   Fase 2: Maraton masiva Onyria 384/384 (8 workers, timeout 90s/partida)
echo   Fase 3: Verificacion de determinismo bit-a-bit (10 semillas)
echo   Log   : Documentacion\jugabilidad\PRUEBA_ONYRIA_4H.log
echo   JSON  : Documentacion\jugabilidad\PRUEBA_ONYRIA_4H_RESULTADO.json
echo   Puedes pulsar Ctrl+C en cualquier momento para detener y guardar.
echo ======================================================================
echo.

python -B tools\simular_onyria.py --con-l4 --l4-jobs 8 --duracion-min 240 --desde 400000 --workers 8 --timeout 90 --determinismo 10 --salida Documentacion\jugabilidad\PRUEBA_ONYRIA_4H_RESULTADO.json --log Documentacion\jugabilidad\PRUEBA_ONYRIA_4H.log
set EXIT_CODE=%ERRORLEVEL%

echo.
echo ======================================================================
echo   Prueba finalizada - codigo de salida: %EXIT_CODE%
echo   Revisa:
echo     - Documentacion\jugabilidad\PRUEBA_ONYRIA_4H.log
echo     - Documentacion\jugabilidad\PRUEBA_ONYRIA_4H_RESULTADO.json
echo   Ya puedes avisarle al agente para revisar los resultados.
echo ======================================================================
pause
exit /b %EXIT_CODE%
