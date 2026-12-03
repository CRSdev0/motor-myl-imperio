# F3 etapa 7C: conversión al resolver un Talismán

Sin commits. Criterios: ECL-008 D4, ECL-005 Q8 y F1 (#275: «cuando se resuelva» se aplica aunque se resuelva sin efecto y no se aplica si se anula), ECL-009 (exhumado va al Destierro), ECL-022 (U2: `turno_entrada_juego` en toda entrada). CP nuevo: **CP-077**. Último CP usado: CP-077.

## Alcance y cambios

- **Modelo (`game.py`, `efectos.py`):** `destino_final` (de carta o de `resolucion_talisman`) admite `{"convertir": {"a": "aliado"|"totem"|"oro", "sin_habilidad": bool, "fuerza": int, "raza": str, "zona": "oro_pagado"}}`. Se valida con `validar_destino_final` (al declarar, en `_declaracion_talisman_parcial` y `_validar_resolucion_talisman`) y `efectos._params_destino_convertir` (sin `mismo_tipo`, duración, habilidad concedida ni claves desconocidas). Un destino inválido hace la carta injugable (no se ofrece y `aplicar` lanza `GameError`).
- **Cierre (`_finalizar_talisman_jugado`):** si el destino es una conversión y la carta se resolvió con normalidad (también «sin efecto»), `efectos.convertir_talisman_al_resolver` la mueve (con `cierre_jugada=True`, bajo el control de quien la jugó) a la zona de su nuevo tipo (o `oro_pagado`) y la convierte de forma permanente (`_convertir_cartas(forzar=True)`: sin `_puede_convertirse`, porque la propia carta resuelve su texto); después `_cerrar_marco` limpia `jugandose`. El resto de la ruta (pago, jugada contada una vez, `talisman_resolucion_finalizada`, `carta_jugada`) no cambia.
- **Valen el destino de siempre (no se convierte):** jugada anulada (`_cerrar_jugada_anulada`, con `destino_si_anulado` o el del anulador), jugada exhumada (Destierro), efecto con error, efecto abortado, derrota, carta movida por su propio efecto.
- **Sin ETB:** la conversión no dispara «cuando entra en juego», no consume «entra sin habilidad» (#193, que mira el tipo impreso) y fija `turno_entrada_juego` por la regla común de entrada desde fuera.
- **Validador de Talismanes:** un paso `convertir` con `ref` admite ahora también `habilidad` y `zona` (antes solo `a`, `sin_habilidad`, `fuerza`, `raza`, `duracion`).
- **CP-077** (`TALISMAN-CONVERTIDO-AL-RESOLVER-QUEDA-EN-LA-ZONA-DE-SU-TIPO-SIN-ETB`): solo auditoría, una vez por conversión efectiva. Ficha, matriz, plan de trazabilidad, registro de eventos, README, índice ECL, validador (134 filas, 105 enlaces) y `CONTEXTO_AGENTES.md` actualizados.

## Selección de cartas (texto leído en `myl_vigilantes.sqlite`)

La búsqueda de «Cuando se resuelva» / «conviértelo» solo da #275 y #289 con esa formulación.

| Carta | Estado |
|---|---|
| #289 Los Olvidados | **Conectada y completa** (`F3_convertir.json`): convierte una carta oponente de coste ≤2 en un Tótem con la habilidad concedida (entrada `concedidas.olvidados`, CP-075) y, al resolverse, se convierte en Tótem sin habilidad en tu Línea de Apoyo (`destino_final` con `convertir`). Pasa a `completo_carta: true` |
| #275 Aniquilar Titanes | **No conectada.** Mecanismo y «No puede ser Anulado» probados con fixture sobre la definición real. Falta el efecto modal «Destruye una carta oponente de coste 2 o menos, o Baraja una carta sin habilidad que no sea Oro» (un Talismán aún no admite modos en la resolución: D.CTORTAL; hoy solo está la inmunidad a anular) |
| #263 Serafurgia | **No conectada y no era 7C** (no dice «cuando se resuelva»): «convierte una carta oponente … y muévelo a tu Oro Pagado» cambia el controlador de una carta oponente (la conversión actual conserva el controlador), el efecto es condicional («Si lo haces», tras Desterrar un Oro) y su segunda activada actúa desde el Cementerio (D.CONTCEM) |

## Pruebas

- `tests/test_convertir_al_resolver.py` (23): Oro sin habilidad en Oro Pagado, Tótem en Apoyo, Aliado con Fuerza, efecto una sola vez, jugada y pago sin duplicar, una sola aparición de la copia, `jugandose` limpio, sin ETB, sin consumir #193, `turno_entrada_juego`, «sin efecto» sí convierte, CP-077 una vez y solo auditoría; anulado (Cementerio / `destino_si_anulado` Destierro, sin efecto ni CP), exhumado (Destierro), error y aborto de efecto (Cementerio), validación de parámetros y de `destino_final` inválido, oferta pura, `cementerio`/`destierro` sin cambios; escenarios de #275 (conversión y «No puede ser Anulado»).
- `tests/test_cartas_F3_convertir_resolver.py` (9): una prueba por cláusula de #289 (`test_c289_*`), incluido el despacho real de la disparada concedida en la Vigilia del controlador de la carta convertida.
- Registradas en `tests/run_all.py`; `tests/test_programas.py` actualizado (#289 completa).
- **Roja:** con `myl/engine/{game,efectos}.py` anteriores (`git stash`), `test_cartas_F3_convertir_resolver` falla 8 de 9 (la restante es la comprobación de la entrada del catálogo) y `test_convertir_al_resolver` ni importa (`_params_destino_convertir` no existe).

## Resultados

- `python tests/run_all.py`: **143/143** suites (141 previas más `convertir_al_resolver` y `cartas_F3_convertir_resolver`), 822 s, ejecutado completo tras la última corrección.
- Una primera pasada dio 142/143: `robustez_f1` fallaba porque el auditor (`tools/auditar_partidas.py`, regla R20 «un Talismán no es un Permanente») no conocía la conversión al resolver, ahora jugable por los bots con #289. Corrección: el auditor exime a los Talismanes cuyo `mover` tiene `razon == "talisman_resuelto_convertido"`. Se repitió `run_all` completo.
- `tests/test_costes.py` OK (194 aserciones); `unittest` de criterios y trazabilidad: 68 OK; validador (134 filas, 105 enlaces) y `--self-test` OK; `py_compile` OK; `tools/auditar_partidas.py` sin hallazgos; `tools/generar_reimpresiones.py --check` OK; `tools/metricas_catalogo.py --estricto` OK.
- Huellas de referencia: sin cambios, no se regeneró nada.

## DUDAS (sin decidir; conservador aplicado) — para el Especialista junto con las de 7A/7B

1. **Efecto abortado o con error.** La conversión solo se aplica si el Talismán se resolvió con normalidad; con `error_de_efecto` o `aborto_de_efecto` va al Cementerio. ECL-005 Q8/F1 solo cubren «anulada» (no se aplica) y «resuelta sin efecto» (se aplica). Alternativa: aplicarla también tras un aborto, porque el Talismán «se resolvió».
2. **¿Cuenta como entrar en juego?** No dispara ETB ni reemplazos de entrada (#193) ni «cuando una carta entra en juego» de terceros; sí fija `turno_entrada_juego` y renueva la copia. Hoy `_registrar_entrada_para_limites` cuenta la puesta en juego por nombre para «un X por turno» (la conversión pasa por `mover`). Ninguna carta del catálogo lo usa, pero habría que decidir si cuenta.
3. **Exhumado.** Prevalece el Destierro (ECL-009), sin conversión; ninguna adopción dice lo contrario. #275 y #289 no tienen Exhumar impreso, pero un efecto podría exhumarlos.
4. **Prohibiciones e inmunidades de convertir sobre la propia carta.** `#114`, `#238`, `#046` y «no puede ser convertido» no actúan sobre el Talismán que se convierte a sí mismo (no está en juego al resolverse).
5. **Control y zona.** «Tu Línea de Apoyo / tu Oro Pagado» = el jugador que jugó el Talismán, aunque el dueño sea otro (p. ej. un Talismán del Cementerio rival jugado por un efecto).
6. **«Coste 2 o menos» en #289 y los Oros.** Se usa el filtro `coste_2_o_menos`, que excluye cartas sin coste impreso (Oros). Si un Oro en juego debiera contar como de coste 0, #289 podría convertirlo.
7. **Control de la carta convertida por #289.** La disparada concedida («Al comienzo de tu Vigilia, tu oponente Roba…») se lee desde su controlador actual (el oponente), como en 7B; por eso roba el jugador que lanzó #289.
8. **Orden entre la conversión y los avisos de cierre.** La carta se convierte antes de `_cerrar_marco`; mientras tanto sigue `jugandose` (no interactuable). No se observó ningún efecto visible, pero es una decisión de orden.

> **Nota (2026-10-18):** las dudas de este registro quedaron resueltas por ECL-023 (adopción en `F3_adopciones.md`); aplicación y pruebas en [F3_ecl023.md](F3_ecl023.md).
