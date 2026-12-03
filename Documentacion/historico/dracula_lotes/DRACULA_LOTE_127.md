# Lote 127 de Dracula - Retrato de la Condesa y Baobhan-Sith

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1206 | Retrato de la Condesa | 3 | 12 |
| 1201 | Baobhan-Sith | 3 | 14 |

Balance: **#1206 cierra su estado parcial** (queda completa), **1 completa
nueva** (#1201) y **26 pruebas**. Ambas comparten la generalizacion del
mecanismo de peaje (`escape`).

## Implementacion

### #1206 RETRATO DE LA CONDESA (cierre del parcial)

- ETB: busca un Oro del Castillo a la Mano (ya existia).
- No se puede ganar el control de cartas ajenas (ya existia).
- **Pago alternativo**: para afectar al controlador, el oponente debe
  Desterrar una carta del tope de su Castillo.
  - Se cobra en `_proteccion_jugador_omite` con un COSTE de `desterrar` desde
    `Zone.CASTILLO`; el tope es la primera carta del `deque`.
  - No se usa `botar_castillo`: es dano, activa Escudos y cuenta como Botar.
  - Obligatorio y automatico; sin carta desterrable no puede afectar.
  - Se cobra por cada paso que afecte al jugador (conservador, AMB-304).

### #1201 BAOBHAN-SITH

- `nombrar_tipo`: Oro, Totem, Arma o Talisman (Aliado no se ofrece).
- Peaje temporal global `peajes_jugar_por_tipo`: al jugar una carta del tipo
  nombrado se debe Desterrar una carta de la Mano (determinista, ambos
  jugadores, hasta el proximo turno del controlador).
- Restriccion `activar` sobre Aliados oponentes con Fuerza efectiva
  estrictamente menor que Baobhan-Sith (`fuerza_menor_que_fuente`).

## Nucleo

- `myl/engine/state.py`: `peajes_jugar_por_tipo`.
- `myl/engine/continuas.py`: `peajes_jugar_por_tipo`, comprobacion en
  `puede_jugar_carta`, filtro `fuerza_menor_que_fuente`.
- `myl/engine/game.py`: `_escape_de`, `_cartas_escape`, peaje de proteccion del
  jugador, expiracion y cobro de peajes de jugar.
- `myl/engine/efectos.py`: verbo `nombrar_tipo`.
- **Correccion del arquitecto**: los peajes de #1086 y #1201 se validan juntos
  y `_escape_jugar_disponible` simula la misma asignacion determinista que el
  cobro, para que la legalidad no declare jugable lo que el Paso B no puede
  pagar. Dos pruebas de regresion.

Decisiones: `DRACULA_DECISIONES.md` (lote 127) y AMB-302...AMB-307.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_127
  Ran 26 tests ... OK

dirigidas
  test_lote_dracula_126        24 OK
  test_lote_dracula_125        24 OK
  test_lote_dracula_124        27 OK
  test_lote_dracula_96         23 OK
  test_costes                  242 aserciones, 0 fallos
  test_continuas                48 aserciones, 0 fallos
  test_continuas_ampliadas      34 OK
  test_jugar_cartas            111 aserciones, 0 fallos
  test_jugar_verbo              24 OK
  test_jugar_sin_coste         110 aserciones, 0 fallos
  test_historial_turno          40 OK
  test_disparadores_movimiento  76 OK
  test_barajar_en_juego         40 aserciones, 0 fallos
  test_desterrar                78 aserciones, 0 fallos
  test_auditoria_desterrar      29 OK
  test_salida_apnap             11 OK
  test_programas              2701 aserciones, 0 fallos
  test_catalogo_fragmentos      10 OK
  test_dracula_cobertura         6 OK
  test_paso_d                   73 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 227 | parciales 0 | pendientes 13
  Clausulas: 494 | tests: 1534
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  448/448 suites | pared 350,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  449/449 suites | pared 1483,3 s (EXIT=0)
```

L4 obligatoria por tocar legalidad de jugar, peajes, restricciones y estado.
`regresion` 1190,5 s (dentro de umbral); avisos en suites largas por carga
concurrente.

## Estado del catalogo

- **227/240 completas**, **0 parciales** y **13 pendientes**.
- 494 clausulas, 1534 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1206, #1201)
- `myl/engine/state.py`, `continuas.py`, `game.py`, `efectos.py`
- `tests/test_lote_dracula_127.py`, `tests/test_lote_dracula_96.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_127.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
