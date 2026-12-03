# Lote 105 de Dracula - Amo de las Cadenas

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1063 | Amo de las Cadenas | 4 | 13 |

Balance: **1 completa nueva**, **13 pruebas** y un **cambio de nucleo
acotado** en el evento `buscar`.

## Cambio de nucleo

- `myl/engine/movimientos.py`: `buscar` entra en `EVENTOS_CON_CUANDO` con
  `jugador` y `tipos`.
- `myl/engine/game.py`: `disparar_evento_lote`/`_preparar_evento_lote` aceptan
  un `hecho` opcional; para `buscar` se usan los disparadores declarados
  (cartas fuera de juego) y se evalúa `cuando` por observador.
- `myl/engine/efectos.py`: el gancho de `buscar` pasa el jugador y si el filtro
  es «solo Aliados» (helper `_busqueda_solo_aliados`).
- No toca costes, combate, turnos ni RNG; por tocar `myl/engine/*` se ejecuta
  **L4**.

## Implementacion de la carta

- Limite `controlar_copias`; jugar desde la Mano gratis al buscar un Aliado;
  bloqueador opcional al atacar; no puede portar Armas.
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 105) y AMB-213.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_105
  Ran 13 tests ... OK

dirigidas (105, programas, catalogo, costes, cobertura y terreno)
  Ran 37 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 201 | parciales 1 | pendientes 38
  Clausulas: 431 | tests: 1166
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  106/106 suites | pared 5,5 s

python tests/run_all.py --perfil lote --jobs 6
  426/426 suites | pared 363,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  427/427 suites | pared 1543,7 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. Avisos de tiempos por carga; en
solitario `partidas_forzadas` 4,4 s, `verificacion_fc274ea` 13,4 s,
`determinismo_hashseed` 107,8 s y `robustez_f1` 229,4 s.
