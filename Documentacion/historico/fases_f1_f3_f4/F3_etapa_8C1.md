# F3 etapa 8C-1 — Talismanes de respuesta con modos y vía gratuita condicionada

Fecha: 2026-10-23. Criterio: [ECL-009](../criterios_provisionales/especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md) Q15 (modos de #041 y #280), D7.6 (#023/#059), D9.3 (prevenir un efecto que afecta al jugador), con su adopción en [F3_adopciones](F3_adopciones.md) (punto 2: alcance mínimo) y [ECL-005](../criterios_provisionales/especialista_claude/ECL-005_anular.md) Q8 (destino de la carta anulada). Continúa [F3_etapa_8B](F3_etapa_8B.md) y [F3_ecl024](F3_ecl024.md). CP-081, CP-082 y CP-083.

## Alcance implementado

- **Modos de Talismán de respuesta (CP-081).** `resolucion_talisman.modos_declaracion` (≥ 2 modos `{id, respuesta, objetivos_declaracion?, programa}` + campos comunes `destino_final`, `destino_si_anulado`, `inmunidades`). `Game._validar_resolucion_con_modos` valida cada modo como una resolución completa. El modo se elige en el Paso A de la respuesta (elección `OPCION` pública, antes de los objetivos y del pago, `Game._elegir_modo_talisman`; op `jugar_talisman_modo_reanudar`); en el Paso D solo se ofrecen los modos aplicables (`Game._modos_aplicables_respuesta`, pura); con uno solo no se pregunta. `_jugar_carta(modo_talisman=…)` se propaga por el Paso A de objetivos y por la reanudación de créditos de Oro virtual.
- **`destino_final: "barajar_castillo"`** («Cuando se resuelva, Barájalo en tu Castillo»): al resolverse va al Castillo de su dueño y lo baraja al cerrar el marco; anulada (o con error técnico) va al Cementerio.
- **Evento `afectar_jugador` (CP-083).** Pasos que afectan al jugador oponente de quien controla el efecto (`Game._eventos_de_paso`): Botar, Descartar o Robar a `rival`/`oponente`/`cada_jugador`, y mirar su Mano. La prevención omite esa parte (`efectos._evento_prevenido`) y el resto del efecto se resuelve; en «cada jugador» solo se omite la parte de quien previene.
- **Vía gratuita condicionada (CP-082).** `datos/costes_alternativos.json`: `alternativo: {oro: 0}`, `condicion_ventana: ["oro_propio_afectado"]` y `destino_via_gratuita: "destierro"` (`Game._ventana_cumple_via_gratuita`, ahora con el jugador; `Game._destino_via_gratuita`). El bloqueo de `sin_coste` en las respuestas ya no existía (ECL-024); no hizo falta quitarlo.

## Cartas (`datos/programas/F3_respuestas_modos.json`)

| Carta | Estado |
|---|---|
| #041 Visión de Enoc | **parcial**: Única (keyword), «Cuando se resuelva, Barájalo», modos anular / prevenir. Falta «Cuando Botes esta carta por daño, puedes Barajar hasta cinco cartas de los Cementerios» (D.TRIGMOV, oleada 3) |
| #280 Transformación | **completa**: ambos modos, «y Destiérralo» (también anulada) |
| #023 Fuego Purificador | **completa**: prevención pagando 1 Oro (Cementerio) o vía gratuita con un Oro propio afectado (Destierro) |
| #059 Fuego Purificador | **completa** (reimpresión de #023, generada con `tools/generar_reimpresiones.py`; su coste alternativo está en `costes_alternativos.json`) |

## Criterios aplicados

ECL-009 Q15.1 (modo en el Paso A; solo los aplicables en D), Q15.2 (#041), Q15.3 (#280), D7.6 (#023/#059: jugada sin pagar su coste, CP-066; con #174 solo pagando 1; sin Destierro al pagar), D9.3 + adopción punto 2 (alcance mínimo), ECL-005 Q8.2/Q8.3 (destino de la carta anulada: «y Destiérralo» sí; «Barájalo» no).

## Pruebas

- `tests/test_respuestas_modos.py` (38, motor): validación de `modos_declaracion`, Paso A (oferta, elección pública antes de pagar, un modo auto-elegido, ninguno aplicable, marco no prevenible, CP-081, pureza), destino «Barájalo» (resuelta, anulada, conserva el total de cartas) y `afectar_jugador` (qué pasos afectan al jugador, omisión, «cada jugador», CP-083, no protege otros marcos, pureza).
- `tests/test_cartas_F3_respuestas.py` (53, catálogo real): `test_c041_*` (18), `test_c280_*` (15), `test_c023_*` (17) y `test_c059_*` (3).
- Adaptados: `tests/test_jugar_sin_coste.py` (ahora 5 costes alternativos), `tests/test_programas.py` (#280, #023, #059 completas; fixture de la mano rival sin respuestas jugables en P6 Mammon: antes no había ninguna carta de respuesta en las manos aleatorias). Suites registradas en `tests/run_all.py`.
- **Roja primero**: ambos ficheros se escribieron y se ejecutaron contra el código previo (copia de `HEAD`): `test_respuestas_modos.py` 31 de 38 en rojo (9 fallos, 22 errores) y `test_cartas_F3_respuestas.py` 44 de 53 en rojo (10 fallos, 34 errores); los restantes comprueban pureza o ausencia de oferta, que ya se cumplía.

## Resultados

- `python tests/run_all.py`: **149/149 suites en 920,6 s (~15,3 min)** (147 previas más `respuestas_modos` y `cartas_F3_respuestas`). Una primera pasada completa (1076 s) también dio 149/149; entre ambas se corrigió el auditor (ver abajo).
- `python tests/test_costes.py` 194/194; `unittest` de criterios y trazabilidad OK (68); validador de la matriz (también `--self-test`) OK con 140 filas y 117 enlaces; `py_compile` OK; `generar_reimpresiones.py --check` OK (13 reimpresiones); `tools/auditar_partidas.py` sin hallazgos (600 partidas); `tools/metricas_catalogo.py --estricto` OK.
- **Hallazgo del auditor**: la primera ejecución de `auditar_partidas` dio 2 hallazgos R19 («uid repetido»): #041 vuelve al Castillo al resolverse (Mano→Castillo, entre zonas privadas, sin uid en el log) y puede jugarse otra vez como copia nueva. Se corrigió la regla (`tools/auditar_partidas.py`: la jugada que declara `destino_final` Mano o Castillo libera el uid) y se añadieron dos aserciones a `tests/test_auditor.py` (69/69). No es un fallo del motor.
- Fixture frágil corregido: `tests/test_programas.py` P6 (Mammon): las manos aleatorias de `construir_mazo` pueden traer #041, #280 o #023/#059, que ahora son respuestas jugables y abrían un Paso D que ese test no modela; el fixture aparta esas cartas al fondo del Castillo rival.
- Huellas de referencia (`paso_d_referencia.json`, etc.) sin regenerar: no cambiaron.

## DUDAS (no decididas; conservador)

1. **Conjunto de pasos que «afectan al jugador» (#280 modo 2).** No dictaminado en detalle (DAR `08_glosario.md:22-28`). Se usa el conjunto conservador: Botar, Descartar y Robar dirigidos a «tu oponente» o a cada jugador, y mirar su Mano (incluye el Robar forzado, que «obliga a realizar una acción»). No se prevén restricciones («no puedes jugar…»), daño por combate ni otras acciones sin certeza en el Paso D. Confianza media-baja (CP-083).
2. **«Cada jugador» en el modo 2**: se omite solo la parte de quien previene y el efecto se resuelve para el otro jugador (alcance mínimo). La lectura «total» (el paso entero no ocurre) queda descartada por la adopción.
3. **Un solo modo aplicable no se pregunta** (se elige solo y se registra `talisman_modo_elegido`). Si el Especialista prefiere preguntar siempre, es un cambio de una línea en `_jugar_carta`.
4. **#041 anular, «un Talismán»**: cualquier controlador (también la jugada propia); el coste se mide con el B1 de la jugada (ECL-005 Q13). **Prevenir, «un Aliado»**: en juego, de cualquier controlador.
5. **«Barájalo en tu Castillo»**: «tu» = el Castillo de su dueño (el Talismán se juega desde la Mano propia). Tras un aborto reglamentario se baraja igual (como la conversión, ECL-023 U2); con error técnico va al Cementerio. Se baraja aunque la prevención no llegue a actuar («sin efecto» es resolverse). No decidido por el dictamen.
6. **#023 «Oro que controles afectado»**: solo cuentan los objetos ciertos del Paso D (objetivos capturados en A o pasos globales, ECL-009 Q16.2). Un Oro afectado por un paso con elección en el Paso E no abre la vía gratuita.
7. **Pagar el coste de #023 con el propio Oro afectado** lo mueve de la Reserva al Oro Pagado y cambia su copia: la prevención sobre esa copia fallaría («no se traslada a la copia nueva», CP-078). Es consecuencia de reglas ya adoptadas; el jugador puede elegir otro Oro o protegerse con la vía gratuita.
8. **Privacidad del movimiento de #041 al Castillo**: el `mover` Mano→Castillo no revela la carta (zona privada a privada), aunque su jugada fue pública.
9. **Ruta `solo_si_hay_respuesta`**: las manos aleatorias ahora pueden contener respuestas aplicables (#041, #280, #023/#059), de modo que las partidas de bots abren Paso D más a menudo. No cambia las huellas de referencia (ver Resultados).
