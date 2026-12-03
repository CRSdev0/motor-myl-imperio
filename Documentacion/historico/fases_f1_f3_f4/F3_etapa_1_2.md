# F3 etapas 1 y 2: perder la habilidad (silenciar)

Sin commits. CP nuevos: **CP-047 a CP-050** (ECL-008). Criterios: `F3_adopciones.md` (ECL-008), DAR 7.1, 7.4 y 7.7, D13.1-D13.5 de DICTAMEN_02 (antecedente atribuido, no adoptado por sí solo).

## Mecanismo

- `cards.py`: efectos `EFECTO_SILENCIO`, `EFECTO_SILENCIO_NOMBRE` (Alicia) y `EFECTO_NOMBRE_ELEGIDO` (Malleus); `keywords_efectivas` devuelve 0 con silencio de instancia.
- `state.py`: `silenciar`, `registrar_entrada_sin_habilidad` y `entradas_sin_habilidad`; `mover` consume el reemplazo antes del callback de entrada (antes de capturar el ETB, CP-049). `_silencio_posible` es un atajo de rendimiento.
- `continuas.py`: `silenciada(game, inst)` (pura, recalculada), `protegida`, declaraciones `silencia` (ámbitos de aura, `nombrada`, `fuente`) y `no_pierde_habilidad`. Consultada por `puede_activar_habilidades`, `puede_disparar_habilidades`, `auras_de`, `restricciones_activas`, `keywords_con_auras`, `es_inmune_fuera_del_juego`, `modcoste`, costes pasivos de Buscar, `es_no_atacable`/`es_no_bloqueable` y la captura de salida.
- Anti-bucle DAR 7.7: iteración a punto fijo; si hay ciclo se ignora la declaración de la última carta en entrar (`identidad_copia`). El ejemplo literal del DAR se resuelve bien (test).
- Verbos: `perder_habilidad` (con `ref` en Talismanes), `entrada_sin_habilidad`, `nombrar`. `MapaDeclaraciones` (versión) cachea qué cartas silencian.
- Cambio colateral: `_estado_destruccion` respeta «no puede salir del juego» (Destruir es salida del juego; lo necesita Azrael #134).

## Cartas (`datos/programas/F3_silenciar.json`)

Completas: **#212, #202, #234, #134, #193**. Parciales: #191 (falta la disparada de Fase Final desde el Cementerio: «otra carta» no está soportado en costes), #063 (solo «el portador pierde su habilidad»; faltan Exhumar, «pierde su Fuerza» y la Fase Final), #138 (no jugable: faltan los otros dos modos; el modo de silencio se prueba con fixture).

## Pruebas

`tests/test_silenciar.py` (37) y `tests/test_cartas_F3_silenciar.py` (34), registradas en `run_all`. Roja: `ImportError` del primero y 17 fallos y 12 errores del segundo sin el catálogo. Ajustados por completitud nueva: `test_programas`, `test_mostrar`, `test_cartas_robar_nivel2`. Documentación de CP actualizada (fichas, matriz 111 filas / 77 enlaces, README, plan, registro, validador).

## Dudas (conservador aplicado)

1. D13.1 pide elegir el objetivo en el Paso A; las activadas no tienen Paso A de objetivos (Tetramorfo elige al resolver, como Semyazza).
2. `identidad_copia` como orden de entrada se renueva en movimientos internos: una carta que se mueve cuenta como «más nueva» en el anti-bucle.
3. El reemplazo «entra sin habilidad» (#193) no caduca (el texto no lo dice).
4. «No puede perder su habilidad» sobre «pierde»: interpretación de DAR 7.4 (CP-048, confianza media).
5. Límite de copias («Solo puedes controlar una copia») sigue por definición, no por instancia silenciada.
6. Selección por nombre de Alicia/Malleus: ~300 opciones por elección.

## Ajustes de ECL-013 (2026-10-08)

- **Q2:** el anti-bucle usa `CardInst.orden_entrada`, un contador propio de `GameState` (`asignar_orden_entrada`) que `mover` asigna solo al entrar desde fuera del juego; moverse dentro del juego (p. ej. declarar atacante) no lo cambia. Tests: `test_q2_*` y el ejemplo del DAR.
- **Q3:** `_aplicar_entradas_sin_habilidad`: una carta consume todos los pendientes que la cubren, cuenta el tipo con que entra y, si es inmune o protegida (`Game._puede_silenciar_al_entrar`), el efecto se agota sin silenciar. Tests `test_q3_*`.
- **Q5:** la continua `nombrada` solo alcanza cartas en juego (`_cerrar(nombres_juego)`); CP-047.4 reescrito (solo disparadas ya declaradas).
- **Q4:** sin cambio de código (el estado se recalcula en cada consulta); CP-048 confirmado.
- **U1 pendiente:** #212 y #134 pasan a `completo_carta: false` (objetivo elegido al resolver, no en el Paso A). Completas: #202, #234 y #193. `CARTAS_COMPLETAS` y los tests de A1/programas ajustados.
- No hechos (estructurales aparte): Q1/U1 y U2.
