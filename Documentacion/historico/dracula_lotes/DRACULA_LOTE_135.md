# Lote 135 de Dracula - Llamada Sombria y cierre del catalogo

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1078 | Llamada Sombria | 3 | 17 |

Balance: **1 completa nueva** y **17 pruebas**. Con este lote el catalogo
alcanza **240/240 cartas completas, 0 parciales y 0 pendientes**.

## Implementacion

- **Clausula 1**: `condicion_jugar` con `controlas_al_menos` de 3 Oros; con 2
  no se ofrece y la jugada se rechaza sin cobrar.
- **Clausula 2**: `buscar` un Arma de coste 1 en el Castillo elegido
  (propio o rival) y jugarla sin pagar su coste impreso. El ETB del Arma se
  resuelve despues de que la Llamada vaya al Cementerio.
- **Clausula 3**: evento `habilidad_arma1_resuelta` capturado en
  `_cerrar_marco` solo si la habilidad llego a resolver (Paso E ejecutado, no
  cancelada, partida viva, Arma impresa de coste 1). Se guarda una instantanea
  autocontenida del Paso E (`MarcoHabilidad.programa_efecto`). El observador
  desde el Cementerio paga `{accion: desterrar, fuente: true, oro: 1}` y usa
  `repetir_efecto_arma1`:
  - controlador ORIGINAL y misma fuente si existe (AMB-334);
  - objetivos revalidados, omitiendo los ilegales sin re-eleccion ni azar
    (AMB-335);
  - decisiones internas no declaradas se vuelven a pedir; si el efecto depende
    del coste/declaracion o pierde referencias, no se ofrece (AMB-336);
  - marcador anti-reentrada y el efecto repetido no se registra de nuevo.

## Nucleo

- `myl/engine/marcos.py`: `ejecutada` y `programa_efecto` en `MarcoHabilidad`.
- `myl/engine/game.py`: indices, captura al cerrar marco, saneado del efecto
  repetible, `_capturar_habilidad_arma1_resuelta` y `parametros_extra` en el
  despacho de eventos.
- `myl/engine/efectos.py`: `repetir_efecto_arma1`, instantanea en
  `_paso_d_disparada` y reanudaciones de coste.
- `datos/programas_dracula/dracula.json` (#1078).

Decisiones: `DRACULA_DECISIONES.md` (lote 135) y AMB-334...AMB-336.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_135
  Ran 17 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
  test_lote_dracula_134        20 OK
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
  test_jugar_verbo             24 OK
  test_barajar_en_juego        40 aserciones, 0 fallos
  test_desterrar               78 aserciones, 0 fallos
  test_anular                  65 OK
  test_cancelar                41 OK
  test_talismanes_ordinarios   21 OK
  test_respuestas_modos        39 OK
  test_cartas_F3_respuestas    53 OK
  test_triggers                44 aserciones, 0 fallos
  test_salida_apnap            11 OK
  test_programas             2701 aserciones, 0 fallos
  test_catalogo_fragmentos     10 OK
  test_dracula_cobertura        6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 240 | parciales 0 | pendientes 0
  Clausulas: 513 | tests: 1707
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  456/456 suites | pared 372,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  457/457 suites | pared 1425,8 s (EXIT=0)
```

L4 obligatoria por tocar el cierre de marcos, la captura del efecto resuelto y
el replay. `regresion` 1152,7 s (dentro de umbral); avisos en suites largas por
carga. El aviso de `jugar_cartas` era carga: en solitario mide 17-18 s.

## Estado del catalogo

- **240/240 completas**, **0 parciales** y **0 pendientes**.
- 513 clausulas, 1707 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1078)
- `myl/engine/marcos.py`, `game.py`, `efectos.py`
- `tests/test_lote_dracula_135.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_135.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
