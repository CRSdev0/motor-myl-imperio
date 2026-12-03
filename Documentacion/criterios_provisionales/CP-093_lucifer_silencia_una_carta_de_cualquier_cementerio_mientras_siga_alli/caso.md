# CP-093 — Lucifer, el Caído (#300): «una carta en juego o en el Cementerio» pierde su habilidad mientras siga en el Cementerio, F4 D.TRIGMOV / ECL-029 P7

Versión documental: **2026-11-01**. Procedencia: Especialista Claude (sub agente de IA; [ECL-029](../especialista_claude/ECL-029_trigmov.md), D7: alta en que la rama existe, media en «cualquier Cementerio»); adoptado por el director por delegación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-029»). Interpretación de IA; no ruling oficial.

## Escenario

#300: «Cuando un Oro o una carta de un Cementerio entre en juego bajo tu control, dos veces por turno, una carta en juego o en el Cementerio pierde su habilidad hasta tu próximo turno». Hasta ahora el silencio solo existía para cartas en juego (hueco D.CONTCEM).

## DAR literal citado

- `08:14-15`: sin zona, el alcance es el juego; aquí el texto nombra el Cementerio, así que el defecto no aplica.
- `07:15-17`: perder la habilidad alcanza toda la caja de texto.
- `08:67-69`: una zona pública es objetivo y se elige en el Paso A. `08:102-104`: al cambiar de zona es una copia nueva.
- #089 («No puede perder su habilidad en ninguna Zona») confirma que el silencio fuera del juego existe en el catálogo.

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

1. **«el Cementerio»**, sin posesivo: el de cualquier jugador. La carta elegida es objetivo del Paso A de la disparada (como una carta en juego) y se revalida en el Paso E (misma copia, misma zona).
2. **Duración.** Hasta el próximo turno del controlador de #300 **mientras la carta siga en ese Cementerio**: si cambia de zona, es una copia nueva y el silencio termina.
3. **Efectos.** Sin habilidad no puede exhumarse, pierde las activadas y las disparadas desde el Cementerio y cualquier continua que dependa de estar allí.
4. **Inmunidad.** #089 en el Cementerio no pierde la habilidad («en ninguna Zona»): la declaración continua sin condiciones que la protege vale también fuera del juego.

## Contrato técnico

`datos/programas/oleada3_trigmov.json` (#300): la ranura de `entrada:lucifer_silencia` admite `zonas: ["en_juego", "cementerio"]`. `efectos.perder_habilidad` / `_silenciar_cartas` aceptan una carta del Cementerio y llaman a `GameState.silenciar(..., fuera_de_juego=True)`; ese efecto de instancia lleva `datos["fuera_de_juego"]` y `GameState._renovar_identidad_copia` lo purga en cualquier cambio de zona. `continuas._estado_silencio_calc` lee también los Cementerios de ambos jugadores (el camino rápido sin silencio no cambia) y `continuas.protegida` consulta `_protegida_fuera_de_juego`. Los consumidores existentes (`Game._tiene_exhumar` vía `keywords_con_auras`, `puede_activar_habilidades`, `puede_disparar_habilidades`) ya llaman a `silenciada`, así que no hace falta más código. Consulta pura; sin cambios si nadie silencia nada.

## Emisor y audiencia

`efectos._silenciar_cartas` emite el aviso CP-093 con `solo_auditoria=True` y `destinatarios=()`, una vez por carta del Cementerio silenciada de verdad (no por una carta en juego, no cuando #089 la protege); nunca desde consultas.

## Pruebas

`tests/test_ecl029.py::P7LuciferCementerio` y `AvisosP7P5` (`test_cp093_*`): objetivo del Paso A en cualquier Cementerio, pérdida de Exhumar y de activadas/disparadas, fin del silencio al salir, duración hasta el próximo turno del controlador, #089 inmune, objetivo que cambia de copia antes del Paso E, aviso. Registro: [F4_ecl029](../../jugabilidad/F4_ecl029.md).

## Dudas abiertas

- Confianza media en «cualquier Cementerio» (propio o rival); si se dictamina «propio», basta quitar `de: cualquiera` de la ranura para ese origen.
