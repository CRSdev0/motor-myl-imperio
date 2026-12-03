# Lote 113 de Dracula - Balaur

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1003 | Balaur | 4 | 15 |

Balance: **1 completa nueva**, **15 pruebas** y un **cambio de nucleo
acotado** en los costes de habilidad. **#1022 Balaur** (texto identico) queda
para el lote 114 reutilizando el mismo JSON.

## Cambio de nucleo

- `myl/engine/filtros.py`: filtro `fuera_del_juego_o_coste_0` (fuera del
  juego o coste impreso 0).
- `myl/engine/modcoste.py`: `coste_adicional_continuo` acepta `aplica`
  (`jugar` por defecto, `habilidades` para #1003/#1022).
- `myl/engine/game.py`:
  - `_coste_adicional_temporal` suma el termino declarativo para
    `aplica != "jugar"`.
  - La ruta de pago de una activada SIN coste declarado cobra
    `_coste_adicional_temporal(..., "habilidades")` (antes solo se comprobaba
    al ofrecer).
- Por tocar `myl/engine/*` y costes se ejecuta **L4**.

## Implementacion

- **Oro al atacar, entrar o salir**: tres disparadores con
  `poner_en_oro_pagado` desde Mano o Cementerio.
- **Recargo por jugar cartas de coste 0**: `modificadores_coste` `aplica:
  "jugar"` contra los oponentes.
- **Recargo por habilidades de cartas fuera del juego o de coste 0**:
  `modificadores_coste` `aplica: "habilidades"` con el filtro nuevo.
- **Dano de combate al Destierro**: continua `solo_fuente`.
- Decisiones: `DRACULA_DECISIONES.md` (lote 113) y AMB-227…AMB-232.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_113
  Ran 15 tests ... OK

dirigidas (programas, catalogo, costes, oferta_recargos,
modificadores_coste, lotes 04/50/112, cobertura)
  test_lote_dracula_113  15 OK
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_lote_dracula_04   21 OK
  test_lote_dracula_50   7 OK
  test_lote_dracula_112  11 OK
  test_modificadores_coste  35 OK
  test_oferta_recargos    4 OK
  test_dracula_cobertura  6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 210 | parciales 1 | pendientes 29
  Clausulas: 452 | tests: 1278
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  434/434 suites | pared 348,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  435/435 suites | pared 1579,5 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y los costes de habilidad. Avisos de tiempos por carga; en solitario: `jugar_cartas` 20,5 s, `f1_control` 2,7 s, `partidas_forzadas` 4,5 s, `verificacion_fc274ea` 14,6 s, `paso_d` 22,3 s, `batalla` 51,0 s, `determinismo_hashseed` 104,9 s, `robustez_f1` 201,4 s y `auditor` 22,7 s.

Nota: la primera L3 fallo por un fixture de `test_dracula_terreno.py` que fijaba
#1003 como ?carta pendiente de ejemplo?; se sustituyo por una comprobacion
estructural (texto en las 240 y `completo_carta` booleano).

## Estado del catalogo

- **210/240 completas**, **1 parcial** (#1206) y **29 pendientes**.
- 452 clausulas, 1278 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1003)
- `myl/engine/filtros.py`
- `myl/engine/modcoste.py`
- `myl/engine/game.py`
- `tests/test_lote_dracula_113.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_113.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
