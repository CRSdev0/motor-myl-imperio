# F1 Etapa 5 — `anular`

Implementada el 2026-10-07 sobre `08e0f9c`. Criterio: ECL-005 (adoptado por el director, `F1_adopciones.md`), canonizado como **CP-042** ([ficha](../criterios_provisionales/CP-042_anular/caso.md)). Interpretación de IA, no ruling oficial.

## Alcance

- Ranura `jugada_en_curso` (`clave`, `clase`, `de`, `filtro`, `sin_pagar_coste`; `n=1`): candidata = la jugada del marco más interior (el que abrió la ventana). Solo en respuestas con `respuesta.categoria == "anular"`. Se captura en el Paso A con `{ref, uid, identidad_copia, marco}`. `habilidad_en_curso` y `jugador` siguen rechazadas (etapa 6).
- Verbo `anular` (`EFECTOS`; `{"ref": clave}` + `destino` opcional, o `carta=UID`, o implícito para activadas). Marca `marco.anulada` en el Paso E del anulador tras revalidar (`Game.puede_anular_marco`, pura). Fallo: evento `anulacion_fallida{motivo}` (+ CP-041 interno) y la respuesta queda «sin efecto».
- Categoría `anular` activa por defecto (`categorias_respuesta_aplicables`): `respuestas_legales` solo ofrece la respuesta en el Paso D de una jugada anulable. Un Talismán de respuesta no se ofrece en Vigilia ni en Guerra fuera del Paso D.
- Paso E de la anulada (`Game._cerrar_jugada_anulada`): sin programa, ETB ni «cuando se resuelva»; destino del anulador > `destino_si_anulado` > Cementerio del dueño. Eventos `anulacion_aplicada`, `jugada_anulada`, `carta_jugada(anulada=True)`. Contadores desde el fin del Paso B; costes sin devolver; derrota al moverla si era la última carta del Castillo. Buscar la cuenta como movida/completada y «Luego» continúa.
- Inmunidad: `inmunidades` (definición o `resolucion_talisman`) y `_jugar_carta(inmunidades_fijadas=...)` quedan fijadas en el marco desde el Paso A; la continua de otra fuente (`restricciones` con `prohibe: "ser_anulado"`, `objetivo: jugadas_propias | jugadas`) se evalúa en cada consulta.
- Filtros nuevos de la gramática (no del catálogo): `talisman_coste_2_o_menos`, `totem_coste_2_o_menos`.
- Sin ampliar `datos/programas_6b.json` ni `completo_carta`.

## Corrección adyacente (defecto de la etapa 4)

«Luego» tras `buscar`→jugar que atraviesa el Paso D fallaba con `AttributeError` (la reanudación de `luego_continuar` no recibía el resultado de Buscar si la elección pendiente era una ventana). Ahora el paso previo del mismo programa lo aporta (`efectos._aplicar_programa_en_contexto`). Cubierto por `test_luego_tras_buscar_jugar_que_atraviesa_la_ventana_sin_anular` (roja en `08e0f9c`).

## Pruebas

- Nueva `tests/test_anular.py` (63; registrada en `run_all` como `anular`), con los 18 casos de ECL-005 adaptados. `tests/test_paso_d.py`: una aserción actualizada (`categorias_respuesta_aplicables` por defecto = `{"anular"}`); `tests/paso_d_referencia.json` no cambia.
- **Roja:** la suite contra `git archive 08e0f9c` (sin cambios de motor): 50 de 63 rojas (9 fallos + 41 errores).

## Decisión sobre CP-043

No se canoniza el Paso D de la etapa 4 (ECL-004): su estructura (turnos, `NO_RESPONDER`, ámbito) es el contrato de la ventana y no una interpretación que se aplique en una resolución efectiva con alternativa; CP-042 traza la aplicación de `anular`. Revisable si el director prefiere un CP propio de la ventana.

## Dudas no cubiertas (no decididas)

1. Anulación desde una disparada del Paso C (ECL-005 Q5a, sin carta real) y «Si es Anulado» (#037, #061, #277); #167 frente a A-D03-D17.2.
2. El filtro «de coste X» usa el coste impreso de la definición; ECL-005 menciona `coste_b1` (coste pagado) para «Anula una carta de coste X» con B1.
3. Exhumar en Aliados/Armas anulados (destino) y destinos «en juego bajo el control del anulador» (#166).
4. «Puede ser afectado» de otras continuas (Mar de Azufre) no impide anular: la carta que se juega está fuera del juego (regla 1 de `puede_ser_afectado`).
5. Respuesta mixta de modos (#199 con «Destruye» o «Anula»): solo se modela la respuesta de categoría única `anular`.
6. Anulaciones simultáneas de dos respuestas al mismo marco: la segunda falla con `ya_anulada` si la primera ya se aplicó (no hay respuesta legal que las solape en el modelo actual).
