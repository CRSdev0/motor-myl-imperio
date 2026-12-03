# Lote 32 de Drácula — Martillo Sacro

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1103 | Martillo Sacro | 3 | 6 |

Balance: **1 completa nueva**, **3 cláusulas** y **6 pruebas**
`test_c1103_*` en `tests/test_lote_dracula_33.py`.

## Decisión

- El ETB/activada con «si tiene Exhumar, en vez de eso…» se modela como **dos
  activadas** con el mismo `grupo_limite` («martillo_vigilia»): una declara
  solo Aliados de coste ≤ 2 con Exhumar y los Destierra; la otra solo sin
  Exhumar y los Destruye. Ambas son una vez por turno y comparten el límite.
  Se evita así una referencia de objetivo dentro de un constructor `si`, que el
  validador de activadas rechaza.
- Nuevos filtros `aliado_coste_2_o_menos_con_exhumar` y
  `aliado_coste_2_o_menos_sin_exhumar`.
- Continua `ambito: "portador"`: +1 Fuerza e Indestructible.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_33
  Ran 6 tests ... OK

python -B -m unittest tests.test_lote_dracula_33 tests.test_filtros tests.test_continuas tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 20 tests ... OK
  (248 aserciones de filtros, 0 fallos)

python tests/run_all.py --perfil completo --jobs 10
  351/351 suites | suma 2533,6 s | pared 1534,3 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 97 completas | 0 parciales | 143 pendientes
  199 cláusulas | 363 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambio en `myl/engine/filtros.py`.** Sin fallos; hay
avisos de tiempos en varias suites largas (batalla, paso_d, f3_cierre, fuzz),
sin errores funcionales.
