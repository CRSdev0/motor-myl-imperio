# Lote 12 de Drácula — Hacha de Seth

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1175 | Hacha de Seth | 3 | 4 |

El texto de Drácula contiene la errata «en el mano» frente a «en la mano» de
AyD #0188. Por lo demás es idéntica; se copia la declaración completa de AyD y
se prueba sobre la base de Drácula.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_13
  Ran 4 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  15/15 suites | pared 1,0 s

python tests/run_all.py --perfil lote --jobs 6
  330/330 suites | pared 333,1 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 72 completas | 1 parcial | 167 pendientes
  149 cláusulas | 241 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
