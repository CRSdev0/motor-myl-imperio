# Lote 47 de Drácula — Valerious

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1095 | Valerious | 2 | 8 |

Balance: **1 completa nueva**, **2 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_48.py`.

## Cambio de motor

- **Condición `fuente_pago_coste`** (`condiciones.py`): verdadera si la copia
  fuente pagó su coste este turno. Se apoya en el evento `coste_pagado` de esa
  copia (registrado antes de la entrada en juego) y descarta las jugadas
  gratuitas con `jugada_sin_coste_impreso`. Una entrada directa por efecto no
  genera `coste_pagado` y, por tanto, no cumple la condición.

## Carta

- **ETB:** si pagaste su coste, baraja todas las cartas oponentes en juego que
  no sean Oro (`barajar` con `controlador: "oponente"`, `filtro: "no_oro"` y
  `todas: true`).
- **Disparada de `jugada` rival:** opcional; coste Desterrar la propia carta
  (funciona desde la Mano y desde el juego, con `desde_zonas: ["Mano"]`); elige
  un Aliado oponente y le concede `debe_atacar` por el turno.
- Si no hay Aliado oponente legal, la disparada no se ofrece.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_48
  Ran 8 tests ... OK

Dirigidas (lote 48, condiciones declarativas, lote 45, terreno y cobertura)
  Ran 63 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 139 completas | 0 parciales | 101 pendientes
  292 cláusulas | 570 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  365/365 suites | pared 343,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  366/366 suites | pared 1462,3 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
