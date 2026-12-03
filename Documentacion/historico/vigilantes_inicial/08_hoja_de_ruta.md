# 08 — Hoja de ruta y forma de trabajo (desde 2026-10-06)

Rama: `jugabilidad-y-especialista-claude`, creada desde `blindaje-en-desarrollo` (commit `1f2a08a`, suite 74/74).

## Decisiones de dirección del usuario (2026-10-06)

1. **Dirección delegada.** El usuario delega en Claude el orden del trabajo, la coordinación de sub agentes y la decisión sobre cuándo hacer el blindaje global. Objetivo: un motor blindado y jugable.
2. **Especialista Claude.** Las dudas reglamentarias las resuelve un sub agente etiquetado **«Especialista Claude»** ([definición](../.claude/agents/especialista-claude.md)), además de los históricos Especialista A (Gemini) y C (GPT). Sus dictámenes son interpretaciones de IA, no rulings oficiales.
3. **Documentación liviana, salvo interpretaciones.** El seguimiento por etapa puede ser breve. Lo innegociable: toda interpretación o ambigüedad resuelta queda registrada en `criterios_provisionales/` (ver [registro del Especialista Claude](criterios_provisionales/especialista_claude/README.md)) y queda referenciada en el código o los tests que la aplican.
4. **Futuro.** Habrá más ediciones y una interfaz gráfica para jugar contra bots. El motor (backend) debe quedar aislado del frontend.

## Decisiones técnicas tomadas por el director

- **Frontend web.** El motor sigue siendo una biblioteca Python sin dependencias de UI. Una capa de servicio separada (por ejemplo `myl/servicio/`, HTTP + WebSocket) va a exponer solo `acciones_legales`, `elecciones_para`, `eventos_para(jugador)` y el estado visible de cada jugador, en JSON. El cliente web va en otro directorio o paquete y se puede empaquetar como app de escritorio más adelante. El cliente nunca recibe el `EventLog` crudo.
- **Multiedición.** El código nuevo no debe suponer que existe una sola edición: los IDs de carta deben poder identificar la edición, y `CardDb`/`programas` deben poder cargar varias. La migración se hará en su propia etapa.
- **Blindaje por construcción.** Cada interpretación nueva se registra y, si afecta a resoluciones efectivas, se instrumenta con `criterio_provisional_aplicado` en la misma etapa que la implementa. Las brechas retroactivas BR-01–BR-09 y las fases 2–5 de [blindaje_trazabilidad/plan.md](criterios_provisionales/blindaje_trazabilidad/plan.md) se programan después del núcleo jugable (F2), porque instrumentar reglas que todavía no existen obligaría a rehacer el trabajo.

## Fases

| Fase | Contenido | Estado |
| --- | --- | --- |
| F0 | Cerrar BR-11: Q1/Q3, Q5 y Q6 se consultan al Especialista Claude (ECL-001–003); se implementan y se registran | En curso |
| F1 | Núcleo jugable: acción ordinaria de jugar Talismanes, ventana de respuesta / Guerra de Talismanes, `anular` y `cancelar` | Planificación |
| F2 | Blindaje global: BR-01–BR-09 y fases 2–5 del plan de blindaje | Pendiente |
| F3 | Mecánicas faltantes: `perder_habilidad`, `convertir`, `exhumar`, jugar sin coste general, agrupar por efecto | Pendiente |
| F4 | Catálogo por lotes: conectar cartas con un test por cláusula y llevar la métrica de cartas completas | Pendiente |
| F5 | Persistencia y repetición de partidas: acciones/elecciones estructuradas, semillas y versiones (también la necesita el frontend) | Pendiente |
| F6 | Bot heurístico y después búsqueda (MCTS) | Pendiente |
| F7 | Capa de servicio JSON y cliente web; preparación multiedición | Pendiente |

## Ciclo de cada etapa

1. Plan breve con el criterio de cierre.
2. Las dudas se consultan al Especialista Claude y su dictamen queda como ECL antes de implementar.
3. Primero una prueba roja; después la implementación.
4. Se ejecutan `python tests/run_all.py`, `tests/test_costes.py` si se tocan costes, el validador documental y su `--self-test`.
5. Revisión independiente (sub agente) del diff contra `AGENTS.md`.
6. Nota de etapa en `Documentacion/jugabilidad/` con alcance, criterios usados (ECL/CP), pruebas y resultado.
7. Commit en la rama.

Las salidas de pruebas solo se archivan como `.txt` cuando son evidencia de una regresión roja.
