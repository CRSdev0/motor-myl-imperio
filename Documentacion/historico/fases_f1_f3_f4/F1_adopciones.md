# F1 — Adopciones de dictámenes del Especialista Claude

Las decisiones de este archivo son del director, que actúa por delegación del usuario. Hay que trasladarlas al índice `criterios_provisionales/especialista_claude/README.md` en cuanto el implementador de BR-11 deje de editarlo.

## ECL-006 (Q6, Q11, Q12) — adoptado provisionalmente el 2026-10-06, confianza media-alta

Se adoptan todas las respuestas y propuestas del dictamen.

**Objetivos (Q6)**
- **Objetivo inválido:** falla solo la parte del efecto que lo usa.
- **Fallan todos los objetivos:** la carta se resuelve sin efecto y va a su destino final. Cuenta como jugada, pero no como anulada.
- **Revalidación en el Paso E:** identidad, filtro, interactuabilidad e inmunidad. Si falla, no hay sustitución.
- **Movimientos dentro del juego:** si cambian `identidad_copia`, la carta deja de ser el objetivo (respuesta a la pregunta 1 del dictamen).

**Cancelar (Q11)**
- Solo se pueden cancelar habilidades activadas y disparadas. Los Talismanes se anulan; no se cancelan.
- Al cancelar, el coste queda pagado y el uso queda consumido.
- Si el texto no menciona zona, cancelar solo alcanza fuentes en juego. La carta #195 alcanza cualquier zona.

**Disparadas (Q12)**
- Cada disparada tiene su propio Paso D, que va después de su Paso C, en el orden de resolución.
- No se abre una ventana para el bloque.

**Coordinación con Q8 (ECL-005)**
- #275 «cuando se resuelva»: se aplica aunque la carta se resuelva sin efecto.

## ECL-004 (Q1–Q4) — adoptado provisionalmente el 2026-10-06, confianza media

**Q1 — Paso D**
- Cada jugador tiene como máximo una respuesta por ventana. El orden es fijo: primero el rival del controlador, luego el controlador. Pasar consume el turno (pregunta 4 del dictamen).
- Cada respuesta abre su propio Paso D, en el que empieza su rival.
- Una respuesta se resuelve entera antes de que el siguiente jugador use su turno.
- Ámbito: solo se responde al marco que abrió la ventana (el más interior). Es el valor conservador por defecto, revisable junto con Q5.

**Q2 — Guerra de Talismanes**
- Empieza el defensor.
- Cada prioridad permite una acción o un pase, y en ambos casos la prioridad pasa al rival (pregunta 3).
- Jugar pone los pases a 0. Dos pases consecutivos cierran la Guerra.
- Las respuestas del Paso D y las disparadas del Paso C no modifican la prioridad ni el contador.

**Q3 — Respuestas válidas**
- Categorías: en respuesta/redirigir, anular, cancelar y prevenir. La parte de respuesta debe ser aplicable en ese momento.
- Las habilidades «para Anular/cancelar/prevenir» son disparadas: solo se usan en el Paso D.
- Habilidades mixtas: se clasifican por modo. El modo de respuesta solo vale en el Paso D; el modo libre funciona como activado. Ambos modos comparten el límite por turno (pregunta 1; confianza media-baja, revisable).

**Q4 — Turnos y límites**
- En la Guerra, ambos jugadores pueden jugar Talismanes y activar habilidades.
- En la Vigilia rival, el jugador sin turno solo puede actuar mediante el Paso D o disparadas.
- «Una vez en tu turno» = solo en el turno del controlador. «Una vez por turno» = en cualquier turno, propio o ajeno.

**Contrato técnico adoptado**
- Separar `st.prioridad` de `st.activo`. Durante la Guerra, `activo` sigue siendo `turno_de`.
- El Paso C y «tu turno» usan `turno_de`.
- `respuesta` y `momentos` son excluyentes por modo.
- Límite defensivo de anidación: 64 marcos.

## ECL-005 (Q5, Q7–Q10, Q13) — adoptado provisionalmente el 2026-10-06

**Q5 — Anulación y Paso D.** El Paso D se abre aunque la carta ya esté anulada. Una segunda anulación de esa misma carta no es una respuesta legal. Una anulación ya resuelta no se revierte. Las habilidades «Puedes […] para Anular» actúan como respuesta en el Paso D. No hay soporte genérico para disparadas que anulen en el Paso C: no se prohíben, pero se implementarán cuando exista una carta real (pregunta 3).

**Q7 — Derrota.** Si el Castillo queda vacío, la derrota ocurre al trasladar la carta anulada a su destino en el Paso E, igual que en D25.5.

**Q8 — Destino de la carta anulada.**
- Por defecto va al Cementerio de su dueño.
- Va a Destierro si la carta dice «cuando lo juegues, Destiérralo» o si se jugó con Exhumar.
- Si el anulador fija un destino, se usa ese.
- «Cuando se resuelva…» no se aplica, porque la carta no se resuelve.
- Nota de coordinación con ECL-006: «resuelta sin efecto» sí se considera resuelta; «anulada» no.

**Q9 — Cuenta como jugada.** Una carta anulada se considera jugada desde el final del Paso B: cuenta para «juega X», para Luego e «y», y para los contadores y cupos. No cuenta como «entrar en juego».

**Q10 — Costes.** No se devuelve ningún coste.

**Q13 — Inmunidad.** Se comprueba al declarar y otra vez al resolver.
- La inmunidad impresa en la carta, o la que concede la instrucción que la juega o la paga, queda fijada desde el Paso A o el Paso B.
- La inmunidad continua que viene de otra fuente se evalúa en cada momento.

**Pospuesto hasta conectar cada carta (F4):**
- Momento en que se aplica «Si es Anulado» (#037, #061, #277).
- #167 Rugido de Titán. El dictamen contradice el antecedente A-D03-D17.2, que no está adoptado como CP. Hay que elevarlo al usuario antes de conectar la carta.

## ECL-007 (detalles de objetivos) — adoptado provisionalmente el 2026-10-06

**Q1 — Zonas privadas.** En el Paso A no se eligen objetivos en la Mano ni en el Castillo; las cartas de esas zonas se eligen en el Paso E. Se mantiene el rechazo actual del motor.

**Q2 — Cartas inmunes como objetivo.** Una carta inmune (Indestructible, Indesterrable, «no puede ser afectada») se puede elegir, y la parte del efecto que la usa falla en el Paso E. Solo «no puede ser objetivo» impide elegirla. La jugada declarada debe superar el umbral de «más de un 0 %» con su configuración concreta: si no lo supera, se rechaza antes del pago. Esto responde la pregunta 2 del dictamen.

**Q3 — Varias ranuras.** Las cartas de una misma ranura deben ser distintas. Con «otro» entre ranuras, se expresa con `distinta_de`. Sin «otro», una misma carta puede ocupar dos ranuras; las partes se resuelven en orden y una parte fallida se rige por CP-041.

**Q4 — «Sin efecto».** «Sin efecto» significa que ninguna parte se cumplió en más del 0 %; «hasta 0» cuenta como cumplido al 100 % (respuesta a la pregunta 1). Si la única parte obligatoria cambia un 0 %, la carta no se puede jugar (confianza baja).

**Corrección técnica (pregunta 3).** Una ranura de Cementerio o Destierro con menos candidatas que `n` se resuelve en la medida de lo posible, en lugar de rechazarse.

Implementado el 2026-10-06 como precisión de CP-041: ver `F1_ecl007_y_fugas.md`.

## Decisión del usuario sobre #167 Rugido de Titán (2026-10-07)

El usuario adoptó el criterio del Especialista Claude (ECL-005): #167 **no** se protege a sí misma de ser anulada. Su prevención es un efecto que se aplica en su Paso E, de modo que la jugada sigue pudiendo anularse en el Paso D. Queda **sustituido** el antecedente A-D03-D17.2 del Especialista A, que nunca se adoptó como CP.
