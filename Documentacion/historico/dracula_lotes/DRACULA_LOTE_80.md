# Lote 80 de Drácula — El Démeter

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1049 | El Démeter | 3 | 8 |

Balance: **1 completa nueva**, **3 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_80.py`, con **un estado temporal nuevo**.

## Implementación

- **ETB:** muestra del tope hasta un Aliado de coste 2 o menos y lo pone en la
  Mano.
- **Bloqueo forzado:** nuevo estado `debe_bloquear`; `_declarar_bloqueo` exige
  cubrir tantos atacantes legales como sea posible sin pedir más bloques que
  atacantes disponibles.
- **Continua:** en la Reserva, los ataques de tus Aliados no pueden
  cancelarse (`no_cancelar_ataque`).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_80
  Ran 8 tests ... OK

Dirigidas (80 y 79, terreno y cobertura)
  Ran 33 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 175 completas | 0 parciales | 65 pendientes
  370 cláusulas | 854 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  82/82 suites | pared 3,9 s

python tests/run_all.py --perfil lote --jobs 6
  397/397 suites | pared 315,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  398/398 suites | pared 1555,6 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/cards.py` y `game.py`. Avisos de
tiempos por carga; en solitario `partidas_forzadas` 4,6 s y `paso_d` 20,7 s,
en baseline o por debajo, sin regresi?n funcional.
