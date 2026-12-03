# Lote 14 de Drácula — La Catrina

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1198 | La Catrina | 2 | 4 |

## Decisión

`barajar` con `todas: true`, alcance oponente y filtro `no_oro`; después
`desterrar` con cantidad dinámica (conteo de Oros rivales) desde el tope del
Castillo rival; continua `cartas_oponentes` en Cementerio y Destierro con
efecto `silencia`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_15
  Ran 4 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  17/17 suites | pared 1,1 s

python tests/run_all.py --perfil lote --jobs 6
  332/332 suites | pared 313,5 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 75 completas | 1 parcial | 164 pendientes
  155 cláusulas | 252 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
