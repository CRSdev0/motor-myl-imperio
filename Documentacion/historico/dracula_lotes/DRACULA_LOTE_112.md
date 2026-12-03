# Lote 112 de Dracula - Vínculo de Sangre

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1031 | Vínculo de Sangre | 5 | 11 |

Balance: **1 completa nueva**, **11 pruebas** y un **cambio de nucleo
aditivo** en los recargos por afectar.

## Cambio de nucleo

- `myl/engine/game.py`:
  - `_recargos_afectar_vigentes` emite el recargo de un PAR
    (`objetivo_uids`) solo mientras las dos cartas sigan en juego.
  - `recargo_por_afectar` y `recargo_afectar_max` aceptan el par, sin cambiar
    las rutas de #037 (temporal), #183 (continua con filtro) y #1123
    (continua de portador).
  - `conceder_recargo_afectar_pareja` valida y registra el par.
  - Purga del par al cierre del turno solo si se rompe; si sigue completo,
    perdura.
- `myl/engine/efectos.py`: verbo `recargo_afectar_pareja` (dispatcher,
  inmunidad, tabla `EFECTOS`) y alta en `VERBOS_CON_REF_OBJETIVO`.
- Por tocar `myl/engine/*` y los recargos de coste se ejecuta **L4**.

## Implementacion

- **Destierro al jugarse**: `destino_final: "destierro"`.
- **Dos cartas propias no-Oro**: ranura de Paso A obligatoria (`n: 2`,
  `minimo: 2`, `filtro: "no_oro"`).
- **Recargo del par**: +1 Oro al oponente, una vez por jugada/activacion que
  declare como objetivo a cualquiera de las dos, mientras ambas sigan en
  juego. Modelo AMB-078.
- **Baraja hasta tres de los Cementerios y Roba dos**: data-only.
- Decisiones: `DRACULA_DECISIONES.md` (lote 112) y AMB-221…AMB-226.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_112
  Ran 11 tests ... OK

dirigidas (programas, catalogo, costes, lotes 04/50, elecciones, cobertura)
  test_lote_dracula_112  11 OK
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_lote_dracula_04   21 OK
  test_lote_dracula_50   7 OK
  test_elecciones        53 aserciones, 0 fallos
  test_dracula_cobertura 6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 209 | parciales 1 | pendientes 30
  Clausulas: 448 | tests: 1263
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  433/433 suites | pared 336,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  434/434 suites | pared 1570,5 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y los recargos de coste. Sin avisos de
tiempos en esta ejecucion.

## Estado del catalogo

- **209/240 completas**, **1 parcial** (#1206) y **30 pendientes**.
- 448 clausulas, 1263 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1031)
- `myl/engine/game.py`
- `myl/engine/efectos.py`
- `tests/test_lote_dracula_112.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_112.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
