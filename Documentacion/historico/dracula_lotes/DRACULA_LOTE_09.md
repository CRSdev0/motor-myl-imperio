# Lote 9 de Drácula — aura de raza y búsqueda de Dracu

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1152 | Duque Godofredo | 1 | 3 |
| 1190 | Dracu | 2 | 4 |

Balance del lote: **2 completas nuevas**, **3 cláusulas** y **7 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_10.py`.

## Decisiones

- **1152:** aura `aliados_propios` con `filtro: {raza: "caballero"}` y +1;
  incluye al propio Duque.
- **1190:** ETB con modos Oro / Aliado (`otro_aliado` excluye Dracu y sus
  copias); el daño de combate al Destierro se declara como continua
  `dano_combate` con `destino: "destierro"`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_10
  Ran 7 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  12/12 suites | pared 1,0 s

python tests/run_all.py --perfil lote --jobs 6
  327/327 suites | pared 314,0 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 59 completas | 1 parcial | 180 pendientes
  120 cláusulas | 203 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
