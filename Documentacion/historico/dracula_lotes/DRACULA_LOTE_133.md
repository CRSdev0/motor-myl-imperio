# Lote 133 de Dracula - Murcielago

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1035 | Murcielago | 4 | 17 |

Balance: **1 completa nueva** y **17 pruebas**. Quedan **2 pendientes**:
#1078 y #1194, con su medicion y propuesta conservadora documentadas; no se
marcan completas.

## Implementacion

- **Reparto de Fuerza** (`repartir_fuerza`): el jugador elige una cantidad por
  Aliado (`0..restante`) y el ultimo recibe el resto, con suma exacta; cada
  parte se aplica con `modificar_fuerza` permanente. Sin UI libre (AMB-328).
- **«Aliados de distinta Fuerza en juego»**: conteo `{"distintos": "fuerza"}`
  sobre la Fuerza efectiva de ambos jugadores (AMB-329).
- **«Un jugador Bota»**: el controlador elige propio o rival (precedente
  #1052); el resto del ETB es JSON puro.

## Pendientes documentados

- **#1078 Llamada Sombria**: las clausulas 1-2 son JSON puro, pero «repetir ese
  efecto» exige registrar el ultimo efecto resuelto de un Arma de coste 1 y
  repetirlo desde el Cementerio (evento `habilidad_resuelta`, captura al cerrar
  el marco y replay con riesgo de reentrada). Núcleo estimado 100-140 lineas.
- **#1194 Bathory**: «ataco este/el anterior turno» y «dos del fondo de un
  Castillo» ya son datos, pero falta un evento POSTERIOR «sea afectado» (no hay
  ventana posterior; la de respuesta se resuelve antes y es opcional) y un
  historial por carta de bloqueadores (hoy `Game.bloqueos` se vacia al cerrar
  el combate). Núcleo estimado 100-140 lineas.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_133
  Ran 17 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
  test_lote_dracula_132        24 OK
  test_lote_dracula_131        18 OK
  test_lote_dracula_130        27 OK
  test_lote_dracula_129        31 OK
  test_lote_dracula_128        19 OK
  test_lote_dracula_127        26 OK
  test_lote_dracula_126        24 OK
  test_lote_dracula_125        24 OK
  test_costes                 242 aserciones, 0 fallos
  test_auditor                 81 aserciones, 0 fallos
  test_continuas               48 aserciones, 0 fallos
  test_continuas_ampliadas     34 OK
  test_jugar_cartas           111 aserciones, 0 fallos
  test_barajar_en_juego        40 aserciones, 0 fallos
  test_desterrar               78 aserciones, 0 fallos
  test_modificar_fuerza        33 OK
  test_cartas_oleada3_fuerza   60 OK
  test_cartas_botar_nivel1      7 OK
  test_robar_botar_barajar     OK
  test_elecciones              OK
  test_triggers                44 aserciones, 0 fallos
  test_cantidades_dinamicas    33 OK
  test_salida_apnap            11 OK
  test_programas             2701 aserciones, 0 fallos
  test_catalogo_fragmentos     10 OK
  test_dracula_cobertura        6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 238 | parciales 0 | pendientes 2
  Clausulas: 510 | tests: 1670
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  454/454 suites | pared 343,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  455/455 suites | pared 1450,8 s (EXIT=0)
```

L4 obligatoria por tocar el reparto de Fuerza y los conteos. `regresion` 1165,3 s
(dentro de umbral); avisos en suites largas por carga concurrente.

## Estado del catalogo

- **238/240 completas**, **0 parciales** y **2 pendientes** (1078, 1194).
- 510 clausulas, 1670 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1035)
- `myl/engine/efectos.py` (`repartir_fuerza`, conteo `distintos: fuerza`)
- `tests/test_lote_dracula_133.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_133.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
