# Lote 129 de Dracula - Valva Albe y Tripulacion Maldita

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1059 | Valva Albe | 2 | 16 |
| 1076 | Tripulacion Maldita | 3 | 15 |

Balance: **2 completas nuevas** y **31 pruebas**. No comparten una unica
primitiva, pero cada una reutiliza lo existente con un nucleo acotado.

## Implementacion

### #1059 VALVA ALBE

- `reduccion_por_destruir`: minimo 1, 3 Oro por Totem, filtro
  `totem_coste_1_o_mas`.
  - El jugador elige cuantos Totems propios destruye (0..maximo que hace
    pagable el coste) antes de declarar y validar.
  - La destruccion se paga al reanudar como COSTE
    (`destruir_varias(razon="coste_destruir")`), respetando Indestructible e
    inmunidades. No hay segunda eleccion de cuales: primeras elegibles en orden
    Defensa -> Ataque -> Apoyo (AMB-312).
  - El descuento entra como B1 con el suelo menor compartido.
- ETB: `descartar` con cantidad dinamica `totems_salidos_apoyo` (tope 2). El
  contador se incrementa en `GameState.mover` (punto unico) y se reinicia al
  empezar cada turno; cuenta cualquier salida de un Totem de la Linea de Apoyo
  de su controlador, incluidos los destruidos como coste de la propia carta
  (AMB-313).

### #1076 TRIPULACION MALDITA

- `condicion_jugar`: 7+ cartas en el Cementerio rival, de cualquier tipo
  (AMB-314).
- Al resolver: `nombrar`; `revelar_al_azar` (una sola tirada de `rng.choice`,
  revela sin mover y deja la referencia); si la revelada coincide por nombre,
  el lanzador la juega desde el Cementerio rival con -2 (minimo 0) mediante
  `jugar_mostradas(origen="cementerio_rival")`; si no, roba dos (AMB-315).

## Nucleo

- `myl/engine/game.py`: `reduccion_por_destruir` (normalizacion, elegibles,
  maximo, oferta), `descuento_destruir`/`destruir_decidido` en `_jugar_carta`,
  reanudacion y contador de turno.
- `myl/engine/efectos.py`: `jugar_destruir_reanudar`, `revelar_al_azar`,
  `jugar_mostradas` con `origen`, `descartar` con N dinamico y formula
  `totems_salidos_apoyo`.
- `myl/engine/state.py`/`zones.py`: `totems_salidos_apoyo_este_turno` en
  `mover`.
- `myl/engine/filtros.py`: `totem_coste_1_o_mas`, `nombre_nombrado`.
- `myl/engine/condiciones.py`: `carta_en_zona` con `de:"cualquiera"`.

Decisiones: `DRACULA_DECISIONES.md` (lote 129) y AMB-312...AMB-315.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_129
  Ran 31 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
  test_lote_dracula_128        19 OK
  test_lote_dracula_127        26 OK
  test_lote_dracula_126        24 OK
  test_lote_dracula_125        24 OK
  test_costes                  242 aserciones, 0 fallos
  test_continuas                48 aserciones, 0 fallos
  test_continuas_ampliadas      34 OK
  test_jugar_cartas            111 aserciones, 0 fallos
  test_jugar_verbo              24 OK
  test_jugar_sin_coste         110 aserciones, 0 fallos
  test_barajar_en_juego         40 aserciones, 0 fallos
  test_desterrar                78 aserciones, 0 fallos
  test_auditor                  81 aserciones, 0 fallos
  test_convertir                38 OK
  test_cartas_F3_convertir      30 OK
  test_poner_en_juego_selector  45 OK
  test_portar_armas_ab          28 OK
  test_auditoria_subir          43 OK
  test_mostrar                  74 aserciones, 0 fallos
  test_mostrar_auditoria        78 OK
  test_nombrar                  26 OK
  test_descartar                27 aserciones, 0 fallos
  test_auditoria_descartar      25 OK
  test_destruir                 34 aserciones, 0 fallos
  test_auditoria_destruir       25 OK
  test_cantidades_dinamicas     33 OK
  test_filtros                 265 aserciones, 0 fallos
  test_filtro_declarativo       16 OK
  test_condiciones_declarativas 19 OK
  test_buscar_jugar_talismanes  40 OK
  test_talismanes_ordinarios    21 OK
  test_salida_apnap             11 OK
  test_programas              2701 aserciones, 0 fallos
  test_catalogo_fragmentos      10 OK
  test_dracula_cobertura         6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 231 | parciales 0 | pendientes 9
  Clausulas: 499 | tests: 1584
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  450/450 suites | pared 349,3 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  451/451 suites | pared 1506,4 s (EXIT=0)
```

L4 obligatoria por tocar el camino de coste/jugar, `GameState.mover`,
`descartar` dinamico y `jugar_mostradas`. `regresion` 1211,9 s (dentro de
umbral); avisos en suites largas por carga concurrente.

## Estado del catalogo

- **231/240 completas**, **0 parciales** y **9 pendientes**.
- 499 clausulas, 1584 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1059, #1076)
- `myl/engine/game.py`, `efectos.py`, `state.py`, `zones.py`, `filtros.py`,
  `condiciones.py`
- `tests/test_lote_dracula_129.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_129.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
