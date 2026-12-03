# Lote 84 de Drácula — Muma Padurii

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1005 | Muma Padurii | 4 | 14 |
| 1024 | Muma Padurii (reimpresión) | 4 | 4 |

Balance: **2 completas nuevas**, **8 cláusulas** y **18 pruebas** en
`tests/test_lote_dracula_84.py`, **sin cambios de motor**.

## Implementación

- **Jugada gratuita:** activada una vez por turno con `jugar` desde Mano o
  Cementerio (`filtro: aliado_coste_1`, `sin_coste`, sin `opcional`),
  condicionada a que exista al menos un Aliado de coste 1 en esas zonas
  (`coste_igual: 1`).
- **Fase Final:** disparada opcional que sube un Aliado de coste 1 en juego a
  la Mano, con puerta `historial` (haber jugado un Aliado de coste 1 ese
  turno). Duda registrada: no se marca el Aliado concreto jugado por la
  habilidad; se permite cualquier Aliado de coste 1 propio (criterio
  conservador, ver `DRACULA_DECISIONES.md`, lote 84).
- **Robar y protección:** activada una vez por turno que roba 2 (lo que haya) y
  aplica `proteger_jugador` hasta el próximo turno propio.
- **Aura:** los Aliados oponentes pierden 2 de Fuerza.
- **#1024** reimpresión con texto idéntico: mismo programa y pruebas propias
  por cláusula.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_84
  Ran 18 tests ... OK

Dirigidas (84, cobertura y terreno)
  Ran 43 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 181 completas | 0 parciales | 59 pendientes
  382 cláusulas | 897 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil lote --jobs 6
  401/401 suites | pared 316,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  402/402 suites | pared 1543,7 s (EXIT=0)
```

Lote sin cambios de motor: L3 y L4 al cierre del lote, según la verificación
agrupada. Avisos de tiempos por carga; en solitario `partidas_forzadas` 4,5 s,
`paso_d` 20,7 s y `f3_cierre` 66,3 s (baseline 99,6 s), sin regresión
funcional.
