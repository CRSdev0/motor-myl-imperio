# F1 Etapa 2 (+2b) — Guerra de Talismanes con jugadas

Implementada el 2026-10-06 sobre `350be5b`+. Criterio de partida: `F1_adopciones.md` (ECL-004 Q2/Q4, «Contrato técnico adoptado»).

## Alcance

- **Etapa 2:** separar la prioridad de `st.activo`; en la Guerra se pueden jugar Talismanes ordinarios (ambos jugadores) y las jugadas ceden la prioridad.
- **Etapa 2b:** activar habilidades en la Guerra cuando su declaración incluye `momentos` con `"guerra"`.
- **Limpiezas técnicas** reportadas en `F1_etapa_0_1.md` (auditor R19/R20/R21 y R02; `mirar`/`mostrar` sobre la Mano).
- Sin ampliar el catálogo: `datos/programas_6b.json` y `completo_carta` no se tocan; las pruebas inyectan fixtures en `game.habilidades`.

## Cambios

- **`st.prioridad`** (`state.py`, valor -1 = sin fijar, se lee como `turno_de` vía `quien_tiene_prioridad()`). `activo`/`inactivo` ya no se intercambian: durante toda la Batalla `activo == turno_de`. Entrada a la Guerra: `prioridad = rival(turno_de)`, `pases = 0`. `_pasar_prioridad`: `pases += 1`; con 2 termina (prioridad vuelve al dueño del turno); si no, `prioridad = rival(prioridad)`. `_avanzar_turno` y `INICIO_ASIGNACION_DANO` la restablecen.
- **`_actor_de(accion)`** (nuevo) y `_decisor_por_tp`/`quien_decide()`: elección pendiente → su dueño; Guerra → quien tiene la prioridad; resto → `activo`. `aplicar`/`_aplicar_impl` lo usan en jugar y activar. El Paso C de jugar y los filtros «en tu turno» siguen usando `turno_de` (caso 11).
- **Cesión de prioridad tras la jugada.** Jugar o activar con prioridad pone `pases = 0` y abre una «cesión pendiente» (`Game._cesion_guerra`); `_resolver_cesion_guerra()` se evalúa al final de cada `aplicar` y, sin elecciones pendientes, pasa la prioridad al rival de quien jugó (evento `cede_prioridad`). Se eligió esto en lugar de un op `guerra_tras_jugada` dentro del programa del Talismán porque también cubre los cierres por aborto o error de efecto (que no ejecutan el op de cierre) y las activadas con pagos suspendidos. Una jugada rechazada antes de pagar no abre cesión ni cambia pases (la validación previa es atómica).
- **Jugar en la Guerra.** `_jugar_carta` acepta Talismanes ordinarios de la Mano con `jugador == prioridad` en `GUERRA_TALISMANES` (y en Vigilia propia como antes). `_acciones_jugar(solo_talismanes=True)` los ofrece. Aliados, Tótems y Armas no se ofrecen y se rechazan antes de declarar o cobrar salvo que `autorizado_por_efecto` (la autorización textual de #231 aún no existe como mecanismo: **permanentes en Guerra no implementados**).
- **Activadas (2b).** `momentos` (lista de `"vigilia_propia"`, `"guerra"`); sin `momentos` = solo Vigilia propia, como hoy. `_ventana_activacion()` (pura) valida el punto: Vigilia = jugador activo + `vigilia_propia`; Guerra = prioridad + `guerra`. Lo usan la oferta (`_acciones_activadas`) y `_validar_contexto_activacion` (así las reanudaciones tras pagos suspendidos también quedan cubiertas). `_activar_habilidad` acepta ambos puntos.
- **`limite`** (`"por_turno"` por defecto | `"en_tu_turno"`): `"en_tu_turno"` exige `controlador == turno_de` (`_evaluar_activacion`, pura). Valores no válidos → no se ofrece y la activación efectiva deja `habilidad_activacion_no_soportada`. El contador por instancia y turno (D3) no cambia.
- **Auditor** (`tools/auditar_partidas.py`): `tipo_carta` se normaliza (minúsculas, sin acentos) y R19/R20/R21 ahora disparan con logs reales; R02 solo marca el robo natural (`tp == ROBAR_Y_LIMITE`).
- **`mirar`/`mostrar` sobre la Mano** omiten cartas `jugandose=True` (extensión técnica de CP-010, anotada en su inventario).
- Aserciones ajustadas por el contrato adoptado: `test_reglas.py` y `test_batalla.py` comprobaban el intercambio `activo`/`inactivo`; ahora comprueban `st.prioridad`/`quien_decide()` y que `activo` sigue siendo el dueño del turno.

## Criterios aplicados

- ECL-004 Q2 (confianza media): empieza el defensor, una acción o un pase por prioridad, jugar reinicia pases, cierra con dos pases consecutivos, las disparadas del Paso C no tocan prioridad ni pases.
- ECL-004 Q4: en la Guerra ambos jugadores juegan Talismanes y activan; el jugador sin turno no actúa en la Vigilia rival; «una vez en tu turno» = solo el turno del controlador; «una vez por turno» = cualquier turno.
- No se instrumentó `criterio_provisional_aplicado`: no existe un CP que cubra ECL-004. Si el director quiere trazar la cesión de prioridad o `en_tu_turno`, hay que canonizar un CP nuevo (no se inventó ningún ID).

## Pruebas

- Nueva `tests/test_guerra_prioridad.py` (29; registrada en `run_all` como `guerra_prioridad`): casos 6–11 y 19–24 de ECL-004 adaptados (el caso 10 sin Paso D: la cesión se liga a quien jugó aunque otro resuelva una elección dentro de su jugada), más rechazos sin mutación, oferta, pureza, `auto_avanzar` con elección pendiente y alternancia completa.
- `tests/test_f1_control.py` (+3): `mirar`/`mostrar` omiten `jugandose`. `tests/test_auditor.py` (+7): tipos reales y R02 por efecto.

## Roja resumida

`test_guerra_prioridad.py` contra el código previo: 24 de 28 pruebas rojas (6 fallos + 18 errores: `GameState` sin `prioridad`; «un Talismán se juega desde la Mano solo en la Vigilia del jugador del turno»; «solo se ofrece en Vigilia Libre»; `en_tu_turno` y `momentos` no existían). Las 4 restantes eran guardas que ya se cumplían. Las de `test_f1_control` (mirar/mostrar) fallaban 3/3 sin el cambio en `efectos.py`.

## Resultados

- `python tests/run_all.py`: 77/77 suites en 123,4 s (incluye fuzz y regresión).
- `python tests/test_costes.py`: 194 aserciones, 0 fallos.
- `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`: 68 tests OK.
- `validar_matriz_integracion_avisos.py` y `--self-test`: OK.
- `py_compile` de los módulos y pruebas tocados: OK. `tests/test_mutacion.py` (fuera de `run_all`): 52 aserciones, 0 fallos.

## Hallazgos y dudas

1. **Auditor, hallazgos previos no relacionados:** normalizar `tipo_carta` no destapó nada (R19/R20/R21: 0 en 300 partidas con 4 717 `carta_jugada`). Siguen apareciendo, igual que antes del cambio, R01 («evento tras el fin», p. ej. `programa_interrumpido` tras `fin`), R11 («Indestructible destruido en combate», uid repetido) y, en alguna corrida, R16 (motivo `castillo_vacio_al_mirar` no está en la lista blanca). Los conteos varían entre corridas con la misma semilla (posible orden no determinista de conjuntos); no se investigaron por quedar fuera de esta etapa.
2. Permanentes jugables en Guerra por texto de carta (#231): sin mecanismo, rechazados.
3. `cede_prioridad` es un evento público nuevo del log; si se quiere que el frontend lo consuma, debe entrar en el catálogo de eventos visibles.
4. Con prioridad separada, las jugadas del defensor llevan `jugadas_este_turno` propio (se reinicia al empezar su turno), coherente con Q9.
