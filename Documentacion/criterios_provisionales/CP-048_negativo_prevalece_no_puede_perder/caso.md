# CP-048 — «No puede perder su habilidad» prevalece sobre «pierde su habilidad» (F3 etapa 2 / ECL-008, contrato técnico 1)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), contrato técnico, punto 1); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media (es una interpretación de DAR 7.4).

## Escenario

#046 Libro de Revelaciones (Oro): «Si está en tu Reserva, no puede perder su habilidad». Otra carta intenta hacerle perder la habilidad (Tetramorfo no puede elegir Oros, pero sí un silencio continuo o un efecto de Aliado «oponente»; el caso se prueba con fixtures sobre definiciones reales, porque #046 no se conecta en esta etapa).

## DAR literal citado

- DAR 7.4 (`07_habilidades.md:72-75`): cuando dos continuas se contradicen «siempre tendrá prioridad el efecto en negativo (por ejemplo entre ganar una habilidad y perder esa habilidad, el negativo es perderla)».
- El DAR no resuelve el caso «pierde» frente a «no puede perder». Es la interpretación del dictamen: la restricción «no puede» es el negativo y manda sobre el efecto que pretende quitar la habilidad.

## Decisión adoptada

1. Una carta protegida (la continua de la protección está activa) **no pierde su habilidad** por un efecto de instancia ni por una continua; mientras esté protegida el verbo la omite y **no deja un efecto latente** (si la protección cesa después, la carta no queda silenciada retroactivamente).
2. La protección depende de su condición (en #046, estar en la Reserva) y no de que la carta conserve su habilidad: está protegida precisamente por tenerla.

## Contrato técnico

`continuas.protegida(game, inst)` (pura) y el efecto declarativo `{"tipo": "no_pierde_habilidad"}` en `continuas` (ámbito `fuente`); `continuas.silenciada` lo aplica al cerrar el conjunto silenciado; `efectos._silenciar_cartas` omite a la protegida con el evento `perder_habilidad_omitida`.

## Emisor y audiencia

`efectos._silenciar_cartas`, una vez por resolución del verbo en la que la protección dejó fuera al menos una carta. Escenario `NEGATIVO-PREVALECE-NO-PUEDE-PERDER-SU-HABILIDAD`; `destinatarios=()`, `solo_auditoria=True`. No se emite desde consultas (`silenciada`) ni cuando la protección no interviene.

## Pruebas

`tests/test_silenciar.py` (`Etapa2Continuo.test_no_puede_perder_su_habilidad`, `CriteriosProvisionales.test_cp048_*`).

## Fuera de alcance (no decidido)

La parte «los demás Oros no pueden ser convertidos» de #046 (F3 etapa 6) y la carta #046 completa.

## Actualización ECL-013 (2026-10-08)

Procedencia añadida: Especialista Claude ([ECL-013](../especialista_claude/ECL-013_silenciar.md)), adoptado por el director por delegación; U1 y U2 decididos por el usuario (2026-10-08); detalle en [F3_adopciones.md](../../jugabilidad/F3_adopciones.md). Q4: CP-048 **confirmado**. Los silencios por nombre o continuos se reevalúan en cada consulta (si la protección cesa, la carta pierde la habilidad; si cesa la fuente, la recupera).

## Actualización 2026-11-07: conversión «sin habilidad» no es pérdida de habilidad

Criterio aportado por el usuario: la protección de CP-048 impide el verbo
`perder_habilidad` y el silencio continuo (A), pero **no** la conversión que
establece que la carta pasa a ser una carta sin habilidad (C). La conversión es
un cambio de características, no una pérdida: la carta resultante queda sin
habilidad y la protección no la revierte; solo se omite el efecto de silencio.
La protección contra convertirse (`ser_convertido`) se evalúa aparte. Este
criterio supera la lectura anterior de las pruebas de conversión y se documenta
en [AUDITORIA_HABILIDADES_2026-11-07.md](../../jugabilidad/AUDITORIA_HABILIDADES_2026-11-07.md).
