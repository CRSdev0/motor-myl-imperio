# Lote 117 de Dracula - Lady Mina Harker

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1007 | Lady Mina Harker | 4 | 15 |

Balance: **1 completa nueva**, **15 pruebas** y un **cambio de nucleo
aditivo** en disparadores y continuas. **#1026** (texto identico) queda para
el lote 118 sin tocar el motor.

## Cambio de nucleo

- `myl/engine/movimientos.py`: evento `ataque_declarado` (eventos con
  `cuando`, clave `n_atacantes`, validación y coincidencia).
- `myl/engine/game.py`:
  - alta del evento en `EVENTOS_CONOCIDOS`, `EVENTOS_CON_LIMITE` y
    `EVENTOS_COORDINADOS`;
  - despacho en `_declarar_ataque` (solo ahí) mediante
    `disparar_ataque_declarado`;
  - `mano_publica_de` (consulta pura);
  - `coste_extra_por_nombre` admite `"ambos"`.
- `myl/engine/efectos.py`: `nombrar` admite `coste_extra_ambito: "ambos"`.
- `myl/engine/continuas.py`: `Aura.mano_publica` y su efecto declarativo.
- Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion

- **Buscar al entrar/salir**: una carta del Castillo propio a la Mano (0..1).
- **Ataque con un solo Aliado**: observador `ataque_declarado` (opcional) que
  nombra una carta que no sea Oro.
- **Recargo**: +1 Oro al jugarla y +1 al activar sus habilidades hasta tu
  próximo turno, por nombre (todas las copias).
- **Mano descubierta**: continua informativa `mano_publica`.
- Decisiones: `DRACULA_DECISIONES.md` (lote 117) y AMB-243…AMB-248.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_117
  Ran 15 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, nombrar,
salida_apnap, paso_d_disparadas, batalla)
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_dracula_cobertura 6 OK
  test_nombrar           26 OK
  test_salida_apnap      11 OK
  test_paso_d_disparadas 16 OK
  test_batalla           47 aserciones, 0 fallos

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 214 | parciales 1 | pendientes 25
  Clausulas: 463 | tests: 1343
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  438/438 suites | pared 344,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  439/439 suites | pared 1660,4 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. Avisos de tiempos por carga; en solitario: `partidas_forzadas` 4,4 s, `verificacion_fc274ea` 13,2 s, `jugar_cartas` 18,0 s, `regresion` 1251,0 s, `determinismo_hashseed` 101,2 s, `paso_d` 20,5 s y `robustez_f1` 206,3 s.

## Estado del catalogo

- **214/240 completas**, **1 parcial** (#1206) y **25 pendientes**.
- 463 clausulas, 1343 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1007)
- `myl/engine/movimientos.py`
- `myl/engine/game.py`
- `myl/engine/efectos.py`
- `myl/engine/continuas.py`
- `tests/test_lote_dracula_117.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_117.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
