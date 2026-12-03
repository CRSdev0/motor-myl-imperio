# Lote 15 de Drácula — Daga Bebedora y parciales exactos

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Estado | Cláusulas | Pruebas |
|---:|---|---|---:|---:|
| 1219 | Daga Bebedora | completa | 2 | 3 |
| 1120 | Efigie | **parcial** | 1 | 2 |
| 1116 | Monjas de Budapest | **parcial** | 1 | 2 |
| 1226 | Fortaleza Hoshi | **parcial** | 1 | 2 |

Balance del lote: **1 completa nueva**, **3 parciales exactos**, **5 cláusulas**
y **9 pruebas** `test_cNNNN_*` (`test_lote_dracula_16.py` y `_17.py`).

## Pendientes exactos

- **1120:** la copia usa `de: "rival"` + filtro de coste, pero no queda atada
  por referencia al Aliado desterrado; con varios rivales elegibles podría
  copiar de otro. `copiar_habilidad` no acepta refs en `de`.
- **1116:** falta el ETB de jugar dos Tótems del Cementerio con suma de costes
  ≤3; `buscar` no admite esa restricción.
- **1226:** falta el ETB de mostrar dos Tótems de distinto nombre y jugarlos;
  `mostrar` no admite `distinto: nombre` ni destino de jugada.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_16 tests.test_lote_dracula_17
  9 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  19/19 suites | pared 1,1 s

python tests/run_all.py --perfil lote --jobs 6
  334/334 suites | pared 305,7 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 76 completas | 4 parciales | 160 pendientes
  160 cláusulas | 261 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
