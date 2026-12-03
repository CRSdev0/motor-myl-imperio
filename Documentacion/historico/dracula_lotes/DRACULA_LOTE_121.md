# Lote 121 de Dracula - Comer Insectos

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1075 | Comer Insectos | 4 | 12 |

Balance: **1 completa nueva**, **12 pruebas** y un **cambio de nucleo
localizado** en el receptor del daño.

## Cambio de nucleo

- `myl/engine/cards.py`: estado `dano_no_prevenible`.
- `myl/engine/filtros.py`: `con_habilidad` y `con_habilidad_coste_1_o_mas`.
- `myl/engine/game.py`:
  - `dano_no_prevenible_de` y `dano_recibido(..., exento=...)` con
    `_dano_suprimido`;
  - `_plan_dano_combate` marca las filas no prevenibles, ignora la prevención
    de ventana de esos Aliados y acumula `dano_exento`;
  - `_asignar_dano` pasa la porción exenta y limita historial/disparo de daño
    a los Aliados marcados cuando solo pasa esa porción.
- `myl/engine/efectos.py` (`botar`): pasa la porción exenta si la fuente tiene
  el estado.
- Por tocar `myl/engine/*` y daño se ejecuta **L4**.

## Implementacion

- **Exhumar** impreso.
- **Destruye hasta dos cartas con habilidad de coste 1 o más** que controles.
- **Tus Aliados ganan Fuerza permanente por cada destruida**.
- **Su daño no puede ser prevenido** (supresión, no reducción).
- Decisiones: `DRACULA_DECISIONES.md` (lote 121) y AMB-260…AMB-264.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_121
  Ran 12 tests ... OK

dirigidas (dano, dano_supresion, dano_modificadores, dano_destino,
combate_eventos, cartas_oleada3_dano, programas, catalogo, costes)
  test_dano              52 aserciones, 0 fallos
  test_dano_supresion    22 OK
  test_dano_modificadores 13 OK
  test_dano_destino      11 OK
  test_combate_eventos   29 OK
  test_cartas_oleada3_dano 34 OK
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos 10 OK
  test_costes            242 aserciones, 0 fallos

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 218 | parciales 1 | pendientes 21
  Clausulas: 476 | tests: 1399
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  442/442 suites | pared 364,8 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  443/443 suites | pared 1481,5 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y el da?o. Avisos de tiempos por carga; en solitario: `partidas_forzadas` 4,4 s y `verificacion_fc274ea` 13,3 s.

## Estado del catalogo

- **218/240 completas**, **1 parcial** (#1206) y **21 pendientes**.
- 476 clausulas, 1399 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1075)
- `myl/engine/cards.py`
- `myl/engine/filtros.py`
- `myl/engine/game.py`
- `myl/engine/efectos.py`
- `tests/test_lote_dracula_121.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_121.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
