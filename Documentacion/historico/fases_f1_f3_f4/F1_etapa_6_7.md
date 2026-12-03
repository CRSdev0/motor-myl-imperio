# F1 Etapas 6, 6b y 7 — `cancelar`, Paso D de las disparadas y robustez

Implementadas el 2026-10-07 sobre `035c100`. Criterios: ECL-006 Q11/Q12 (adoptado por el director, `F1_adopciones.md`), ECL-004 y ECL-005 Q13, canonizados como **CP-043** ([ficha](../criterios_provisionales/CP-043_cancelar_habilidades/caso.md)). Interpretación de IA, no ruling oficial. Con esta entrega queda cerrada la fase F1.

Base: el `git stash` «F1 etapa 6 parcial» se aplicó y se verificó entero (el stash sigue guardado, sin borrar). Defecto hallado en él: el evento `habilidad_cancelada` pasaba `tipo=` a `EventLog.add` (choque con su primer parámetro), de modo que toda cancelación fallaba con `TypeError`; el campo público es ahora `tipo_habilidad`.

## Alcance

- **6 — cancelar.**
  - Ranura `habilidad_en_curso` (`clave`, `clase`, `de`, `filtro`, `zonas_fuente`; `n=1`): la candidata es el `MarcoHabilidad` del marco más interior que abrió la ventana (activadas y disparadas; nunca `MarcoJugada`). `zonas_fuente`: `en_juego` por defecto, `cualquiera` para #195.
  - Verbo `cancelar` (`{"ref": clave}`, `carta=UID` o implícito para activadas de respuesta). Revalida en su Paso E (marco en curso, no cancelada, ranura, inmunidad AHORA) y marca `cancelada`; fallo: `cancelacion_fallida{motivo}` y la respuesta queda sin efecto (CP-041).
  - Paso E de la cancelada: no ejecuta su programa; coste pagado, uso consumido y fuente intacta. Eventos `cancelacion_aplicada` y `habilidad_cancelada` (públicos) y CP-043 solo auditoría, uno por aplicación efectiva.
  - Inmunidad: `inmunidades` de la carta o de la declaración quedan fijadas en el marco desde el Paso A; la continua `restricciones[{prohibe: "ser_cancelado", objetivo: habilidades_propias | habilidades | habilidades_de_si_misma}]` se evalúa en cada consulta.
  - Categoría `cancelar` activa por defecto (`categorias_respuesta_aplicables = {anular, cancelar}`): solo se ofrece en el Paso D de un `MarcoHabilidad` cancelable.
- **6b — Paso D en disparadas.**
  - Cada disparada utilizada recorre su propio A–E: revalidación CP-001 → Paso A (marca de uso) → `pagar_coste_disparador` → Paso C → Paso D (`MarcoHabilidad` de tipo `disparada`, RESPUESTA con E y las tareas restantes en `programa_restante`) → Paso E. Una ventana por habilidad en el orden de resolución; ninguna para el bloque APNAP, las tareas descartadas ni las continuas.
  - B5: `_disparar` ya no avanza al siguiente disparador mientras el anterior deja una elección o ventana pendiente (`disparar_restantes`).
  - El Paso D se inyecta en el programa solo si puede abrirse alguna ventana (modo `siempre` o alguna carta con modo `respuesta` en la partida); en las demás partidas el programa no cambia.
- **Corrección de la etapa 5.** El filtro «de coste X» de `anular` usa el coste B1 de la jugada (coste de la carta tras reducciones, sin el coste adicional B2; ECL-005 Q13/ECL-009 Q15), fijado en el marco desde el Paso A (`MarcoJugada.coste_b1`) y no el impreso. Cierra la duda 2 de `F1_etapa_5.md`.
- **7 — robustez.** `tests/test_robustez_f1.py`: partidas completas con mazos que llevan fixtures de Talismanes (ordinario, con objetivos, anular, cancelar), Aliados con disparadas (libre, con coste, dos ETB, con elección) y Tótems con activadas libres, con coste y de respuesta `cancelar`, en ambos modos de ventana.
- **Auditor** (`tools/auditar_partidas.py`), tres reglas que daban falsos positivos con las novedades de F1 y de Oro virtual: R17 cuenta el Oro virtual (`virtual`), R21 no exige zona de Permanente a una jugada `anulada`, R19 reinicia el conteo de jugadas de una carta que vuelve a la Mano o al Castillo (otra copia).
- Sin ampliar `datos/programas_6b.json` ni `completo_carta`.

## Pruebas

- `tests/test_cancelar.py` (41) y `tests/test_paso_d_disparadas.py` (16), registradas en `run_all` (`cancelar`, `paso_d_disparadas`); `tests/test_robustez_f1.py` (3; 100 partidas por modo, `robustez_f1`); `tests/test_anular.py` +2 (coste B1) y una aserción actualizada (`categorias_respuesta_aplicables`).
- `tests/test_paso_d.py` / `tests/paso_d_escenarios.py`: con ventana en las disparadas el resumen `*_efecto` se registra al suspenderse el disparador y el llamador continúa antes del Paso E, de modo que en el modo `siempre` cambia el ORDEN de algunos eventos (no su contenido). La equivalencia `siempre` frente al modo por defecto compara ahora el multiconjunto de eventos y los dos RNG (`orden_libre`), y descarta `*_efecto` y los avisos posteriores a `fin`. `tests/paso_d_referencia.json` (modo por defecto) no cambia.
- **Roja** contra `035c100` sin cambios de motor: `test_cancelar` 33/41 rojas (9 fallos + 24 errores); `test_paso_d_disparadas` 10/16 (9 + 1); `test_anular` 7 rojas en los casos nuevos de coste B1 y la categoría por defecto; `test_robustez_f1` 2/3 en error (sin `cancelar`).
- Cierre de la etapa 7 (200 partidas): 0 bucles ni excepciones, 50 cartas por jugador, auditor limpio, `jugandose`, `en_curso`, marcos de disparada y elecciones limpios al terminar. Cobertura exigida y observada en ambos modos: jugadas anuladas, habilidades canceladas (disparadas y activadas), ventanas de disparadas con respuestas.

## Dudas no cubiertas (no decididas)

1. **Cadenas de respuestas sin límite.** Una activada de respuesta sin `una_vez_por_turno` (fixture) permite que ambos jugadores se respondan sin fin; el límite de 64 marcos lo corta con `ErrorDeInvariante` en lugar de cerrar la ventana. Ninguna carta real lo declara; conviene decidir cómo termina una cadena así (F4).
2. **Resumen `*_efecto` de una disparada cancelada.** Con ventana, `etb_efecto`/`ataque_efecto` se registra al suspenderse la disparada, antes de saberse si la cancelan; el evento no refleja la cancelación (existe `habilidad_cancelada`).
3. Alcance de «cancela una habilidad» sin mención de zona (ECL-006, pregunta 3; adoptado el valor conservador `en_juego`), `bloquear_reuso_turno` (#207 Huitzilin) y «Si es cancelada»: sin carta real, no implementados.
4. Disparadas que responden («Puedes Barajarlo para cancelar una habilidad», #003/#034, #207): no existe todavía el modo de respuesta para disparadas; solo Talismanes y activadas.
5. «Una carta no se juega dos veces» (R19) se reinicia al volver a la Mano o al Castillo; la jugada desde el Cementerio con Exhumar no se audita.
