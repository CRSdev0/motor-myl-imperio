# Lote 92 de Drácula — Transformación de Lucy

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1016 | Transformación de Lucy | 3 | 6 |

Balance: **1 completa nueva**, **3 cláusulas** y **6 pruebas** en
`tests/test_lote_dracula_92.py`, con **cambios de motor acotados**.

## Implementación

- Al jugarlo se Destierra; dos modos.
- **Control:** gana el control de un Aliado/Tótem propio controlado por el
  rival y descarta tantas cartas como su coste (`descartar` con cantidad
  `coste_carta` por referencia, antes del control).
- **Fuerza:** un Aliado gana +2 permanente e Indesterrable al final del turno
  (`retardar` a la Fase Final, con guarda de que siga en juego).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_92
  Ran 6 tests ... OK

python -B -m unittest tests.test_costes
  242 aserciones, 0 fallos
```

```text
python tests/run_all.py --perfil lote --jobs 6
  409/409 suites | pared 356,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  410/410 suites | pared 1647,3 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/game.py` y `myl/engine/efectos.py`.
Avisos de tiempos por carga; en solitario todas las suites avisadas quedan en
baseline o por debajo (detalle: `batalla` 52,5 s, `f3_cierre` 63,0 s,
`fuzz` 81,0 s, `jugar_cartas` 16,9 s, `mostrar_auditoria` 28,0 s,
`determinismo_hashseed` 112,0 s y `robustez_f1` 225,2 s, +9 % dentro del
umbral).
