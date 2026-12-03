# CP-083 — Prevenir un efecto que fuera a afectar al jugador, alcance mínimo (#280 Transformación, modo 2), F3 etapa 8C-1 (ECL-009 D9.3)

Versión documental: **2026-10-23** (ampliada por [ECL-025](../especialista_claude/ECL-025_prevenir_8c.md), decisión U3 del usuario). Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D9.3 y Q15.3, confianza media-baja), adoptado provisionalmente por el director el 2026-10-07 (adopción punto 2: «#280 y #245: alcance mínimo»). Interpretación de IA; no ruling oficial.

## Escenario

P0 juega un efecto que hace que P1 Bote, Descarte o Robe, o que mira su Mano. P1 responde con Transformación (modo 2): «Prevén un efecto que fuera a afectarte, busca un Aliado en tu Castillo y ponlo en tu mano». ¿Qué se previene?

## DAR literal citado

- `08_glosario.md:22-28`: un jugador se ve afectado cuando se le restringe una acción, se ven cartas de sus Zonas privadas, recibe daño directo o se le obliga a realizar una acción; elegir libremente no afecta.
- `08_glosario.md:413-415`: prevenir es impedir una acción de juego en particular.

## Interpretación adoptada

- **Alcance mínimo**: la prevención impide las partes del efecto que afectan al jugador; **el resto del efecto se resuelve**. No es una anulación ni una cancelación (esas tienen sus propias inmunidades). Si el efecto es global («cada jugador Bota…») solo se omite la parte de quien previene.
- **Qué afecta al jugador (ampliado por ECL-025 U3, usuario)**: Botar, Descartar o Robar dirigidos a «tu oponente» o a cada jugador; mirar su Mano; **mirar o buscar en su Castillo** (con la zona fijada en el programa: `buscar` con `origen`/`origenes` solo `castillo_rival`, `mirar` con `zona: castillo, de: rival`); y **otras acciones que lo obligan sobre su Mano** (`desterrar` con `zonas` que incluyen la Mano y `a: rival`/`oponente` o `cada_jugador`; `poner_en_castillo` desde la Mano con `a: rival`; `mostrar` su Mano). Elegir libremente qué carta no cambia que la acción sea obligada (`08:25-26`). Quedan fuera: el Desterrar del tope de su Castillo hecho por el controlador (cambio aleatorio, dudoso), los Desterrar/Destruir de sus cartas en juego (afectan a la carta, es el modo 1) y las búsquedas con la zona por elegir en el Paso E.
- **Restricciones y costes adicionales que el efecto le impone** (parte de la ampliación U3): no son expresables aún en el motor (no existe verbo que cree una restricción o un coste adicional sobre el jugador; D.NOMBRAR sigue pendiente), así que quedan fuera hasta que exista la carta (DUDA 1 de [F3_ecl025](../../jugabilidad/F3_ecl025.md)). Las continuas de cartas en juego tampoco se previenen (`07:33-34`).
- **Aplicabilidad**: solo en el Paso D de un marco del oponente con al menos un paso de ese conjunto previsto (nada tras un «Luego»); las partes unidas con «y» (buscar un Aliado) se resuelven aunque la prevención no llegue a actuar.

## Contrato técnico

Evento sin objeto carta `afectar_jugador` (`Game._EVENTOS_SIN_OBJETO`): `Game._eventos_de_paso` lo asigna a `botar`/`descartar`/`robar` con `a` ∈ {rival, oponente, cada_jugador, ambos}, a `mirar` de la Mano o el Castillo rival, a `buscar` solo en el Castillo rival y a `desterrar`/`poner_en_castillo`/`mostrar` obligados sobre la Mano rival (`efectos._evento_prevenido` intercepta también estos verbos; en `desterrar` con `cada_jugador` se reduce a quien controla el efecto); `respuesta.evento` y el paso `prevenir` con `evento: "afectar_jugador"`. `efectos._evento_prevenido` omite el paso (o, en «cada jugador», reduce su destinatario a quien controla el efecto). Aviso `CP-083` (solo auditoría) por cada parte omitida; nunca desde consultas.

## Ruta y pruebas

`_respuesta_aplicable` → verbo `prevenir` (evento) → `Prevencion` → `_aplicar_paso` (`_evento_prevenido`). Pruebas: `tests/test_respuestas_modos.py` (`AfectaAlJugador`), `tests/test_cartas_F3_respuestas.py` (`test_c280_modo_2_*`) y `tests/test_ecl025.py` (`P3AfectarJugador`). Registro: [F3_etapa_8C1](../../jugabilidad/F3_etapa_8C1.md).

## Dudas abiertas

Confianza media-baja (el texto admite también la lectura «total»; se elevó al usuario en ECL-009). El conjunto de pasos que afectan al jugador lo fijó ECL-025 U3 (ver arriba); restricciones y costes adicionales siguen sin verbo en el motor (ver DUDAS de [F3_ecl025](../../jugabilidad/F3_ecl025.md) y [F3_etapa_8C1](../../jugabilidad/F3_etapa_8C1.md)).
