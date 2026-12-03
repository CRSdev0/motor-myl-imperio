# CP-056 — La disparada de salida la controla quien controlaba la carta al salir (F3 / ECL-015 Q2)

Versión documental: **2026-10-09**. Procedencia: Especialista Claude ([ECL-015](../especialista_claude/ECL-015_disparadas_de_salida.md), Q2); decisión del usuario el 2026-10-09 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md), «Adopciones de ECL-015»). Interpretación de IA, no ruling oficial. Confianza del dictamen: **media** (el DAR no dice expresamente quién controla una disparada de una carta que ya no está en juego).

## Escenario

Una carta ajena controlada por el rival (p. ej. #172 Garras de Demonio portada por un Aliado robado, o #124 Castiel con control cambiado) sale del juego. ¿Quién declara la disparada de salida, la ordena, evalúa sus condiciones, controla el Paso D y aplica el efecto («tu oponente Bota dos cartas»)?

## DAR literal citado

- 08 Glosario (`08_glosario.md:99-101`): al salir se consideran las características de la zona de origen.
- `08_glosario.md:124-125`: el controlador de una carta en juego es el jugador dueño de esa Zona.
- `08_glosario.md:133-134`: el controlador de un efecto es el jugador que utilizó la habilidad.
- `08_glosario.md:220-221`: la carta va a la zona fuera del juego de su dueño «independiente de quién la controlaba antes de salir del juego».

## Decisión adoptada

La disparada de salida la controla **en todo** quien controlaba la carta justo antes de salir (el controlador previo): declaración, orden en su bloque APNAP, condiciones del Paso A, costes, controlador del marco en el Paso D, efecto y sentido de «tu» / «tu oponente». El dueño solo determina la zona de destino. Si la carta no tenía controlador previo (no estaba en juego), se usa el dueño (caso defensivo). En el ejemplo, B controla a Garras de A: B declara y ordena, B es el controlador del Paso D, el «oponente» que Bota dos es A, y Garras va al Cementerio de A.

## Contrato técnico

- `Game._preparar_salidas_lote`: la tarea guarda `controlador` y `controlador_programa` = controlador previo y `dueno` = propietario; `_disparar` ejecuta el programa con el controlador previo.
- `salida_dispara` conserva `controlador_previo` y el jugador de la carta (dueño).

## Emisor y audiencia

`Game._avisar_cp056`, desde `_continuar_disparadores_entrada`, al comenzar la resolución efectiva (tras la revalidación de la tarea, antes de su Paso D/E) de una tarea `salida` cuyo controlador previo difiere del dueño. Escenario `SALIDA-LA-CONTROLA-EL-CONTROLADOR-PREVIO`; `destinatarios=()`, `solo_auditoria=True`; una vez por tarea. No se emite cuando controlador y dueño coinciden, ni en tareas descartadas o silenciadas, ni desde consultas (`acciones_legales`).

## Pruebas

`tests/test_ecl015.py`: `Q2ControladorPrevio` (Garras #172 robada: declara/ordena B, `d_controlador` = B, bota A, va al Cementerio de A, un CP-056; sin control ajeno no hay CP-056; Castiel #124 ajeno lo declara el controlador y elige entre cartas del rival del controlador). Actualizado `tests/test_auditoria_destruir.py` (arrastre de Arma ajena).

## Fuera de alcance

Q1 (APNAP y Paso D para toda disparada) no es un CP nuevo: aplica F1 Q12, CP-001 y DAR 07:58-71, ya canonizados.
