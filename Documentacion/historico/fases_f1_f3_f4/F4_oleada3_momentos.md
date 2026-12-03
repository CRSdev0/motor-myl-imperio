# F4 oleada 3 / D.MOMENTOS: ventanas al comienzo de Fase (2026-11-02)

Pieza `D.MOMENTOS` de la oleada 3. Estado: **contrato abierto; M1 hecho
(2026-11-02)**. Este documento fija el alcance y el orden de los encargos.
Orden general en `F4_oleada3_estado.md` §4.

## 1. Qué falta hoy (comprobado)

`Game.MOMENTOS_ACTIVACION = {vigilia_propia, guerra}` y
`Game.MOMENTOS_JUGADA = MOMENTOS_ACTIVACION + {fase_final_propia,
fase_final_oponente}` (ECL-020). `_momentos_de` rechaza cualquier otro valor, y
`auto_avanzar` solo se detiene en los puntos de `PUNTOS_DE_DECISION_ACTIVO`.

Consecuencia: **no existe ventana para jugar al comienzo de la Agrupación, de la
Vigilia, del Bloqueo ni «de cualquier Fase»**, y una activada «en tu Fase Final»
(#125) tampoco tiene momento. La Fase Final del oponente sí está soportada para
jugar cartas (paso b, ECL-020 U-b).

Cartas que nombran la pieza (`F4_oleada3_estado.md` §2.8):

| Carta | Cláusula de momento | Otras piezas |
|---|---|---|
| #056 Marca de la Bestia | comienzo de tu Agrupación | `A.TAL` (ETB mostrar Oro), activada desde Cementerio |
| #085 Cam | comienzo del Bloqueo | `D.KWTEMP` + `D.FUERZA` + `D.CTORTAL` |
| #086 Elías | comienzo del Bloqueo | **bloqueada por AMB-001** |
| #106 Cuarto Sello | comienzo de cualquier Fase | `A.TAL` + `D.FILTRO` |
| #125 Turiel | comienzo de cualquier Fase + activada en tu Fase Final | `D.FUERZA` + `D.KWTEMP` |
| #130 Sem | comienzo del Bloqueo con coste reducido | `D.COSTE` + `D.COND` |
| #174 Mar de Azufre | comienzo de cualquier Fase | `A.REST*` |
| #197 Marcha sobre Versalles | comienzo de la Fase Final oponente | rama «si no» + contador de Oros |
| #231 Espada del Orden | Guerra de Talismanes (Arma) | `A.TAL` + `D.FILTRO` |
| #260 Supremacía Kaiju | comienzo de cualquier Fase | `A.TAL` |
| #282 Guerrillero Rodriguez | comienzo de la Vigilia | `D.REST2` |

Solo 3 se desbloquean con esta pieza sola (#056, #174, #282); el resto necesita
además otra pieza. Por eso el orden de encargos prioriza la infraestructura.

## 2. Contrato técnico

### 2.1 Vocabulario de momentos

Se amplía el vocabulario con claves por **punto de fase**, no por fase:

| Clave | Punto | Quién |
|---|---|---|
| `agrupacion_propia` | antes de agrupar, en la Agrupación del jugador del turno | solo el del turno |
| `vigilia_inicio` | `TP.INICIO_DE_VIGILIA`, antes de poner Oro | solo el del turno |
| `bloqueo` | `TP.INICIO_BLOQUEO`, antes de declarar bloqueadores | ambos, con prioridad |
| `cualquier_fase` | inicio de Agrupación, Vigilia, Batalla y Fase Final | ambos, con prioridad |
| `fase_final_propia` | `TP.INICIO_FASE_FINAL` para activadas; paso b para jugar | el del turno |
| `fase_final_oponente` | paso b de la Fase Final del rival (ya existe, ECL-020) | el rival |

`guerra` y `vigilia_propia` se conservan tal cual. `_momentos_de` valida el
vocabulario; un valor desconocido sigue siendo error declarativo.

### 2.2 Ventana

- En cada punto de §2.1, si **alguna** carta o activada del jugador con
  prioridad declara ese momento, se abre una ventana de decisión; si no,
  `auto_avanzar` la salta (huellas sin cambios, igual que el paso b).
- La ventana ofrece solo las jugadas/activadas compatibles con el momento, más
  «pasar». No se puede usar para jugar cartas ordinarias.
- Orden de prioridad: el jugador del turno primero; después el rival (APNAP).
  Dos pases cierran la ventana.
- Una carta jugada resuelve **entera** antes de continuar la fase; la fase
  sigue su curso normal (no se salta la agrupación ni la declaración de
  bloqueo).

### 2.3 Costes y reducciones

`#130 Sem`: la reducción de un Oro solo es válida si la carta se juega en la
ventana `bloqueo`; fuera de ella la carta no se ofrece por esa vía. La reducción
se declara en el paso A y se revalida al pagar (regla general de costes).

## 3. Ambigüedades registradas (ver `AMBIGUEDADES_Y_DEFAULTS.md`)

- **AMB-024** — ¿«al comienzo de cualquier Fase» incluye Agrupación y Batalla y
  se abre antes de las acciones de la fase? Default: **sí**, en el TP de inicio
  de cada fase.
- **AMB-025** — ¿Puede usar la ventana el jugador que no tiene el turno?
  Default: en «tu/tus» solo el del turno; en «cualquier Fase» ambos, activo
  primero.
- **AMB-026** — ¿Cuántas cartas caben en una ventana? Default: **una por
  jugador**; después pasa. Reversible en `_abrir_ventana_fase`.
- **AMB-027** — ¿Jugar en la Agrupación cancela la agrupación? Default: **no**;
  se agrupa después.
- **AMB-028** — ¿Jugar «al comienzo de la Vigilia» consume la puesta de Oro del
  turno (5.B.2)? Default: **no**; la ventana es anterior al Oro. Reversible en
  `_cerrar_ventana_oro`.

## 4. Encargos

1. **M1 — Vocabulario y validación.** Hecho: `agrupacion_propia`,
   `vigilia_inicio`, `bloqueo` y `cualquier_fase` en
   `MOMENTOS_ACTIVACION/JUGADA`. Sin cambio de comportamiento.
2. **M2 — Ventana de comienzo de Vigilia.** Hecho (2026-11-02): la ventana se
   abre tras los disparadores de 5.B.1, solo si el jugador del turno tiene una
   carta con `vigilia_inicio`; ofrece esas jugadas y «cerrar ventana». Conectado
   #282 (solo la ventana; sus otras cláusulas siguen pendientes). Tests en
   `tests/test_momentos_fase.py` (14 en total con M3-M5).
3. **M3 — Ventana de comienzo de Agrupación.** Hecho (2026-11-02): la ventana
   se abre antes de agrupar y la Agrupación sigue después (AMB-027). #056 aún no
   se conecta: no tiene entrada de programa y le faltan sus otras cláusulas.
4. **M4 — Ventana de comienzo del Bloqueo.** Hecho (2026-11-02): se abre antes
   de `DECLARAR_BLOQUEO`. #130/#085/#086 siguen pendientes por sus otras piezas.
5. **M5 — «Cualquier Fase».** Hecho el soporte (2026-11-02): vale en el inicio
   de Agrupación, Vigilia, Batalla y Fase Final; de momento solo para el jugador
   del turno (la prioridad del rival queda para cuando se conecte una carta).
   **#174 Mar de Azufre quedó completa el 2026-11-04** con este momento
   (`momentos_jugar: ["cualquier_fase"]`, AMB-137/138 y suite
   `test_mar_de_azufre.py`); #106/#125/#260 siguen pendientes por sus otras
   cláusulas.
6. **M6 — Activada en tu Fase Final.** **No aplica** (comprobado 2026-11-03):
   #125 Turiel «En tu Fase Final, puedes Barajar una carta de un Cementerio» es
   una **disparada opcional** (`evento: fase_final`, `turno: propio`), el mismo
   patrón ya usado por #124/#142/#189, y pertenece a `D.FASE`, no a
   `D.MOMENTOS`. No se crea una ventana de activadas en la Fase Final.

Cada encargo: test L1 por cláusula, suite de la carta, `test_paso_d` si toca
huellas y L3 al cerrar el encargo. L4 al cerrar la pieza (toca el flujo de
fases, que es núcleo).

## 5. Riesgos

- **Flujo de fases:** abrir ventanas cambia `auto_avanzar`; las huellas de
  `test_paso_d` son la red. Si una ventana no tiene ofertas, no debe abrirse.
- **Bucles:** dos jugadores con cartas del mismo momento pueden encadenar; el
  default de una carta por jugador y ventana lo corta.
- **Cartas parciales:** conectar solo la ventana sin el resto del texto dejaría
  una carta jugable a medias (política de Talismanes parciales). Las cartas se
  marcan `completo_carta: false` hasta que todas sus cláusulas están.
