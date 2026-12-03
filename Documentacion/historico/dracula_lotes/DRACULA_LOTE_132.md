# Lote 132 de Dracula - Estaca en el Corazon y Pedrenyal

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1030 | Estaca en el Corazon | 4 | 12 |
| 1104 | Pedrenyal | 2 | 12 |

Balance: **2 completas nuevas** y **24 pruebas**. Quedan 3 pendientes para
cerrar las 240.

## Implementacion

### #1030 ESTACA EN EL CORAZON

- «No puede ser Anulado» impreso.
- Limite de una copia por turno al jugarla (`limites` `jugar_por_turno`, por
  nombre).
- `permitir_activar_fuera`: permiso de UN SOLO USO para activar una habilidad
  ACTIVADA de una carta de coste IMPRESO <=2 en Cementerio o Destierro de
  cualquier jugador, resuelta bajo quien activa. No relaja ventanas, condiciones
  ni pagos, se agota al declarar una activacion valida y nunca permite jugar la
  carta (AMB-324).
- `ganar_control(todas, de:cualquiera, a:dueno, filtro:no_oro)`: devuelve a su
  dueno toda carta en juego que no sea Oro (AMB-325).

### #1104 PEDRENYAL

- Continua de portador: +2 de Fuerza e Indestructible (la palabra clave tambien
  esta impresa en el Arma).
- Activada de respuesta al evento `afectar_carta` (efecto oponente vigente que
  preve afectar alguna carta) con condiciones `portador_afectado` y
  `hay_portador_alternativo` (AMB-326).
- Coste «Descartar una carta»; efecto `cambiar_portador` (validacion atomica,
  eleccion entre portadores legales, sin preguntar si solo hay uno) y robar una
  (AMB-327).

## Nucleo

- `myl/engine/state.py`: `permisos_activar_fuera`.
- `myl/engine/game.py`: `_permiso_activar_fuera`, plumbing de `jugador` en la
  evaluacion/declaracion de activaciones, consumo del permiso, evento
  `afectar_carta` en respuestas y oferta de activaciones fuera del juego.
- `myl/engine/efectos.py`: verbos `permitir_activar_fuera` y
  `cambiar_portador`.
- `myl/engine/condiciones.py`: `portador_afectado` y
  `hay_portador_alternativo`.

Decisiones: `DRACULA_DECISIONES.md` (lote 132) y AMB-324...AMB-327.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_132
  Ran 24 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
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
  test_anular                  65 OK
  test_cancelar                41 OK
  test_control_ganar           58 OK
  test_f1_control              17 OK
  test_portar_armas_ab         28 OK
  test_portar_armas_b5         10 OK
  test_arrastre_armas          OK
  test_keywords                39 aserciones, 0 fallos
  test_keyword_reglas          22 aserciones, 0 fallos
  test_auditoria_habilidades   16 OK
  test_auditoria_habilidades_catalogo 13 OK
  test_oro_jugar_o_activar      6 OK
  test_salida_apnap            11 OK
  test_programas             2701 aserciones, 0 fallos
  test_catalogo_fragmentos     10 OK
  test_dracula_cobertura        6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 237 | parciales 0 | pendientes 3
  Clausulas: 507 | tests: 1653
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  453/453 suites | pared 344,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  454/454 suites | pared 1485,5 s (EXIT=0)
```

L4 obligatoria por tocar activaciones fuera del juego, respuestas
`afectar_carta`, portadores y control global. `regresion` 1197,2 s (dentro de
umbral). El aviso de `catalogo_fragmentos` era carga: en solitario mide 0,7 s.

## Estado del catalogo

- **237/240 completas**, **0 parciales** y **3 pendientes** (1035, 1078, 1194).
- 507 clausulas, 1653 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1030, #1104)
- `myl/engine/game.py`, `efectos.py`, `condiciones.py`, `state.py`
- `tests/test_lote_dracula_132.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_132.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
