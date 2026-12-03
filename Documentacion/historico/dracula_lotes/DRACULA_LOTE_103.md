# Lote 103 de Dracula - Zagovornik

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1193 | Zagovornik | 3 | 20 (+8 de nucleo) |

Balance: **1 completa nueva**, **28 pruebas** y un **cambio de nucleo
acotado** en el coste B1.

## Cambio de nucleo

- `myl/engine/cards.py`: `EFECTO_REDUCCION_JUGAR` y lector puro
  `reduccion_coste_jugar(inst)` (suma de `n` y el menor `minimo`).
- `myl/engine/efectos.py`:
  - verbo `reducir_coste_jugar` (valida `n`, `minimo`, `duracion`; resuelve
    UID, `"fuente"` o `{"paso": ...}`; instala el efecto en la copia);
  - `conceder_keyword` acepta `carta: {"paso": ...}` con
    `_carta_de_referencia` (mismo patron que `perder_habilidad`);
  - alta en `EFECTOS` y `VERBOS_CON_REF_OBJETIVO`, rama en
    `_aplicar_paso_con_objetivo`.
- `myl/engine/game.py`: `coste_efectivo` fusiona la reduccion de la copia con
  la reduccion de la jugada y el MENOR de los minimos (CP-088);
  `_VERBOS_REF_HABILIDAD`, la tabla inline de Talismanes y la lista de
  `carta: {"paso": ...}` admiten los dos verbos.
- Por tocar `myl/engine/*` y `coste_efectivo` se ejecuta **L4**.

## Implementacion de la carta

- Activada una vez por turno (Vigilia propia + Guerra): busca un Talisman en
  el Castillo propio, lo pone en el Cementerio, le concede Exhumar por el
  turno y una reduccion de 1 Oro con minimo 1 por el turno.
- Continua: los Aliados oponentes pierden 2 de Fuerza mientras esta en juego.
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 103) y AMB-211.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_103 tests.test_reduccion_coste_carta
  Ran 28 tests ... OK

dirigidas (103, nucleo, costes, programas, catalogo, cobertura y terreno)
  Ran 52 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 199 | parciales 1 | pendientes 40
  Clausulas: 427 | tests: 1142
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  104/104 suites | pared 5,6 s

python tests/run_all.py --perfil lote --jobs 6
  423/423 suites | pared 361,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  424/424 suites | pared 1571,1 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y `coste_efectivo`. Avisos de tiempos
por carga; en solitario `partidas_forzadas` 4,3 s, `verificacion_fc274ea`
13,0 s y `jugar_cartas` 18,8 s.
