# CP-047 — Perder la habilidad: toda la caja de texto, sin revertir lo ya resuelto (F3 etapa 1 / ECL-008 D1)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), D1 y §B); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: alta en la no reversión y en el cese de continuas; media en que una habilidad ya declarada termine de resolverse.

## Escenario

Una carta pierde su habilidad por un efecto con duración: #212 Tetramorfo («una carta que no sea Oro y todas sus copias pierdan su habilidad hasta la Fase Final»), #134 Azrael («un Aliado oponente pierde su habilidad y no puede salir del juego hasta tu próximo turno»), #138 Intervención Divina («una carta de coste 2 o menos pierde su habilidad por el turno»), #202 Xanadú y #191 Malleus (continuas) y #234 Alicia (nombre).

## DAR literal citado

- DAR 7.1 (`07_habilidades.md:15-17`): perder la habilidad «se refiere a toda la caja de texto, incluyendo condiciones, costes y efectos».
- DAR 7.4 (`07_habilidades.md:72-75`): entre ganar y perder una habilidad, el negativo es perderla.
- DAR 7.5 (`07_habilidades.md:79-88`): los efectos con duración se mantienen durante su periodo; un efecto suspendido «no es una nueva habilidad».
- Glosario «Condición» (`08_glosario.md:109-111`): las condiciones permanecen hasta el Paso E «incluso si la carta pierde su habilidad».
- Glosario «Copia» (`08_glosario.md:99-102`) y D13.2/D13.4 de DICTAMEN_02 (antecedente atribuido): la carta objetivo y sus copias **en juego**; al salir y volver a entrar es copia nueva y recupera la habilidad.

## Decisión adoptada

1. Mientras dure, la carta no tiene **continuas, activadas, disparadas, palabras clave ni habilidades concedidas**; su Fuerza, sus marcadores y lo ya resuelto **no se revierten** (D1).
2. «Y todas sus copias» alcanza a las cartas **en juego** del mismo nombre, de cualquier jugador; la copia de la mano o del Cementerio no se toca (D13.2).
3. El efecto vive en la copia, sobrevive a los movimientos dentro del juego (premisa A1, P1) y se purga al salir del juego (D13.4). Expira por turno con los mismos puntos que el Oro virtual.
4. Solo las **disparadas ya declaradas** terminan de resolverse aunque la fuente pierda la habilidad (ECL-013 U3); el silencio se comprueba en el Paso A de cada habilidad, no en la resolución.
5. Cada carta alcanzada se comprueba por separado: una inmunidad (`puede_ser_afectado`) o «no puede perder su habilidad» deja a esa carta fuera sin impedir al resto (CP-048 para este último caso).

## Contrato técnico

- `CardInst.efectos_temporales[EFECTO_SILENCIO]` (`GameState.silenciar`), `continuas.silenciada(game, inst)` (pura; recalculada en cada consulta) consultada por `puede_activar_habilidades`, `puede_disparar_habilidades`, `auras_de`, `restricciones_activas`, `keywords_con_auras`/`keywords_efectivas`, `modcoste` y los costes pasivos de Buscar.
- Verbo `efectos.perder_habilidad(carta | n, filtro, de, duracion = fin_de_turno | proximo_turno, copias, y_no_sale_del_juego)`; con `{"ref": ...}` en la resolución de un Talismán (Paso A/E, CP-041).

## Emisor y audiencia

`efectos._silenciar_cartas`, una vez por resolución del verbo que deja a **al menos una** carta sin habilidad. Escenario `PERDER-HABILIDAD-CAJA-COMPLETA-NO-REVIERTE-LO-RESUELTO`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = controlador del efecto. Nada oculto se infiere (las cartas en juego son públicas). No se emite desde consultas (`silenciada`, `acciones_legales`), sin candidatas ni cuando todas las alcanzadas son inmunes o están protegidas.

## Pruebas

`tests/test_silenciar.py` (`Etapa1Instancia`, `CriteriosProvisionales`) y `tests/test_cartas_F3_silenciar.py` (#212, #134, #138, #202, #191, #234, #193, #063).

## Fuera de alcance (no decidido)

Los usos «una vez por turno» que dependan de habilidades concedidas, la interacción con Convertir (F3 etapas 6 y 7) y el límite de copias («Solo puedes controlar una copia»), que hoy se declara por definición y no por instancia.

## Actualización ECL-013 (2026-10-08)

Procedencia añadida: Especialista Claude ([ECL-013](../especialista_claude/ECL-013_silenciar.md)), adoptado por el director por delegación; U1 y U2 decididos por el usuario (2026-10-08); detalle en [F3_adopciones.md](../../jugabilidad/F3_adopciones.md). CP-047.4 (U3): se protegen **solo las disparadas ya declaradas**; el silencio se comprueba en el Paso A de cada habilidad (activada o disparada), de modo que una activada aún no declarada no se protege. El orden de entrada del anti-bucle (DAR 7.7) usa un contador propio (Q2). U1 (objetivo en el Paso A de activadas y disparadas) y U2 (fin de los efectos en el paso c de la Fase Final) quedan como cambios estructurales aparte: #212 y #134 son parciales hasta U1.
