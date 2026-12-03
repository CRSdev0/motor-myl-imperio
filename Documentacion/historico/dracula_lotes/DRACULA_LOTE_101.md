# Lote 101 de Dracula - Culto a la Muerte

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1208 | Culto a la Muerte | 3 | 11 (+5 de nucleo) |

Balance: **1 completa nueva**, **16 pruebas** (11 de la carta + 5 del verbo) y
un **cambio de nucleo acotado** en `cancelar`.

## Cambio de nucleo

- `myl/engine/efectos.py`:
  - `cancelar` admite `prohibe_activar_nombre` (booleano estricto) y
    `prohibe_activar_alcance` (`rival` por defecto o `ambos`).
  - Helper `_prohibir_activaciones_por_nombre`: registra `{nombre,
    hasta_turno, fuente}` y, con `alcance="rival"`, `{alcance, jugador}`.
  - La regla se registra SOLO si la cancelacion se aplica, tanto en la ruta
    puntual como en `_aplicar_cancelar_con_objetivo` (respuesta con ref).
- `myl/engine/game.py`:
  - `_VERBOS_REF_HABILIDAD["cancelar"]` admite los dos parametros nuevos.
  - Tabla inline de Talismanes: rama `cancelar` con `no_reutilizable`,
    `prohibe_activar_nombre` y `prohibe_activar_alcance` (antes caia en el
    conjunto vacio y #207 solo funcionaba como activada).
  - `activacion_prohibida_por_nombre` respeta `alcance="rival"` y sigue
    tratando como globales las reglas sin `alcance` (#1046).
- Por tocar `myl/engine/*` se ejecuta **L4** al cierre.

## Implementacion de la carta

- Modo 1: anula una jugada de coste B1 <= 2 que no sea Aliado y la Destierra
  por el destino del propio `anular`.
- Modo 2: cancela una habilidad en curso y, solo si se aplica, el oponente no
  puede activar habilidades de cartas con ese nombre hasta el final del turno.
- «Unica» por palabra clave impresa.
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 101) y AMB-209.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_101 tests.test_cancelar_prohibir_nombre
  Ran 16 tests ... OK

dirigidas (101, nucleo, cancelar, programas, catalogo, costes, cobertura,
terreno y #1046)
  Ran 89 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 196 | parciales 1 | pendientes 43
  Clausulas: 421 | tests: 1102
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  102/102 suites | pared 4,7 s

python tests/run_all.py --perfil lote --jobs 6
  420/420 suites | pared 349,4 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  421/421 suites | pared 1479,9 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. Los avisos de tiempos fueron por
carga; en solitario quedan en baseline `partidas_forzadas` 4,3 s,
`verificacion_fc274ea` 13,0 s, `jugar_cartas` 15,2 s, `paso_d` 20,8 s,
`batalla` 49,6 s, `determinismo_hashseed` 98,8 s y `robustez_f1` 197,2 s.
