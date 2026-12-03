# Lote 17 de Drácula — umbrales de Fuerza

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1157 | Dragón Nival | 1 | 3 |
| 1160 | Flecha Ácida | 1 | 3 |
| 1118 | Murciélagos del Caos | 1 | 3 |

Balance del lote: **3 completas nuevas**, **3 cláusulas** y **9 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_18.py`.

## Cambio de motor

Se registraron los filtros de umbral de Fuerza sobre Aliados:
`aliado_fuerza_1_o_menos`, `aliado_fuerza_2_o_menos`,
`aliado_fuerza_3_o_menos`, `aliado_fuerza_4_o_menos`,
`aliado_fuerza_3_o_mas` y `aliado_fuerza_4_o_mas`. Leen la Fuerza efectiva y
exigen tipo Aliado; sin instancia/partida fallan cerrado. No cambian el
comportamiento de filtros existentes.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_18
  Ran 9 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  336/336 suites | suma 2146,6 s | pared 1342,9 s | EXIT=0
  (regresión, robustez, fuzz y determinismo verdes)

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 80 completas | 3 parciales | 157 pendientes
  163 cláusulas | 270 tests | 0 completas sin test por cláusula
```

**L4 obligatoria ejecutada por tocar `myl/engine/*`.** Sin regresiones ni tests
retirados.
