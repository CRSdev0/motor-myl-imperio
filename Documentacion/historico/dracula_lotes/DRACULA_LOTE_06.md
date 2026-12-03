# Lote 6 de Drácula — descartes, barajados y destierros

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Estado | Cláusulas | Pruebas |
|---:|---|---|---:|---:|
| 1058 | Vôlve Negre | completa | 2 | 3 |
| 1096 | Poeta del Upir | completa | 2 | 4 |
| 1082 | Rifle Winchester | completa | 4 | 5 |
| 1188 | Bayou St. John | completa | 3 | 4 |
| 1121 | Gusano Vampiro | **parcial** | 1 | 3 |

Balance del lote: **4 completas nuevas**, **1 parcial**, **9 cláusulas** y **16
pruebas** `test_cNNNN_*` en `tests/test_lote_dracula_07.py`.

## Decisiones

- **1082:** la base lista `Indestructible` en `palabras_clave` pero no en el
  campo `habilidad`; se declara una continua `solo_fuente` con la keyword.
- **1096:** `subir` tiene alcance por defecto `rival`; la activada declara
  `a: "propio"` para el Cementerio propio.
- **1107:** «Oro, Arma o Tótem» = filtro registrado `no_aliado_ni_talisman`.
- **1121:** el Talismán funciona con modos tope/fondo; la continua desde el
  Cementerio se deja **fuera** porque el filtro `con_furia` reentra en
  `keywords_con_auras` y produce `RecursionError`. `completo_carta: false`.
- **1188:** «hasta dos Aliados» = ranura `n: 2, minimo: 0`; las dos opciones de
  coste (Descartar / Destruir) son opciones de la activada.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_07
  Ran 28 tests ... OK

python -B -m unittest tests.test_lote_dracula_01 ... _07
  Ran 167 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  9/9 suites | pared 0,9 s

python tests/run_all.py --perfil lote --jobs 6
  324/324 suites | pared 330,6 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 49 completas | 1 parcial | 190 pendientes
  94 cláusulas | 167 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
