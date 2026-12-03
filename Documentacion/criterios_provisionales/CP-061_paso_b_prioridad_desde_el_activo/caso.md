# CP-061 — En el paso b de la Fase Final la prioridad empieza en el jugador activo (F3 / ECL-020 Q1, U-a)

Versión documental: **2026-10-12**. Procedencia: Especialista Claude ([ECL-020](../especialista_claude/ECL-020_paso_b_fase_final.md), Q1; confianza **media-alta** en que el rival actúa y **baja** en el orden); decisión del usuario U-a el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md), «Adopciones de ECL-020»). Interpretación de IA, no ruling oficial.

## Escenario

#197 Marcha sobre Versalles: «Puedes jugarlo al comienzo de la Fase Final oponente». DAR 5.D.b es impersonal («Se pueden jugar cartas que puedan jugarse…») y no fija quién tiene la prioridad ni cuántas veces se puede actuar. ¿Actúa el rival, con qué orden y cuándo se cierra el paso?

## DAR literal citado

- `05_fases.md:116-117` (5.D.b): «Se pueden jugar cartas que puedan jugarse "Al comienzo de la Fase Final" o "En la Fase Final"». Impersonal; compárese con `05_fases.md:38-39` («El jugador activo puede…»).
- Precedentes que no coinciden: Pasos C y 7.4 empiezan por el activo; Guerra (`05_fases.md:90-91`) por el inactivo; Bloqueo (`:77-79`) por el defensor. El DAR no fija prioridad para 5.D.b: es criterio aportado.
- `07_habilidades.md:17-18` (Regla de Oro): el texto de la carta prevalece sobre la regla; por eso solo se juegan cartas cuyo texto da la ventana.

## Decisión adoptada

En el paso b actúan **ambos** jugadores, solo con cartas cuyo texto da la ventana. **Empieza el jugador activo**, la prioridad se alterna (una jugada o un pase por turno) y el paso se cierra con **dos pases consecutivos** (patrón de ECL-004 Q2); jugar una carta pone el contador a 0 y cede la prioridad al rival de quien jugó. Si ninguno de los dos tiene ofertas, el paso se salta sin pedir decisión. En el paso b no se activan habilidades (Q3).

## Contrato técnico

- `Game._ofertas_fase_final(j)` (pura) enumera las jugadas de `j` (`fase_final_propia` si `j` es el del turno, `fase_final_oponente` si no); `Game._hay_ofertas_paso_b()` decide si el paso pide decisión.
- `Game._abrir_paso_b()` fija `st.prioridad = turno_de`, `pases_consecutivos = 0` y emite el aviso; `CERRAR_FASE_FINAL` actúa como «pasar» (`Game._pasar_paso_b`); la cesión tras jugar reutiliza la de la Guerra.
- Declaración: `resolucion_talisman.momentos` (Talismanes) o `momentos_jugar` en el programa (Aliados, Tótems, Armas).

## Emisor y audiencia

`Game._avisar_cp061`, desde `Game._abrir_paso_b`, al abrirse el paso b con al menos una oferta. Escenario `PASO-B-FASE-FINAL-PRIORIDAD-DESDE-EL-ACTIVO`; `destinatarios=()`, `solo_auditoria=True`; una vez por apertura. No se emite desde consultas ni cuando el paso se salta.

## Pruebas

`tests/test_paso_b_fase_final.py` (casos 1 a 4 y 6 a 10 del dictamen, más Aliados y Tótems con permiso, reinicio del contador y pureza).
