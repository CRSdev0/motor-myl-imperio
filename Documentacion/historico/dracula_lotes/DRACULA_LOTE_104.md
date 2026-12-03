# Lote 104 de Dracula - Chestnut Hill

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1233 | Chestnut Hill | 3 | 11 (+2 de nucleo) |

Balance: **1 completa nueva**, **13 pruebas** y un **cambio de nucleo acotado**
en el validador de activadas.

## Cambio de nucleo

- `myl/engine/game.py`: `_pasos_planos_habilidad(programa, *, ramas_si=False)`
  desciende por `entonces`/`si_no` solo cuando se pide; `_ranuras_de_habilidad`
  lo invoca con `ramas_si=True`. `acciones_previstas` y el umbral conservan el
  comportamiento anterior (no prevén ramas condicionales).
- Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion de la carta

- Totem en juego con una respuesta `prevenir` del evento `salir_del_juego`
  (objetos propios, origen oponente), `veces_por_turno: 2`.
- Programa: `tirar_dados` 1d6; par previene; impar destierra las dos primeras
  cartas del Castillo rival (parcial si hay menos).
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 104) y AMB-212.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_104 tests.test_refs_en_si_activadas
  Ran 13 tests ... OK

dirigidas (104, nucleo, programas, catalogo, costes, cobertura y terreno)
  Ran 37 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 200 | parciales 1 | pendientes 39
  Clausulas: 428 | tests: 1153
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  105/105 suites | pared 4,4 s

python tests/run_all.py --perfil lote --jobs 6
  425/425 suites | pared 309,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  426/426 suites | pared 1506,2 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. Avisos de tiempos por carga; en
solitario `partidas_forzadas` 4,4 s, `verificacion_fc274ea` 12,9 s, `paso_d`
19,9 s, `determinismo_hashseed` 104,4 s y `robustez_f1` 201,0 s.
