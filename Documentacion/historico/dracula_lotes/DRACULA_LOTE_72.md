# Lote 72 de Drácula — Reina Ana

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1061 | Reina Ana | 5 | 8 |

Balance: **1 completa nueva**, **5 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_72.py`, con **cambios de motor acotados**.

## Implementación

- **Barajada desde la Mano:** disparo `movida` (`de: Mano`, `causa: barajada`)
  que juega una copia del Castillo con filtro `copia_de_reina_ana` y
  `reduccion_coste: {cantidad: 1, minimo: 0}` (CP-097, precedente Arakiel).
- **Entrada y salida:** roba una carta el controlador; cada jugador baraja una
  carta de su Mano (el rival la elige con `quien_elige: "dueno"`); un Aliado
  elegido no hace daño de combate ese turno.
- **Continua:** los Aliados oponentes pierden 1 de Fuerza.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_72
  Ran 8 tests ... OK

Dirigidas (lotes 72 y 71, terreno y cobertura)
  Ran 31 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 166 completas | 0 parciales | 74 pendientes
  348 cláusulas | 779 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  74/74 suites | pared 2,5 s

python tests/run_all.py --perfil lote --jobs 6
  389/389 suites | pared 350,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  390/390 suites | pared 1579,2 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/filtros.py`. Avisos de tiempos por
carga; en solitario `jugar_cartas` 17,0 s, `fuzz` 18,7 s, `robustez_f1`
98,4 s, `batalla` 48,3 s y `partidas_forzadas` 5,0 s, en baseline o por debajo,
sin regresi?n funcional.
