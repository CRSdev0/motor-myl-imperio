# Lote 110 de Dracula - Manicomio

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1085 | Manicomio | 2 | 15 |

Balance: **1 completa nueva**, **15 pruebas** y un **cambio de nucleo
localizado** en la entrada por jugada.

## Cambio de nucleo

- `myl/engine/continuas.py`:
  - `Aura.dado_sin_etb` y el efecto declarativo
    `{"tipo": "dado_sin_etb", "caras": 6, "paridad": "impar"}`.
  - `dado_sin_etb_que_afecta`: primera regla que alcanza a la carta (varias
    copias no acumulan tiradas).
- `myl/engine/game.py` (`_resolver_entrada_jugada`): al JUGAR un Aliado
  alcanzado se lanza `game.rng.dice(caras)` (log `tirar_dados`, motivo
  `manicomio_entrada`) y, con la paridad indicada, se llama a
  `_registrar_y_disparar_etb(..., con_etb_propio=False)`. Solo suprime el ETB
  propio; continuas, activadas y observadores externos siguen.
- No afecta a `poner_en_juego` (no es «jugar»). Por tocar la ruta de entrada y
  consumir RNG se ejecuta **L4**.

## Implementacion

- **Mostrar**: activada `una_vez_por_turno` con el patron de #1049 El Demeter
  (`mostrar` del tope del Castillo hasta un Aliado de coste 2 o menos, a la
  Mano, barajando el resto). Data-only.
- **Dado**: regla continua para ambos jugadores, coste impreso 2 o menos,
  solo Aliados y solo al jugar. Con impar no dispara el ETB propio.
- Decisiones: `DRACULA_DECISIONES.md` (lote 110) y AMB-219.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_110
  Ran 15 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, jugar_cartas,
continuas, continuas_ampliadas, usar_etb)
  Ran 31 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)
  test_continuas_ampliadas  34 OK
  test_usar_etb             5 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 207 | parciales 1 | pendientes 32
  Clausulas: 445 | tests: 1239
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  111/111 suites | pared 11,8 s

python tests/run_all.py --perfil lote --jobs 6
  431/431 suites | pared 353,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  432/432 suites | pared 1596,0 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`, la ruta de entrada y el RNG. Avisos de tiempos por carga; en solitario `partidas_forzadas` 4,4 s, `jugar_cartas` 25,4 s, `verificacion_fc274ea` 13,3 s, `paso_d` 20,6 s, `determinismo_hashseed` 96,7 s y `robustez_f1` 203,0 s.

## Estado del catalogo

- **207/240 completas**, **1 parcial** (#1206) y **32 pendientes**.
- 445 clausulas, 1239 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1085)
- `myl/engine/continuas.py`
- `myl/engine/game.py`
- `tests/test_lote_dracula_110.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_110.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
