# Lote 91 de Drácula — Aniquilar a la Bestia

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1045 | Aniquilar a la Bestia | 3 | 11 |

Balance: **1 completa nueva**, **3 cláusulas** y **11 pruebas** en
`tests/test_lote_dracula_91.py`, con **cambios de motor acotados**.

## Implementación

- Hasta tres cartas de coste total ≤4 pierden su habilidad y son Destruidas
  (el orden alcanza a las Indestructibles impresas).
- En el Cementerio, los Aliados de ambos jugadores pierden 1 de Fuerza.
- **Motor:** soporte de `escape` en restricciones `ser_desterrado`: el
  destierro se permite si el actor puede pagar y `desterrar_varias` baraja la
  carta de su Mano antes de mover (elección determinista, AMB-183).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_91
  Ran 11 tests ... OK

python -B -m unittest tests.test_costes
  242 aserciones, 0 fallos
```

```text
python tests/run_all.py --perfil lote --jobs 6
  408/408 suites | pared 330,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  409/409 suites | pared 1543,9 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/game.py` y
`myl/engine/continuas.py`. Avisos de tiempos por carga; en solitario
`partidas_forzadas` 4,5 s y `paso_d` 21,1 s, en baseline o por debajo.
