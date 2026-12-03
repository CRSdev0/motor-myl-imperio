# CP-052 — «No puede ser agrupado» bloquea también la Agrupación natural (F3 etapa 3 / ECL-008 D11)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), D11); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: **alta**.

## Escenario

#144 Magog («elige un Oro para que no pueda ser agrupado el próximo turno»), #082 Gog y #108 Lanza del Juramento: el Oro elegido se encuentra en el Oro Pagado cuando llega la Fase de Agrupación de su controlador. Hasta F3 etapa 3, `GameState.agrupar` movía **todas** las cartas sin consultar ninguna restricción (defecto latente).

## DAR literal citado

- Fase de Agrupación (`05_fases.md:14-22`): «se agrupan todas las cartas que deban y puedan agruparse».
- Glosario, «Agrupar» (`08_glosario.md:7-8`): en la Fase de Agrupación las cartas se agrupan automáticamente «a menos que algún efecto de carta o habilidad no lo permita».
- Glosario, «Afectar» (`08_glosario.md:10-21`): incluye modificar «la facultad de agruparse».
- 7.4: una restricción prevalece sobre un efecto que ordene la acción.

## Decisión adoptada

1. «No puede ser agrupado» **sin calificar** bloquea la Agrupación natural y la agrupación por efecto durante su ventana. La errata de Caleuche añade «por efectos» cuando solo se quiere bloquear la segunda; la forma sin calificar bloquea ambas (alternativa descartada: Magog y Gog serían casi inútiles).
2. La carta bloqueada se queda en su zona (Oro Pagado, Línea de Ataque); las demás se agrupan con normalidad. Las cartas bloqueadas no aparecen como agrupadas en el evento `agrupar`.
3. La restricción es un efecto temporal de la **copia**: la acompaña mientras se mueve dentro del juego (pagar el Oro, agruparlo por efecto) y se purga al salir del juego (ECL-008 P1).

## Contrato técnico

- Efecto temporal `no_agrupable` (`cards.EFECTO_NO_AGRUPABLE`; `datos`: `desde_turno`, `hasta_turno`, `alcance`) y consulta pura `GameState.puede_agruparse(inst, por_efecto)`.
- `GameState.agrupar(dueno)` recorre la Línea de Ataque y el Oro Pagado con `agrupar_carta(..., por_efecto=False)`; las bloqueadas se anotan en `bloqueadas` del evento `agrupar` (solo si hay alguna, para no alterar las partidas sin bloqueos).

## Emisor y audiencia

`GameState.agrupar`, al terminar la Fase de Agrupación cuando alguna carta quedó bloqueada. Escenario `NO-PUEDE-SER-AGRUPADO-BLOQUEA-AGRUPACION-NATURAL`; `destinatarios=()`, `solo_auditoria=True`; una vez por Agrupación con bloqueos. No se emite sin bloqueos ni desde consultas.

## Pruebas

`tests/test_agrupar_efecto.py` (`AgrupacionNatural`: respeta el bloqueo, el evento no cambia sin bloqueos, ventana del turno siguiente y expiración; CP-052 una vez y solo auditoría) y `tests/test_cartas_F3_agrupar_exhumar.py` (#144: el Oro elegido no se agrupa en la Agrupación rival).

## Fuera de alcance (no decidido)

El alcance `solo_efecto` existe en el mecanismo pero no lo usa ninguna carta del catálogo. La duración «hasta tu próximo turno» de #108 (EXP_PROXIMO_TURNO) está probada con fixture; la carta #108 no se conecta en esta etapa.
