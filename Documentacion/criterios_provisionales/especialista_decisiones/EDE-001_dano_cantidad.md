# EDE-001 — Cantidad de daño de combate (D.DANO 1B-1): orden, acumulación y alcance

Especialista: Especialista de Decisiones (DeepSeek, sub agente de IA). Fecha: 2026-11-02.
Formato: Imperio — edición Ángeles y Demonios: Vigilantes. Interpretación de IA; no ruling oficial.
Consulta origen: encargo `D.DANO` 1B-1 (`Documentacion/jugabilidad/F4_oleada3_dano.md` §4).

## Preguntas

1. #033 Enoc (doble por copia) y #183 Heracles (doble continuo) sobre el mismo Aliado: ¿se apilan a cuádruple?
2. Si el Aliado tiene a la vez un efecto `doble` y otro `anula` (#223), ¿cuál prevalece?
3. ¿El doble se aplica antes o después de la prevención de la ventana de evento (#088/#268, CP-079)?
4. ¿Cuándo expira y cuándo se purga el modificador por copia?
5. «Un Aliado» en #033/#223, sin «tus»: ¿de cualquier jugador?
6. #077 Moloch: ¿«los Aliados bloqueados» son los atacantes bloqueados y alcanza a ambos jugadores? ¿El tope de tres atacantes es daño?

## Fuentes consultadas

- `docs/dar/secciones/07_habilidades.md:74-76` (Regla del Negativo), `05_fases.md:62-67` (bloqueado/bloqueador y bloqueador que sale), `05_fases.md:103-110` (comparación de Fuerzas), `08_glosario.md:14-16` (efectos sin destinatario), `08_glosario.md:99-105` (cambio de zona = copia nueva), `08_glosario.md:188-198` (daño), `08_glosario.md:426-431` (suma y daño total).
- Texto impreso: #033, #077, #183, #223 (`myl_vigilantes.sqlite`).
- EIM-001 «Daño y modificación del daño», adoptado íntegramente el 2026-11-02 (`F4_adopciones.md`, «Adopciones de EIM-001»).
- CP-079 (ventana de evento, daño de combate y salida del juego), CP-053.1, D15 (`02_decisiones.md:257-273`), D16.

## Lo que dicen las fuentes (literal)

- EIM-001, contrato 2: «Cada modificación (`fijar`, `multiplicar`, `anular`, `suprimir`, `prevenir`, `reducir`, `cambiar_destino`) se declara con una prioridad y una duración. La Regla del Negativo (`07:74-76`) justifica que `anular`/`suprimir` prevalezcan sobre `multiplicar`: si algo “no hace daño”, el doble no lo resucita.»
- EIM-001, Q1: el doble se aplica a la cantidad que el Aliado asigna al Castillo, antes de la suma del «un solo daño total» (`05:105-106`; `08:426-431`).
- EIM-001, Q1: el Aliado se elige en el Paso A y es visible en el D; la duplicación se purga «si la copia sale del juego o cambia de identidad y no se transfiere a una reentrada».
- EIM-001, Q2: «bloqueados» = Aliados atacantes que resultaron bloqueados; alcance a ambos jugadores (D15); «no hacen daño» elimina su aportación, no la destrucción por comparación.
- CP-079: la ventana de evento se abre entre C4.b y C4.c; prevenir el daño de un Aliado «elimina su aportación al daño total al Castillo», no su destrucción.

## Clasificación por pregunta

1. **CONSERVADORA.** No hay texto que ordene apilar dos reemplazos del mismo tipo; los reemplazos no se acumulan.
2. **CUBIERTA.** Regla del Negativo (EIM-001, contrato 2).
3. **CUBIERTA.** CP-079 D9.4 + EIM-001: la prevención elimina la aportación; el modificador se calcula antes y no la resucita.
4. **CUBIERTA.** EIM-001 Q1 + DAR 7.5 (`expira en el paso c`) + `08:99-105` (purga al salir).
5. **CUBIERTA.** EIM-001 Q1(2) + D15 + `08:14-16`: sin calificador, cualquier Aliado en juego.
6. **CUBIERTA.** EIM-001 Q2 + D15: atacantes bloqueados, ambos jugadores. El tope de tres restringe la DECLARACIÓN de atacantes y vive en `acciones_legales`/`_declarar_ataque`, no en el daño (EIM-001, contrato 4).

## Respuesta operativa

1. Se aplica **un solo** factor doble: `dano = bruto × 2`, no ×4. Dos efectos `doble` sobre la misma copia no cambian el resultado.
2. Si conviven `doble` y `anula`, el resultado es **0**; el doble no se aplica.
3. `Game.dano_de_combate` calcula la aportación **con** modificadores; después `_aporte` aplica la prevención de la ventana (CP-079) y la deja en 0 si procede.
4. El modificador por copia (`cards.EFECTO_DANO_COMBATE`) se purga al salir del juego (`_renovar_identidad_copia`) y al expirar en el paso c (`expirar_efectos_fin_turno`). Una reentrada es una copia nueva sin el modificador.
5. El objetivo de #033/#223 se ofrece sobre Aliados en juego de **ambos** jugadores (líneas de Defensa, Ataque y Apoyo); se elige en el Paso A y se revalida en el E.
6. #077: la continua se declara `ambito: aliados_todos`, `dano_combate: anula`, `solo_bloqueados: true`; el tope se declara `restricciones` → `prohibe: limite_atacantes`, `n: 3`, `alcance: ambos`.

## Defaults conservadores aplicados

| Pregunta | Default | Regla nueva que NO se inventa | Cómo revertirlo |
|---|---|---|---|
| 1 | Un solo doble | No se inventa una pila de multiplicadores | Quitar la deduplicación de `modos_dano_combate`/`modificador_dano_combate` |
| 2 | `anula` prevalece | No se inventa un orden `doble` → `anula` ni viceversa | Invertir la comprobación en `Game.dano_de_combate` |
| 4 | Purga al salir + expira en paso c | No se inventa persistencia entre copias | Dejar de purgar en `_renovar_identidad_copia` |
| 5 | Cualquier Aliado en juego | No se inventa «tus» | Cambiar `de` de la ranura a `propio` |

## Escalado al usuario

- **AMB-001 / #086 Elías:** sigue bloqueada; el DAR no cuantifica daño al bloqueador. No se conecta.
- **AMB-004 / #130:** el orden entre `fijar` y `multiplicar` no está en el DAR. Hoy no aplica porque #130 no está conectada; cuando se conecte, se pregunta antes de elegir. Ninguna de las dos bloquea `D.DANO`.

## Confianza: alta en 2, 3, 4, 5 y 6; media en 1 (la no-acumulación es la lectura conservadora, no una cita literal)

## Contrato técnico sugerido (no normativo)

- `cards.EFECTO_DANO_COMBATE {modo: doble|anula}`, leído por `cards.modificador_dano_combate`.
- `continuas.Aura.dano_combate` + `dano_combate_solo_bloqueados`, aplicados por `{"tipo": "dano_combate", "modo", "solo_bloqueados"}`.
- `continuas.modos_dano_combate(game, inst, bloqueado=)` como lectura pura única de las continuas.
- `Game.dano_de_combate` como único punto de la cantidad; `_aporte` sigue siendo el único punto de la prevención.

## Casos de prueba sugeridos

- Atacante 5 sin bloqueador con doble → 10; con `anula` → 0; con ambos → 0; con dos dobles → 10.
- Atacante 5 bloqueado por 3 con doble → 4 (2 × (5−3)); el bloqueador se destruye.
- #077 en mesa: atacante bloqueado → 0 y bloqueador destruido; no bloqueado → Fuerza completa; bloqueador que salió antes → Fuerza completa.
- Modificador por copia: expira al final del turno y no sobrevive a salir y reentrar.
- Consulta `dano_de_combate` sin escribir log.

Implementados en `tests/test_dano_modificadores.py` y `tests/test_cartas_oleada3_dano.py`.

## Impacto documental

- Filas AMB-002, AMB-003, AMB-008, AMB-012 y AMB-013 de
  `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- No crea CP: aplica EIM-001/CP-079 y DAR literal. Si más adelante se conecta el
  destino al Destierro (1B-2) con una decisión de orden no cubierta, esa decisión
  sí se canonizará.
