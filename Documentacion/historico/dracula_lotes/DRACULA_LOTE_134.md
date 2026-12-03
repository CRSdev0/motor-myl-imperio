# Lote 134 de Dracula - Bathory

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1194 | Bathory | 4 | 20 |

Balance: **1 completa nueva** y **20 pruebas**. Queda **#1078** como unica
pendiente.

## Implementacion

- **Evento posterior `afectado`** (no respuesta): se despacha despues del verbo
  que alcanza a la copia, con instantanea de controladores previa (last known
  information si sale del juego), solo para copias EN JUEGO que declaran el
  evento y solo si el efecto es de un oponente. Deduplicacion por
  `(marco mas exterior, copia, "afectado")` y guarda de reentrada (AMB-330).
  Cubre verbos simples, con objetivo y los que eligen sus objetos al resolver
  (`destruir`, `desterrar`, `barajar`, `convertir`, `perder_habilidad`,
  `subir`, `conceder_keyword`).
- **«Ataco este turno o el anterior»**: historial por carta con `fuente: true`
  y `turno: este`/`anterior` (AMB-331).
- **«Un Aliado que lo haya bloqueado este turno o el anterior»**: al declarar
  bloqueo se anota la pareja (bloqueador, atacante) en el historial del
  controlador del ataque, que sobrevive al cierre del combate;
  `desterrar_bloqueador` filtra por la copia atacante y los dos turnos, omite
  bloqueadores que ya salieron, elige si hay varios y Destierra por la ruta
  comun (AMB-332).
- **«Dos cartas del fondo de un Castillo»**: eleccion propio/rival +
  `desterrar` con `zonas:["fondo_castillo"]` (patron #1009, AMB-333).

## Nucleo

- `myl/engine/efectos.py`: `_instantanea_afectables`, `_despachar_afectados`,
  hooks en `aplicar`/`_aplicar_paso_con_objetivo`, `desterrar_bloqueador` y
  `afecta_cartas` en las elecciones de cartas.
- `myl/engine/game.py`: `disparar_afectado`, `_defs_con_evento`, registro de
  bloqueos y dispatch al resolver elecciones.
- `myl/engine/elecciones.py`, `marcos.py`: `afecta_cartas` y `Marco.afectados`.
- `myl/engine/state.py`, `zones.py`: historial `bloqueo` con `objeto_uid`.

Decisiones: `DRACULA_DECISIONES.md` (lote 134) y AMB-330...AMB-333.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_134
  Ran 20 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
  test_lote_dracula_133        17 OK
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
  test_combate_eventos         29 OK
  test_historial_turno         40 OK
  test_elecciones              OK
  test_destruir                34 aserciones, 0 fallos
  test_convertir               38 OK
  test_modificar_fuerza        33 OK
  test_keywords                39 aserciones, 0 fallos
  test_triggers                OK
  test_salida_apnap            11 OK
  test_programas             2701 aserciones, 0 fallos
  test_catalogo_fragmentos     10 OK
  test_dracula_cobertura        6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 239 | parciales 0 | pendientes 1
  Clausulas: 511 | tests: 1690
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  455/455 suites | pared 346,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  456/456 suites | pared 1500,6 s (EXIT=0)
```

L4 obligatoria por tocar el evento posterior `afectado`, el historial de
bloqueos y el despacho desde elecciones de cartas. `regresion` 1211,7 s (dentro
de umbral); avisos en suites largas por carga concurrente.

## Estado del catalogo

- **239/240 completas**, **0 parciales** y **1 pendiente** (#1078).
- 511 clausulas, 1690 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1194)
- `myl/engine/efectos.py`, `game.py`, `elecciones.py`, `marcos.py`, `state.py`,
  `zones.py`
- `tests/test_lote_dracula_134.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_134.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
