# CP-053 — «El próximo turno» de Magog y Gog: el turno siguiente completo, sin bloquear el turno actual (F3 etapa 3 / ECL-008 D11)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), D11, «Ventanas»); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: **media** en las ventanas temporales.

## Escenario

#144 Magog: «En tu Vigilia, una vez por turno, elige un Oro para que no pueda ser agrupado el próximo turno». Se activa en el turno N de su controlador; el «próximo turno» es el turno N+1, que pertenece al oponente.

## DAR literal citado

- Fase de Agrupación (`05_fases.md:14-22`) y término del turno (`05_fases.md:118-119`): en el paso 1 de la Agrupación «concluyen los efectos que digan "hasta el próximo turno"» (`05_fases.md:20-22`), es decir, al comienzo del turno siguiente, sea de quien sea; los de «por el turno» concluyen al terminar éste. «Del beneficiario» no está en el DAR: es la lectura de «hasta **tu** próximo turno» (p. ej. #108, `07_habilidades.md:82-83`, solo como ejemplo de duración). El DAR no define «el próximo turno» sin calificar (corregido por ECL-014 Q5, 2026-10-09; la decisión no cambia).

## Decisión adoptada

1. «El próximo turno» es el **turno ordinal siguiente completo**: la restricción rige durante todo el turno N+1 (incluida su Agrupación) y **vence al terminar** ese turno.
2. **No bloquea** lo que queda del turno actual: en el turno N el Oro elegido aún puede agruparse por efecto (p. ej. #124 o #206).
3. Se distingue de «hasta tu próximo turno» (#108 Lanza), que rige desde la resolución y concluye al comienzo del siguiente turno del controlador (`EXP_PROXIMO_TURNO`).
4. El Oro elegido puede estar en la Reserva al elegirlo; si después se paga, la restricción lo acompaña (ECL-008 P1). Si sale del juego, se purga.

## Contrato técnico

- Verbo `no_agrupable` (`ventana: "proximo_turno"`): añade al Oro elegido el efecto temporal `no_agrupable` con `expiracion=EXP_TURNO_ORDINAL`, `desde_turno = turno + 1` y `hasta_turno = turno + 1`. `GameState.expirar_efectos_fin_turno` retira los `EXP_TURNO_ORDINAL` cuyo `hasta_turno` ya llegó, en el mismo punto que los efectos «por el turno».
- El Oro elegido es cualquier Oro **en juego** (Reserva u Oro Pagado, propio o rival). Sin Oros en juego, la activada no se ofrece (`hay_oro_en_juego`).

## Emisor y audiencia

`efectos._aplicar_no_agrupable`, al marcar el Oro elegido con la ventana `proximo_turno`. Escenario `NO-AGRUPABLE-EL-PROXIMO-TURNO-ES-EL-TURNO-SIGUIENTE-COMPLETO`; `destinatarios=()`, `solo_auditoria=True`; una vez por resolución del verbo. No se emite con la ventana `hasta_proximo_turno_propio` ni desde consultas.

## Pruebas

`tests/test_agrupar_efecto.py` (`VerboNoAgrupable`: desde/hasta el turno siguiente, no bloquea el turno actual, CP-053 una vez y solo auditoría) y `tests/test_cartas_F3_agrupar_exhumar.py` (#144: bloquea la Agrupación del rival y expira al terminar ese turno).

## Fuera de alcance (no decidido)

#082 Gog queda sin conectar (necesita el evento «cuando haga daño» y la Fuerza permanente). Si el «próximo turno» de un efecto lanzado en la Fase Final del turno N debería contar como N+1 (aquí sí) está cubierto por el mismo criterio.
