# Lote 34 de Drácula — Falso Infante y palabras clave de la base

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1117 | Falso Infante | 3 | 5 |

Balance: **1 completa nueva**, **3 cláusulas** y **5 pruebas**
`test_c1117_*` en `tests/test_lote_dracula_35.py`.

## Cambio de motor (`myl/engine/cards.py`)

- Las palabras clave declaradas en la columna `palabras_clave` de la base se
  suman al bitmask `texto_flags`. La base a veces no las repite al inicio de
  `habilidad` (Exhumar en #1117; Furia en #1050/#1179). Sin la fusión, esas
  cartas perdían keywords que la propia base declara de forma estructurada.
- El cambio es global para cualquier edición, pero en Ángeles y Demonios las
  columnas ya coincidían con el texto; no se observaron regresiones.

## Programa

- `coste_propio`: reducir 1 por cada carta con Exhumar que controles
  (`controladas_filtro` + `con_exhumar`), mínimo 1.
- Disparada `fase_final` con `turno: "propio"`:
  - elige Castillo propio o rival y Destierra la carta del fondo;
  - después `desterrar` hasta 1 carta de los Cementerios (`a: "ambos"`).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_35
  Ran 5 tests ... OK

python -B -m unittest discover -s tests -p "test_lote_dracula_*.py"
  Ran 372 tests ... OK

python -B -m unittest tests.test_paso_d.Equivalencia tests.test_filtros tests.test_continuas tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 20 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  353/353 suites | suma 2197,6 s | pared 1370,6 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 99 completas | 0 parciales | 141 pendientes
  203 cláusulas | 372 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambio en `myl/engine/cards.py`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.

La primera L4 no incluia `test_lote_dracula_35` por faltar su registro en
`run_all.py`; registrado y repetida: 353/353 suites.
