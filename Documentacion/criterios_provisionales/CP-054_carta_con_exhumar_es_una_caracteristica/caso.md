# CP-054 — «Carta con Exhumar» es una característica de la copia, no la vía de juego (F3 etapa 4 / ECL-009 D3)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D3); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: **media** (alternativa descartada: «con Exhumar» = jugada por la vía Exhumar).

## Escenario

#096 Expulsar el Mal: «Anula una carta con Exhumar y Destierra esa carta». ¿Puede anular un Aliado con Exhumar impreso que se está jugando **desde la Mano**? ¿Y una carta que solo tiene Exhumar concedida (#190)?

## DAR literal citado

- Glosario, «Exhumar» (`08_glosario.md:233-256`): es una habilidad continua que permite jugar la carta desde el Cementerio; los Aliados, Armas o Tótems cuya caja dice «Puedes jugar este … desde tu Cementerio pagando su coste» también se consideran con Exhumar; **una carta que otro efecto autoriza a jugarse desde el Cementerio no se considera con Exhumar** (`:255-256`).
- Glosario, «Copia» (`08_glosario.md:101-102`): al cambiar de zona la carta se considera una copia distinta. Que lo concedido por un efecto se pierda al cambiar de zona es **inferencia** (ECL-008 P1), no texto literal del DAR (corregido por ECL-014 Q5, 2026-10-09).

## Decisión adoptada

1. «Una carta con Exhumar» es toda carta que **tiene** la habilidad cuando se comprueba: la impresa (aunque se juegue desde la Mano) y la concedida mientras dure (#190 «por el turno»).
2. No cuenta una carta sin Exhumar jugada desde el Cementerio por una autorización externa (#094, #019, #247, Miguel).
3. La ranura de #096 se evalúa en el Paso A y se revalida en el Paso E (CP-041): si la carta pierde la habilidad entre medias, esa parte falla.
4. Un Talismán o Aliado jugado por la vía Exhumar es siempre «con Exhumar» (la tiene); lo que distingue este criterio es la jugada **desde la Mano** o con la habilidad **concedida**.

## Contrato técnico

- `cards.tiene_exhumar(inst)` = `KW_EXHUMAR in keywords_efectivas(inst)`.
- Campo `con_exhumar: true` en una ranura `jugada_en_curso` (`Game._marco_cumple_ranura`).
- `MarcoJugada.exhumada` fija la **vía** (se queda aunque la carta pierda la habilidad): un Talismán exhumado va al Destierro incluso anulado (`_cerrar_jugada_anulada`, `_finalizar_talisman_jugado`).

## Emisor y audiencia

`efectos._aplicar_anular_con_objetivo`, al anular con una ranura `con_exhumar` una jugada que **no** es por la vía Exhumar (jugada desde la Mano o con Exhumar concedida): es donde la lectura «característica» se separa de la lectura «vía». Escenario `CARTA-CON-EXHUMAR-ES-UNA-CARACTERISTICA-NO-LA-VIA-DE-JUEGO`; `destinatarios=()`, `solo_auditoria=True`; una vez por anulación. No se emite al anular una jugada ya exhumada ni desde consultas.

## Pruebas

`tests/test_cartas_F3_agrupar_exhumar.py` (`Expulsar096`: anula una carta con Exhumar jugada desde la Mano y la destierra con CP-054; no se ofrece contra una carta sin Exhumar; la Exhumar concedida cuenta; contra una jugada exhumada no se emite; revalidación en el Paso E) y `tests/test_exhumar.py` (mecanismo).

## Fuera de alcance (no decidido)

Belfegor #014/#047 y Marchosias #147 («Puedes jugarlo desde tu Cementerio…») se tratan como Exhumar por la plantilla autorreferente (ECL-009 D2); el mecanismo `via_cementerio` con coste adicional no se implementa en esta etapa (ninguna de esas cartas se conecta). Libro de Enoc (carta barajada como coste de Exhumar rival) tampoco.
