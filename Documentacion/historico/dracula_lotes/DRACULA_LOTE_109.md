# Lote 109 de Dracula - Romualdito

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1187 | Romualdito | 2 | 18 |

Balance: **1 completa nueva**, **18 pruebas** y un **cambio de nucleo
acotado** en la prevencion del Paso D.

## Cambio de nucleo

- `myl/engine/game.py`:
  - `_VERBOS_AFECTAN_CARTA` incorpora `ganar_control` e
    `intercambiar_control`. La aplicacion ya consultaba `puede_ser_afectado`;
    lo que faltaba era la prevision de estas acciones en el Paso D.
  - `_CAMPOS_RANURA_PREVENIBLE` y `_normalizar_ranura_prevenible` admiten
    `verbos`: lista no vacia de verbos conocidos que acota la oferta de una
    ranura `accion_prevenible`. Sin `verbos`, la ranura cubre todos los verbos
    del evento como hasta ahora (aditivo).
  - `_candidatas_accion_prevenible` descarta las acciones cuyo verbo no esta
    en `verbos`.
- Por tocar `myl/engine/*` y el Paso D se ejecuta **L4**.

## Implementacion

- **Vigilia**: al comienzo de la Vigilia propia, si no hay otros Oros en la
  Reserva (`excluir_fuente`), elige Castillo propio o rival y Destierra las dos
  primeras cartas de su tope; despues Destierra hasta una carta de un
  Cementerio (0..1). Data-only.
- **Prevencion**: respuesta `prevenir` sobre un Aliado de cualquier jugador
  frente a efectos del oponente, acotada a destruir, convertir y cambio de
  control (`ganar_control`/`intercambiar_control`). Convierte Romualdito en Oro
  sin habilidad de forma permanente y omite la accion prevenida.
- Decisiones: `DRACULA_DECISIONES.md` (lote 109) y AMB-218.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_109
  Ran 18 tests ... OK

dirigidas (programas, catalogo, costes, prevenir, F3_prevenir, paso_d,
dracula_cobertura)
  test_lote_dracula_109  18 OK
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  242 aserciones, 0 fallos
  test_costes            242 aserciones, 0 fallos
  test_cartas_F3_prevenir  77 OK
  test_prevenir_8c2      83 OK
  test_cartas_F3_prevenir_8c2  79 OK
  test_prevenir_8c3      38 OK
  test_cartas_F3_prevenir_8c3  22 OK
  test_prevenir_evento   59 OK
  test_paso_d            73 OK
  test_ecl025            50 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 206 | parciales 1 | pendientes 33
  Clausulas: 443 | tests: 1224
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  430/430 suites | pared 375,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  431/431 suites | pared 1548,2 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y el Paso D. Avisos de tiempos por
carga; en solitario: `partidas_forzadas` 5,2 s, `verificacion_fc274ea` 17,1 s,
`jugar_cartas` 22,5 s, `paso_d` 25,5 s, `determinismo_hashseed` 104,6 s,
`batalla` 48,1 s, `mostrar_auditoria` 23,7 s, `robustez_f1` 190,1 s,
`f3_cierre` 61,3 s, `auditor` 23,4 s y `fuzz` 87,2 s.

## Estado del catalogo

- **206/240 completas**, **1 parcial** (#1206) y **33 pendientes**.
- 443 clausulas, 1224 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1187)
- `myl/engine/game.py`
- `tests/test_lote_dracula_109.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_109.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
