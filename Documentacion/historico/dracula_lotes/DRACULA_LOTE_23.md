# Lote 23 de Drácula — Revólver Webley

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1047 | Revólver Webley | 3 | 7 |

Balance: **1 completa nueva**, **3 cláusulas** y **7 pruebas**
`test_c1047_*` en `tests/test_lote_dracula_24.py`.

## Implementación

- Continua `ambito: "portador"`: +2 de Fuerza y Furia.
- ETB: `jugar` opcional desde Mano o Cementerio con
  `reduccion_coste {"cantidad": 1, "minimo": 0}`.
- Después del verbo opcional, `conceder_estado` con `inmune_oponentes` y
  `duracion: "proximo_turno"` sobre `{"ref": "portador"}`. La protección se
  aplica aunque no se juegue ninguna carta: el «puedes» recae sobre la jugada.

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_24
  Ran 7 tests ... OK

python -B -m unittest tests.test_lote_dracula_24 tests.test_dracula_terreno tests.test_dracula_cobertura tests.test_catalogo_fragmentos tests.test_programas
  Ran 31 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  26/26 suites | pared 1,2 s

python tests/run_all.py --perfil lote --jobs 6
  341/341 suites | pared 326,0 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 88 completas | 2 parciales | 150 pendientes
  177 cláusulas | 309 tests | 0 completas sin test por cláusula
  0 textos divergentes
  Manifiesto al día.
```

Sin cambios de motor: **L4 no aplica**. L3 y `--perfil nuevo` verdes.
