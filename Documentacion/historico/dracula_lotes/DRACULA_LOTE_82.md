# Lote 82 de Drácula — Legua Muerta

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1122 | Legua Muerta | 4 | 7 |

Balance: **1 completa nueva**, **4 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_82.py`, con **cambios de motor acotados**.

## Implementación

- **Coste:** nuevo filtro `oro_con_habilidad`; reducción de 1 Oro por cada Oro
  con habilidad, mínimo 1. `no_jugar_sin_coste` impide la vía gratuita sin
  bloquear la reducción impresa.
- **Barajar:** `barajar_todas` admite `de` (propio/rival); se barajan primero
  los Aliados rivales y luego los propios.
- **Botar:** por cada Aliado rival barajado, el rival Bota una carta, mediante
  `resultado_paso` sobre el registro rival.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_82
  Ran 7 tests ... OK

Dirigidas (82 y 81, terreno y cobertura)
  Ran 28 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 178 completas | 0 parciales | 62 pendientes
  373 cláusulas | 868 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  84/84 suites | pared 4,4 s

python tests/run_all.py --perfil lote --jobs 6
  399/399 suites | pared 315,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  400/400 suites | pared 1534,0 s (EXIT=0)
```

L4 obligatoria por los cambios en `filtros.py`, `efectos.py` y `game.py`.
Avisos de tiempos por carga; en solitario `partidas_forzadas` 4,6 s y
`paso_d` 20,7 s, en baseline o por debajo, sin regresi?n funcional.
