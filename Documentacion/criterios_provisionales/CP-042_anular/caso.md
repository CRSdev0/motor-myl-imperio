# CP-042 — Anular en el Paso D: destino, cuenta como jugada, sin devolución, inmunidad en declaración y resolución (F1 etapa 5 / ECL-005)

Versión documental: **2026-10-06**. Procedencia: Especialista Claude ([ECL-005](../especialista_claude/ECL-005_anular.md), Q5, Q7–Q10 y Q13); adopción provisional del director por delegación del usuario (2026-10-06, [F1_adopciones.md](../../jugabilidad/F1_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media-alta (alta en Q7, Q8 por defecto, Q9 y Q10; media en Q13; media-baja en la anulación desde una disparada del Paso C, no implementada).

## Escenario

Un jugador juega una carta (Aliado, Tótem, Arma o Talismán). En el Paso D de esa jugada, su rival (o el propio controlador) responde con un Talismán o una habilidad de modo `respuesta` con categoría `anular`. Ejemplos de prueba, sobre definiciones reales sin ampliar el catálogo: #041 Visión de Enoc (anula un Talismán de coste 2 o menos), #199 Voces de Hielo (anula un Tótem de coste 2 o menos), #275 Aniquilar Titanes («No puede ser Anulado») y #169 Primer Sello como carta anulada.

## DAR literal citado

- DAR 6, Pasos A–E (`docs/dar/secciones/06_jugar_cartas.md:10-33`) y 6.34-36: la carta permanece en su origen, protegida, hasta el Paso E.
- Glosario, «Anular»/«Respuesta» (`08_glosario.md`) y `00_cambios_recientes.md:26-31`: condiciones para responder; una respuesta no puede apuntar a una carta inmune.
- `02_zonas.md:11`: derrota con el Castillo vacío (D25.5/CP-008 para el cierre normal).
- Citas completas y razonamiento: ECL-005, secciones «Fuentes consultadas» e «Interpretación y razonamiento». El DAR no fija el destino de la carta anulada ni dice expresamente que la inmunidad impresa se fije en el Paso A; son interpretaciones.

## Decisión adoptada

1. **Momento.** La anulación solo marca la jugada. Se aplica en el Paso E de la respuesta anuladora, tras revalidar con el estado de ese momento. La carta anulada se traslada en **su propio** Paso E.
2. **Segunda anulación (Q5).** Una carta ya anulada no es candidata a otra anulación: esa respuesta no es legal. Una anulación ya resuelta no se revierte. El Paso D de la carta anulada se abre igualmente (otras respuestas siguen siendo legales).
3. **Destino (Q8).** Por orden: el destino que fije el anulador (`destino` del verbo), el `destino_si_anulado` de la definición («Cuando lo juegues, Destiérralo», Exhumar en Talismanes) o el Cementerio del dueño. «Cuando se resuelva…» no se aplica porque la carta no se resuelve; un `destino_final` de resolución no se hereda.
4. **Sin programa ni entrada.** La carta anulada no ejecuta programa, ETB ni «cuando se resuelva» y no entra en juego (Aliados, Tótems y Armas incluidos). Eventos públicos `anulacion_aplicada` (al marcar), `jugada_anulada` (en su Paso E, con destino y anulador) y `carta_jugada` con `anulada=True`, `resolucion_completa=False`.
5. **Derrota (Q7).** Si era la última carta del Castillo desde el que se jugó, la derrota ocurre al trasladarla en el Paso E (no en el Paso D); se cortan las continuaciones posteriores (por ejemplo, «y Roba»).
6. **Cuenta como jugada (Q9).** Desde el final del Paso B: contadores y cupos (`jugadas_este_turno`), «juega X» de Buscar→jugar (Buscar la cuenta como movida y completada) y «Luego». No cuenta como «entrar en juego».
7. **Sin devolución (Q10).** No se devuelve ningún coste (Oro, Oro virtual, costes adicionales, usos por turno). Tampoco los de la respuesta anuladora si su anulación falla.
8. **Inmunidad (Q13), en ambos momentos.** Al declarar, una jugada inmune no es candidata y la respuesta no se ofrece (sin forma legal de responder, no se juega). Al resolver, se revalida: si la jugada ganó inmunidad entre medias la anulación falla (`anulacion_fallida`), las partes ligadas fallan (la respuesta se resuelve sin efecto, CP-041), los costes se pierden y el uso queda consumido. La inmunidad **impresa o dada por la instrucción que juega la carta** (`inmunidades` de la definición, `inmunidades_fijadas` de `_jugar_carta`) queda fijada desde el Paso A/B y no se pierde aunque la carta pierda su habilidad; la **continua de otra fuente** (`restricciones[{prohibe: "ser_anulado"}]`) se evalúa en cada momento.
9. **Ámbito (ECL-004 Q1).** Solo el marco más interior, el que abrió la ventana.

## Contrato técnico

- Ranura `jugada_en_curso` en `resolucion_talisman.objetivos_declaracion` (`clave`, `clase`, `de`, `filtro`, `sin_pagar_coste`; `n=1`, `minimo=1`; exige `respuesta.categoria == "anular"`); la usa solo el verbo `anular` con `{"ref": clave}` (`destino` opcional). `Game._candidatas_jugada_en_curso` (pura), `Game.puede_anular_marco` (pura), `Game._inmunidad_continua_anular`.
- Verbo `efectos.anular(carta=UID | implícito, destino=None)`; sin `carta` anula la jugada a la que responde la fuente (activadas con `respuesta: {"categoria": "anular"}`).
- `MarcoJugada`: `anulada`, `anulada_por`, `destino_anulador`, `inmunidades_fijadas`, `destino_si_anulado`, `sin_pagar_coste`, `responde_a`.
- `Game._cerrar_jugada_anulada` (Paso E de la anulada), llamado desde `_resolver_entrada_jugada` y `_resolver_talisman_jugado`.
- `categorias_respuesta_aplicables` incluye `anular` por defecto; `respuestas_legales` ofrece la respuesta solo en el Paso D de una jugada anulable, nunca en Vigilia ni en Guerra fuera del Paso D (ECL-004 Q3).

## Emisor y audiencia

`efectos._marcar_jugada_anulada`, una vez por aplicación efectiva (cada anulación que marca la jugada). Escenario `ANULAR-PASO-D-DESTINO-CUENTA-COMO-JUGADA-SIN-DEVOLUCION`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = controlador del anulador. Nada oculto se infiere (la jugada es pública desde la declaración); el aviso solo documenta la interpretación. No se emite en consultas, en rechazos previos al pago ni cuando la revalidación falla.

## Pruebas

`tests/test_anular.py` (63): anular Talismán, Aliado (sin ETB), Tótem y Arma; desde el Castillo como última carta y con más cartas; contrarrespuesta; segunda anulación; inmune impreso, fijado en A, dado por la instrucción y continuo (ganado entre D y E, perdido antes de declarar); destinos; contadores y costes; Buscar→jugar y «Luego»; P0/P1; modos de ventana `siempre` y por defecto; Guerra; filtros, `de` y `sin_pagar_coste`; activadas de respuesta; pureza de `acciones_legales`/`respuestas_legales`; auditor sin hallazgos.

## Fuera de alcance (no decidido)

Anulación desde una disparada del Paso C (ECL-005 Q5a; sin carta real), momento de «Si es Anulado» (#037, #061, #277) y #167 Rugido de Titán frente a A-D03-D17.2 (elevables al usuario), Exhumar en Aliados/Armas como destino de anulación, y cartas que fijan «en juego bajo el control del anulador» (#166).
