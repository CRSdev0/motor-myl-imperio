# Lote 88 de Drácula — Hijos de la Noche

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1029 | Hijos de la Noche | 1 | 9 |

Balance: **1 completa nueva**, **1 cláusula** (Talismán) y **9 pruebas** en
`tests/test_lote_dracula_88.py`, con **cambios de motor acotados**.

## Implementación

- Una sola búsqueda (`n: 5`, `hasta`, `distinto_tipo_entre_ellas`) del Castillo
  rival al Destierro, con registro de pasos y condición «tres o menos».
- **Motor:** `poner_en_oro_pagado` acepta `carta: {"paso": clave, ...}` (misma
  excepción que `perder_habilidad`) y `desde` admite `destierro`/`destierro_rival`,
  de modo que el Oro del bonus es exactamente el recién Desterrado.
- Bonus en tres modos de declaración (`solo_buscar`, `oro_y_robar`, `jugar`)
  porque CP-081 no admite `elegir_entre` en Talismanes.
- **Dudas registradas:** precompromiso del bonus, robo de 2 sin Oro movido y
  riesgo residual de contaminación del registro por observadores de búsqueda.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_88
  Ran 9 tests ... OK

Dirigidas (88, 87, cobertura y terreno)
  Ran 32 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 185 completas | 0 parciales | 55 pendientes
  393 cláusulas | 936 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil lote --jobs 6
  405/405 suites | pared 344,4 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  406/406 suites | pared 1570,2 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y `myl/engine/game.py`.
Avisos de tiempos por carga; en solitario `partidas_forzadas` 4,4 s, `paso_d`
20,7 s, `batalla` 47,7 s y `robustez_f1` 219,8 s (baseline 207,0 s, +6 %, dentro
del umbral).
