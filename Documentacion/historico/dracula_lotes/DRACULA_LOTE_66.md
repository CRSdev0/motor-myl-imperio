# Lote 66 de Drácula — Lobos de los Cárpatos

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1050 | Lobos de los Cárpatos | 2 | 9 |

Balance: **1 completa nueva**, **2 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_66.py`, con **cambios de motor acotados**.

## Implementación

- **ETB opcional:** dos modos, `descarta` y `destruye`, con coste de acción.
  El modo `destruye` usa `excluye_fuente: true` para no destruir a Lobos.
  Después: `robar 2` y `modificar_fuerza` permanente sobre la fuente.
- **Cupo global de Barajar desde Cementerios:**
  - Restricción de jugador `limite_barajadas_cementerio` con `alcance: ambos`
    y `n: 3`.
  - Contador `PlayerState.barajadas_cementerio_este_turno`, reiniciado al
    comenzar el turno de cada jugador.
  - `barajar` con origen Cementerio recorta `n` al cupo restante;
    `_barajar_al_dueno` repite la comprobación como red de seguridad.
  - Solo cuenta el origen Cementerio.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_66
  Ran 9 tests ... OK

Dirigidas (lotes 66 y 65, terreno y cobertura)
  Ran 36 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 160 completas | 0 parciales | 80 pendientes
  336 cláusulas | 732 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  68/68 suites | pared 3,1 s

python tests/run_all.py --perfil lote --jobs 6
  383/383 suites | pared 331,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  384/384 suites | pared 1502,3 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/*`. Avisos de tiempos en
`partidas_forzadas` (+46 %), `paso_d` (+26 %) y `robustez_f1` (+16 %), sin
fallos.
