# Lote 128 de Dracula - Paladin Arthur Holmwood y Valva Bailor

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1055 | Paladin Arthur Holmwood | 2 | 11 |
| 1112 | Valva Bailor | 2 | 8 |

Balance: **2 completas nuevas** y **19 pruebas**, con un nucleo pequeno
(+76 lineas) que reutiliza `mostrar`/`prohibir`, `subir`, `poner_en_juego`,
`conversion` y `salida_aliado`.

## Implementacion

### #1055 PALADIN ARTHUR HOLMWOOD

- ETB: `mostrar` n=1 de la Mano rival `al_azar` y
  `prohibir_jugar_mostradas` hasta tu proximo turno. La prohibicion es por
  NOMBRE, igual que #1054; Mano rival vacia no muestra ni prohibe (AMB-308).
- Observador `salida_aliado` con `tipos: ["arma"]`, `causa: "destruida"`,
  `jugador: "propio"` y `desde_zonas: ["cementerio"]`: funciona con Arthur en
  juego o en tu Cementerio, es opcional, maximo 2/turno, y `subir` mueve la
  carta del evento (`carta: "evento"`). No dispara por Desterrar, Barajar,
  Botar, Aliados ni Armas ajenas (AMB-309).

### #1112 VALVA BAILOR

- Indestructible impresa.
- ETB `poner_en_juego` n=2 `hasta` desde lineas en juego y ambos Cementerios,
  filtro `coste_2_o_menos_o_cementerio`, `conversion` a Totem sin habilidad de
  coste 5 (`entrada_como: "convertido"`) y a tu Linea de Apoyo.
- Lectura conservadora: union de cartas EN JUEGO de cualquier controlador con
  coste impreso <=2 y cartas de CUALQUIERA de los dos Cementerios con cualquier
  coste; maximo 2, mezcla permitida (AMB-310/311).

## Nucleo

- `myl/engine/movimientos.py`: `salida_aliado` admite `causa`.
- `myl/engine/game.py`: observadores de `salida_aliado` desde zonas declaradas
  en `desde_zonas` y controlador del observador fuera de juego.
- `myl/engine/efectos.py`: `subir` con `carta` (UID del evento), origenes en
  juego en `poner_en_juego`, `coste` en la conversion y contexto de filtro de
  `subir`.
- `myl/engine/cards.py` y `state.py`: `EfectoTemporal.coste` y override del
  coste impreso efectivo.
- `myl/engine/filtros.py`: `coste_2_o_menos_o_cementerio`.

Decisiones: `DRACULA_DECISIONES.md` (lote 128) y AMB-308...AMB-311.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_128
  Ran 19 tests ... OK

dirigidas
  test_lote_dracula_127        26 OK
  test_lote_dracula_126        24 OK
  test_lote_dracula_125        24 OK
  test_lote_dracula_124        27 OK
  test_lote_dracula_96         23 OK
  test_costes                  242 aserciones, 0 fallos
  test_continuas                48 aserciones, 0 fallos
  test_continuas_ampliadas      34 OK
  test_jugar_cartas            111 aserciones, 0 fallos
  test_barajar_en_juego         40 aserciones, 0 fallos
  test_desterrar                78 aserciones, 0 fallos
  test_auditor                  81 aserciones, 0 fallos
  test_convertir                38 OK
  test_cartas_F3_convertir      30 OK
  test_poner_en_juego_selector  45 OK
  test_portar_armas_ab          28 OK
  test_auditoria_subir          43 OK
  test_salida_apnap             11 OK
  test_programas              2701 aserciones, 0 fallos
  test_catalogo_fragmentos      10 OK
  test_dracula_cobertura         6 OK
  test_paso_d                   73 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 229 | parciales 0 | pendientes 11
  Clausulas: 497 | tests: 1553
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  449/449 suites | pared 348,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  450/450 suites | pared 1490,3 s (EXIT=0)
```

L4 obligatoria por tocar observadores de salida, conversión, `poner_en_juego`,
`subir` y coste efectivo. `regresion` 1197,9 s (dentro de umbral); avisos en
suites largas por carga concurrente.

## Estado del catalogo

- **229/240 completas**, **0 parciales** y **11 pendientes**.
- 497 clausulas, 1553 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1055, #1112)
- `myl/engine/cards.py`, `state.py`, `efectos.py`, `game.py`, `filtros.py`,
  `movimientos.py`
- `tests/test_lote_dracula_128.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_128.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
