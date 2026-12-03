# Lote 11 de Drácula — reimpresiones con extensiones

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1132 | Compendium Maleficarum | 2 | 2 |
| 1139 | Flor de Lis | 2 | 2 |
| 1145 | Hem Hem Real | 2 | 2 |
| 1173 | Carro Egipcio | 2 | 3 |
| 1177 | Karakórum | 2 | 2 |
| 1178 | Xanadú | 2 | 2 |
| 1213 | Libro de Enoc | 4 | 5 |
| 1222 | Visión de Enoc | 2 | 2 |
| 1228 | Libro de Revelaciones | 3 | 3 |

Balance del lote: **9 completas nuevas**, **21 cláusulas** y **23 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_12.py`.

## Método

Se comparó el catálogo **fusionado** de AyD (base + `extensiones`) con Drácula.
Nueve cartas tienen el texto normalizado idéntico y ya están completas en AyD;
se copia su declaración fusionada completa y se prueba sobre
`myl_dracula.sqlite`. Varias habían quedado parciales en su entrada base y se
completaron después con extensiones (`#1173` daño al Destierro, `#1222`
disparada al ser Botada por daño, etc.).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_12
  Ran 23 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  14/14 suites | pared 1,2 s

python tests/run_all.py --perfil lote --jobs 6
  329/329 suites | pared 336,1 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 71 completas | 1 parcial | 168 pendientes
  146 cláusulas | 237 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
