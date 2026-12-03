# Lote 67 de Drácula — White Worm

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1037 | White Worm | 2 | 9 |

Balance: **1 completa nueva**, **2 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_67.py`, con **un cambio de motor acotado**.

## Interpretaciones

Dictamen del especialista, registrado como criterio interpretativo:

- «Una carta que no sea Oro» = cualquier carta **en juego** de cualquier
  jugador; el destino «tu Oro Pagado» implica ganar su control.
- El coste se mide **antes** de convertir.
- Las dos habilidades tienen **contadores separados**.
- El segundo efecto reparte un único presupuesto 0-3 entre Barajar y/o
  Destierro de los dos Cementerios; Roba una aunque se elijan cero.

## Implementación

- **Primera activada:** objetivo `de: "cualquiera"` con filtro `no_oro`;
  `convertir` a Oro sin habilidad, `zona: "oro_pagado"`,
  `control_si_hasta: 1`. La condición de coste 3+ se mide con
  `registro_pasos` + `resultado_paso` `medida: "coste_impreso"` (coste impreso
  antes de convertir; decisión conservadora documentada). Si se cumple,
  `barajar` un Oro propio.
- **Segunda activada:** `repartir` n=3 sobre Cementerios con verbos Barajar y
  Desterrar, después `robar 1`.
- **Motor:** se añade `medida: "coste_impreso"` a `resultado_paso` y a la
  cantidad dinámica, porque tras convertir la carta ya es Oro y su coste
  efectivo es `None`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_67
  Ran 9 tests ... OK

Dirigidas (lotes 67 y 66, terreno y cobertura)
  Ran 32 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 161 completas | 0 parciales | 79 pendientes
  338 cláusulas | 741 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  68/68 suites | pared 3,2 s

python tests/run_all.py --perfil lote --jobs 6
  383/383 suites | pared 340,7 s (EXIT=0)
  (avisos de tiempos en `partidas_forzadas` +45 % y `fuzz` +17 %)

python tests/run_all.py --perfil completo --jobs 10
  384/384 suites | pared 1526,8 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y
`myl/engine/condiciones.py`. Los avisos de tiempos del perfil completo
(`partidas_forzadas` +46 %, `paso_d` +21 %, `robustez_f1` +17 %) se
revisaron: `partidas_forzadas` en solitario vuelve a 4,6 s; no hay regresi?n
funcional.
