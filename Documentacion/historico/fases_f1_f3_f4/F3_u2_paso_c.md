# F3 · U2: expiración en el paso c de la Fase Final

**Alcance.** Decisión U2 del usuario (adoptada en «Adopciones de ECL-013», `F3_adopciones.md`; dictamen CP-047.3 de `ECL-013_silenciar.md`): los efectos «hasta la Fase Final», «por el turno»/«Este turno» (incluidos los `efectos_temporales` `EXP_FIN_TURNO` y `EXP_TURNO_ORDINAL` vencidos) y el Oro virtual ordinario terminan en el **paso c** de la Fase Final (`docs/dar/secciones/05_fases.md:118-119`), antes del robo (d) y del descarte por límite (e–f).

**Cambios.**
- `myl/engine/game.py`: nuevo `Game._concluir_efectos_de_turno()` (`limpiar_oro_virtual` + `expirar_efectos_fin_turno`), llamado desde el manejador automático de `TP.FIN_DE_TURNO` (paso c). `_fase_final()` ya no expira nada: solo registra `fin_turno`, apaga `primer_turno` y avanza el turno. El orden de los demás pasos no cambia (a: `_disparar_ventana("fase_final")` al entrar en `INICIO_FASE_FINAL`; d: robo; e–f: descarte).
- Sin cambios en `state.py`: los créditos con duración «hasta tu próximo turno» y los `EXP_PROXIMO_TURNO` siguen venciendo en `registrar_inicio_turno_oro_virtual`/`expirar_efectos_comienzo_turno`.
- Disparadores de Fase Final (`fase_final`, retardados de la oleada 1): se disparan en el paso a/b, que ya precede a c, así que su relación con el paso c ya era la del DAR (verbo y ventana sin cambios).

**CP.** Sin CP nuevo (CP-056 sigue libre). Es la aplicación del texto literal del DAR 5.D.c (el motor se desviaba de él), no una interpretación aplicada: ninguna resolución emite un aviso y no hay ficha. La única lectura que sostiene el cambio para el Oro virtual (el Glosario «Generar» habla de «el turno») es «el paso c es el término del turno»; el propio 5.D.c lo afirma. Si el director prefiere canonizarla igualmente, el número es CP-056.

**Pruebas.** `tests/test_paso_c_fase_final.py` (5; registrada en `run_all`): efecto de fin de turno vigente tras el paso a y gone en el robo; ya expirado ante el descarte por límite; Oro virtual ordinario perdido en c y el de «próximo turno» conservado; `EXP_PROXIMO_TURNO` y permanente sin cambio; el turno sigue cerrando. Roja inicial: 3 fallos contra el código previo. Se ajustaron las llamadas directas a `_fase_final()` que dependían de la expiración (ahora invocan antes `_concluir_efectos_de_turno()`) en `test_agrupar_efecto`, `test_cartas_F3_agrupar_exhumar`, `test_efectos_temporales` y `test_reglas_dictamen`.

**Huellas.** Ver resultado de `run_all` y auditor en el mensaje de cierre; no se regeneró ninguna huella.

**Dudas.** (1) Si deseas CP-056 para dejar rastro de auditoría. (2) El paso b (jugar cartas «En la Fase Final») no tiene punto de decisión propio en el motor; no se tocó.
