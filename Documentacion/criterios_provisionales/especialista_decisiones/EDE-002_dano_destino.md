# EDE-002 — Reparto del daño de combate por destino (D.DANO 1B-2)

Especialista: Especialista de Decisiones (DeepSeek, sub agente de IA). Fecha: 2026-11-02.
Formato: Imperio — edición Ángeles y Demonios: Vigilantes. Interpretación de IA; no ruling oficial.
Consulta origen: `D.DANO` 1B-2 (`Documentacion/jugabilidad/F4_oleada3_dano.md` §5).

## Preguntas

1. Si conviven aportaciones al Cementerio y al Destierro, ¿se aplican como un solo daño o por partes?
2. ¿En qué orden se aplican las partes cuando el Castillo puede vaciarse a mitad?
3. ¿La reducción/supresión de «quien recibe» se aplica al total antes de repartir, o a cada parte?
4. Si una carta reduzca por N (no a 0), ¿cómo se reparte N entre destinos?

## Fuentes consultadas

- `05_fases.md:103-110`: el daño de todos los atacantes se suma y pasa como un solo daño total.
- `08_glosario.md:193-196`: el daño enviado al Destierro sigue siendo daño.
- `02_zonas.md:11` y DAR 2.1: la derrota mira el tamaño del Castillo, no el destino.
- EIM-001, Q3 y contrato 1: un solo punto de aplicación antes de mover cartas; el destino es una etiqueta del evento de daño.
- D17 (`02_decisiones.md:292-303`): en «cada jugador», la derrota del primero corta el efecto de inmediato.
- CP-079: la prevención por Aliado se aplica en la ventana de evento, antes de la suma.

## Lo que dicen las fuentes (literal)

- EIM-001, contrato 1: «Modelar cada daño como `DamageEvent { ... cantidad, tipo, destino, causa, etiquetas }`, con un solo punto de aplicación antes de mover cartas.»
- EIM-001, Q1: la duplicación se aplica a la cantidad que el Aliado asigna al Castillo, «antes de la suma del “un solo daño total”».
- `05_fases.md:105-106`: el daño se suma y pasa como un solo daño total.

## Clasificación por pregunta

1. **CUBIERTA.** Es un solo daño total: `dano_recibido` se consulta una vez con la suma; el destino es una etiqueta por aportación.
2. **CONSERVADORA.** El DAR no ordena las partes. Se aplican en el orden de declaración de los atacantes, que es el orden en que el motor ya calcula el detalle, y se corta al terminar la partida (D17).
3. **CUBIERTA.** EIM-001 contrato 1 y CP-079: se modifica/reduce el total antes de mover cartas. El reparto usa las aportaciones ya modificadas.
4. **ESTRUCTURAL (latente).** Hoy no hay ninguna carta conectada que reduzca por N el daño al Castillo; solo supresiones a 0 (#149/#297/#218). Cuando exista, hay que decidir el reparto (proporcional o por orden). No se inventa ahora.

## Respuesta operativa

- `_plan_dano_combate` devuelve `dano_total` (suma) y `dano_por_destino` (acumulado por `cementerio` y `destierro`), manteniendo el detalle por atacante con su destino.
- `_asignar_dano` consulta `Game.dano_recibido(defensor, dano_total, via="combate")` **una vez**. Si el resultado es 0, no se mueve nada.
- Si hay resultado > 0 y coincide con el total (supresión total o ninguna), se reparte por destino en orden de declaración de atacantes. Si en algún momento el Castillo queda vacío, se para: la partida ya terminó y no se aplican porciones posteriores.
- La traza `plan_dano` conserva `dano_total` y añade `dano_por_destino` solo cuando hay Destierro (para no alterar las huellas de las partidas sin destino).
- `Game.destino_dano_combate(atacante, *, bloqueado)` es PURA: efecto de copia > continuas > `cementerio`.

## Defaults conservadores aplicados

| Pregunta | Default | Regla nueva que NO se inventa | Cómo revertirlo |
|---|---|---|---|
| 2 | Orden de declaración, corte al vaciar | No se inventa prioridad Cementerio/Destierro ni reparto simultáneo físico | Aplicar una sola zona para todo el total |
| 4 | No aplica todavía | No se inventa un reparto proporcional | — (latente hasta que exista reducción por N) |

## Escalado al usuario

- **AMB-014:** orden de aplicación de las partes cuando el Castillo se vacía. El default (orden de declaración) es determinista y reversible; si el usuario prefiere otra prioridad, se cambia en un solo punto.
- **AMB-004 / #130** sigue latente (fijar vs duplicar).
- **AMB-001 / #086** sigue bloqueada.

## Confianza: alta en 1 y 3; media en 2 (orden no textual)

## Contrato técnico sugerido (no normativo)

- `cards.EFECTO_DESTINO_DANO {destino: destierro}` por copia, leído por `cards.destino_dano_combate`.
- `continuas.Aura.destino_dano`, aplicado por `{"tipo": "dano_combate", "destino": "destierro"}` (compatible con `modo` en el mismo efecto).
- Verbo `modificar_destino_dano` con `carta` ref/UID y `duracion`.
- `_plan_dano_combate` → `dano_por_destino`; `_asignar_dano` → un `danar_castillo` por destino, en orden de declaración.

## Casos de prueba sugeridos

- Un atacante con destino Destierro: todas las cartas al Destierro, Cementerio vacío.
- Dos atacantes, uno a cada destino: cada aportación a su zona; el total es la suma.
- Castillo con menos cartas que el daño: la partida termina y no se aplican porciones posteriores.
- `anula`/doble + destino: el destino no resucita un daño anulado.
- Consulta pura de destino y purga al salir/reentrar.

## Impacto documental

- Filas AMB-014 y AMB-015 de `AMBIGUEDADES_Y_DEFAULTS.md`.
- Si el orden se confirma, no requiere CP (es aplicación del «un solo daño total» + D17); si el
  usuario cambia la prioridad, se canoniza como CP.
