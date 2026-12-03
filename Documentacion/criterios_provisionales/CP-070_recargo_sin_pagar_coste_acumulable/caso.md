# CP-070 — El recargo de #208 es acumulable, F3 ECL-021

Versión documental: **2026-10-12**. Procedencia: Especialista Claude (ECL-021, Q3 (media)); decidido por el usuario (2026-10-12) ([ECL-021](../especialista_claude/ECL-021_jugar_sin_coste.md)); adoptado el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Criterio aportado por el usuario; interpretación de IA, no ruling oficial.

## Escenario

Una #208 en cada Reserva y una jugada sin pagar su coste: ¿+1 o +2?

## DAR literal citado

- `08_glosario.md:230-232`: un efecto sin sujeto afecta a cada jugador.
- `06_jugar_cartas.md:19-22`: los costes adicionales se pagan aunque se juegue sin pagar el coste.

## Decisión adoptada

Son dos efectos independientes de «cuesta un Oro adicional»: se acumulan (+2).

## Contrato técnico

- `modcoste.coste_adicional_continuo` ya sumaba todos los modificadores; `modcoste.recargos_sin_pagar` (pura) cuenta los aportes con `jugada: sin_pagar_coste`.

## Emisor y audiencia

`Game._jugar_carta`, al declarar una jugada sin pagar su coste con dos o más aportes. Escenario `RECARGO-SIN-PAGAR-COSTE-ACUMULABLE`; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas. Una vez por aplicación efectiva.

## Pruebas

tests.test_ecl021. Registro: [F3_ecl021.md](../../jugabilidad/F3_ecl021.md).
