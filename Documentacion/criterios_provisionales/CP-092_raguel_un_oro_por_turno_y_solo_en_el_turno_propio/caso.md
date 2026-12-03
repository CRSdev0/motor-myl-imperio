# CP-092 — Raguel (#120): un Oro por turno, por cualquier vía, y solo en el turno propio, F4 D.HIST / ECL-028 H1

Versión documental: **2026-11-02** (revisada por [ECL-030](../especialista_claude/ECL-030_dudas_ecl028_ecl029_kwtemp.md), A2 y A3, adoptadas por el director; la versión del 2026-11-01 es la decidida por el usuario). Procedencia: Especialista Claude (sub agente de IA; [ECL-028](../especialista_claude/ECL-028_hist_y_ecl027.md), H1: alta en la cantidad y la vía, media en «en su turno»); decidido por el usuario el 2026-11-01 según la recomendación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-028»). Interpretación de IA; no ruling oficial.

## Escenario

Raguel #120: «Los jugadores solo pueden poner un Oro en juego en su turno». Es una restricción para cada jugador (`08:467-470`) y prevalece sobre la acción (`07:72-75`).

## DAR literal citado

- `08:467-470`, `07:72-75`: restricción de jugador; prevalece.
- `02:13-21`: Reserva de Oro y Oro Pagado son zonas en juego. `03:58-60`: una vez por turno para el Oro de la mano; `05:29-31` exceptúa los efectos; `05:38`.
- `05:118-122`: las restricciones «por turno» cuentan las acciones del turno. `07:11-14`: lo que no se puede hacer no se aplica, en la medida de lo posible.

## Decisión adoptada (criterio aportado por el Especialista y decidido por el usuario; no es literal del DAR)

Dos límites a la vez para los jugadores afectados (los dos, mientras Raguel esté en juego y con habilidad):

1. **Cantidad.** Como máximo **una** entrada de Oro en juego por turno, por **cualquier vía** (Oro de turno, efectos como #265 o #285, buscar o poner en juego, Daga del Bandido, etc.). Cuentan las entradas del turno en curso, incluso las anteriores a la llegada de Raguel.
2. **Momento.** Solo en el **turno propio**: en el turno del rival ningún Oro puede entrar (impide, p. ej., #265 en turno ajeno).
3. **Efecto vetado.** La parte que pondría un Oro de más no se aplica: el Oro se queda en su zona de origen y el resto del efecto sigue. Si un lote pondría varios y solo cabe uno, **elige quien ejecuta la puesta** (CP-013 por analogía): tomar el primero del orden solo vale si ese orden lo eligió él libremente; si el orden viene impuesto (el orden físico del lote), se le ofrece una elección de tantos Oros como quepan, sin reordenar nada más (ECL-030 A3). Los que no entran se quedan en su origen.
4. **Umbral.** Una habilidad cuya única parte es poner a la propia carta (un Oro) en juego y que el veto ya impide no se ofrece (F1 Q2).
5. **Convertir.** Convertir una carta en juego en Oro no es entrar (CP-071) y no cuenta ni se veta. En cambio, un Talismán que «al resolverse se convierte en Oro» sí entra en juego como Oro: con el veto activo no se convierte y va a su destino de siempre.

## Contrato técnico

Raguel declara dos `restricciones` de jugador (`prohibe: poner_oro_fuera_de_turno` y `prohibe: limite_oros_por_turno`, `n: 1`, `alcance: ambos`). `Game.veto_entrada_oro(jugador)` (PURA) las lee con `continuas.restricciones_sobre_jugador` y el historial `entrada` de tipo Oro de este turno. Es el **punto único de control**; lo consultan, antes de mover: `Game._poner_oro` (rechazo de la acción, que no deja rastro más allá del registro de la acción de `aplicar`) y `acciones_legales`; `efectos._mover_a_oro_pagado_comun` (Buscar, Mostrar, `poner_en_oro_pagado`); el selector de `efectos._mover_y_procesar_entradas_poner_en_juego` (por carta, no por lote); `Game._finalizar_talisman_jugado` (conversión al resolver); `Game._evaluar_activacion` (umbral). `GameState.mover` NO lo exige (el fuzz mueve cartas directamente, ignorando las reglas): el punto único lo es por convención y por las pruebas. Cada Oro que no entra por el veto emite `entrada_oro_vetada` (privado para su tenedor si sale de una zona privada) y el aviso `CRITERIO_CP092` (`zones.py`) con `solo_auditoria=True` y `destinatarios=()`.

## Emisor y audiencia

`Game.registrar_entrada_oro_vetada`; solo auditoría interna. Nunca desde consultas ni al rechazar la acción de poner el Oro de turno (`AGENTS.md` §2: un rechazo no deja rastro).

## Pruebas

`tests/test_ecl030.py::A3RaguelLote` (elección de cuál entra, lote mixto, sin hueco, sin Raguel, pureza del cupo) y `tests/test_ecl028.py::H1Raguel` (`test_h1_*` y `test_c120_*`): Oro de turno y luego efecto, efecto y luego Oro de turno, turno ajeno, ambos jugadores, entradas anteriores a Raguel, renovación por turno, Oro Pagado, Buscar, Talismán que se convierte en Oro, sin Raguel/silenciado/fuera de juego, consulta pura, aviso, umbral. En `tests/test_cartas_oleada3_hist.py` se actualizó `test_c120_entrada_del_catalogo` (#120 completa). Registro: [F4_ecl028](../../jugabilidad/F4_ecl028.md).

## Dudas abiertas

- Confianza media en «en su turno» (lectura de dos límites): si se dictamina que solo acota el cupo, basta quitar la restricción `poner_oro_fuera_de_turno` de #120 (el límite es una bandera de dato).
- El destinatario del veto es quien pasaría a controlar el Oro; coincide en todo el catálogo actual con quien pone el Oro. **A2 (ECL-030, confianza media):** el sujeto literal es quien ejecuta la puesta (CP-013); si en el futuro una carta pone un Oro bajo el control de otro jugador, el veto y el cupo deben medirse por **quien pone** el Oro. Sin consecuencias de juego hoy.
- **A3 (ECL-030):** implementado para el selector de `poner_en_juego` (orden físico impuesto): `Game.cupo_entrada_oro` (pura) y una elección `oro_cupo` del ejecutor. Las rutas de un solo Oro por paso (Buscar, Mostrar, Talismán convertido) no tienen lote que ordenar; si aparece una carta real que ponga varios Oros por otra vía, hay que revisar que el orden sea libre o añadir la misma elección.
