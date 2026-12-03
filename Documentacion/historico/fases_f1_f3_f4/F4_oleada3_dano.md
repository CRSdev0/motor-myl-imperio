# F4 oleada 3 / D.DANO: daño y su modificación (2026-11-02)

Pieza `D.DANO` de la oleada 3, con el contrato fijado por
[EIM-001](../criterios_provisionales/especialista_imperio/EIM-001_dano_de_combate.md)
y su adopción en [F4_adopciones.md](F4_adopciones.md) (2026-11-02). Se implementa en
tres encargos: **1A** puntos únicos (identidad), **1B** modificadores del que hace el
daño, **1C** supresiones del que lo recibe.

## 1. Alcance

El daño de combate se calculaba en `_plan_dano_combate` (suma de aportaciones por
atacante) y se aplicaba con un único `GameState.danar_castillo(defensor, total)`. No
existía ningún punto donde transformar la cantidad ni el destino, ni donde suprimir el
daño antes de mover cartas. Eso hacía inexpresables seis cláusulas del catálogo.

## 2. Contrato de la pieza

| Punto | Dónde | Qué decide |
|---|---|---|
| `Game.dano_de_combate(atacante, bruto, *, bloqueado)` | `_plan_dano_combate`, antes de sumar | cuánto daño al Castillo asigna **ese** Aliado |
| `Game.dano_recibido(jugador, cantidad, *, via)` | `_asignar_dano`, antes de `danar_castillo` | cuánto de ese total llega al Castillo (`via`: `combate` \| `directo`) |

`bloqueado` distingue al atacante que resultó bloqueado; si su bloqueador salió del
juego antes de C4, el DAR manda que su daño pase completo «como si no hubiera sido
bloqueado» (`05_fases.md:65-67`), así que el indicador se calcula con los bloqueos
vivos y no con el historial.

## 3. Encargo 1A — puntos únicos, sin cambio de comportamiento

Ambas funciones son la identidad (`max(0, cantidad)`). El evento `plan_dano` sigue
registrando el total bruto, de modo que la traza no cambia. El daño directo (`botar`)
todavía no pasa por `dano_recibido`: se conecta en 1C, cuando haya algo que suprimir.

**Verificación de 1A:** `tests/test_paso_d.py` 73/73 con las huellas
`paso_d_referencia.json` **sin regenerar** (100 partidas idénticas evento a evento),
`tests/test_dano.py` 52 aserciones, `tests/test_batalla.py` 47 aserciones,
`tests/test_auditor.py` 80 aserciones y `tests/test_robustez_f1.py` 4/4.

## 4. Encargo 1B-1 — cantidad (2026-11-02)

Hecho. Tres fuentes y un solo orden, en `Game.dano_de_combate`:

1. **Efecto de la copia** (`cards.EFECTO_DANO_COMBATE`, leído por
   `cards.modificador_dano_combate`): `doble` (#033) o `anula` (#223). Viaja con
   la copia dentro del juego, se purga al salir (`_renovar_identidad_copia`) y
   expira en el paso c (`expirar_efectos_fin_turno`).
2. **Continua que alcanza al atacante** (`continuas.modos_dano_combate`, efecto
   `{"tipo": "dano_combate", "modo": ..., "solo_bloqueados": ...}`): #077
   (`ambito: aliados_todos`, `anula`, `solo_bloqueados`) y el doble de #183
   (aún sin conectar).
3. **Prevalencia**: `anula` gana a `doble` y dos dobles no se apilan (EIM-001,
   contrato 2; Regla del Negativo). La prevención de la ventana de evento
   (CP-079) se aplica **después**, en `_aporte`: un daño prevenido sigue siendo 0.

Verbo nuevo `modificar_dano_combate` (`carta` ref/UID, `modo`, `duracion`), con
objetivo del Paso A (U1) y validación de `modo` en la declaración.

**Cartas conectadas:** #033 (cláusula de daño y, en 1B-2, también la reducción
de coste con `controlas_como_maximo`; **completa**), #077 (continua + tope de
tres atacantes; la activada de los Cementerios sigue pendiente) y #223 (primera
cláusula; Subir el propio Oro como coste sigue pendiente). #077 y #223 quedan
`completo_carta: false` con el pendiente declarado.

**Pruebas:** `tests/test_dano_modificadores.py` (13) y
`tests/test_cartas_oleada3_dano.py` (14), registradas en `run_all.py`.
`tests/test_dano.py` 52/52, `test_batalla.py` 47/47, `test_continuas.py` OK y
`test_paso_d.py` 73/73 con las huellas sin regenerar.

## 5. Encargo 1B-2 — destino (2026-11-02)

Hecho. El daño sigue siendo **un solo daño total** y el destino es una etiqueta
por aportación:

- `cards.EFECTO_DESTINO_DANO` + `cards.destino_dano_combate` (efecto por copia);
  `continuas.Aura.destino_dano` + `continuas.destino_dano_combate` (continua);
  `Game.destino_dano_combate` combina ambos y devuelve `cementerio` | `destierro`.
- `_plan_dano_combate` acumula `dano_por_destino` y una lista `porciones` en el
  orden de declaración; el detalle solo añade `destino` cuando es Destierro, y
  `plan_dano` solo añade `dano_por_destino` si hay Destierro (huellas intactas).
- `_asignar_dano` consulta `dano_recibido` **una vez** con la suma y reparte el
  presupuesto en orden de declaración, agrupando tramos contiguos del mismo
  destino: un combate sin Destierro sigue siendo **una sola** llamada a
  `danar_castillo`. Si el Castillo se vacía, la partida termina y se corta
  (DAR 2.1 + D17). La traza y el historial (`dano_hecho`/`dano_recibido`) se
  conservan.
- Verbo `modificar_destino_dano` (`carta` ref/UID, `destino`, `duración`).
- Arquetipo `jinete` ({266,267,268,269}) para «cuatro Aliados Jinete» (#267).

**Cartas conectadas:** #186 **completa** (portador: +1 Fuerza, Furia,
Imbloqueable, daño al Destierro; ETB ya existente); **#033 completa** (además de
la cláusula de daño, se conectó «Si no controlas más de un Aliado, reduce su
coste en un Oro» con la condición nueva `controlas_como_maximo`); #203, #247,
#248 y #267 (continua de destino; el resto de sus cláusulas sigue pendiente por
otras piezas); #158 y #205 (activada de destino; el resto pendiente).

**Pruebas:** `tests/test_dano_destino.py` (11) y 20 tests de carta nuevos en
`tests/test_cartas_oleada3_dano.py` (34 en total), registradas en `run_all.py`.
`test_paso_d.py` 73/73 **sin regenerar huellas**, `test_dano` 52/52,
`test_batalla` 47/47, `test_historial_turno` 40/40, `test_ecl028` 63/63,
`test_auditor` 80/80, `test_continuas` OK, criterios 68/68, reimpresiones OK.

## 6. Encargo 1C — supresión del daño recibido (2026-11-02)

Hecho. `Game.dano_recibido` es el punto único y lee dos fuentes puras:

- **Restricciones de jugador** `recibir_dano` (#109 «No puedes recibir daño»),
  consultadas con `continuas.restricciones_sobre_jugador`; caducan con la fuente.
- **`PlayerState.supresiones_dano`** (`GameState.suprimir_dano` /
  `GameState.dano_suprimido`): `via` = `combate` | `directo` | `todo` y
  `hasta` = `fin_turno` (paso c), `inicio_turno_propio` (paso 1 de la
  Agrupación) o `turno_ordinal` (N turnos globales). Son booleanas (no se
  acumulan) y no consumen el Escudo de Daño (CP-085, AMB-016).
- El **Botar de un efecto** (`efectos.botar`) pasa por `dano_recibido` con
  `via="directo"` antes de mover cartas; el Botar pagado como coste no.

Verbo `suprimir_dano` (`via`, `vigencia`, `alcance`, `turnos`). El parámetro se
llama `vigencia` para no chocar con el `hasta` booleano de los verbos de
búsqueda.

**Cartas conectadas:** **#149** y **#218 completas** (ETB de supresión y
activada de descarte; destruir el Oro para suprimir todo el daño del turno y
desterrarlo del Cementerio para Barajar hasta tres). **#297** (dos turnos
globales + Barajar Aliados del Destierro; falta la parte de Desterrar por Fuerza
de atacantes) y **#109** (restricción «no recibes daño» + portador +3 e
Indesterrable; faltan coste, activada y la restricción del Castillo).

**Pruebas:** `tests/test_dano_supresion.py` (19), registrada en `run_all.py`.
`test_paso_d.py` 73/73 sin regenerar huellas, `test_dano` 52, `test_batalla` 47,
`test_historial_turno` 40, `test_ecl028` 63, `test_auditor` 80,
`test_costes` 235, `test_programas` 1736, `test_robustez_f1` 4/4, criterios
68/68, validador y `--self-test`, reimpresiones OK. Catálogo: **198 con entrada
/ 109 completas**.

## 7. Pendiente

- **`D.DANO` cerrada** (1A + 1B-1 + 1B-2 + 1C). Quedan abiertas solo las cartas
  parciales con cláusulas de otras piezas: #077/#223/#203/#247/#248/#267/#158/
  #205/#109/#297, cada una con su `pendiente` declarado.
- #086 Elías sigue **bloqueada**: su texto presupone un modelo de daño al bloqueador
  que el DAR no cuantifica (EIM-001, Q1(b), default no adoptado).
