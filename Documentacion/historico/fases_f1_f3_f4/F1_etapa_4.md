# F1 Etapa 4 — marcos en curso y Paso D (ventana de respuesta) vacío

Implementada el 2026-10-06 sobre `c5b4d58`. Criterio de partida: `F1_adopciones.md` (ECL-004 Q1/Q3, «Contrato técnico adoptado») y el «Contrato técnico» del dictamen ECL-004 (`Paso D (Q1)`, `Validez de la respuesta (Q3)`, casos 1-5 y 24). Cambio estructural: se prioriza que en el modo por defecto nada observable cambie.

## Alcance

- `Game.en_curso: list[Marco]` con `MarcoJugada` y `MarcoHabilidad` (módulo nuevo `myl/engine/marcos.py`).
- Paso D entre el Paso C y el Paso E de toda jugada y de toda activación: `TipoEleccion.RESPUESTA`.
- Acción `NO_RESPONDER` (distinta de `PASAR_PRIORIDAD`).
- `Game.respuestas_legales(jugador, marco)` pura y punto de extensión `respuesta` por modo.
- Modos de ventana: `solo_si_hay_respuesta` (por defecto) y `siempre`.
- Sin ampliar el catálogo: `datos/programas_6b.json` y `completo_carta` no se tocan. En esta etapa ninguna carta tiene modo de respuesta, así que `respuestas_legales` devuelve siempre vacío en las partidas reales.

## Diseño

**Marcos.** `MarcoJugada(id, controlador, uid, identidad_copia, origen, coste_pagado, objetivos, anulada)` y `MarcoHabilidad(id, controlador, fuente, identidad, clave, objetivos, cancelada)`. Se apilan en el Paso A (`_abrir_marco_jugada` en `_jugar_carta`; `_abrir_marco` en `_activar_habilidad`, también al reanudar tras un pago de créditos y en las continuaciones Subir/Poner, que llevan el id del marco en sus parámetros) y se retiran en `_cerrar_marco`. Límite defensivo `LIMITE_MARCOS = 64` (`ErrorDeInvariante`); el marco se abre antes de marcar la carta, así que superar el límite no deja nada mutado. `identidad_copia` se lee sin inicializar el token (leerla no consume identidades, de ahí que el log sea idéntico).

**`jugandose` centralizado.** Solo `_abrir_marco_jugada` pone `jugandose = True` y solo `_cerrar_marco` lo pone a `False` (test que lo fija por inspección del código). Los nueve puntos que antes lo limpiaban a mano (cierre del Talismán, salidas anticipadas, entrada de permanentes, pago rechazado) ahora llaman a `_cerrar_marco`.

*Puntos que NO quedan centralizados / conservan el comportamiento previo a propósito:*
- Salidas que antes **no** limpiaban la bandera y ahora solo cierran el marco sin tocarla (`limpiar_jugandose=False`): `abortada` por aborto del Paso C en una jugada sin coste de un permanente, `abortada_derrota` tras el Paso C o antes del Paso E, y `jugada_interrumpida` por «carta fuera del origen». Es un riesgo latente anterior a la etapa (una carta que aborta en el Paso C se queda `jugandose=True`); se conserva para no cambiar el log ni el estado. Reportado como hallazgo.
- `state.py:644` (`movida_mientras_se_juega = True` al mover una carta jugándose) no se toca.
- Red de seguridad: sin elecciones pendientes no pueden quedar marcos entre acciones; al terminar cada `aplicar` (también si falla) `_descartar_marcos_huerfanos` retira los que quedaran (p. ej. un efecto cuyo programa se cortó) **sin** tocar `jugandose`. Los marcos de habilidades con elecciones intermedias se cierran por esa vía o al terminar el programa.

**Paso D.** `_abrir_paso_d(marco, turno, continuacion)` crea una `EleccionPendiente(tipo=RESPUESTA, marco, orden=(rival(controlador), controlador), turno)` con la continuación (el Paso E del marco) en `programa_restante` y `continuar_despues_de_programa_restante=True` (lo exterior se anexa detrás). No se crea ninguna pila paralela: el Paso E de cada marco viaja como op (`jugar_carta_paso_e`, `jugar_talisman_paso_e`, `habilidad_programa_paso_e`). Las ops históricas `jugar_*_reanudar` (continuación tras el Paso C) ahora pasan por Paso D y E (`_continuar_tras_paso_c`). Los cierres por derrota/aborto del programa reutilizan el cauce de `_resolver_eleccion_en_contexto`.
- `NO_RESPONDER` consume el turno: abre la ventana del segundo jugador (misma continuación) o, si no queda nadie, ejecuta la continuación por el cauce común.
- Responder (jugada/activación): se valida contra `respuestas_legales` antes de mutar nada (`_responder`); la respuesta abre su marco y su propio Paso D con orden `(rival(responde), responde)`, se resuelve completa y la ventana exterior se reanuda en el turno siguiente mediante la op `ventana_respuesta_reanudar` (cierra antes los marcos interiores). Quien ya respondió o pasó no recupera turno en la ventana exterior.
- Ámbito: solo se responde al marco más interior (el de la ventana).
- Guerra: las respuestas y las ventanas no modifican `st.prioridad` ni `pases_consecutivos`; la cesión de prioridad (etapa 2) sigue ocurriendo solo cuando la jugada original cierra por completo (no hay elecciones pendientes).
- Buscar→jugar atraviesa la ventana: devuelve `estado: "pendiente_de_respuesta"` (tratado como el pendiente previo a la entrada).
- `_actor_de()` y `quien_decide()` devuelven el dueño de la ventana; `acciones_legales(otro) == []`. `_acciones_de_eleccion` de una ventana devuelve `[NO_RESPONDER, *respuestas_legales]` (NO_RESPONDER primero: `bot_primera` no responde por accidente).

**Modos.** `Game(..., modo_ventana_respuesta="solo_si_hay_respuesta"|"siempre")` (por defecto `Game.MODO_VENTANA_RESPUESTA_DEFECTO`). `solo_si_hay_respuesta` salta el turno de quien no tiene respuesta legal, sin evento sintético; `siempre` pregunta a ambos (no filtra información sobre la mano ajena).

**Punto de extensión (Q3).** `resolucion_talisman.respuesta` y `activadas[].respuesta` = `{"categoria": "anular"|"cancelar"|"prevenir"|"en_respuesta"|"redirigir", "evento"?, "filtro"?}`, validado sin efectos (`_normalizar_respuesta`). Excluyente con `momentos`. Un modo con `respuesta` no se ofrece ni se acepta fuera del Paso D (ni en Vigilia, ni en la Guerra, ni vía Buscar), y en el Paso D solo valen los modos con `respuesta`. La aplicabilidad por categoría vive en `_respuesta_aplicable`, que en esta etapa devuelve `False` siempre (`Game.categorias_respuesta_aplicables` vacío); las etapas 5-6 habilitan `anular`/`cancelar`/etc. Los tests la habilitan por instancia con fixtures.

## Pruebas

- Nueva `tests/test_paso_d.py` (63; registrada en `run_all` como `paso_d`) y utilidades `tests/paso_d_escenarios.py` y `tests/paso_d_referencia.json`:
  - Equivalencia (huellas SHA-256 del log completo + los dos RNG + ganador/turno) contra `c5b4d58`: 60 partidas sembradas del auditor, 40 partidas del arnés de regresión y 9 escenarios con fixtures (Talisman, Aliado, Arma, Guerra, activadas, objetivos, Subir). La referencia se generó con el código de `c5b4d58` (`git worktree`).
  - Modo `siempre` equivalente salvo los eventos de la ventana (`accion no_responder` y `eleccion_resuelta` de `respuesta:*`, más el aviso `programa_interrumpido` repetido que añade el programa envolvente cuando la derrota ocurre dentro del Paso E).
  - `siempre`: orden rival → controlador → Paso E (Aliado, Talismán, activada, activada con coste Subir, Guerra, objetivos del Paso A, Buscar→jugar); `acciones_legales(otro) == []`; pureza de `acciones_legales`/`respuestas_legales`/`quien_decide` en cada ventana; rechazos sin mutar; límite de 64 marcos; `jugandose` solo escrito por abrir/cerrar marco.
  - Respuestas con fixtures (casos 2-4 y 5 de ECL-004): resolución anidada en orden inverso, turno único por ventana, quien pasa no recupera turno, cuatro respuestas encadenadas, activada de modo respuesta, no toca prioridad ni pases.
  - Validación del modo `respuesta` y exclusión con `momentos`.
- `tests/test_reglas_dictamen.py`: una aserción por inspección de código (`jugar delega en una sola ruta común de entrada`) leía `_jugar_carta`; ahora comprueba que `_jugar_carta` delega en `_paso_d_y_e_jugada` y que esta llama a `_resolver_entrada_jugada` (el contrato de una sola ruta común se mantiene).
- **Roja:** `test_paso_d.py` (con el import de `marcos` sustituido por stubs) contra `c5b4d58`: 55 de 62 pruebas rojas (13 fallos + 42 errores: `Game` sin `en_curso`, sin `modo_ventana_respuesta`, sin `NO_RESPONDER`, sin `respuestas_legales`...). Las 7 restantes son las 4 de equivalencia (que deben pasar en ambos lados) y 3 guardas triviales.

## Resultados

- Equivalencia ampliada (fuera de la suite): 300 partidas del auditor + 300 del arnés de regresión + 9 escenarios, idénticas entre `c5b4d58` y el código actual; en `siempre`, 300 + 300 idénticas salvo eventos de la ventana.
- `python tests/run_all.py`: 80/80 suites en 130,8 s (incluye fuzz y regresión).
- `tests/test_regresion.py` (2 500 partidas + 120 k ops) y `tests/test_fuzz.py` (640 000 ops) con el modo `siempre` forzado como defecto: OK, sin bucles. `tools/auditar_partidas.py` con `siempre` (300 partidas): sin hallazgos.
- `python tests/test_costes.py`: 194 aserciones, 0 fallos. `test_coste_subir.py`: 43 tests OK. `test_coste_poner_en_castillo.py`: 61 tests OK.
- `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`: 68 tests OK.
- `validar_matriz_integracion_avisos.py` y `--self-test`: OK. `py_compile` de los módulos y pruebas tocados: OK.
- `python tools/auditar_partidas.py`: 600/600 partidas, sin hallazgos.

## Dudas y observaciones (no decididas)

1. **Aviso `programa_interrumpido` repetido en `siempre`:** si la derrota ocurre dentro del Paso E de una jugada que pasó por la ventana, el programa de continuación que envuelve el Paso E añade un segundo aviso al final del log (el modo por defecto no lo tiene). Es un artefacto de ejecutar E como op; el auditor (R01) ya toleraba este tipo de aviso tras `fin`.
2. **`jugandose` no liberado** en los cierres por aborto del Paso C de un permanente, derrota previa al Paso E y «carta fuera del origen» (anterior a la etapa; se conservó). *Corregido el 2026-10-06: ver `F1_ecl007_y_fugas.md`, parte B.*
3. **Ámbito de la respuesta** (solo el marco más interior): conservador por defecto, revisable junto con Q5 (ECL-004).
4. **Respuestas con créditos de Oro virtual:** la bandera `como_respuesta` viaja en los pasos de reanudación de créditos (jugar y activar), pero solo se ha probado con Oro físico.
5. **Habilidades de respuesta de disparadas** (Q12/etapa 6b): sin soporte; esta etapa solo cubre jugadas y activaciones.
6. **Buscar→jugar de un Talismán de modo `respuesta`:** se rechaza (el modo de respuesta solo vale en el Paso D); a decidir cuando existan cartas mixtas (Q3, confianza media-baja).
7. El evento de apertura de ventana no se registra (solo `accion no_responder` y `eleccion_resuelta`); si el frontend necesita un evento de «ventana abierta» hay que añadirlo al catálogo de eventos visibles.
