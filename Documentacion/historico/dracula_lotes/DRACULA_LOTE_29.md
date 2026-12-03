# Lote 29 de Drácula — Cáliz de Sangre

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1019 | Cáliz de Sangre | 2 | 6 |

Balance: **1 completa nueva**, **2 cláusulas** y **6 pruebas**
`test_c1019_*` en `tests/test_lote_dracula_30.py`.

## Cambios de motor

- `myl/engine/efectos.py`: nuevo verbo `poner_en_reserva`, que mueve Oro(s) de
  la Mano a la Reserva del jugador. Acepta `n`, `hasta`, `seleccion`, `carta` y
  `filtro`; no consume la cuota de la acción de turno ni dispara ETB.
- `myl/engine/costes.py`: el coste `barajar` admite `zona: "reserva_oro"`.
  `_candidatas_barajar` y el pago usan la zona declarada; el caso Mano se
  mantiene intacto.

## Programa

- Vigilia, una vez por turno: coste Barajar 1 Oro de la Reserva; después
  `poner_en_reserva` 1 desde la Mano.
- Fase Final: `elegir_entre` barajar hasta 2 del Cementerio propio, desterrar 1
  del propio o desterrar 1 del rival. El tercer modo elige el Cementerio de
  Destierro, porque el texto dice «un Cementerio» sin posesivo.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_30
  Ran 6 tests ... OK

python -B -m unittest tests.test_lote_dracula_30 tests.test_costes tests.test_barajar_destierro tests.test_barajar_en_juego tests.test_robar_botar_barajar tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 20 tests ... OK
  (242 aserciones de costes, 0 fallos)

python tests/run_all.py --perfil completo --jobs 10
  348/348 suites | suma 2149,6 s | pared 1334,8 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 94 completas | 0 parciales | 146 pendientes
  190 cláusulas | 347 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambios en `myl/engine/*`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
