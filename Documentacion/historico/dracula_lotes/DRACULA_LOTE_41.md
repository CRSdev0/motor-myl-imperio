# Lote 41 de Drácula — permisos de juego por continua

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1065 | Viajero Jonathan Harker | 2 | 4 |
| 1090 | Sir Peter Hawkins | 2 | 5 |

Balance: **2 completas nuevas**, **4 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_42.py`.

## Cambio de motor

- `Aura.permite_jugar`: continúa que concede ventanas extra para jugar cartas
  de un tipo desde la Mano. Cada entrada es `{tipo, ventana}`; el tipo de carta
  se declara en `carta_tipo` para no colisionar con `tipo: permite_jugar`.
- `Game._momentos_jugar_de` suma esas ventanas a las del texto de la carta, y
  `_acciones_jugar` las tiene en cuenta en Bloqueo y en Guerra.

## Cartas

- **#1065 Viajero Jonathan Harker:** Furia; en tu Vigilia, una vez por turno,
  juega un Arma de la mano reduciendo su coste en un Oro (mínimo 0); al
  comienzo del Bloqueo permite jugar Aliados.
- **#1090 Sir Peter Hawkins:** Furia; al entrar, roba dos y descarta una o
  busca un Arma del Castillo a la mano; permite jugar Armas en Guerra de
  Talismanes.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_42
  Ran 9 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 127 completas | 0 parciales | 113 pendientes
  264 cláusulas | 484 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  44/44 suites | pared 2,6 s

python tests/run_all.py --perfil lote --jobs 6
  359/359 suites | pared 359,0 s (EXIT=0)
```

**L4 obligatoria por cambios en `myl/engine/*`.** Resultado final: **360/360
suites**, EXIT=0, pared **1468,3 s** (suma 2363,9 s).
