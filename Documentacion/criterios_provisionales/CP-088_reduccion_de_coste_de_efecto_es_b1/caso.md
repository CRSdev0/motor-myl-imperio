# CP-088 — Reducción de coste de un efecto al jugar una carta: es B1 y no «sin pagar su coste» (#001/#015/#028 Miguel), F4 / ECL-026 P3

Versión documental: **2026-10-31**. Procedencia: Especialista Claude (sub agente de IA; [ECL-026](../especialista_claude/ECL-026_cierre_f3.md), P3, puntos 4 y 5) y decisión del usuario del 2026-10-24 (cambio estructural autorizado; [F3_adopciones](../../jugabilidad/F3_adopciones.md), «Adopciones de ECL-026»). Interpretación de IA; no ruling oficial. Confianza del Especialista: media («reducida ≠ sin pagar su coste») y baja (#229).

## Escenario

P0 controla Miguel (#001, #015 o #028) en su turno y usa «Una vez en tu turno, juega una carta de tu mano o de un Cementerio reduciendo su coste en un Oro, hasta un mínimo de 0». Elige una carta (un Talismán sin respuesta, un Aliado, un Tótem o un Arma) y la juega pagando un Oro menos.

## DAR literal citado

- `06_*` (Pasos de una jugada), B1: «Se aumenta y/o reduce el coste (si no indica nada, hasta un mínimo de 1)… El resultado de este cálculo es el coste de la carta que se está jugando y que interactúa con otros efectos (Anula una carta de coste X…)»; B2: se suman los costes adicionales y se restan los Oros menos (`06:13-22`).
- `08_glosario.md:177-186`: reducir el coste es una Condición de Juego; con varias reducciones, «se toma el menor valor entre ellos como coste mínimo».
- `08_glosario.md:154-159` y el ejemplo `:624-629` (coste Alternativo frente a reducción hasta 0): reducir el coste hasta 0 sigue siendo pagar el coste.
- Anexo 2, «Secuencia de cartas jugadas» (`08:587-602`): un Talismán jugado por una habilidad se juega completo (sus pasos A–E) dentro de la habilidad.

## Interpretación adoptada

1. **La reducción de Miguel es B1.** Coste = impreso + aumentos − reducciones, con el **menor** de los mínimos concurrentes (0 con Miguel, aunque la carta traiga «hasta un mínimo de 1», p. ej. #139); la reducción nunca sube el coste y el resultado nunca baja de 0. Ese B1 reducido es el coste de la carta a efectos de anular (CP-044, `MarcoJugada.coste_b1`) y para «cuando juegues una carta de coste X». Después se aplica B2 (costes adicionales y Oros menos).
2. **No es jugar «sin pagar su coste».** La carta se juega pagando su coste, aunque reducido (también reducido a 0): no aplica el recargo de #208 (CP-070), no cuenta para el cupo de jugadas sin coste ni dispara «jugada sin pagar su coste» ni se marca `sin_pagar_coste` (CP-066).
3. **#229 («Sólo puede jugarse pagando su coste impreso») no es elegible por Miguel** (lo conservador: la reducción es obligatoria y el B1 deja de ser el impreso; confianza baja). Marca `solo_coste_impreso` en la entrada de la carta; se excluye de la consulta y se rechaza antes de cobrar.
4. **Talismán por efecto.** Miguel puede jugar un Talismán de su Mano (rama Mano: se elige en el Paso E) o de un Cementerio (rama Cementerio: objetivo del Paso A de Miguel, CP-068/069) que no sea de respuesta, tenga objetivos legales y resuelva más de un 0 %. Su `MarcoJugada` se abre anidado en el Paso E de Miguel, con su propio Paso A (objetivos), B, C, D (puede ser anulado) y E; el Talismán está `jugandose` en su origen de A a E y va al Cementerio de su **dueño**; el Paso E de Miguel termina cuando termina el Talismán. Sin jugables, la parte resuelve sin efecto y la rama Mano no revela nada.

5. **Revisión ECL-027 P9 (2026-10-31, #259 Golpe Solar): la cantidad de la reducción puede ser dinámica y se fija en el B1 de la carta jugada.** «Descarta hasta dos cartas y juega un Aliado de tu mano o Cementerio reduciendo su coste en tantos Oros como cartas hayas Descartado, hasta un mínimo de 0» (`08:624-629`): la reducción es el número de cartas **realmente** descartadas por el Talismán en su Paso E, medida justo antes del Paso B del Aliado y tratada como B1 con mínimo 0 (si vale 0 no hay reducción y el Aliado se juega pagando su coste, no «sin pagar su coste»). En la rama Cementerio el Aliado es objetivo del Paso A, cuando aún no se sabe cuánto se descartará: el Paso A lo valida con la **reducción máxima alcanzable** (min(2, cartas interactuables de la Mano distintas del propio Talismán)) y el Paso E lo revalida con la reducción real (CP-041); si no puede pagarse esa parte se resuelve sin efecto, sin sustituir el objetivo, y el resto del Talismán se aplica. Un Aliado descartado no puede jugarse por la rama Cementerio (se fijó antes en el Paso A) ni por la rama Mano (ya no está en ella). Sin aviso nuevo: se emite el mismo `CP-088` una vez por jugada con reducción pagada.

## Contrato técnico

Verbo `jugar` con `reduccion_coste: {cantidad, minimo}` (y `jugable.reduccion_coste` en la ranura del Cementerio) → `Game._normalizar_reduccion_coste` → `Game._jugar_carta(reduccion_coste=…)` → `Game.coste_efectivo(reduccion_efecto=…)` (B1) y `puede_jugar_por_efecto` / `jugables_por_efecto` (consulta pura, misma regla que el pago). `_validar_resolucion_talisman` acepta la Mano cuando hay autorización de efecto; un Talismán de respuesta se rechaza en consulta y en jugada. La reducción exige autorización de efecto y no se combina con `sin_coste`, `sin_pagar_coste_impreso` ni Exhumar. Reducción dinámica (ECL-027 P9): `reduccion_coste: {"cantidad": {"tipo": "resultado_paso", "clave", "a_zona", "de_zona", "cota_declaracion": {"mano_max": N}}, "minimo": M}` (`Game._es_reduccion_dinamica`, `_validar_reduccion_dinamica`, `_resolver_reduccion_dinamica`), resuelta a `{cantidad, minimo}` entera en el verbo `jugar` y en `efectos._aplicar_jugar_con_objetivo` (Paso E) y, con `declaracion=True` (cota), en `Game._ranura_jugable_ok` (Paso A); un paso de Talismán lleva `hasta: true` (constructor `hasta` al resolver) y `registro: clave` (`registro_pasos` abrir/cerrar) para medir lo descartado (`Game._expandir_pasos_talisman`). Aviso `CP-088` (solo auditoría, `destinatarios=()`) una vez por jugada de efecto con reducción pagada (Paso B), nunca desde consultas.

## Ruta y pruebas

`tests/test_ecl027.py::GolpeSolar259` (reducción dinámica, cota del Paso A, revalidación en el E, Aliado descartado, mínimo 0) y `tests/test_miguel.py` (B1, mínimos, B2, anulación con el coste reducido, 0 ≠ «sin pagar», #229, #041, anidamiento y orden de pasos, ramas Mano y Cementerio, una vez por turno, consulta pura, validación antes de cobrar y emisión única del aviso). Registro: [F4_miguel](../../jugabilidad/F4_miguel.md).

## Dudas abiertas

- Cota del Paso A de la rama Cementerio (confianza media del Especialista, ECL-027 P9): se mide con las cartas interactuables de la Mano distintas del Talismán; el Oro del propio Talismán no se reserva en esa estimación (el pago real lo valida).

- #229 (confianza baja): si el usuario prefiere que la reducción de Miguel no impida jugarla, bastaría retirar la marca `solo_coste_impreso`.
- Alternativa descartada: tratar la reducción como un «Oro menos» (B2); entonces el Talismán conservaría su coste impreso para anular.