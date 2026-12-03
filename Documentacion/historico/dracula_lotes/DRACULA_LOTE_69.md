# Lote 69 de Drácula — Cráneos Vivos

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1235 | Cráneos Vivos | 2 | 7 |

Balance: **1 completa nueva**, **2 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_69.py`, con **un cambio de motor acotado**.

## Implementación

- **ETB:** el controlador elige Castillo propio o rival; `mostrar` revela hasta
  dos cartas de **distinto tipo** (nuevo `distinto: "tipo"`), las Destierra en
  el Destierro de su dueño y baraja el resto.
- **Activada:** coste `pagar` la propia carta (`fuente: true`); después
  `convertir` la fuente a Oro sin habilidad. La carta queda en el Oro Pagado y
  pierde sus habilidades.
- **Botar:** cantidad `conteo_distintos` con `por: "tipo"`, `zona:
  "destierro"` y `a: "ambos"`, por lo que cuenta los dos Destierros.

## #1012 Locura de Renfield

Queda **pendiente** con bloqueo preciso: «Mirar tres cartas ... mano o
Destierro» exige ampliar `mirar` con destino Destierro y reparto libre por
carta; además falta fijar si «su último turno» incluye el turno rival en curso.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_69
  Ran 7 tests ... OK

Dirigidas (lotes 69 y 68, terreno y cobertura)
  Ran 29 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 163 completas | 0 parciales | 77 pendientes
  341 cláusulas | 756 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  71/71 suites | pared 3,5 s

python tests/run_all.py --perfil lote --jobs 6
  386/386 suites | pared 355,3 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  387/387 suites | pared 1557,9 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/efectos.py`. Avisos de tiempos en
`partidas_forzadas` y `paso_d`; `partidas_forzadas` en solitario 4,5 s
(baseline 5,2 s), sin regresion funcional.
