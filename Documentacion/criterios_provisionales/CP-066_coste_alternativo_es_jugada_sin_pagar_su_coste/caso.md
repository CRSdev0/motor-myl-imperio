# CP-066 — El coste alternativo de Azazel es una jugada sin pagar su coste, F3 etapa 5/ECL-009 D7.4

Versión documental: **2026-10-12**. Procedencia: Especialista Claude ([ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D7; confianza **alta**), adoptado provisionalmente por el director el 2026-10-07 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial.

## Escenario

#133 Azazel: «Puedes Botar dos cartas para jugarlo sin pagar su coste». ¿La jugada por su coste alternativo cuenta como jugada sin pagar su coste (para #116, #174, #208, #211 y #272/#290), o solo la exención «impresa» de los efectos?

## DAR literal citado

- `08_glosario.md:156-157`: la carta jugada con coste alternativo «no se considera que fue jugada pagando su coste de oro».
- Texto de #133: «para jugarlo sin pagar su coste».
- `06_jugar.md` B2 (`06:19-22`): los costes adicionales se pagan aunque la carta se juegue sin pagar su coste.

## Decisión adoptada

Es una jugada sin pagar su coste. Consecuencias: #174 la veta; #208 añade un Oro adicional (B2) sin «limpiar» la jugada; #116 la cuenta y la limita; #211 y #272/#290 pueden anularla. `MarcoJugada.sin_pagar_coste` vale `True` tanto con la exención impresa de un efecto como con el coste alternativo.

## Contrato técnico

- `Game._jugar_carta` fija `sin_pagar = sin_coste or sin_pagar_coste_impreso`, la usa para el recargo B2 (`coste_adicional_total(sin_pagar_coste=True)`) y para el marco.
- `Game.puede_sin_coste_alternativo` (pura) decide si `Action.jugar(sin_coste=True)` se ofrece en `acciones_legales`.
- `Action.key()` incluye `sin_coste`: jugar pagando y jugar gratis son acciones distintas.

## Emisor y audiencia

`Game._jugar_carta`, tras el Paso B de una jugada con coste alternativo. Escenario `COSTE-ALTERNATIVO-ES-JUGADA-SIN-PAGAR-SU-COSTE`; `destinatarios=()`, `solo_auditoria=True`; una vez por jugada efectiva. No se emite desde `acciones_legales` ni desde las consultas.

## Pruebas

`tests/test_cartas_F3_jugar.py` (`test_c133_cuenta_como_jugada_sin_pagar_su_coste_cp066`, `test_c211_*`, `test_c208_*`) y `tests/test_jugar_verbo.py` (marco y recargo). Registro de la etapa: [F3_etapa_5.md](../../jugabilidad/F3_etapa_5.md).
