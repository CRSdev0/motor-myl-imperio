# EDE-003 — Supresión del daño recibido (D.DANO 1C)

Especialista: Especialista de Decisiones (DeepSeek, sub agente de IA). Fecha: 2026-11-02.
Formato: Imperio — edición Ángeles y Demonios: Vigilantes. Interpretación de IA; no ruling oficial.
Consulta origen: `D.DANO` 1C (`Documentacion/jugabilidad/F4_oleada3_dano.md` §6).

## Preguntas

1. #149 Guardián del Tiempo: «no recibes daño de combate hasta tu próximo turno», ¿hasta dónde llega?
2. #297 Cambiar de Tamaño: «durante este y el siguiente turno, los jugadores no reciben daño de combate», ¿cuántos turnos y de quién?
3. #218 Guitarra Morisca: «reduce a 0 todo el Daño que fueras a recibir este turno», ¿incluye el daño directo? ¿el Botar pagado como coste? ¿se consume?
4. ¿Qué pasa con el Escudo de Daño diferido (#192, CP-085) si el daño ya quedó en 0 por una supresión?
5. #109 Cetro Demoníaco: «No puedes recibir daño», ¿es una continua del jugador? ¿qué pasa si la fuente sale?
6. El daño directo de un efecto (`botar_castillo`), ¿pasa por el mismo punto?
7. ¿La supresión impide la destrucción por comparación o cuenta como «daño hecho»?
8. ¿Dos supresiones se acumulan?

## Fuentes consultadas

- EIM-001, Q3 y Q4; contrato 5 y 6.
- `05_fases.md:118-122` (el turno termina en el paso c de la Fase Final), `05_fases.md:20-22` y `05_fases.md:35-36` (hasta el próximo turno, paso 1 de la Agrupación), `08_glosario.md:188-198` (daño y Botar), `08_glosario.md:193-196` (daño al Destierro).
- CP-053.1, CP-053.3, CP-074, CP-085, CP-091, CP-101, D16.
- Texto impreso: #109, #149, #218, #297.

## Lo que dicen las fuentes (literal)

- EIM-001 Q4: «“Hasta tu próximo turno” = hasta el comienzo de tu próximo turno (paso 1 de la Agrupación, antes de agrupar)»; «“Este y el siguiente turno” = dos turnos globales, el actual y el siguiente completo; uno de cada jugador».
- EIM-001 Q3: «Todo … este turno» no es «el próximo daño»; es una prevención con duración, no un reemplazo, y no se consume. El Botar pagado como coste no es daño.
- EIM-001 contrato 5: el escudo de duración se consulta «en cada `DamageEvent` al jugador, después de calcular la cantidad y antes de mover cartas».
- CP-091: un Botar prevenido del todo no es daño; el coste no es daño.

## Clasificación por pregunta

1. **CUBIERTA.** EIM-001 Q4 + CP-053.3/CP-074: hasta el paso 1 de la Agrupación del controlador.
2. **CUBIERTA.** EIM-001 Q4 + CP-053.1: dos turnos globales completos, ambos jugadores.
3. **CUBIERTA.** EIM-001 Q3: combate y directo; **no** coste; **no** se consume; expira en el paso c.
4. **CONSERVADORA.** Si la cantidad ya es 0 por supresión, el escudo no se consume: no hay daño que prevenir. Es la lectura que menos reglas inventa.
5. **CUBIERTA.** Es una continua del controlador mientras la fuente esté en juego; al salir, deja de proteger. Se modela como restricción de jugador `recibir_dano`.
6. **CUBIERTA.** El Botar de un efecto es daño (`08:51-52`) y debe pasar por `Game.dano_recibido(via="directo")`; el Botar como coste (`es_dano=False`) no.
7. **CUBIERTA.** La destrucción por comparación no es daño (EIM-001 Q2/Q4, CP-079). Un daño suprimido del todo no se registra como `dano_hecho` (CP-091).
8. **CONSERVADORA.** Son supresiones booleanas: dos no suman ni cambian nada.

## Respuesta operativa

- `PlayerState.supresiones_dano`: lista de `{via: "combate"|"todo", hasta: "fin_turno"|"inicio_turno_propio", turno, jugador}`.
- `Game.dano_recibido(jugador, cantidad, *, via)` devuelve 0 si alguna supresión vigente cubre `via`; si no, la cantidad. PURA.
- Expiración: las de `fin_turno` se limpian en el paso c (`GameState.expirar_efectos_fin_turno`); las de `inicio_turno_propio`, en `expirar_efectos_comienzo_turno(jugador)`.
- #297 usa `hasta_turno = turno + 1` (global) y se evalúa por ordinal de turno.
- #109 se declara como `restricciones` → `prohibe: "recibir_dano"`, `objetivo: "jugador"`, `alcance: "controlador"`; `dano_recibido` consulta `restricciones_sobre_jugador`.
- `botar_castillo`/`danar_castillo` de un efecto llaman a `dano_recibido` con `via="directo"` antes de mover cartas; el pago de coste no.

## Defaults conservadores aplicados

| Pregunta | Default | Regla nueva que NO se inventa | Cómo revertirlo |
|---|---|---|---|
| 4 | El escudo no se consume si la cantidad es 0 | No se inventa un «evento de daño» con cantidad 0 | Llamar al escudo siempre |
| 8 | Booleano, no acumulativo | No se inventan capas de supresión | Sumar/restar cantidades |

## Escalado al usuario

- **AMB-016:** ¿el escudo diferido se consume si la supresión ya dejó el daño en 0? Default: no. Es un caso de borde sin texto; reversible en un punto.
- **AMB-011 (#109):** alcance «todo el daño» confirmado por el texto; si el usuario quiere limitarlo, se cambia la declaración.

## Confianza: alta en 1, 2, 3, 5, 6 y 7; media en 4 y 8

## Contrato técnico sugerido (no normativo)

- `PlayerState.supresiones_dano` y `GameState.expirar_efectos_*` para limpiarlas.
- `Game.dano_recibido` como único punto de lectura; `restricciones_sobre_jugador` para #109.
- `botar_castillo(..., via="directo")` solo cuando `es_dano=True`.
- Aviso `solo_auditoria=True` solo si el criterio cambia el resultado (no desde consultas).

## Casos de prueba sugeridos

- #149: combate del oponente suprimido; al comenzar tu Agrupación, vuelve el daño; el directo no se suprime.
- #297: dos turnos globales (tu turno y el del oponente), luego vuelve.
- #218: combate y Botar de efecto suprimidos; el coste de Botar no; no se consume; expira en el paso c.
- #109: continua mientras la fuente está en juego; al salir, el daño vuelve; ambas vías.
- Escudo #192 con supresión: no se consume.
- Destrucción por comparación intacta; `dano_hecho` no se registra si el daño fue 0.

## Impacto documental

- Filas AMB-011, AMB-016 y AMB-017 de `AMBIGUEDADES_Y_DEFAULTS.md`.
- Si el escudo no se consume, no hace falta CP (aplicación de CP-085 + «no hay daño»); si se
  decide lo contrario, se canoniza.
