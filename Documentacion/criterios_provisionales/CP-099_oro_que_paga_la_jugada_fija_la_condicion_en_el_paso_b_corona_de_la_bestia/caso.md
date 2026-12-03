# CP-099 — Corona de la Bestia (#113): «Cuando lo uses para pagar el coste de un Aliado…» es una condición del pago fijada en el Paso B, F4 D.KWTEMP / ECL-030 C3

Versión documental: **2026-11-02**. Procedencia: Especialista Claude (sub agente de IA; [ECL-030](../especialista_claude/ECL-030_dudas_ecl028_ecl029_kwtemp.md), C3: confianza alta en el momento y media en el detalle del recargo); adoptado por el director por delegación el 2026-11-02 ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-030»). Criterio interpretativo aportado por el especialista; no ruling oficial. Interpretación de IA; no ruling oficial.

## Escenario

#113: «Cuando lo uses para pagar el coste de un Aliado de coste 2 o menos, si atacaste con dos o más Aliados en tu turno anterior, ese Aliado no puede ser Anulado y entra en juego con Furia». ¿Cuándo se fija la inmunidad a Anular? ¿Es una disparada?

## DAR literal citado

- `08:30-32`: Anular solo es posible después de pagar todos los costes.
- `08:172-176`: «Cuando utilices este Oro para pagar…» es la redacción del ejemplo de habilidad **continua**.
- `06:16-22`, `03:27-28`: el coste B1 y el pago del Paso B (un solo pago, recargos B2 incluidos).
- ECL-005 Q13.4 (F1, Q13): la inmunidad que concede la instrucción que juega **o paga** queda fijada desde el Paso A o el Paso B.

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

No es una disparada (el rival podría Anular el Aliado ya pagado antes de que resolviera). Es una **condición del pago**: al terminar el Paso B de la jugada de un Aliado, si la Corona estaba entre los Oros pagados, su controlador tiene su habilidad, el coste B1 del Aliado es 2 o menos y se atacó con dos o más Aliados en el turno propio anterior, la jugada queda con inmunidad a Anular y el Aliado entra con Furia (permanente, 7.5). No abre Paso C ni D, no consume el límite por turno de la activada y vale para cualquier jugada de un Aliado. Cuenta también si la Corona paga un recargo B2 de esa jugada (confianza media).

## Contrato técnico

Entrada con `al_pagar_jugada: [{filtro, condicion, inmunidades, con_keywords, criterio}]` (validada al cargar). `Game._fijar_efectos_de_oro_pagado` (tras el Paso B de `_jugar_carta`) lee los `coste_pagado` de la propia jugada, mide el filtro con el coste B1, evalúa la condición de historial (`anterior_propio`, `ataque`, Aliado, mínimo 2), añade las inmunidades a `marco.inmunidades_fijadas` y registra la Furia con `registrar_keywords_al_entrar`. Respeta el silencio de la Corona.

## Emisor y audiencia

`Game._fijar_efectos_de_oro_pagado`, una vez por Oro y declaración que se aplica; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas.

## Pruebas

`tests/test_ecl030.py::C3Corona`: pagada con la Corona, Furia, coste 3 y Tótem no cuentan, un solo ataque, Corona que no paga, Corona silenciada, aviso, activada intacta, consultas sin efecto. Registro: [F4_ecl030](../../jugabilidad/F4_ecl030.md).

## Dudas abiertas

- Confianza media en el recargo B2 (la Corona cuenta si paga un recargo de esa misma jugada).
- El pago de Oro físico toma los primeros Oros de la Reserva (orden físico); no hay elección de qué Oros se pagan (AGENTS §2).
