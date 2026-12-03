# CP-039 — Mostrar omite cartas que se están jugando y baraja en huecos (BR-11/Q5)

Versión documental: **2026-10-06**. Procedencia: Especialista Claude ([ECL-002](../especialista_claude/ECL-002_mostrar_recorrido_carta_protegida.md)); adopción provisional del director por delegación del usuario (2026-10-06). Interpretación de IA, no ruling oficial.

## Escenario

Un Talismán T que se está jugando (`jugandose=True`) permanece en el Castillo (por ejemplo, jugado por Buscar/Jugar desde su propio Castillo) y un efecto Mostrar recorre ese Castillo desde el tope: «hasta mostrar X» o «muestra N cartas». Vale para Castillo propio o rival, cualquier actor y varias protegidas.

## DAR literal citado

- `docs/dar/secciones/06_jugar_cartas.md:34-36`: la carta que se juega permanece en su zona y no se puede interactuar con ella salvo autorización específica.
- `08_glosario.md:334-338` (Interactuar): incluye «mostrarla».
- `08_glosario.md:361-370` (Mostrar): una a una, en la medida de lo posible, barajado tras el efecto.
- `08_glosario.md:289-310` (Hasta) y `02_zonas.md:11` (Castillo vacío). El DAR no dice expresamente cómo se recorre una zona con una carta no interactuable.

## Decisión adoptada

1. El recorrido omite toda carta que no pasa `puede_interactuar()`: no se revela, no se evalúa contra filtros, no cuenta para N ni para «hasta mostrar» y no forma parte del resto.
2. Resolución en la medida de lo posible; no se aplica la regla de suficiencia de costes (CP-009).
3. Antes de mover se revalida la interactuabilidad; una seleccionada que pasó a protegida no se mueve ni se sustituye.
4. Al cerrar, si el Castillo intervenido contiene protegidas, se barajan solo las interactuables en sus huecos (modelo CP-012); sin protegidas, barajado ordinario idéntico al histórico (mismo consumo de RNG).
5. No se adelanta la derrota mientras la protegida siga en el Castillo; la derrota llega, si procede, en su cierre (D25.5).
6. Se levanta el veto preventivo D25.7 para Mostrar sobre el mismo Castillo del Talismán en resolución.

## Contrato técnico

- `efectos.mostrar`: `continue` antes de `revelar_publicamente` para cartas no interactuables.
- `efectos._continuar_mostrar_destinos`: revalidación previa; evento público `mostrar_objetivo_bloqueado` (destinos fuera del juego) o el `poner_en_oro_pagado_bloqueado` existente (Oro Pagado).
- `efectos._cerrar_mostrar`: `barajar_castillo(..., solo_interactuables=True)` solo con protegidas.
- `Game._validar_resolucion_talisman` (veto D25): se eliminó la rama de Mostrar; sus alias (`castillo`, `castillo_propio`, `castillo_rival`) ya no pueden eludir un veto que no existe. Corrige el `ErrorDeInvariante` del punto 8 del contrato de ECL-002.

## Emisor y audiencia

`efectos._cerrar_mostrar`, una vez por aplicación efectiva, si hubo omisión de protegidas en el recorrido, revalidación bloqueada o barajado en huecos. Escenario `MOSTRAR-OMITE-PROTEGIDAS-BARAJA-EN-HUECOS`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = actor. Puede delatar la carta protegida o su posición: sin proyección a jugadores. Sin emisión en rechazos previos ni consultas.

## Pruebas

`tests/test_mostrar_auditoria.py::BR11Cierre`: `test_cp039_protegida_en_tope_no_se_revela_ni_cuenta` (P0/P1, propio/rival), `test_cp039_filtro_que_la_protegida_cumpliria`, `test_cp039_n_fijo_resuelve_en_la_medida_de_lo_posible`, `test_cp039_regresion_error_de_invariante_al_seleccionar_protegida`, `test_cp039_protegidas_interiores_conservan_hueco`, `test_cp039_castillo_solo_protegida_sin_derrota`, `test_cp039_ultima_interactuable_no_adelanta_derrota`, `test_cp039_sin_protegidas_conserva_barajado_ordinario`, `test_cp039_seleccionada_que_pasa_a_protegida_no_se_mueve_ni_sustituye`, `test_cp039_jugada_desde_castillo_propio_sin_veto_preventivo` (P0/P1, `castillo` y `castillo_propio`). Fixtures BR11-09/Q2-04 corregidos con Talismán protegido. Regresión roja: [br11_cierre_rojo.txt](../blindaje_trazabilidad/br11_cierre_rojo.txt).

## Extensión a Buscar (decisión del usuario 2026-10-06)

El usuario decidió alinear Buscar con Mostrar; no se crea un CP nuevo. Cuando el Castillo intervenido por Buscar contiene una carta protegida (`jugandose=True`, por ejemplo el Talismán que resuelve desde ese Castillo), el barajado de cierre es en huecos (`barajar_castillo(..., solo_interactuables=True)`; la protegida conserva su posición). Sin protegidas, el barajado ordinario no cambia y no altera el RNG de las suites existentes. El caso Buscar de un Talismán sobre su propio Castillo (D25) queda así cubierto también al barajar.

- Emisión: CP-039 con escenario `BUSCAR-BARAJA-EN-HUECOS-CON-PROTEGIDA` (versión 2026-10-06) en `efectos._continuar_movimientos_buscar`, tras `buscar_resuelto`, una vez por aplicación; `destinatarios=()`, `solo_auditoria=True`. Se suma al CP-008 privado existente (`tests/test_criterios_provisionales_eventos.py` adaptada).
- Pruebas: `tests/test_buscar_jugar_talismanes.py` (barajado en huecos y ETB tras el Cementerio, P0/P1) y `BuscarEtbTrasCierre.test_sin_protegidas_el_barajado_es_el_ordinario`.
