# Lote 120 de Dracula - Abadía de Carfax

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1048 | Abadía de Carfax | 4 | 14 |

Balance: **1 completa nueva**, **14 pruebas** y un **cambio de nucleo
pequeño** (lectura de restricciones) más un ajuste de rendimiento.

## Cambio de nucleo

- `myl/engine/continuas.py`: `fuente_bloqueada` admite `coste_N` (coste
  efectivo exacto).
- `myl/engine/condiciones.py`: condición `reserva_oro_vacia`.
- `myl/engine/game.py`: `prohibicion_mirar` evalúa las condiciones de la
  restricción (activa también la condición pendiente de Terminal P-12).
- `myl/engine/triggers.py` + `game.py`: `Registro.tiene_evento` y camino
  rápido en `disparar_ataque_declarado` para no recorrer la mesa cuando
  ninguna carta observa ese evento (rendimiento de `regresion`).
- Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion

- **Roba 2 y Baraja o Destierra una de tu Mano** al entrar o salir.
- **No afectable por cartas de coste 1** (`fuentes_bloqueadas: "coste_1"`).
- **Tus Aliados +1 de Fuerza**.
- **Sin Oros en la Reserva, el oponente no mira** (prohibición conservadora,
  AMB-255).
- Decisiones: `DRACULA_DECISIONES.md` (lote 120) y AMB-255…AMB-259.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_120
  Ran 14 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, mirar, mirar_trono,
mirar_continuacion, terminal_p12, guerrillero)
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_dracula_cobertura 6 OK
  test_mirar             0 tests (script) OK
  test_mirar_trono       4 OK
  test_mirar_continuacion 25 OK
  test_c262_terminal_p12 7 OK
  test_c282_guerrillero  6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 217 | parciales 1 | pendientes 22
  Clausulas: 475 | tests: 1387
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  441/441 suites | pared 358,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  442/442 suites | pared 1513,9 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. El camino r?pido de
`disparar_ataque_declarado` devuelve `regresion` a **1219,2 s** (ya no
aparece en los avisos). Avisos de tiempos por carga; en solitario: `partidas_forzadas` 4,5 s, `verificacion_fc274ea` 13,2 s, `determinismo_hashseed` 104,0 s y `robustez_f1` 222,4 s.

## Estado del catalogo

- **217/240 completas**, **1 parcial** (#1206) y **22 pendientes**.
- 475 clausulas, 1387 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1048)
- `myl/engine/continuas.py`
- `myl/engine/condiciones.py`
- `myl/engine/game.py`
- `myl/engine/triggers.py`
- `tests/test_lote_dracula_120.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_120.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
