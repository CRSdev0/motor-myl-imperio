# Lote 123 de Dracula - Escudo de Vlad III

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1237 | Escudo de Vlad III | 3 | 20 |

Balance: **1 completa nueva**, **20 pruebas** y un **cambio de nucleo
localizado** en el observador global de Cementerio.

## Cambio de nucleo

- `myl/engine/game.py`:
  - evento `carta_a_cementerio` en `EVENTOS_CONOCIDOS`, `EVENTOS_CON_LIMITE`,
    `EVENTOS_COORDINADOS` y `EVENTOS_COORDINADOS_CON_LOG_LIMITE`;
  - índice `_defs_con_disparador_cementerio` y cola `_cementerio_pendientes`;
  - captura en `_anotar_movimiento_en_registros` (punto único de todo cambio
    de zona) y despacho al cerrar la acción (`Game.aplicar`);
  - `despachar_cementerio_pendientes` (APNAP, límite por copia, referencia por
    UID de la copia movida).
- `myl/engine/efectos.py`: `carta: "evento"` resuelve la carta movida y
  `desterrar` en modo puntual admite `a: "ambos"`.
- Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion

- **ETB**: muestra del tope propio hasta un Aliado y un Oro; elige uno a la
  Mano y baraja el resto.
- **Cementerio**: una vez por turno, cuando cualquier carta llega a un
  Cementerio, puede desterrarla (también del Cementerio rival).
- **Aliados en juego −1 de Fuerza** (continua).
- Decisiones: `DRACULA_DECISIONES.md` (lote 123) y AMB-270…AMB-276.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_123
  Ran 20 tests ... OK

dirigidas (descartar, salida_apnap, continuas, mostrar, costes, programas,
catalogo, cobertura)
  test_descartar        27 aserciones, 0 fallos
  test_salida_apnap     11 OK (por fichero)
  test_continuas        48 aserciones, 0 fallos
  test_mostrar          74 aserciones, 0 fallos
  test_costes           242 aserciones, 0 fallos
  test_programas        2701 aserciones, 0 fallos
  test_catalogo_fragmentos 10 OK
  test_dracula_cobertura 6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 220 | parciales 1 | pendientes 19
  Clausulas: 481 | tests: 1433
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  444/444 suites | pared 349,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  445/445 suites | pared 1535,2 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y el observador global. La primera
ejecucion registro un `TIMEOUT tras 345s` en `robustez_f1` por contencion de
CPU (validacion del especialista en paralelo); en solitario `robustez_f1`
paso (320,6 s) y la repeticion limpia de L4 quedo verde. Avisos de tiempos por
carga; baseline en solitario pendiente.

## Estado del catalogo

- **220/240 completas**, **1 parcial** (#1206) y **19 pendientes**.
- 481 clausulas, 1433 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1237)
- `myl/engine/game.py`
- `myl/engine/efectos.py`
- `tests/test_lote_dracula_123.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_123.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
