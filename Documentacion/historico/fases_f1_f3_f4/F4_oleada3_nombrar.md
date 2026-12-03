# F4 oleada 3 / D.NOMBRAR: nombrar una carta y sus efectos (2026-11-03)

Pieza `D.NOMBRAR`. Estado: **cerrada (2026-11-03)**: N1-N4 hechos y #261 completa. Orden en `F4_oleada3_estado.md` §4.

## 1. Qué existe ya

- Verbo `nombrar` (`efectos.nombrar`): guarda el nombre elegido en la fuente con
  `EFECTO_NOMBRE_ELEGIDO` o, con `efecto="silencio"`, con
  `EFECTO_SILENCIO_NOMBRE` (#234 Alicia). Las opciones son los nombres distintos
  del catálogo y `excluir_fuente` retira el de la propia carta (#191).
- La continua `ambito: "nombrada"` de #191 ya silencia las cartas nombradas
  mientras el Oro está en la Reserva.

## 2. Diseños que nombran cartas

| Carta | Cláusula | Consumidor que falta |
|---|---|---|
| #007/#048 Zadquiel | Al hacer daño de combate, mira la mano rival y nombra una carta; **no puede jugarse hasta tu próximo turno** | Prohibición de jugar por nombre con vencimiento |
| #191 Malleus | Nombra una carta que no sea él; en la Reserva, las nombradas pierden su habilidad | Ya implementado (continua `nombrada`) |
| #210 Compendium | Al entrar, nombra una carta; el oponente **no puede jugarla durante su próximo turno** | Prohibición de jugar por nombre, un turno concreto |
| #228 Serafín | Al entrar, nombra una carta; **usar sus habilidades cuesta un Oro adicional** hasta tu próximo turno | Coste adicional por nombre sobre activadas y disparadas |
| #243 Gehena | Nombra dos cartas que no sean Talismán: busca una en el Castillo rival y la Destierra; busca la otra en tu Castillo y la pone en tu mano | Buscar **por nombre nombrado** |
| #261 Tesoro de los Césares | Baraja una carta de tu mano para nombrar una carta; esa carta **cuesta un Oro adicional el próximo turno** | Coste adicional por nombre sobre la jugada |

## 3. Contrato técnico

### 3.1 Nombre nombrado vigente

`efectos.nombrar` ya escribe `{"nombre": ...}` en un `EfectoTemporal` de la
fuente. Se añaden lectores puros:

- `Game.nombres_vigentes(jugador, ambito)` → nombres nombrados por fuentes de
  `jugador` que siguen activos.
- Para las prohibiciones y costes con vencimiento se añade al efecto
  `datos["hasta_turno"]` (número de turno global) en vez de una duración nueva:
  el efecto sigue colgado de la fuente y el lector compara con `state.turno`.

### 3.2 Prohibición de jugar por nombre

- Restricción `prohibe: "jugar"` con `filtro: {nombre: "@nombrada"}` o una clave
  nueva `filtro: {nombrada_por_fuente: true}` que resuelve el nombre desde el
  efecto de la fuente (`fuente_uid`).
- Se consulta en `continuas.puede_jugar_carta`, que ya recibe `(game, jugador,
  inst)`.
- Vencimiento: `hasta_turno` del efecto; al no ser el turno, el lector la ignora.

### 3.3 Coste adicional por nombre

- `modcoste` ya tiene `costes_adicionales` en las declaraciones pasivas. Se
  añade una entrada de `modificadores_coste` con
  `objetivo: {nombrada: true}` y `aplica: "jugada"`, o se consulta desde
  `Game.coste_efectivo` un `Game.coste_extra_por_nombre(inst)`.
- Para #228 («usar habilidades… cuesta un Oro adicional») el punto de consulta
  es el coste de una activada/disparada: `costes.coste_activacion_declarado`
  suma el extra cuando la fuente de la habilidad tiene ese nombre.

### 3.4 Buscar por nombre nombrado

- #243: tras `nombrar` dos veces, dos pasos `buscar` con
  `filtro: {nombre: {"ref_nombrada": 0/1}}`. El nombre vive en el efecto de la
  fuente (posiciones 0 y 1). Se añade el parámetro `nombre_nombrado` al
  `buscar` para que el filtro se construya al resolver.

## 4. Ambigüedades registradas

- **AMB-042** — Al nombrar, ¿se puede nombrar una carta que no esté en la mano
  del oponente (#007/#048 dicen «mira la mano de tu oponente y nombra una
  carta»)? Default: **sí se limita a los nombres de esa mano** (es lo que el
  texto obliga a mirar); #210/#228/#261 nombran del catálogo completo.
- **AMB-043** — Si la carta nombrada cambia de nombre por una conversión
  (#075 Valefor → Azi), ¿la prohibición sigue al nombre impreso o al efectivo?
  Default: **al nombre efectivo** en el momento de la consulta.
- **AMB-044** — «Hasta tu próximo turno» con una carta nombrada que se juega en
  el turno del rival: ¿vence al comenzar tu turno o al terminar el suyo?
  Default: **al comenzar tu próximo turno** (número de turno global).

## 5. Encargos

1. **N1 — Lectores de nombre vigente.** Hecho: `nombrar` acepta `prohibe_jugar`,
   `duracion` (`permanente`/`turno`/`proximo_turno_propio`) y `de_mano`; guarda
   `hasta_turno` en el efecto y lo lee `Game.jugada_prohibida_por_nombre`.
2. **N2 — Prohibición de jugar por nombre.** Hecho: `continuas.puede_jugar_carta`
   consulta la prohibición; #210 Compendium (ETB que nombra y prohíbe al oponente
   durante su próximo turno) y #007/#048 Zadquiel (al hacer daño de combate, nombra
   una carta de la mano rival) con su cláusula conectada. Ambos quedan
   `completo_carta: false` por la segunda cláusula (coste desde el Cementerio y
   jugar un Arma con reducción).
3. **N3 — Coste adicional por nombre.** Hecho: `nombrar` acepta `coste_extra` y
   `coste_extra_ambito` (`jugar`/`habilidades`), guardados en el efecto con
   `hasta_turno`; `Game.coste_extra_por_nombre` los suma y se consulta en
   `coste_adicional_total` (B2 de jugar) y en el coste de las activadas
   (`_evaluar_activacion` y el cobro). **#228 Serafín completa** (ETB que recarga
   las habilidades + respuesta de prevención). #261 Tesoro de los Césares con su
   activada conectada; **#261 Tesoro de los Césares completa**: al entrar mira tantas
   cartas del tope de su Castillo como Oros controle (se cuenta a sí
   mismo, es un Oro), pone dos en la Mano (`mirar` con `a_mano`) y
   ordena el resto entre tope y fondo (`reparto_tope_fondo`); y la
   activada que nombra con recargo de Oro.
4. **N4 — Buscar por nombre nombrado.** Hecho: `nombrar` acepta `indice` y
   `excluir_tipo`; el nombre queda ordenado por índice y `Game.nombres_nombrados`
   devuelve los del turno; `buscar` acepta `nombre_nombrado` y construye el filtro
   con ese nombre. **#243 Gehena completa** (dos nombres de la mano rival no-Talismán,
   búsqueda en el Castillo rival al Destierro y en el propio a la mano, y en la Fase
   Final agrupa un Oro y Roba). Los pasos reanudados tras una elección conservan
   `fuente`/`carta_fuente` (`contexto_paso_pendiente`).

Cada encargo: test por cláusula, suite de la carta, `test_paso_d` si toca
huellas y L3; L4 al cerrar la pieza.
