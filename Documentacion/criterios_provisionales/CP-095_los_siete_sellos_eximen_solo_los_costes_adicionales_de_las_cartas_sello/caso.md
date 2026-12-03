# CP-095 — Los Siete Sellos (#114): «no pagas costes adicionales mientras juegas o utilizas la habilidad de cartas Sello», F4 D.TRIGMOV / ECL-029 P8c

Versión documental: **2026-11-01**. Procedencia: Especialista Claude (sub agente de IA; [ECL-029](../especialista_claude/ECL-029_trigmov.md), P8, #114: confianza media); adoptado por el director por delegación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-029»). Interpretación de IA; no ruling oficial.

## Escenario

#114: «…no pagas costes adicionales mientras juegas o utilizas la habilidad de cartas Sello». Alcance dudoso: ¿qué se exime y a quién?

## DAR literal citado

- `06:19-22`, `08:160-163`: el coste adicional (B2) es todo coste extra que otra carta fija para la acción. `08:165-167`: también los que se pagan en el Paso E.
- `08:177-179`: los aumentos B1 son condición de juego, no coste adicional.
- `07:17-18`: la Regla de Oro vence a `08:391-392`.

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

Se eximen **solo** los costes adicionales (B2) que **otras cartas** imponen al jugar un Sello o al utilizar su habilidad (p. ej. Raguel #120, Camino del Inca #208). **No** se eximen: el coste impreso, los costes propios de la habilidad (p. ej. «pagar un Oro y Descartarlo» de #106) ni los aumentos B1. Vale solo para el controlador de #114 («no pagas»), solo para cartas Sello (arquetipo `sello`) y mientras #114 esté en juego y conserve su habilidad.

## Contrato técnico

La entrada de #114 declara `exime_costes_adicionales: {"filtro": "sello"}`. `Game.exime_costes_adicionales(jugador, carta)` (PURA) devuelve las fuentes en juego bajo el control de `jugador`, con habilidad, cuyo filtro cumple la carta. `Game.coste_adicional_total` la consulta primero (con `sin_eximir=True` da el recargo que habría sin ella): es el punto único de la consulta (`acciones_legales`, `coste_efectivo`, `puede_jugar_por_efecto`) y del pago de la jugada; todo coste adicional nuevo, incluido uno al utilizar una habilidad, debe pasar por ese método. Hoy ninguna carta del catálogo impone un recargo al utilizar una habilidad.

## Emisor y audiencia

`Game._jugar_carta` emite el aviso CP-095 con `solo_auditoria=True` y `destinatarios=()`, una vez por jugada en la que la exención elimina un recargo positivo; no se emite si no había recargo, ni desde consultas. Con la exención no se emite CP-070 (recargos acumulados de #208).

## Pruebas

`tests/test_ecl029.py::P8cSieteSellos`: un Sello con y sin #114, un Talismán no Sello, solo su controlador, no exime el coste impreso ni el B1, recargo de «jugar sin pagar su coste», sin habilidad o fuera del juego no exime, aviso una sola vez, sin recargo no avisa, consultas puras. Registro: [F4_ecl029](../../jugabilidad/F4_ecl029.md).

## Dudas abiertas

- La exención de costes al utilizar la habilidad de un Sello no tiene hoy ninguna carta que la ponga a prueba; queda cubierta por el punto único.
