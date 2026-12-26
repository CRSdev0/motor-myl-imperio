# CP-096 — Uriel (#004/#054): «Puedes jugarlo de tu Destierro pagando su coste» es un permiso de jugar, no una activada, F4 D.TRIGMOV / ECL-029 P1

Versión documental: **2026-11-01**. Procedencia: Especialista Claude (sub agente de IA; [ECL-029](../especialista_claude/ECL-029_trigmov.md), D1: alta en «no ofrecer sin Oro», media-alta en el modelo de permiso); adoptado por el director por delegación, cambio estructural pequeño autorizado por la adopción ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-029»). Interpretación de IA; no ruling oficial.

## Escenario

#004 y su reimpresión #054: «Puedes jugarlo de tu Destierro pagando su coste». Se había modelado como una activada de Vigilia desde el Destierro que ejecutaba `jugar`.

## DAR literal citado

- `02:45-47`: el Destierro solo se abandona si un efecto lo nombra. `08:240-251`: la fórmula gemela del Cementerio es Exhumar, un permiso continuo de jugar con los tiempos normales del tipo.
- `08:80-81`: una forma de jugar una carta no es una habilidad que pueda cancelarse. `08:74-77`: las activadas sí se cancelan.
- `08:168-169`, `07:47-48`: los costes deben poder pagarse para declarar. `06:28-29`: una jugada anulada va al Cementerio. `08:234-236`: sin coste alternativo (por analogía con Exhumar).

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

Es una **jugada** con origen Destierro, como Exhumar con otra zona: no se cancela, no abre Paso C/D propio de habilidad, no dispara «cuando utilices una habilidad», no consume el límite por defecto de una vez por turno (el único tope es «un Uriel por turno», que ya cubre toda entrada) y **no se ofrece si no se puede pagar**. Tiempos de un Aliado (Vigilia propia). Se admiten reducciones B1; no hay coste alternativo ni «sin pagar su coste». Si se anula, permanece en el Destierro (corrección posterior, por la FAQ de Alucard; antes iba al Cementerio). Solo del Destierro **propio**.

## Contrato técnico

`Action.jugar(uid, via_destierro=True)` (campo de verdad; entra en `key()`). La entrada declara `jugable_desde: ["destierro"]` (se retira `activada:uriel_jugarlo_del_destierro`; la generada de #054 también). `Game._puede_jugar_desde_destierro` (el silencio lo suprime), `_validar_via_destierro`, `jugables_desde_destierro` (PURAS) y `_acciones_jugar` (candidatas del Destierro con el mismo pago que desde la Mano). `Game._jugar_carta(via_destierro=…)` no se combina con Exhumar, coste alternativo, «sin pagar», autorización de efecto ni respuesta; `efectos.jugar_creditos_oro_reanudar` y la reentrada conservan el campo. Solo Aliados, Tótems y Armas (no Talismanes).

## Emisor y audiencia

`Game._jugar_carta` emite el aviso CP-096 con `solo_auditoria=True` y `destinatarios=()`, una vez por jugada declarada desde el Destierro; nunca desde consultas ni al rechazar la acción. El log público de `jugada_declarada` añade `desde_destierro` solo cuando es cierto.

## Pruebas

`tests/test_ecl029.py::P1UrielDestierro`: sin Oro no se ofrece, se ofrece como jugar en la Vigilia propia, paga el coste y entra en juego, reimpresión, ni en la Guerra ni en turno ajeno, solo Destierro propio, carta sin permiso, sin marco de habilidad ni límite por turno, la activada no gasta el permiso, anulada permanece en el Destierro, incompatibilidades, rechazo sin cobro, silenciado, consulta pura, aviso. Se actualizan dos pruebas de `test_cartas_oleada3_trigmov.py`. Registro: [F4_ecl029](../../jugabilidad/F4_ecl029.md).

## Dudas abiertas

- Confianza media en excluir el coste alternativo y «sin pagar su coste» (por analogía con Exhumar, sin carta que lo ponga a prueba).
