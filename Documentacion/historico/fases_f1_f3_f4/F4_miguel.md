# F4: Miguel (#001/#015/#028) y la reducción de coste de `jugar` (ECL-026 P3, CP-088)

Fecha: 2026-10-31. Cambio estructural autorizado por el usuario ([F3_adopciones](F3_adopciones.md), «Adopciones de ECL-026», P3). Dictamen: [ECL-026](../criterios_provisionales/especialista_claude/ECL-026_cierre_f3.md) P3. Ficha: [CP-088](../criterios_provisionales/CP-088_reduccion_de_coste_de_efecto_es_b1/caso.md).

## Qué se hizo

- **Talismán por efecto desde la Mano.** `_validar_resolucion_talisman` acepta la Mano cuando hay autorización de efecto (`jugar` con `origen: mano`); un Talismán de respuesta se rechaza en la consulta (`puede_jugar_por_efecto`) y en la jugada. El `MarcoJugada` del Talismán se abre anidado en el Paso E de Miguel con su propio Paso A–E (ya funcionaba para el Cementerio, CP-068/069). La reentrada tras el Paso A (modo, objetivos) ahora conserva `origen_autorizado`, `autorizado_por_efecto` y `permitir_elegir_portador` (`reentrada_a` en `_jugar_carta`): antes un Talismán de efecto con objetivos los perdía.
- **`reduccion_coste: {cantidad, minimo}` en `jugar`** (también `jugable.reduccion_coste` en la ranura del Cementerio y en los pasos `ref` de activadas y Talismanes). `Game.coste_efectivo(reduccion_efecto=…)` calcula B1 = impreso + aumentos − reducciones con el menor de los mínimos (incluidos los de `coste_propio`, p. ej. #139), sin subir el coste ni bajar de 0; `MarcoJugada.coste_b1` guarda ese B1 (CP-044); B2 se suma después. Pasa por consulta (`puede_jugar_por_efecto`, `jugables_por_efecto`), pago, reanudación de créditos de Oro y elección de portador. No se combina con `sin_coste`, `sin_pagar_coste_impreso` ni Exhumar, y exige autorización de efecto. Reducido a 0 no es «sin pagar su coste» (sin #208, sin cupo, sin CP-066/070).
- **#229** no es elegible por Miguel: marca `solo_coste_impreso` añadida por *extensión* en `F4_miguel.json` (no se toca `A9_botar.json`; la carta sigue parcial).
- **Catálogo.** `datos/programas/F4_miguel.json`: #001 completa (ETB: el oponente Descarta dos, `hasta` dos Robos, inmunidad `cancelar`; activada `opciones` `mano`/`cementerio`, `limite: en_tu_turno`, una vez por turno). #015/#028 se generan con `tools/generar_reimpresiones.py`. Lista manual de completas de `tests/test_programas.py` actualizada.
- **Auditor.** R19 acepta un coste pagado menor que el impreso cuando precede un aviso CP-088.
- **Tests existentes ajustados** porque «el primer Aliado» de la base era Miguel y ahora tiene programa: `test_generar_oro*`, `test_buscar_oro_pagado`, `test_poner_en_juego_disparadores`, `test_criterios_provisionales_eventos` (CP-023: Aliado sin programa de Fuerza 5) y `test_talismanes_ordinarios` (la Mano ya se abre con autorización de efecto).

## Criterios y decisiones

- CP-088 nuevo (aviso solo de auditoría, una vez por jugada con reducción pagada). Fichas, matriz (145 filas), plan, registro de eventos, README y validador actualizados.
- La rama Mano se ofrece siempre (no se consulta la Mano, F3_ecl021 duda 1).
- Con una sola candidata no hay elección en el Paso E (comportamiento ya existente de `jugar`).

## Pruebas

`tests/test_miguel.py` (39 tests, registrada en `run_all`): tests por cláusula `test_c001_*`/`c015`/`c028`, anidamiento y orden de pasos, Paso A del Talismán antes de pagar, anulación con B1 reducido (coste 0 sí, coste 1 no), 3→2, 0→0, 1→0, mínimos (#139), B2, 0 ≠ «sin pagar» (#208), #229 y #041 no elegibles, sin objetivos/0 %, restricción de Talismanes, ramas Cementerio (Exhumar → Cementerio; Talismán rival → su dueño), Aliado con ETB y Arma, una vez por turno, consulta pura, validación antes de cobrar. Roja: 39/39 fallan o dan error contra `HEAD`.

## Pendiente / DUDAS

1. **#259 Golpe Solar no conectada:** su reducción es «tantos Oros como cartas hayas Descartado» (cantidad dinámica conocida solo tras el Descarte, posterior al Paso A del Talismán) y mezcla modos Mano/Cementerio con objetivo; requiere `reduccion_coste` dinámica (D.CANT) y revalidar la ranura `jugable` en el Paso E.
2. **#229 (confianza baja):** si se prefiere que Miguel pueda jugarla, basta retirar `solo_coste_impreso`.
3. Miguel con mazos reales pregunta al rival por 2 descartes: las suites que usaban «el primer Aliado» (= Miguel) como fixture se ajustaron; no se excluyó ninguna semilla.
