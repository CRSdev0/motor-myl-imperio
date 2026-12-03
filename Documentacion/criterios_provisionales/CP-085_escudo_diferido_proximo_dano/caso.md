# CP-085 — Escudo diferido «Prevén el próximo daño que fueras a recibir» (#192 Amanecer Oscuro), F3 etapa 8C-2 (ECL-009 D8, punto 6)

Versión documental: **2026-10-23**. Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D8/Q14 punto 6 y contrato técnico punto 8), adoptado provisionalmente por el director el 2026-10-07. La duración «hasta usarse» es criterio conservador del implementador. Interpretación de IA; no ruling oficial.

## Escenario

P0 juega Amanecer Oscuro y elige el modo «Prevén el próximo daño que fueras a recibir». Más tarde recibe daño directo (Botar de un efecto) o daño de combate.

## DAR literal citado

- `08_glosario.md:188-198`: Daño directo (siempre «Botar») y daño de combate; «Daño» sin tipo incluye ambos.
- `08_glosario.md:413-415`: prevenir; puede darse como habilidad continua.

## Interpretación adoptada

- Es una prevención que **no es una respuesta**: se crea al resolverse el modo, se aplica sola al próximo daño al Castillo de su controlador y se gasta. No abre ventana ni ocupa la respuesta de nadie.
- «Daño» = Botar de un efecto (cada destinatario por separado) o la asignación de daño de combate (una sola vez); un coste de Botar no es daño recibido. Con daño 0 no se gasta. No impide la destrucción por comparación de Fuerzas.
- **Duración**: el texto no la fija; conservador = hasta usarse (sin vencimiento). Varios escudos: uno por daño, el más antiguo primero.

## Contrato técnico

Verbo `prevenir_proximo_dano` → `PlayerState.escudos_dano`; `GameState._consumir_escudo_dano` desde `botar_castillo(es_dano=True)` y `danar_castillo`. Eventos `escudo_dano_creado` y `dano_prevenido_por_escudo` (públicos); aviso `CP-085` (solo auditoría) por daño prevenido.

## Ruta y pruebas

`tests/test_prevenir_8c2.py` (`EscudoDano`) y `tests/test_cartas_F3_prevenir_8c2.py` (`test_c192_modo_previene_*`). Registro: [F3_etapa_8C2](../../jugabilidad/F3_etapa_8C2.md).

## Dudas abiertas

Duración del escudo; si cada «Botar» de un mismo efecto con varios pasos es un daño distinto (se trata cada paso como un daño).
