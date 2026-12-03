# Registro del Especialista de Decisiones (EDE)

El **Especialista de Decisiones** es un sub agente de IA que adjudica las decisiones
operativas del motor dentro de las fuentes ya adoptadas y separa lo que solo puede decidir
el usuario. Su definición está en
[`.claude/agents/especialista-decisiones.md`](../../../.claude/agents/especialista-decisiones.md).
Sus dictámenes son **interpretaciones de IA, no rulings oficiales**.

No sustituye al **Especialista Claude** (ECL) ni al **Especialista Imperio** (EIM): no crea
reglas nuevas. Aplica el DAR, las fichas CP, las decisiones `D` y las adopciones de fase; si
el texto calla y el proyecto autoriza avanzar, fija un **default conservador**; y lo
**estructural** o en **conflicto** lo escala al usuario.

## Ciclo de un dictamen

1. **EDE-NNN.** Cada consulta produce
   `EDE-NNN_<tema>.md`, escrito íntegro por el especialista. No se corrige después: las
   rectificaciones van en un EDE nuevo o en la ficha CP.
2. **Adopción.** El director adopta o eleva. Toda fila queda en
   [`AMBIGUEDADES_Y_DEFAULTS.md`](../../jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md), con el
   default aplicado y su estado (`aplicado`, `escalado`, `resuelto por el usuario`).
3. **Canonización.** Si el criterio cambia una resolución efectiva, se canoniza como CP con
   el procedimiento de `CONTEXTO_AGENTES.md` (ficha, matriz, validador, aviso
   `solo_auditoria=True`).

## Índice

| EDE | Consulta | Tema | Clase | Estado | CP |
| --- | --- | --- | --- | --- | --- |
| [EDE-001](EDE-001_dano_cantidad.md) | F4 `D.DANO` 1B-1 | Orden y acumulación de multiplicadores, `anula` sobre `doble`, prevención, duración y alcance de «un Aliado» | 5 CUBIERTA / 1 CONSERVADORA | Adoptado por el director por delegación; sin escalados nuevos (#086 y #130 siguen pendientes del usuario) | — |
| [EDE-002](EDE-002_dano_destino.md) | F4 `D.DANO` 1B-2 | Reparto por destino, orden de aplicación y corte por derrota | 2 CUBIERTA / 1 CONSERVADORA / 1 ESTRUCTURAL latente | Adoptado por el director por delegación; AMB-014 al usuario, AMB-004 latente | — |
| [EDE-003](EDE-003_dano_supresion.md) | F4 `D.DANO` 1C | Ventanas de supresión, daño directo, escudo diferido y #109 | 6 CUBIERTA / 2 CONSERVADORA | Adoptado por el director por delegación; AMB-016 al usuario | — |
| [EDE-004](EDE-004_escalado_y_defaults.md) | Política permanente | Qué decide el EDE, qué se escala y cómo se registra; cola única de escaladas | 11 CONSERVADORA vigentes + 5 ESCALADA con default | Adoptado por el director por delegación; la cola queda abierta al usuario sin bloquear | — |

## Relación con el registro de ambigüedades

El registro canónico de preguntas abiertas, defaults conservadores y escalados es
[`Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`](../../jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md).
Este índice solo lista los dictámenes; el registro dice qué se aplicó y qué falta por decidir.
