# Lote 131 de Dracula - Psicofonia y El Caleuche

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1186 | Psicofonia | 3 | 9 |
| 1196 | El Caleuche | 3 | 9 |

Balance: **2 completas nuevas** y **18 pruebas**. Toca la ventana de respuesta,
Anular y los costes B2, con acotamientos por bandera.

## Implementacion

### #1186 PSICOFONIA

- `pago_extra_sin_respuesta: {oro: 1}`: el texto «si pagaste dos Oros» se
  modela como coste base + 1 Oro adicional. Se ofrece al declarar solo si el
  total es pagable; el extra va en B2 y no altera `coste_b1`.
- Si se paga, `MarcoJugada.sin_respuesta` hace que `respuestas_legales`
  devuelva lista vacia: no se pueden jugar cartas ni activar habilidades en
  respuesta (AMB-320).
- Modos: carta en juego de coste impreso <=2 que pierde su habilidad, es
  desterrada y roba 1; o modo con `coste: {oro: 1}` sobre un Aliado, roba 2
  (AMB-321).

### #1196 EL CALEUCHE

- «No puede ser Anulado» impreso.
- Respuesta con `respuesta.jugada: sin_coste_o_no_anulable`: alcanza jugadas
  que no pagaron su coste o son inmunes a Anular; no es Anular, por eso usa
  `ignora_inmunidad` (acotado a su programa).
- Permanente: entra sin habilidad hasta el final del turno, en la zona de su
  tipo (Arma sobre el portador recordado en el marco), bajo el control de quien
  lo jugo, sin ETB ni «Si es Anulado» (AMB-322).
- Talisman: `sin_efecto` vacia el programa y cierra con su destino normal, sin
  marcarlo anulado (AMB-323).
- Tercer modo: baraja una carta en juego de coste <=2 y roba dos.

## Nucleo

- `myl/engine/marcos.py`: `sin_respuesta`, `sin_efecto`, `portador`.
- `myl/engine/game.py`: pago extra y coste de modo (B2), `respuestas_legales`
  vacia, `puede_anular_marco(ignora_inmunidad)`, `respuesta.jugada`,
  `{a: juego}` ampliado a Aliado/Totem/Arma y `controlador: dueno`.
- `myl/engine/efectos.py`: `anular(ignora_inmunidad, sin_efecto)` y
  reanudacion `jugar_pago_extra_reanudar`.

Decisiones: `DRACULA_DECISIONES.md` (lote 131) y AMB-320...AMB-323.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_131
  Ran 18 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
  test_lote_dracula_130        27 OK
  test_lote_dracula_129        31 OK
  test_lote_dracula_128        19 OK
  test_lote_dracula_127        26 OK
  test_lote_dracula_126        24 OK
  test_lote_dracula_125        24 OK
  test_anular                  65 OK
  test_cancelar                41 OK
  test_cancelar_prohibir_nombre 5 OK
  test_respuestas_modos        39 OK
  test_cartas_F3_respuestas    53 OK
  test_talismanes_ordinarios   21 OK
  test_talismanes_objetivos    73 OK
  test_talismanes_declaracion_parcial 13 OK
  test_buscar_jugar_talismanes 40 OK
  test_costes                 242 aserciones, 0 fallos
  test_auditor                 81 aserciones, 0 fallos
  test_continuas               48 aserciones, 0 fallos
  test_continuas_ampliadas     34 OK
  test_jugar_cartas           111 aserciones, 0 fallos
  test_jugar_sin_coste        110 aserciones, 0 fallos
  test_barajar_en_juego        40 aserciones, 0 fallos
  test_desterrar               78 aserciones, 0 fallos
  test_modificadores_coste     35 OK
  test_reduccion_coste_carta    8 OK
  test_salida_apnap            11 OK
  test_programas             2701 aserciones, 0 fallos
  test_catalogo_fragmentos     10 OK
  test_dracula_cobertura        6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 235 | parciales 0 | pendientes 5
  Clausulas: 504 | tests: 1629
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  452/452 suites | pared 344,8 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  453/453 suites | pared 1461,8 s (EXIT=0)
```

L4 obligatoria por tocar la ventana de respuesta, Anular, los costes B2 y la
entrada en juego de permanentes anulados. `regresion` 1173,6 s (dentro de
umbral); avisos en suites largas por carga concurrente.

## Estado del catalogo

- **235/240 completas**, **0 parciales** y **5 pendientes**.
- 504 clausulas, 1629 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1186, #1196)
- `myl/engine/game.py`, `efectos.py`, `marcos.py`
- `tests/test_lote_dracula_131.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_131.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
