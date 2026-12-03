# Lote 130 de Dracula - Urias y Ofrenda a los Abuelos

**Fecha:** 2026-11-25
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1064 | Urias | 3 | 14 |
| 1230 | Ofrenda a los Abuelos | 3 | 13 |

Balance: **2 completas nuevas** y **27 pruebas**, con primitivas aditivas y
camino rapido cuando no hay copias del observador en la partida.

## Implementacion

### #1064 URIAS

- Observador GLOBAL `dano_aliado`: dano de combate (un solo evento por paso,
  C4.1) y Botar de un efecto cuyo origen sea una copia en juego de tipo Aliado.
  No dispara dano rival, fuentes que no sean Aliado, dano suprimido ni Botar de
  un coste. Limite por defecto DAR 7.5 (1/turno y copia); declinar no consume
  (AMB-316).
- Coste opcional «Barajar un Aliado que controles» (`solo_en_juego`, filtro
  `aliado`).
- Conversion de UNA carta propia en juego de coste impreso <=2 y UNA de
  cualquiera de los dos Cementerios a Aliado 2 sin habilidad bajo tu control
  (AMB-317). Furia impresa.

### #1230 OFRENDA A LOS ABUELOS

- Observador `buscar` desde la Mano: dispara si el rival va a buscar en TU
  Castillo o por SEGUNDA vez en el SUYO en el turno. Se anota la busqueda antes
  del despacho y la condicion `busqueda_en` la consulta (AMB-318).
- Se juega sin pagar su coste.
- Tres modos (CP-081): buscar 2 cartas con nombres distintos en Castillo propio
  o rival y desterrarlas, o `prevenir_busqueda` (un solo uso) sobre tu Castillo,
  consumida por el gancho central de `buscar` —incluida la busqueda en curso— y
  caducada al final del turno (AMB-319).

## Nucleo

- `myl/engine/game.py`: evento `dano_aliado`, `disparar_observadores_dano_aliado`
  y `disparar_dano_de_aliado`, despacho en `_asignar_dano`; registro de
  busquedas, prevenciones y `consumir_prevencion_busqueda`.
- `myl/engine/efectos.py`: `disparar_dano_de_aliado` en `botar`,
  `prevenir_busqueda` y gancho de prevencion en el verbo `buscar`.
- `myl/engine/condiciones.py`: condicion `busqueda_en`.
- `myl/engine/movimientos.py`: `cuando` de `dano_aliado`.
- `myl/engine/state.py`: `busquedas_este_turno` y `prevenciones_busqueda`.

Decisiones: `DRACULA_DECISIONES.md` (lote 130) y AMB-316...AMB-319.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_130
  Ran 27 tests ... OK

python -B -m unittest tests.test_paso_d
  Ran 73 tests ... OK

dirigidas
  test_lote_dracula_129        31 OK
  test_lote_dracula_128        19 OK
  test_lote_dracula_127        26 OK
  test_lote_dracula_126        24 OK
  test_lote_dracula_125        24 OK
  test_costes                  242 aserciones, 0 fallos
  test_auditor                  81 aserciones, 0 fallos
  test_continuas                48 aserciones, 0 fallos
  test_continuas_ampliadas      34 OK
  test_jugar_cartas            111 aserciones, 0 fallos
  test_barajar_en_juego         40 aserciones, 0 fallos
  test_desterrar                78 aserciones, 0 fallos
  test_buscar_jugar             35 OK
  test_auditoria_buscar         49 OK
  test_cartas_oleada3_dano      34 OK
  test_dano_modificadores       13 OK
  test_dano_supresion           22 OK
  test_combate_eventos          29 OK
  test_condiciones_declarativas 19 OK
  test_cantidades_dinamicas     33 OK
  test_prevenir                 29 OK
  test_prevenir_evento          59 OK
  test_convertir                38 OK
  test_nombrar                  26 OK
  test_triggers                 OK
  test_refs_en_si_activadas      2 OK
  test_salida_apnap             11 OK
  test_programas              2701 aserciones, 0 fallos
  test_catalogo_fragmentos      10 OK
  test_dracula_cobertura         6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 233 | parciales 0 | pendientes 7
  Clausulas: 502 | tests: 1611
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  451/451 suites | pared 351,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  452/452 suites | pared 1528,6 s (EXIT=0)
```

L4 obligatoria por tocar combate/daño (`dano_aliado`), el Botar de efectos y
el verbo `buscar` con prevencion. `regresion` 1229,6 s (dentro de umbral);
avisos en suites largas por carga concurrente.

## Estado del catalogo

- **233/240 completas**, **0 parciales** y **7 pendientes**.
- 502 clausulas, 1611 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1064, #1230)
- `myl/engine/game.py`, `efectos.py`, `condiciones.py`, `movimientos.py`,
  `state.py`
- `tests/test_lote_dracula_130.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_130.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
