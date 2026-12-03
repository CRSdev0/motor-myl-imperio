# CP-086 — Inmunidad condicional fijada en el Paso A (#136 Fin de Travesía), F3 etapa 8C-2 (ECL-009 D10.2)

Versión documental: **2026-10-23** (revisada por [ECL-025](../especialista_claude/ECL-025_prevenir_8c.md)). Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D10.2 y [ECL-005](../especialista_claude/ECL-005_anular.md) Q13.3), adoptado provisionalmente por el director el 2026-10-07. Interpretación de IA; no ruling oficial.

## Escenario

«Si atacaste en tu anterior turno, este Talismán no puede ser Anulado ni prevenido.» P0 juega #136 habiendo declarado un ataque en su turno propio anterior.

## DAR literal citado

- `08_glosario.md:109-111`: las condiciones de una jugada se fijan en el Paso A y permanecen hasta E aunque la carta pierda su habilidad.

## Interpretación adoptada

- La condición se evalúa **una vez, en el Paso A** del marco; si se cumple, las inmunidades quedan fijadas en el marco (`inmunidades_fijadas`) y no cambian después (ni se ganan si la condición era falsa).
- «Atacaste» = declaraste al menos un Aliado atacante (`declarar_ataque` con atacantes); «tu anterior turno» = tu último turno **propio** completo: en tu turno, el anterior a este; en el turno del rival (#136 se puede jugar como defensor en la Guerra de Talismanes), el último turno propio ya terminado. `GameState.ataco_en_turno_propio_anterior(jugador)` (pura) lee `ataco_turno_anterior` en el turno del jugador y `ataco_este_turno` (aún sin desplazar) en el turno ajeno (corrección de ECL-025; antes se leía siempre `ataco_turno_anterior`).
- Efecto: las respuestas de anulación y de prevención no se ofrecen y se revalidan al resolver.

## Contrato técnico

`resolucion_talisman.inmunidades_condicionales = [{condicion, inmunidades}]`; condición `ataco_turno_anterior` (`PlayerState.ataco_este_turno`/`ataco_turno_anterior`, desplazado por `GameState.registrar_inicio_turno_oro_virtual`); `Game.inmunidades_condicionales_de` (pura) y su unión en `_jugar_carta`. Aviso `CP-086` (solo auditoría) una vez por jugada con la condición cumplida.

## Ruta y pruebas

`tests/test_prevenir_8c2.py` (`AtaqueAnterior`, `InmunidadCondicional`), `tests/test_cartas_F3_prevenir_8c2.py` (`Travesia136`) y `tests/test_ecl025.py` (`P5Ataque136`: ambos turnos). Registro: [F3_etapa_8C2](../../jugabilidad/F3_etapa_8C2.md).

## Dudas abiertas

«Atacaste»: declarar vs. que el ataque llegue a resolverse (se aplica la declaración).
