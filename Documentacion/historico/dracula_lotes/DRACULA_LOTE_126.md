# Lote 126 de Dracula - Hostias Consagradas y Perugia

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1086 | Hostias Consagradas | 4 | 12 |
| 1126 | Perugia | 2 | 12 |

Balance: **2 completas nuevas**, **24 pruebas** y una **primitiva compartida**
de jugadas por tipo y turno, sin contadores nuevos.

## Implementacion

### #1086 HOSTIAS CONSAGRADAS

- Oro Inicial por texto impreso (sin programa adicional).
- `perder_habilidad` sobre la propia carta.
- Restriccion `jugar_mismo_tipo` (n=2) con escape
  `{"accion": "barajar", "desde": "mano", "n": 1}`:
  - se comprueba en `puede_jugar_carta` (puro: solo valida que el escape sea
    pagable);
  - se cobra en el Paso B antes del coste principal, con eleccion determinista
    de la ultima carta interactuable de la Mano;
  - la segunda carta del tipo no paga; desde la tercera es obligatorio;
  - alcanza a ambos jugadores y cuenta lo jugado antes del ETB.
- Continua `debe_atacar` para Aliados oponentes si controlas Eternos, Faeries
  o Sacerdotes.

### #1126 PERUGIA

- ETB `limitar_jugadas_por_tipo(n=1, duracion="dos_turnos")`: tope temporal
  global para ambos jugadores, por tipo efectivo y turno; expira al comenzar
  el segundo turno siguiente. `poner Oro` no consume cupo.
- Salida opcional al ser Desterrado por un Aliado: paga 1 Oro, busca un Aliado
  en cada Castillo (a Destierro de su dueno) y roba una carta.

## Nucleo

- `myl/engine/state.py`: `limites_jugadas_por_tipo`.
- `myl/engine/continuas.py`: `limite_jugadas_por_tipo` y comprobaciones en
  `puede_jugar_carta`.
- `myl/engine/game.py`: expiracion, concesion, peaje `_pagar_peaje_jugar` /
  `_escape_jugar_disponible` y llamada en el Paso B.
- `myl/engine/efectos.py`: verbo `limitar_jugadas_por_tipo`.
- No se anade un contador nuevo: se reutiliza el historial de jugadas.

Decisiones: `DRACULA_DECISIONES.md` (lote 126) y AMB-295...AMB-301.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_126
  Ran 24 tests ... OK

dirigidas
  test_lote_dracula_125        24 OK
  test_costes                  242 aserciones, 0 fallos
  test_continuas                48 aserciones, 0 fallos
  test_continuas_ampliadas      34 OK
  test_cartas_oleada1_continuas 49 OK
  test_jugar_cartas            111 aserciones, 0 fallos
  test_jugar_verbo              24 OK
  test_jugar_sin_coste         110 aserciones, 0 fallos
  test_historial_turno          40 OK
  test_disparadores_movimiento  76 OK
  test_salida_apnap             11 OK
  test_barajar_en_juego         40 aserciones, 0 fallos
  test_buscar_jugar             35 OK
  test_poner_en_juego_disparadores 54 OK
  test_programas              2701 aserciones, 0 fallos
  test_catalogo_fragmentos      10 OK
  test_dracula_cobertura         6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 225 | parciales 1 | pendientes 14
  Clausulas: 492 | tests: 1508
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  447/447 suites | pared 374,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  448/448 suites | pared 1528,5 s (EXIT=0)
```

L4 obligatoria por tocar legalidad de jugar, costes/peaje, restricciones y
estado. `regresion` 1231,7 s (dentro de umbral). Avisos de tiempos en suites
largas por carga concurrente; en solitario `jugar_cartas` 15,5 s y `auditor`
23,7 s, dentro de su baseline.

## Estado del catalogo

- **225/240 completas**, **1 parcial** (#1206) y **14 pendientes**.
- 492 clausulas, 1508 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1086, #1126)
- `myl/engine/state.py`, `continuas.py`, `game.py`, `efectos.py`
- `tests/test_lote_dracula_126.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_126.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
