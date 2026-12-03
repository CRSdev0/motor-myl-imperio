# Lote 116 de Dracula - Rey de los Loçolicos

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1039 | Rey de los Loçolicos | 4 | 18 |

Balance: **1 completa nueva**, **18 pruebas** y un **cambio de nucleo
acotado** en B1 y en la inmunidad de anulacion de la jugada.

## Cambio de nucleo

- `myl/engine/state.py`: `bonos_proximo_talisman` (bono de un solo uso),
  `expirar_bonos_proximo_talisman` y `consumir_bono_proximo_talisman`.
- `myl/engine/efectos.py`: verbo `bonificar_proximo_talisman`.
- `myl/engine/game.py`:
  - `bono_proximo_talisman_pendiente` (lectura pura);
  - ajuste B1 en `coste_efectivo` (suelo concurrente por el MENOR);
  - `"anular"` en las inmunidades del marco antes del pago (CP-042);
  - consumo del bono tras pagar el primer Talisman del turno.
- Por tocar `myl/engine/*`, B1 y anulacion se ejecuta **L4**.

## Implementacion

- **Cualquier Fase**: `momentos_jugar: ["cualquier_fase"]`.
- **Proximo Talisman**: -1 Oro (minimo 1) y no Anulable, un solo uso por
  turno y por jugador.
- **Robar y barajar**: `robar` 1 y dos `barajar` de Mano (propia y rival) con
  `quien_elige: "dueno"`.
- **Aliados oponentes -1**: continua ligada a la fuente en juego.
- Decisiones: `DRACULA_DECISIONES.md` (lote 116) y AMB-238…AMB-242.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_116
  Ran 18 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, anular,
modificadores_coste)
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_dracula_cobertura 6 OK
  test_anular            65 OK
  test_modificadores_coste  35 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 213 | parciales 1 | pendientes 26
  Clausulas: 459 | tests: 1328
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  437/437 suites | pared 343,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  438/438 suites | pared 1625,2 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`, B1 y anulacion. Avisos de tiempos por carga; en solitario: `partidas_forzadas` 4,8 s, `verificacion_fc274ea` 13,4 s, `paso_d` 20,2 s, `determinismo_hashseed` 103,3 s, `batalla` 49,7 s y `robustez_f1` 206,1 s.

## Estado del catalogo

- **213/240 completas**, **1 parcial** (#1206) y **26 pendientes**.
- 459 clausulas, 1328 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1039)
- `myl/engine/state.py`
- `myl/engine/efectos.py`
- `myl/engine/game.py`
- `tests/test_lote_dracula_116.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_116.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
