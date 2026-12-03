# Lote 100 de Dracula - Monjes Ortodoxos

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1069 | Monjes Ortodoxos | 2 | 18 (+5 de nucleo) |

Balance: **1 completa nueva**, **23 pruebas** (18 de la carta +
5 del verbo), y un **cambio de nucleo pequeno y reutilizable** (`usar_etb`).

## Cambio de nucleo

- `myl/engine/efectos.py`: verbo `usar_etb` (vuelve a disparar el ETB propio
  con `Game.disparar_evento_lote`, sin mover ni registrar la carta, sin abrir
  observadores `entrada`); rama en `_aplicar_paso_con_objetivo` ANTES del
  `else` que baraja; caso en `_inmunidad_ante_verbo` (hay efecto si el Totem
  esta en juego, tiene ETB propio y puede dispararlo); registro en `EFECTOS` y
  en `VERBOS_CON_REF_OBJETIVO`.
- `myl/engine/game.py`: `usar_etb` en `_VERBOS_REF_HABILIDAD` (sin extras).
- `myl/engine/filtros.py`: `totem_coste_2_o_menos_con_etb` (tipo efectivo,
  coste <= 2, ETB propio registrado y disparable ahora; PURA).
- Por tocar `myl/engine/*` se ejecuta **L4** al cierre.

## Implementacion de la carta

- ETB opcional modal: usar el ETB de un Totem propio en juego de coste <= 2
  con ETB propio, o generar un Oro `jugar_carta` restringido a Totems por el
  turno.
- Una vez por turno, hasta un Totem del Cementerio propio gana Exhumar por el
  turno y se roban dos cartas (con 0 elegidos roba igual).
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 100) y AMB-208.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_100 tests.test_usar_etb
  Ran 23 tests ... OK

dirigidas (100, usar_etb, programas, catalogo, costes, cobertura, terreno)
  Ran 47 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 195 | parciales 1 | pendientes 44
  Clausulas: 420 | tests: 1091
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  101/101 suites | pared 4,6 s

python tests/run_all.py --perfil lote --jobs 6
  418/418 suites | pared 315,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  419/419 suites | pared 1487,3 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. Los avisos de tiempos fueron por
carga; en solitario quedan en baseline `partidas_forzadas` 4,4 s,
`verificacion_fc274ea` 12,9 s, `jugar_cartas` 19,2 s y
`determinismo_hashseed` 100,8 s.
