# CP-084 — Prevenir que un Aliado o Tótem sea Anulado o su habilidad cancelada (#228 Serafín), F3 etapa 8C-2 (ECL-009 D8.1)

Versión documental: **2026-10-23** (revisada por [ECL-025](../especialista_claude/ECL-025_prevenir_8c.md) y, el 2026-10-30, por [ECL-026](../especialista_claude/ECL-026_cierre_f3.md) P7, adoptado por el usuario el 2026-10-24: la cancelación cubierta se amplía, ver «Interpretación adoptada»; el identificador y la versión del aviso no cambian). Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D8/Q14 punto 1 y [ECL-005](../especialista_claude/ECL-005_anular.md) Q5 y Q13.2), adoptado provisionalmente por el director el 2026-10-07. Interpretación de IA; no ruling oficial.

## Escenario

P0 juega un Aliado o Tótem (o utiliza una habilidad de uno). P1 responde con un anulador (o cancelador). En el Paso D de ese anulador, P0 usa Serafín: «Puedes Desterrarlo para prevenir que un Aliado o Tótem sea Anulado o su habilidad cancelada.»

## DAR literal citado

- `08_glosario.md:413-415`: prevenir es impedir una acción de juego en particular, normalmente en respuesta a que fuera a ocurrir.
- ECL-005 Q5.5 / Q13.2: la prevención de la anulación se juega en el Paso D de la carta o habilidad anuladora; una vez resuelta la anulación ya no se puede deshacer.

## Interpretación adoptada

- La respuesta se ofrece en el Paso D del marco **anulador / cancelador** si va a anular la jugada (o cancelar la habilidad) de una carta Aliado o Tótem y el marco no es inmune a prevenir. El objeto protegido es esa carta (puede estar en la Mano o en otra zona: la jugada no está en juego todavía), de cualquier controlador; origen cualquiera.
- En el Paso E del anulador, la parte «Anula» (o «Cancela») sobre ese objeto **falla** (`anulacion_fallida` / `cancelacion_fallida`, motivo `prevenida`): la carta entra o la habilidad se resuelve; los costes del anulador no se devuelven; el resto del efecto del anulador se resuelve (CP-041).
- La prevención solo protege a la carta elegida y solo frente a ese marco.
- **Partes ligadas a la anulación (ECL-005 Q13.2, adoptado; aplicado por ECL-025):** cuando la anulación falla (por esta prevención, por inmunidad o por revalidación), las partes del anulador **ligadas a ella** no se aplican: «Destierra esa carta» (#021, #096; ya implícito en el `destino` del propio `anular`) y «si es un Aliado, puedes ponerlo en juego…» (#166). Se expresan en el programa con `ligado_a_anulacion: true` (o el nombre del ref de la carta anulada) en el paso, o con un `ref` a la carta anulada como `carta` del paso; el paso se omite con el evento `parte_ligada_omitida`. Las partes independientes se resuelven (CP-041): «y tres cartas del tope de un Castillo» (#021), «Elige entre Robar dos…» (#166). «Si tenía coste 2 o menos, puedes buscar…» (#096) depende de una característica de la carta, no de que se anulara: se trata como independiente (media-baja).
- **Cancelar cubre toda habilidad cuya fuente fuera Aliado o Tótem al usarla (ECL-026 P7, lectura amplia; REVISA ECL-025):** la respuesta de #228 contra una cancelación se ofrece si la carta fuente de la habilidad cancelada era un Aliado o un Tótem **cuando la habilidad se utilizó (Paso A)**, con independencia de la zona desde la que se usó (en juego, Mano o Cementerio) y aunque la fuente ya haya salido del juego (p. ej. como coste) antes del Paso D del cancelador. El tipo es el que se fijó en el Paso A de la habilidad cancelada (`MarcoHabilidad.tipo_fuente`), no el que tenga la fuente después: un Tótem convertido en Oro tras usar su habilidad sigue cubierto; un Oro que usó su habilidad y luego se convierte en Aliado, no. Una habilidad de un Arma no se cubre en ninguna zona. Razones del dictamen: `08:14-15` regula lo que un efecto *afecta* y la cancelación no afecta a la fuente (`08:76-77`); el sintagma «un Aliado o Tótem» rige a la vez «sea Anulado» (carta fuera del juego) y «su habilidad cancelada»; y las habilidades usadas fuera del juego (`07:45-46`) siguen siendo de un Aliado (ECL-018 R1). Confianza media-baja (dictamen). Para «Anulado» el objeto sigue siendo la carta que se está jugando, que por definición no está en juego. #228 sigue necesitando estar en juego y poder salir del juego (ECL-026 P2) para usarse.

## Contrato técnico

Eventos `anular` y `cancelar` (`Game._EVENTOS_PREVENIBLES`); `Game._objetos_anular_cancelar_previstos` (pura) los añade a `acciones_previstas` (para `cancelar` sin exigir que la fuente siga en juego ni sea la misma copia); `MarcoHabilidad.tipo_fuente` fija el tipo en el Paso A (`Game._abrir_marco`) y `Game._objeto_prevenible_cumple` aplica a él el filtro de la ranura; ranura `accion_prevenible` con `evento: anular|cancelar`; `Game._prevencion_de_evento` y el aviso `CP-084` (solo auditoría, una vez por aplicación efectiva; nunca desde consultas) en `efectos._aplicar_anular_con_objetivo`, `anular`, `_aplicar_cancelar_con_objetivo` y `cancelar`.

## Ruta y pruebas

`respuestas_legales` → `_respuesta_aplicable` (prevenir, evento) → Paso A → verbo `prevenir` → Paso E del anulador. Pruebas: `tests/test_prevenir_8c2.py` (`PrevenirAnularCancelar`), `tests/test_cartas_F3_prevenir_8c2.py` (`Serafin228`) y `tests/test_ecl025.py` (`P4Serafin228`; los dos tests de «fuera del juego» se invirtieron por ECL-026) y `tests/test_ecl026.py` (`P7Serafin228`). Registro: [F3_etapa_8C2](../../jugabilidad/F3_etapa_8C2.md).

## Dudas abiertas

Resuelta por ECL-025: las partes ligadas fallan (ver arriba). Pendiente: la marca `ligado_a_anulacion` se aplica ante cualquier fallo de la anulación (ECL-005, texto del dictamen) y no solo ante una prevención; #021/#096/#166 aún no están conectadas (DUDAS de [F3_ecl025](../../jugabilidad/F3_ecl025.md)).
