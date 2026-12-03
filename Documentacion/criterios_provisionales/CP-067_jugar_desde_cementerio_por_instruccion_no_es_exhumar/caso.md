# CP-067 — Jugar desde el Cementerio por la instrucción de un efecto no es Exhumar, F3 etapa 5/ECL-009 D7.2

Versión documental: **2026-10-12**. Procedencia: Especialista Claude ([ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D7; confianza **media-alta**), adoptado provisionalmente por el director el 2026-10-07 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial.

## Escenario

#247 Nefandos, #094 Juramento y otros: «juega un Aliado desde tu Cementerio sin pagar su coste». Si la carta jugada tiene Exhumar, ¿se juega por Exhumar (con sus consecuencias) o por la instrucción?

## DAR literal citado

- `08_glosario.md:233-236`: Exhumar es jugar desde el Cementerio pagando su coste, sin costes alternativos.
- `08_glosario.md:241-242` y `255-256`: las consecuencias de Exhumar se aplican a la carta jugada «mediante la habilidad de Exhumar».

## Decisión adoptada

Una instrucción externa que autoriza jugar desde el Cementerio sin pagar su coste aporta su propio origen y su propia exención: la carta se juega mediante esa instrucción y no mediante Exhumar. Cada jugada tiene una sola vía. Ejemplo: un Talismán con Exhumar jugado así va al Cementerio, no al Destierro.

## Contrato técnico

- Verbo `jugar` (`efectos.jugar`): nunca pasa `via_exhumar`; llama a `_jugar_carta(autorizado_por_efecto=True, origen_autorizado=Cementerio)`.
- `Game._jugar_carta` rechaza combinar `via_exhumar` con una autorización de efecto o con la exención del coste.

## Emisor y audiencia

`efectos._ejecutar_jugada_por_efecto`, al resolverse la jugada desde el Cementerio de una carta con Exhumar. Escenario `JUGAR-DESDE-CEMENTERIO-POR-INSTRUCCION-NO-ES-EXHUMAR`; `destinatarios=()`, `solo_auditoria=True`; una vez por jugada efectiva; nunca desde consultas.

## Pruebas

`tests/test_jugar_verbo.py` (`SinExhumar`: emisión solo con Exhumar y Talismán que no va al Destierro). Registro de la etapa: [F3_etapa_5.md](../../jugabilidad/F3_etapa_5.md).
