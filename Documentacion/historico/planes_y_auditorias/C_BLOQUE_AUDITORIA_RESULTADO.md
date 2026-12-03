# Auditoría e implementación del bloque C aceptado

**Commit:** `d068565`.

**Fecha:** 2026-11-08. **Base:** A/B `deb69b5`, `ea3e9b0`; B.5 `816e168`.
**Entrada normativa:** `C_BLOQUE_CRITERIOS_ACEPTADOS.md` (18 criterios aceptados).
**Alcance:** auditoría del motor y corrección de los criterios aceptados que no
estaban soportados. No se añadieron cartas ni se modificó `datos/programas/`.

## A. Matriz de los 18 criterios

| ID | Estado técnico | Implementación / prueba |
|---|---|---|
| C1-55 | COINCIDE, corregido | `Game._inmune_a_arma`, modos `arma`/`arma_oponente` en `fuente_bloqueada`, filtro en `alcanza_aura`. `test_c_bloque_aceptados` C1-55. |
| C1-56 | COINCIDE, ya existente | Controlador efectivo en verbos, auras y disparadas; `test_portar_armas_ab`, `test_control_ganar`. |
| C1-17 | COINCIDE, ya existente | Abu Simbel no impide jugar un Arma propia sobre un Aliado rival; nueva prueba C1-17 en `test_c_bloque_aceptados`. |
| C1-06L | COINCIDE, corregido | La inmunidad al efecto no impide la anexión; la continua del Arma se filtra. Pruebas C1-06L. |
| C2-59 | COINCIDE, corregido | `continuas.prohibe_ganar_habilidades`; bloqueo de keywords de aura y temporales, `conceder_keyword`, copia y conversión con habilidad. Pruebas C2-59. |
| C2-60 | COINCIDE | No-ganar y no-perder son independientes; prueba C2-60. |
| C2-E | COINCIDE, ya existente | La expiración de una concesión es dejar de ganar; `test_agrupar_efecto`, `test_cartas_oleada3_kwtemp`. |
| C2-P1 | COINCIDE | Protección directa `ser_destruido` no depende del bloqueo de ganancia; prueba C2-P1. |
| C2-P2 | COINCIDE, corregido | La continua se reevalúa y reanuda al cesar el bloqueo; prueba C2-P2. |
| C2-P3 | COINCIDE | Un Arma con bonificación bloqueada se puede anexar; prueba C2-P3. |
| C3-39A | COINCIDE | La continua cesa al salir el Arma antes de su disparada; prueba C3-39A. |
| C3-50 | COINCIDE por diseño existente | La tarea de salida se captura con `puede_disparar` y no se revalida por un silencio posterior; cubierto por el flujo de disparadas y las suites de silencio. |
| C3-54 | COINCIDE | La fuente silenciada no ejecuta su disparada de salida; prueba C3-54. |
| C3-39B | COINCIDE, corregido | `portador_previo` se conserva en la instantánea de salida y en la cola de Armas sin portador; `_carta_de_referencia` resuelve `portador`. Pruebas C3-39B (destrucción y pérdida de capacidad). |
| C4-35 | COINCIDE | Destrucción simultánea: A Indestructible sobrevive y X sale; prueba C4-35 en ambos órdenes. |
| C4-36 | COINCIDE | Destierro simultáneo: A Indesterrable sobrevive y X sale; prueba C4-36 en ambos órdenes. |
| C4-58A | COINCIDE | `puede_salir_del_juego` bloquea destruir, desterrar, barajar y subir; prueba C4-58A y suites de salida. |
| C4-58B | COINCIDE | El estado previo protege al portador en un lote atómico; prueba C4-58B en ambos órdenes. |

## B. Cambios de motor

| Archivo | Cambio |
|---|---|
| `myl/engine/continuas.py` | `prohibe_ganar_habilidades`; modos de inmunidad a Armas; filtro de auras; no-ganar en keywords. |
| `myl/engine/game.py` | `_inmune_a_arma`; modos propios de inmunidad; `portador_previo` en la instantánea de salida. |
| `myl/engine/efectos.py` | No-ganar en concesión/copia/conversión; referencias de contexto `portador`/`fuente`; exclusión de refs de contexto de las ranuras del Paso A. |
| `myl/engine/state.py` | Captura del portador anterior antes de desanexar y cola de salida con `portador_previo`. |
| `tests/test_c_bloque_aceptados.py` | **17 pruebas sintéticas** de los criterios. |
| `tests/run_all.py` | Registro de la suite `c_bloque_aceptados`. |

## C. Comportamiento anterior y nuevo

- Una inmunidad a efectos de Armas ahora se consulta al aplicar el efecto, no
  solo al elegir portador; la anexión sigue siendo legal si el Aliado es un
  portador estructuralmente válido.
- «No puede ganar habilidades» bloquea keywords y habilidades nuevas, pero no
  elimina las impresas, no impide portar y no anula protecciones directas.
- Una concesión continua bloqueada se reanuda si la fuente sigue vigente y cesa
  el bloqueo.
- El último portador legítimo se conserva en la salida de un Arma y puede
  usarse en la disparada «cuando salga».
- Las salidas simultáneas y «no puede salir» conservan el comportamiento ya
  existente; se añadieron pruebas de ambos órdenes.

## D. Catálogo

```text
302 cartas con entrada
294 cartas con completo_carta=true
```

No se modificó `datos/programas/` ni se añadieron cartas.

## E. Verificación

L3 (310 suites, jobs 6): **310/310, EXIT=0**, 1341,5 s.
L4 (311 suites, jobs 10): **311/311, EXIT=0**, 3286,4 s.
Auditor?a sem?ntica: **150/150, SIN HALLAZGOS**.
M?tricas estrictas: **EXIT=0, 302 entradas, 294 completas**.
La referencia `tests/paso_d_referencia.json` no se ha modificado.

## F. Límites y criterios no implementados

Se respetan los límites del documento de aceptación:

- `C1-57` no está aceptado y no se implementó.
- Los subcasos abiertos `C2-D1`, `C2-D4`, `C3-D2`, `C3-D3`, `C3-D4`,
  `C4-D1`, `C4-D3` y `C4-D4` no se convierten en reglas nuevas.
- No se alteran prioridades de disparadas pendientes, silencio o último estado
  conocido más allá de las referencias de contexto necesarias para C3-39B.
