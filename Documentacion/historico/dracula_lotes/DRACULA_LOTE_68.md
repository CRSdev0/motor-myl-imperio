# Lote 68 de Drácula — Sombra Etérea

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1046 | Sombra Etérea | 3 | 8 |

Balance: **1 completa nueva**, **3 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_68.py`, con **cambios de motor acotados**.

## Implementación

- **Jugable al comienzo de cualquier Fase:** `momentos_jugar:
  ["cualquier_fase"]`.
- **Nombrar y bloquear habilidades activadas:** `nombrar` admite
  `prohibe_activar`; registra una regla global temporal por **nombre efectivo**
  en `GameState.activaciones_prohibidas_por_nombre`, con `hasta_turno` y
  alcance a ambos jugadores. Solo se consulta en `_evaluar_activacion`, así que
  no bloquea disparadas ni continuas.
- **Mismo tipo que la carta nombrada:** nuevo filtro de `mostrar`
  `tipo_nombrado`. Lee el nombre de la resolución, exige que tenga un único
  tipo en la base y falla cerrado si no hay nombre o hay reimpresiones de tipos
  distintos.

## Nota de proceso

`tests/test_lote_dracula_67.py` no había quedado registrado en `run_all.py`.
Se añade en este lote junto con el 68; la L4 de cierre cubre ambos.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_68
  Ran 8 tests ... OK

Dirigidas (lotes 68, 67 y 66, terreno y cobertura)
  Ran 40 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 162 completas | 0 parciales | 78 pendientes
  339 cláusulas | 749 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  70/70 suites | pared 3,9 s

python tests/run_all.py --perfil lote --jobs 6
  385/385 suites | pared 339,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  386/386 suites | pared 1573,5 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/state.py`, `game.py` y
`efectos.py`. Los avisos de tiempos del perfil completo se revisaron en
solitario: `partidas_forzadas` 5,1 s (baseline 5,2 s) y `f3_cierre` 78,8 s
(baseline 99,6 s); no hay regresion funcional.
