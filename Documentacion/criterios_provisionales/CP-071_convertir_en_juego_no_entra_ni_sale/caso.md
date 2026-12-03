# CP-071 — Convertir dentro del juego no es entrar ni salir, F3 ECL-008 D4

Versión documental: **2026-10-12**. Procedencia: Especialista Claude (ECL-008, D4 (alta en «no entra ni sale»; media en la reubicación por tipo)); adoptado provisionalmente por el director el 2026-10-07 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Criterio aportado por el Especialista; interpretación de IA, no ruling oficial.

## Escenario

Un efecto convierte una carta que ya está en juego (#180 Shango: un Aliado en un Tótem sin habilidad; #181 y #090: un Oro en un Oro sin habilidad). ¿La carta entra o sale del juego? ¿Dónde queda? ¿Qué pasa con las Armas de un Aliado que deja de serlo?

## DAR literal citado

- `08_glosario.md:99-102` (Copia; «sale del juego» es pasar de una zona dentro del juego a una fuera).
- `08_glosario.md:405-406`: el Arma sin portador válido va al Cementerio de su dueño.
- `02_zonas.md`, `03_tipos_de_carta.md:26-27` (zona de cada tipo).

## Decisión adoptada

- Convertir en juego no es entrar ni salir: sin «cuando entra», sin «cuando sale», sin contar como poner un Oro. La conversión y los demás efectos con duración acompañan a la carta (ECL-008 P1, premisa A1).
- Sin zona indicada por el texto, la carta pasa a la zona de su controlador que corresponde al nuevo tipo: Aliado, Línea de Defensa; Tótem, Línea de Apoyo; Oro, Reserva. Ese movimiento interno reinicia el «una vez por turno» (D3 sin cambios) y renueva `identidad_copia` (ECL-006); conserva el turno de entrada.
- Un Aliado que deja de serlo envía sus Armas al Cementerio de su dueño.
- **Revisión ECL-026 P6 (2026-10-30, adoptada por el usuario el 2026-10-24; el identificador y la versión del aviso no cambian):** el Arma enviada al Cementerio por quedarse sin portador **sale del juego** (`08:99-101`, `08:129-132`): dispara «Cuando salga del juego» (#141, #172) con el controlador que tenía y sus características de origen, declarada al terminar el efecto de la conversión (ECL-017 Q1) o, si la conversión es un coste, en el paso C. **No es «Destruida»** (`08:406-409` dice «enviada»; `08:328-330`): «Cuando sea Destruida» (#231) no se dispara. «Cuando sea puesta en tu Cementerio» (#235) solo se dispara si el Cementerio donde cae es el del controlador de la disparada (confianza baja; el motor aún no tiene ese evento). Lo mismo al expirar una conversión (CP-074). Al reconvertir al portador el Arma no vuelve.

## Contrato técnico

- `GameState.convertir` (efecto `conversion` en `CardInst.efectos_temporales`, vista `CardInst.conversion`), `GameState.tipo_efectivo` y `definicion_efectiva`; `CardDef` nunca se muta. Verbo `convertir` (`efectos.convertir`).
- La expiración y la conversión al resolver son la etapa 7.
- P6: `GameState._enviar_armas_sin_portador` mueve las Armas y anota su salida en `GameState.salidas_armas_pendientes`; `Game.despachar_armas_sin_portador` las entrega al despachador común (`disparar_salidas_lote`, razón `arma_sin_portador`) tras `efectos._convertir_cartas`, al expirar una conversión de fin de turno (`_concluir_efectos_de_turno`) y al comienzo de turno (`_avanzar_turno`). Pruebas: `tests/test_ecl026.py` (`P6ArmasPorConversion`).

- Revisión menor ECL-027 P16 (2026-10-31, sin aviso nuevo): la salida de un Arma que se queda sin portador por la **expiración** de una conversión (paso c de la Fase Final o paso 1 de la Agrupación) se declara y resuelve al **cerrar ese paso**, en un bloque APNAP (primero el jugador activo), y la elige su **controlador previo** (CP-056) con su «puedes» y sus costes (#141: Descartar) en ese momento. En la Fase Final el bloque se resuelve dentro del paso c, antes del Robo (d) y del límite de Mano (e); en la Agrupación, al terminar el paso 1 y **antes** de las disparadas «Al comienzo del turno» del paso 2. Si el controlador previo es el jugador no activo, decide él. Ya se comportaba así (`_concluir_efectos_de_turno` y `_avanzar_turno` despachan `despachar_armas_sin_portador`); se añadió la prueba de punta a punta (`tests/test_ecl027.py::P16SalidaAlExpirar`, con una cláusula fixture de la forma de #141 porque #141 no está conectada).

## Emisor y audiencia

`efectos._convertir_cartas`, una vez por verbo que convierte al menos una carta. Escenario `CONVERTIR-EN-JUEGO-NO-ENTRA-NI-SALE-REUBICA-POR-TIPO`; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas.

## Pruebas

tests.test_convertir, tests.test_cartas_F3_convertir. Registro: [F3_etapa_6.md](../../jugabilidad/F3_etapa_6.md).
