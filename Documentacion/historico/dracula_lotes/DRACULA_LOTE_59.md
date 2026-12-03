# Lote 59 de Drácula — Adivina Szgany

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1070 | Adivina Szgany | 2 estructurales (3 literales) | 11 |

Balance: **1 completa nueva**, **2 cláusulas estructurales** y **11 pruebas**
en `tests/test_lote_dracula_59.py`, con **un cambio de motor acotado**.

## Implementación

- **ETB:** `mostrar` del tope del Castillo con requisito de dos Tótems de
  distinto nombre. El modo `mano` pone ambos en la Mano; el modo `jugar` usa
  `buscar` con `de_mostradas` y juega uno con `reduccion_coste`
  `{cantidad: 1, minimo: 1}`, barajando el resto.
- **Elección real:** `buscar_castillo` ahora abre la elección común cuando el
  `mostrar` anterior dejó más cartas que `n`; antes auto-elegía las primeras.
  Cuando dejó `n` o menos se conserva el auto-consumo (#1226).
- **Guerra de Talismanes:** continua `permite_jugar` con
  `ventana: "guerra"` y `carta_tipo: "totem"`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_59
  Ran 11 tests ... OK

Dirigidas (lote 59, #1226, buscar/jugar y cobertura)
  Ran 169 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 150 completas | 0 parciales | 90 pendientes
  311 cláusulas | 659 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  61/61 suites | pared 1,8 s

python tests/run_all.py --perfil lote --jobs 6
  376/376 suites | pared 293,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  377/377 suites | suma 2958,0 s | pared 2113,7 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/efectos.py`. El aviso de tiempos
de `regresion` (+68 %) se midió mientras terminaba de apagarse una L4 anterior
interrumpida; repetida la L3 en solitario, `regresion` quedó en 178,2 s y la
pared total en 293,7 s, sin fallos.

