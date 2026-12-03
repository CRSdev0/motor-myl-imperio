# Lote 51 de Drácula — Ursitoare

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1191 | Ursitoare | 2 | 7 |

Balance: **1 completa nueva**, **2 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_52.py`.

## Cambio de motor

- **Ranuras con `coste_no_mayor_que`.** Una ranura de `objetivos_declaracion`
  puede exigir que su coste impreso sea **igual o menor** que el de otra ranura
  anterior. Se valida el campo, se filtra en `_candidatas_ranura_talisman` con
  las capturas previas, se revalida en `_validar_capturas_declaradas` y
  `_ranuras_satisfacibles` busca la asignación secuencialmente (igual que
  `objetivo_redirigido`). La declaración interactiva pasa las capturas a cada
  ranura.

## Carta

- **ETB opcional:** baraja un Aliado propio y una carta oponente de **igual o
  menor coste**; roba dos cartas; los jugadores barajan una carta de su mano.
- **Continua:** los Aliados oponentes pierden 1 de Fuerza.
- Si no hay carta oponente con coste legal, la habilidad no se ofrece; si se
  declina, no se mueve nada ni se roba.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_52
  Ran 7 tests ... OK

Dirigidas (lote 52, lote 51, talismanes, objetivos, costes, batalla,
terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 143 completas | 0 parciales | 97 pendientes
  299 cláusulas | 597 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  369/369 suites | pared 356,8 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  370/370 suites | pared 1502,2 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
