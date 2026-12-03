# CP-081 — Modo de un Talismán de respuesta, elegido en el Paso A (#041, #280), F3 etapa 8C-1 (ECL-009 Q15.1)

Versión documental: **2026-10-23**. Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), Q15, confianza media), adoptado provisionalmente por el director el 2026-10-07. Interpretación de IA; no ruling oficial.

## Escenario

P1 tiene en la Mano un Talismán de respuesta con varios modos («Anula un Talismán de coste 2 o menos **o** prevén que un Aliado sea afectado…», #041; «Elige un efecto: …», #280). P0 juega una carta o utiliza una habilidad y P1 puede responder en el Paso D. ¿Cuándo se elige el modo y cuáles se ofrecen?

## DAR literal citado

- `docs/dar/secciones/06_jugar_cartas.md:10-12` y `08_glosario.md:225-227`: las elecciones de una carta se hacen al declararla (Paso A), antes de pagar su coste.
- `08_glosario.md:460-466` (cambio 6): una respuesta de prevención o anulación solo puede jugarse si su parte de respuesta es aplicable en el momento de declararla.

## Interpretación adoptada

- **El modo se elige en el Paso A** de la respuesta, antes de los objetivos y del pago; es una elección pública del jugador que responde. El modo queda fijado: si después su parte de respuesta no llega a actuar (la acción desapareció, el marco pasó a ser inmune), las partes unidas con «y» se resuelven igualmente (ECL-009 Q15.1; CP-041).
- **En el Paso D solo se ofrecen los modos aplicables.** Un modo es aplicable si su categoría de respuesta lo es frente al marco respondido (jugada de un Talismán anulable con coste B1 ≤ 2 para anular; marco prevenible con una acción prevista sobre el objeto exigido para prevenir), tiene candidatas para sus ranuras y resuelve más de un 0 % en alguna parte. Con un solo modo aplicable no se pregunta; sin ninguno la carta no se ofrece; fuera del Paso D ningún modo es aplicable.
- **Los textos comunes se aplican con cualquier modo**: «Cuando se resuelva, Barájalo en tu Castillo» (#041; anulada va al Cementerio, ECL-005 Q8.3) o «y Destiérralo» (#280, condición de juego: también si se anula, ECL-005 Q8.2).

## Contrato técnico

`resolucion_talisman.modos_declaracion` (lista de `{id, respuesta, objetivos_declaracion, programa}` más campos comunes `destino_final`, `destino_si_anulado`, `inmunidades`), validado por `Game._validar_resolucion_con_modos` (cada modo es una resolución completa; sin `modo` devuelve la lista `modos`, con `modo` la resolución de ese modo). `Game._modos_aplicables_respuesta` (pura) decide los ofrecidos; `Game._elegir_modo_talisman` abre la elección `OPCION` pública en el Paso A y la jugada se reanuda con `modo_talisman` (op `jugar_talisman_modo_reanudar`). Al declararse la jugada se registra el evento público `talisman_modo_elegido` y el aviso `CP-081` (solo auditoría, una vez por aplicación efectiva, nunca desde una consulta).

## Ruta y pruebas

`_respuestas_legales_en_ambito` → `_modos_aplicables_respuesta` → `_jugar_carta` (Paso A) → `_elegir_modo_talisman` → `jugar_talisman_modo_reanudar` → `_jugar_carta(modo_talisman=…)`. Pruebas: `tests/test_respuestas_modos.py` (`Validacion`, `PasoA`) y `tests/test_cartas_F3_respuestas.py` (#041, #280). Registro: [F3_etapa_8C1](../../jugabilidad/F3_etapa_8C1.md).

## Dudas abiertas

Ninguna del dictamen. Detalles no dictaminados (conservador): con un solo modo aplicable no se pregunta (el dictamen no obliga a preguntar); el modo no se revalida tras el Paso A salvo por el mecanismo general de la parte de respuesta.
