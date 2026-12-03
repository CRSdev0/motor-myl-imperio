# Lote 7 de Drácula — protección, conversión y silencio

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1181 | Dhampir Feroce | 3 | 4 |
| 1084 | Cementerio de Kingstead | 2 | 3 |
| 1220 | Pnyx | 2 | 3 |
| 1110 | Patrulla Nocturna | 2 | 3 |

Balance del lote: **4 completas nuevas**, **9 cláusulas** y **13 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_08.py`.

## Decisiones

- **1181:** «hasta dos Aliados» sin calificador = `de: "cualquiera"`,
  `n: 2, minimo: 0`; protección `inmune_oponentes` por el turno.
- **1084:** conversión a `mismo_tipo` sin habilidad hasta el próximo turno;
  el disparo de comienzo de turno paga «Destruir esta carta» y Bota tres.
- **1220:** dos ranuras opcionales, una en juego y otra en Cementerio o
  Destierro, silenciadas hasta el próximo turno.
- **1110:** «Arma adicional» = continua `capacidad_armas: 2`, más +1 de Fuerza.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_08
  Ran 13 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  10/10 suites | pared 1,0 s

python tests/run_all.py --perfil lote --jobs 6
  325/325 suites | pared 323,2 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 53 completas | 1 parcial | 186 pendientes
  103 cláusulas | 180 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
