# Lote 111 de Dracula - Vukodlak

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1189 | Vukodlak | 3 | 13 |

Balance: **1 completa nueva**, **13 pruebas** y un **cambio de nucleo
aditivo** en las elecciones declarativas.

## Cambio de nucleo

- `myl/engine/cards.py`: constante `EFECTO_OPCION_ELEGIDA` (memoria de la
  opcion elegida en la copia).
- `myl/engine/condiciones.py`: condicion declarativa `opcion_elegida`
  (validacion y evaluador puro). Compara el turno registrado con el ordinal
  anterior (`st.turno - 1`) o el actual.
- `myl/engine/efectos.py`:
  - `elegir_entre` filtra las opciones por su `condicion` (falla cerrado), no
    hace nada si no queda ninguna, ofrece la unica restante y, con
    `registrar`, anota `{registro, opcion, turno}` en la fuente.
  - La resolucion de `carta: "fuente"` en `_aplicar_paso` usa el contexto
    completo, necesario cuando el paso llega tras una eleccion.
- Sin `condicion` ni `registrar`, el comportamiento de `elegir_entre` es el
  historico. Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion

- **Disparadores**: `etb` y `comienzo_turno` (`turno: "ambos"`). Cada uno abre
  la eleccion entre los dos efectos no elegidos en el turno anterior.
- **Furia**: +2 de Fuerza, Furia e Imbloqueable por el turno y Descarta una
  carta de la Mano. Furia no es palabra clave impresa: solo la concede esta
  opcion.
- **Defensa**: -1 de Fuerza e Indestructible e Indesterrable por el turno.
- **Memoria**: vive en la copia y se purga al salir de juego; una copia nueva
  vuelve a ofrecer ambos efectos.
- Decisiones: `DRACULA_DECISIONES.md` (lote 111) y AMB-220.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_111
  Ran 13 tests ... OK

dirigidas (programas, catalogo, costes, condiciones, elecciones, destruir,
cobertura, lotes 109/110, prevenir, paso_d, usar_etb, continuas)
  Ran 81 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)
  53 aserciones, 0 fallos (elecciones)
  test_cartas_F3_prevenir  77 OK
  test_prevenir_8c2        83 OK
  test_cartas_F3_prevenir_8c2  79 OK
  test_prevenir_8c3        38 OK
  test_cartas_F3_prevenir_8c3  22 OK
  test_paso_d              73 OK
  test_usar_etb             5 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 208 | parciales 1 | pendientes 31
  Clausulas: 447 | tests: 1252
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  432/432 suites | pared 344,8 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  433/433 suites | pared 1531,8 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. Avisos de tiempos por carga; en
solitario: `partidas_forzadas` 4,5 s, `verificacion_fc274ea` 13,2 s,
`paso_d` 20,3 s, `determinismo_hashseed` 104,8 s y `robustez_f1` 208,7 s.

## Estado del catalogo

- **208/240 completas**, **1 parcial** (#1206) y **31 pendientes**.
- 447 clausulas, 1252 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1189)
- `myl/engine/cards.py`
- `myl/engine/condiciones.py`
- `myl/engine/efectos.py`
- `tests/test_lote_dracula_111.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_111.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
