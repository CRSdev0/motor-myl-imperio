# Lote 74 de Drácula — Paladín Harker

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1002 | Paladín Harker | 4 | 9 |
| 1021 | Paladín Harker (reimpresión) | 4 | 3 |

Balance: **2 completas nuevas**, **4 cláusulas** y **13 pruebas** en
`tests/test_lote_dracula_74.py`, con **un cambio de motor acotado**.

## Implementación

- **Nombrar:** `por_cada` sobre un `conteo` de Armas propias con `tope: 3`;
  cada iteración ejecuta `nombrar` con `prohibe_jugar` y
  `duracion: "proximo_turno_propio"`.
- **Activada:** genera un Oro restringido a Armas y Destierra hasta una carta
  de coste 3 o menos en juego (`a: "ambos"`).
- **#1021:** reimpresión con texto idéntico; comparte programa y pruebas
  propias `test_c1021_*`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_74
  Ran 13 tests ... OK

Dirigidas (lotes 74 y 73, terreno y cobertura)
  Ran 34 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 169 completas | 0 parciales | 71 pendientes
  357 cláusulas | 799 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  76/76 suites | pared 3,6 s

python tests/run_all.py --perfil lote --jobs 6
  391/391 suites | pared 344,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  392/392 suites | pared 1558,8 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py`, `game.py` y
`state.py`. Avisos de tiempos por carga; en solitario `partidas_forzadas`
4,5 s y `auditor` 23,1 s, en baseline o por debajo, sin regresi?n funcional.
