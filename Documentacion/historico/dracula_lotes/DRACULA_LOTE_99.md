# Lote 99 de Drácula — Quincery Morris

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas impresas | Pruebas |
|---:|---|---:|---:|
| 1066 | Quincery Morris | 4 | 18 |

Balance: **1 completa nueva**, **18 pruebas** en
`tests/test_lote_dracula_99.py`, sin cambios de motor.

## Implementación

- Indestructible impresa.
- Jugable al comienzo del bloqueo (`bloqueo_defensor`, solo defensor; la
  Vigilia normal sigue disponible).
- Límite `controlar_copias` (puerta de entrada por nombre y jugador; el gap
  global de efecto/control queda documentado en AMB-060/AMB-207).
- ETB obligatoria: un Oro `jugar_o_activar` para Aliados por el turno, robar
  una y descartar una (exacto, elegido por el controlador; Mano vacía no
  falla).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_99
  Ran 18 tests ... OK

python -B -m unittest tests.test_lote_dracula_99 tests.test_programas \
    tests.test_catalogo_fragmentos tests.test_costes \
    tests.test_dracula_cobertura tests.test_dracula_terreno
  Ran 42 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 194 | parciales 1 | pendientes 45
  Clausulas: 418 | tests: 1073
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  100/100 suites | pared 3,5 s

python tests/run_all.py --perfil lote --jobs 6
  416/416 suites | pared 333,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  417/417 suites | pared 1462,5 s (EXIT=0)
```

L4 al cierre del lote (datos y pruebas, sin cambios de motor). Los avisos de
tiempos fueron por carga; en solitario quedan en baseline `partidas_forzadas`
4,3 s, `verificacion_fc274ea` 12,7 s y `jugar_cartas` 16,1 s.
