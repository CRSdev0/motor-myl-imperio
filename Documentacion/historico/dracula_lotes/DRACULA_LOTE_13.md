# Lote 13 de Drácula — Lucy Westenra y Plaga de Ratas

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1073 | Lucy Westenra | 2 | 3 |
| 1109 | Plaga de Ratas | 2 | 4 |

Balance del lote: **2 completas nuevas**, **4 cláusulas** y **7 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_14.py`.

## Decisiones

- **1073:** conversión a Aliado Sombra de Fuerza 0 sin habilidad y toma de
  control con la misma referencia; aura que quita Indesterrable.
- **1109:** búsqueda de la copia con `mismo_nombre`, destino `jugar` y sin
  pagar coste; activada con dos opciones (barajar o +1 permanente).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_14
  Ran 7 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  16/16 suites | pared 1,0 s

python tests/run_all.py --perfil lote --jobs 6
  331/331 suites | pared 332,5 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 74 completas | 1 parcial | 165 pendientes
  153 cláusulas | 248 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
