# Libertadores — Decisiones e incertidumbres del Lote 1

**Fecha:** 2026-11-26  
**Cartas:** 2155, 2156, 2131, 2138, 2136, 2117, 2119, 2150  
**Consultado:** subagente «Especialista en Cartas de Mitos y Leyendas»  
**Estado:** 6 completas, 2 parciales (2119 Brown Bess y 2150 Yekamus).

## 1. Consultas al especialista

### Lucerna (2117)

- **Pregunta:** ¿«Si no tienes Oros» es Mano, Reserva o cualquier zona?
- **Respuesta:** solo la **Mano**. El Oro buscado entra a la Reserva **sin
  habilidad hasta el final del turno**. La errata de julio 2026 (item 33) solo
  añade «sin habilidad por el turno».
- **Certeza:** alta para la zona y el alcance; media para prohibir la jugada si
  ya hay un Oro en la Mano.
- **Opción adoptada:** condición sobre la Mano; el Oro va a Reserva y se le
  aplica `perder_habilidad` por el turno. **No se prohíbe jugar Lucerna** si hay
  Oros en la Mano: el texto no dice «no puedes jugarlo» y el efecto simplemente
  no busca. Se registra la divergencia con la opción conservadora del
  especialista.

### Bajo la Higuera (2155)

- **Pregunta:** ¿El oponente elige antes del robo? ¿Y con menos de cinco cartas?
- **Respuesta:** elige **antes** del robo. Con menos de cinco, la opción de
  desterrar **no es válida**; no puede desterrar «las que haya».
- **Certeza:** alta para el orden; media para el caso de menos de cinco.
- **Opción adoptada:** `elegir_entre` con `quien_elige: rival`; la opción
  «destierra» lleva una condición `carta_en_zona` de 5 cartas en el Castillo
  rival. Si no se cumple, solo queda «no destierra» y se roban cuatro.

### Yekamus (2150)

- **Pregunta:** ¿«Un Aliado» puede ser propio o rival? ¿«Hacer daño» incluye
  daño directo? ¿La restricción dura aunque Yekamus salga?
- **Respuesta:** cualquier Aliado (propio o rival). «Hacer daño» cubre combate
  y daño directo (Botar) **originado por ese Aliado**; no cubre daño de otras
  fuentes. La restricción dura todo el turno aunque Yekamus salga; si el Aliado
  afectado sale, la restricción se pierde con esa copia.
- **Certeza:** alta para el objetivo y la persistencia; media-alta para el daño
  directo.
- **Opción adoptada:** objetivo `aliado` de `cualquiera`; se concede «no puede
  bloquear» y se anula el daño de combate (`modificar_dano_combate`). **No se
  implementa** la supresión del daño directo (Botar) originado por ese Aliado:
  el motor solo ofrece `modificar_dano_combate` por Aliado. Carta **parcial**.

### Brown Bess (2119)

- **Pregunta:** ¿Dispara al entrar ella misma, al jugar otras Armas y al cambiar
  de portador? ¿El +1 es permanente y acumulable?
- **Respuesta:** sí a las tres. El +1 es permanente y acumulable; las Armas
  puestas en juego sin ser jugadas no disparan; el cambio de portador incluye
  reasignaciones por efecto.
- **Certeza:** alta para acumulación y permanencia; media-alta para el
  auto-disparo y para excluir Armas puestas en juego sin jugar.
- **Opción adoptada:** continua del portador +2 y disparo `jugada` al jugar
  **otras** Armas, con `una_vez_por_turno: false` para permitir varios disparos.
  **No se implementan**: (a) el disparo por la propia entrada de Brown Bess,
  porque el evento `jugada` excluye la propia carta; (b) el disparo al cambiar
  un Arma de portador, porque `cambiar_portador` se registra pero no se despacha
  como evento observable. Carta **parcial**.

### Pucatrihuekeche (2138)

- **Pregunta:** ¿«Barajar dos cartas de los Cementerios» permite ambos
  Cementerios? ¿Es «hasta dos»?
- **Respuesta:** permite cartas de **ambos** Cementerios, cada una al Castillo
  de su dueño. Es **exactamente dos** si hay dos o más; si hay menos, se
  resuelve parcialmente. Si no hay ninguna, esa opción no es elegible. Puede
  incluirse a sí misma (ya está en el Cementerio por el coste).
- **Certeza:** alta en lo esencial; media-alta para incluirse a sí misma.
- **Opción adoptada:** `barajar` con `n: 2`, `objetivo: cementerio`,
  `de: cualquiera`, sin `hasta`; la opción se ofrece solo si hay al menos una
  carta en un Cementerio.

### Vuelo del Raiquén (2156)

- **Pregunta:** ¿El filtro de keywords usa impresas, concedidas o ambas? ¿El
  coste es el impreso?
- **Respuesta:** keywords **efectivas** (impresas y concedidas); coste
  **impreso** ≤2. Indestructible **no** impide ser Desterrado (eso es
  Indesterrable), así que un Aliado Indestructible es objetivo legal.
- **Certeza:** alta.
- **Opción adoptada:** filtros nuevos
  `con_indestructible` y
  `con_furia_o_exhumar_o_indestructible`, combinados con `coste_max(2)`.

## 2. Cambios de motor necesarios

1. **`buscar` a la Reserva** (`myl/engine/efectos.py`): se añade
   `"reserva": Zone.RESERVA_ORO` a `_DESTINOS_BUSCAR`, para Lucerna.
2. **Filtros de keywords** (`myl/engine/filtros.py`):
   `con_indestructible`,
   `con_furia_o_exhumar_o_indestructible` y
   `aliado_coste_2_o_menos_con_furia_o_exhumar_o_indestructible`.
3. **Fixture de pruebas** (`tests/plantilla_libertadores.py`):
   `colocar_libertadores` registra los disparadores de las cartas colocadas EN
   JUEGO; sin esto los triggers de salida/jugada no existen en los tests.

No se cambió ninguna regla existente.

## 3. Incertidumbres registradas

| Punto | Certeza | Opción adoptada | Estado |
|---|---|---|---|
| Lucerna jugable con Oro en Mano | media | Permitir; el efecto no busca | Decidido |
| Bajo la Higuera con Castillo <5 | media | No ofrecer «destierra» | Decidido |
| Yekamus: daño directo (Botar) | media-alta | Solo daño de combate | **Pendiente** |
| Brown Bess: auto-disparo | media-alta | No implementado | **Pendiente** |
| Brown Bess: cambio de portador | media-alta | No implementado | **Pendiente** |

## 4. Verificación del lote

```text
python -B -m unittest tests.test_lote_libertadores_01 -v
Ran 25 tests ... OK
```

Manifiesto:

```text
256 cartas | completas 6 | parciales 2 | pendientes 248
11 clausulas | 25 tests | 0 completas sin test por clausula
```
