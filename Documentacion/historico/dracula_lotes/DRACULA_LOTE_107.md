# Lote 107 de Dracula - Maldicion Vudu

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1232 | Maldicion Vudu | 4 | 13 |

Balance: **1 completa nueva**, **13 pruebas**, **sin cambios de motor**
(data-only).

## Implementacion

- Solo se juega en el turno propio (`condicion_jugar`).
- Modos: cancelar una habilidad (respuesta) o una carta en juego pierde su
  habilidad por el turno.
- Fase Final desde el Cementerio: mueve todos los Oros de la Reserva al Oro
  Pagado con `poner_en_oro_pagado`.
- Activada desde el Cementerio: se destierra como coste para Barajar o
  Desterrar una carta de un Cementerio.
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 107) y AMB-216.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_107
  Ran 13 tests ... OK

dirigidas (107, programas, catalogo, costes, cobertura y terreno)
  Ran 37 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 204 | parciales 1 | pendientes 35
  Clausulas: 438 | tests: 1196
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  108/108 suites | pared 4,6 s

python tests/run_all.py --perfil lote --jobs 6
  428/428 suites | pared 362,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  429/429 suites | pared 1503,2 s (EXIT=0)
```

Lote data-only: L3 al cierre y L4 al cierre del lote. Avisos de tiempos por
carga; en solitario `partidas_forzadas` 4,5 s, `verificacion_fc274ea` 13,5 s,
`jugar_cartas` 17,4 s, `determinismo_hashseed` 109,1 s y `robustez_f1` 224,2 s.
