# F3 · Paso b de la Fase Final (punto 5 de la cola de TRASPASO)

> **Actualizado por ECL-020** ([F3_ecl020.md](F3_ecl020.md), 2026-10-12): actúan ambos jugadores con prioridad desde el activo (CP-061), `fase_final_propia` ya no existe para activadas, se añade `fase_final_oponente` y `momentos_jugar` para Aliados, Tótems y Armas. Las dudas 1 a 5 de abajo están resueltas allí; el texto siguiente es el estado previo.

**DAR 5.D (`docs/dar/secciones/05_fases.md`).** a) se disparan y resuelven las habilidades «Al comienzo de la Fase Final» / «En la Fase Final»; **b) «Se pueden jugar cartas que puedan jugarse "Al comienzo de la Fase Final" o "En la Fase Final"»**; c) término del turno (expiraciones, U2); d) robo; e–f) límite de mano. El DAR no dice quién tiene prioridad en b ni si actúa el rival, y habla de *jugar cartas* (no de activar habilidades).

**Cambios.**
- `timing.py`: `TP.FASE_FINAL_LIBRE = 18` entre INICIO_FASE_FINAL y FIN_DE_TURNO (el enum conserva el orden del turno; FIN_DE_TURNO, ROBAR_Y_LIMITE y DESCARTE_POR_LIMITE pasan a 19–21; los TP se registran por nombre, nada depende del valor). `test_unidad` actualizado a 22 puntos. Punto de decisión **condicional**, como `DESCARTE_POR_LIMITE`.
- `actions.py`: `ActionType.CERRAR_FASE_FINAL` (cierra el paso b).
- `game.py`:
  - el manejador de `INICIO_FASE_FINAL` pasa a `FASE_FINAL_LIBRE`, dispara el paso a y, si no hay elección pendiente y `_ofertas_fase_final(turno_de)` está vacía, salta directo a `FIN_DE_TURNO` (comportamiento anterior, sin decisión ni coste para bots). Si una disparada del paso a deja una elección, el paso b se evalúa después en `auto_avanzar`.
  - `_ofertas_fase_final(j)` (pura): Talismanes de la Mano jugables (`_acciones_jugar(solo_talismanes=True)`) + `_acciones_activadas(j)`; solo para el jugador del turno.
  - `acciones_legales` en el paso b: ofertas + `CERRAR_FASE_FINAL`; sin ofertas devuelve `[]`. `quien_decide` = jugador del turno.
  - Momento nuevo `fase_final_propia` en `MOMENTOS_ACTIVACION` (activadas) y en `resolucion_talisman.momentos` (campo nuevo, mismo formato y valor por defecto `vigilia_propia` + `guerra` que las activadas; sin él nada cambia). `_ventana_talisman(jugador, momentos)` (pura) rige Vigilia, Guerra y paso b; `_jugar_carta` la reaplica al ejecutar. En el paso b solo se juegan Talismanes (Aliados/Tótems/Armas se rechazan).
  - `_ventana_activacion` y `_activar_habilidad_en_marco` aceptan `FASE_FINAL_LIBRE`.
- No existe `fase_final_oponente` (ver DUDA 1): un momento desconocido hace la declaración inválida (no se ofrece).

**Criterios.** Texto literal del DAR 5.D.b. Sin CP nuevo (CP-065 sigue siendo el último): no hay interpretación aplicada, solo se abre la ventana que el DAR describe; que solo actúe el jugador del turno es el mínimo conservador, no un criterio adoptado.

**Pruebas.** `tests/test_paso_b_fase_final.py` (14, registrada en `run_all`): sin ofertas no hay decisión; activada abre el paso, el rival no actúa, `una_vez_por_turno` y cierre; efectos de fin de turno siguen vigentes en b y expiran en c; momentos por defecto/vigilia/guerra no abren el paso; momento inválido no se ofrece; Talismán con `fase_final_propia` se ofrece y se juega en b; solo-final no se ofrece ni se juega en Vigilia; sin `momentos` conserva el comportamiento; `momentos` mal formados no se ofrecen; pureza de la consulta; `CERRAR_FASE_FINAL` fuera de b se rechaza. Roja inicial: 7 de 14 fallan contra el código previo (el resto cubre invariantes que ya se cumplían). Ajuste de un test existente: `test_ventanas_turno` acepta `FASE_FINAL_LIBRE` como `tp` durante el paso a.

**Huellas.** Sin cambios: ninguna carta del catálogo declara `fase_final_propia`, así que en partidas reales el paso b nunca tiene ofertas. Resultados de verificación en el mensaje de cierre.

**DUDAS para el Especialista.**
1. ¿Actúa también el rival en el paso b, y con qué prioridad/orden? El DAR no lo fija. Se aplicó solo el jugador del turno. Afecta a #197 Marcha sobre Versalles («Puedes jugarlo al comienzo de la Fase Final oponente»), que necesita `fase_final_oponente` y que decida el rival; por eso ese momento no se añadió.
2. ¿«Al comienzo de la Fase Final» y «En la Fase Final» son la misma ventana de juego (paso b) o «al comienzo» es anterior al paso a? Se trató como una sola ventana (paso b).
3. ¿Las *habilidades activadas* pueden usarse en el paso b? El DAR 5.D.b solo habla de jugar cartas; se admitió `fase_final_propia` en activadas por encargo, y ninguna carta real lo usa todavía. Las «En tu Fase Final, puedes…» del catálogo siguen siendo disparadas del paso a.
4. Jugar en b Aliados/Tótems/Armas con «Puedes jugarlo… Fase Final» (no hay ejemplo en el catálogo): solo se soportan Talismanes.
5. Exhumar en el paso b no se ofrece (la ventana de Exhumar sigue siendo Vigilia/Guerra).
