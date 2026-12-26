# Estrategia de pruebas: niveles, perfiles y regresión paralela

> **Estado:** aprobada por el usuario el 2026-11-02 y **ampliada el 2026-11-03** con la verificación agrupada por lote y los subagentes en paralelo (§12). Sustituye la política de
> «`run_all` completo para cualquier cambio» por una verificación por niveles,
> manteniendo la cobertura y la regla de **una prueba por cláusula**.
>
> **Fuente de verdad del estado:** `TRASPASO_ARQUITECTO.md` §5 + este documento.
> Los tiempos son mediciones del árbol actual (2 234,5 s de `run_all`, 0,70 s
> por partida) y proyecciones; se actualizarán al implementar.

## 1. Diagnóstico que justifica el cambio

La pasada completa tarda ~37 min, pero **8 suites concentran el 93,8 %**:

| Suite | Tiempo | % |
|---|---:|---:|
| `regresion` (≈3 140 partidas) | 1 760,5 s | 78,8 % |
| `robustez_f1` (200 partidas) | 127,0 s | 5,7 % |
| `fuzz` (80 × 8 000 ops) | 53,2 s | 2,4 % |
| `determinismo_hashseed` | 51,2 s | 2,3 % |
| `f3_cierre` | 35,0 s | 1,6 % |
| `mostrar_auditoria` | 28,5 s | 1,3 % |
| `batalla` | 23,6 s | 1,1 % |
| `paso_d` | 16,4 s | 0,7 % |
| Otras 168 suites (incluidas 1 318 pruebas de carta) | ~139 s | 6,2 % |

Hechos comprobados en el código:

- `tests/run_all.py:195-224` ejecuta las 176 suites **en serie** por
  `subprocess.run`; no hay perfiles, filtros ni paralelismo.
- `tests/test_regresion.py:28` fija `N_PARTIDAS = 2500`, pero la suite ejecuta
  además 80 partidas de fases (246-298), 160 de determinismo (302-313) y 400 de
  legalidad (325-335): **≈3 140 partidas**.
- Cada partida es determinista por `seed=i` y `partida_id`, pero el runner **no
  imprime la semilla que falla** (`errores[dato]`, 180-187).
- Medición de cobertura: 150 partidas → 223 diseños distintos entraron en juego
  (74 % del catálogo). La curva satura: +13 diseños entre las partidas 75 y 150.
- En las 2 500 partidas solo entraron en juego **279 de 302 diseños**. Un
  subconjunto greedy de **15 semillas** cubre esos 279: el resto de la
  regresión repite combinaciones, no descubre diseños nuevos. Por eso L3 usa
  300 semillas (15 de cobertura + relleno uniforme), no 15: la diversidad de
  secuencias sigue aportando para invariantes e interacciones.
- Hay un bug documentado que **2 500 partidas no vieron** (elección a medias al
  avanzar fase, `test_regresion.py:43-45`): la regresión aleatoria no sustituye
  a la prueba dirigida.

Conclusiones:

1. El coste no está en las pruebas por cláusula; está en una única suite.
2. Reducir partidas a ciegas pierde cobertura sin ganar proporcionalmente.
3. Paralelizar las partidas conserva la cobertura y ataca el 79 % del tiempo.
4. La regresión rápida debe usar **semillas elegidas por cobertura**, no las
   primeras N.

## 2. Niveles

### L0 — Smoke (10-30 s)

- `py_compile` de los archivos tocados.
- `test_programas` (catálogo coherente).
- `test_filtros` si se toca `filtros.py`.
- La suite de la pieza o de la carta tocada.

Uso: ciclo rojo-verde mientras se implementa.

### L1 — Cláusula (segundos)

- Un `test_cNNN_<clausula>` por cláusula, con casos válidos, inválidos y límite.
- **No se elimina ni se reduce esta cobertura.**
- Se ejecuta al implementar o modificar una carta.

### L2 — Mecánica e integración (segundos/minutos)

- Suites de primitiva: `test_costes`, `test_dano*`, `test_combate_eventos`,
  `test_movimientos`/`test_disparadores_*`, `test_continuas`, `test_control`…
- Integración con las cartas afectadas.
- Se ejecuta cuando se toca una primitiva o una carta que la usa.
- Selección por nombre de suite con `run_all --suite <nombre>` (repetible).
  Un manifiesto de etiquetas queda como mejora opcional, no bloqueante.

### L3 — Regresión rápida (por lote)

- **300 partidas** completas con semillas de cobertura
  (`tests/semillas_cobertura.json`), no las primeras 300.
- `test_paso_d` (huellas de 60 partidas + escenarios).
- `robustez_f1` con 30 semillas por modo.
- `fuzz` con 10 semillas × 8 000 operaciones.
- Invariantes globales en cada partida (50 cartas, UID único, zona coherente,
  mano ≤ 9, perdedor sin Castillo).
- Objetivo del **núcleo L3** (300 partidas + `test_paso_d` + robustez/fuzz
  reducidos): ≤1 min con 6 procesos. El perfil `lote` completo, que además
  ejecuta todas las suites dirigidas, mide **7,5 min** (ver §8).

### L4 — Exhaustiva (hitos, núcleo y cierre de pieza)

- 2 500 partidas + todas las suites.
- `--con-fases` (opcional) añade las fases internas de 80 partidas de fases,
  160 de determinismo y 400 de legalidad; por defecto están fuera porque
  `test_determinismo_hashseed` y las suites dirigidas ya cubren esas áreas.
- `fuzz` completo (80 × 8 000), determinismo por `PYTHONHASHSEED`, robustez
  completa, auditor y validador.
- **Paralela** (`--jobs 10` en esta máquina): medido **9,7 min**; objetivo ≤10 min.
- Sustituye a la pasada completa actual; no se recorta la cobertura de reglas.

## 3. Perfiles del runner

```text
python tests/run_all.py --perfil smoke
python tests/run_all.py --perfil lote            # L1/L2 + L3
python tests/run_all.py --perfil completo        # L4 (por defecto)
python tests/run_all.py --perfil completo --jobs 10
python tests/run_all.py --perfil nuevo --jobs 6  # solo suites de Dracula
# fases internas de regresion (opcional):
python tests/test_regresion.py --partidas 2500 --jobs 10 --con-fases
python tests/run_all.py --suite costes --suite combate_eventos
```

- El perfil por defecto sigue siendo `completo` para no romper hábitos.
- `--suite` acepta el nombre de la suite (el primer campo de `SUITES`).
- `--jobs N` propaga el paralelismo a `test_regresion`, trocea las suites largas
  y reparte los grupos en un pool de procesos.
- `--sin-fragmentar` desactiva el troceo por semillas; `--sin-agrupar` aísla
  cada suite (el perfil `completo` ya lo hace salvo `--agrupar`).
- `--actualizar-tiempos` guarda la línea base del perfil y
  `--estricto-tiempos` convierte en fallo una subida >15 % en las suites largas
  o >20 % en el resto.
- El runner imprime un resumen por suite y **las semillas fallidas**.

## 4. Matriz de ejecución por tipo de cambio

| Cambio | Mínimo obligatorio | Antes de commit |
|---|---|---|
| Documentación / comentarios | `py_compile` + validador | L0 |
| Datos de una carta / una cláusula | L1 + suite de la carta + `test_programas` + `test_paso_d` | L0 + L1 |
| Mecánica compartida (filtros, daño, movimientos, continuas…) | L1/L2 afectadas + `test_costes` si aplica | L3 |
| Núcleo: costes, movimiento, APNAP, combate, control, estado | L1/L2 + `test_paso_d` + auditor | **L4 completo** |
| Cierre de una pieza de F4 | L1/L2 + auditor + validador | **L4 completo** |
| Cambio de huellas o de criterios CP | L1/L2 + `test_paso_d` + validador | **L4 completo** + justificación de huellas |

Reglas adicionales:

- `test_costes.py` sigue siendo obligatoria siempre que el cambio afecte a
  costes o a sus dependencias.
- Un fallo aleatorio **se convierte en test dirigido** en `tests/regresiones/`
  antes de cerrar la incidencia.
- No se excluyen semillas ni se retiran tests para poner en verde.
- Las huellas `tests/paso_d_referencia.json` (históricas) no se regeneran. Los
  escenarios se comparan con ellas; las partidas completas, con
  `tests/paso_d_referencia_vigente.json`, que se regenera con
  `python tests/test_paso_d.py --regenerar-vigente` solo tras demostrar que la
  diferencia viene del cambio de regla.

## 5. Reproducibilidad

- `test_regresion` imprime `seed`, `partida_id` y el comando para repetir:
  `python tests/test_regresion.py --desde <seed> --partidas 1`.
- Si una activada se ofrece pero el motor la rechaza (`habilidad_no_activada`,
  umbral del 0 %), el arnés la descarta para esa decisión y elige otra acción.
  Es una red de seguridad: el cierre inválido ya no se ofrece (REG-003
  corregido en `_acciones_de_eleccion` con `validador_cierre`).
- `test_fuzz` imprime la semilla del primer fallo y acepta `--shard k/n`.
- `test_robustez_f1` acepta `--partidas`, `--shard k/n`, `--json` y
  `--exigir-cobertura`; sin `--shard` mantiene su modo unittest.
- `test_determinismo_hashseed` acepta `--shard k/n` y compara las cuatro
  semillas de hash dentro del shard.
- `tests/regresiones/` registra `{id, bug, seed, comando, fecha, suite}`.

## 6. Paralelismo

- `test_regresion` reparte bloques de semillas entre procesos
  (`ProcessPoolExecutor`), con agregación determinista de resultados.
- Cada partida es independiente: `Game` propio, `Random` local, `CardDb` de
  solo lectura.
- `run_all` trocea `robustez_f1`, `fuzz` y `determinismo_hashseed` por semillas
  (2 shards en L3, hasta 4 en L4) y agrega la cobertura al final; así una suite
  larga no deja a los demás procesos esperando. La cobertura de robustez se
  comprueba sobre la suma de todos los shards, no por shard.
- Las suites pequeñas se agrupan en workers persistentes (`tests/_runner_agrupado.py`)
  en L3 y en el perfil `nuevo`; L4 las aísla por defecto. Nunca se mezclan
  suites de Ángeles y Demonios con Dracula en el mismo worker, porque
  `filtros.construir_grupos` es estado global del proceso.
- `CardDb.load` y `cargar_catalogo` memorizan por proceso con firma
  (mtime/tamaño) y devuelven copias independientes; un cambio en disco invalida
  la caché.
- Criterio de aceptación: 100 semillas en serie y en paralelo dan el mismo
  veredicto y la misma traza de eventos.

## 7. Estimación

| Estrategia | Por lote | Total 40 lotes |
|---|---|---|
| Actual (todo completo) | 37 min | ~24,7 h |
| L3 por lote + L4 cada 6 | ~3,5 min | ~6 h |
| **L3 por lote + L4 por cierre de pieza** | ~3,5 + 9,7 min | **~7-8 h** |

Medido: el `lote` completo en paralelo tarda **202,3 s (3,4 min)**; la **L4
completa, `--jobs 10`, tarda 579,9 s (9,7 min)** con 180/180 suites y la
regresión de 2 500 en 441 s. La pasada completa antigua era 1 645,5 s (27,4 min)
aun con la regresión parcialmente paralela; la serie pura era ~37 min.
Con la optimización de rendimiento del motor (−35/−50 %) ambas bajarían a la
mitad.

## 8. Estado de implementación (2026-11-02)

Implementado en el árbol de trabajo:

- `tests/test_regresion.py`: `--partidas`, `--desde`, `--jobs`, `--semillas`,
  `--con-fases` (opt-in); impresión de **semilla y comando** por fallo; RNG
  local por partida (REG-002); reparto de bloques con `ProcessPoolExecutor`
  (con `--semillas` reparte sublistas, no rangos contiguos).
- `tests/run_all.py`: `--perfil {smoke,lote,completo}`, `--suite`, `--jobs`.
  Con `--jobs > 1`, la regresión corre en paralelo y el resto de suites en un
  pool de procesos.
- `tests/test_fuzz.py`: `--seeds`, `--ops`.
- `tests/test_robustez_f1.py`: `ROBUSTEZ_PARTIDAS` (30 en perfil `lote`).
- `tests/regresiones/`: REG-001, REG-002 y REG-003.
- `tools/seleccionar_semillas.py` y `tests/semillas_cobertura.json`.

Medición de la mejora:

| Modo | Tiempo |
|---|---:|
| regresión 60 partidas, serie | 41,3 s |
| regresión 60 partidas, 6 procesos | 12,7 s |
| regresión 2 500 partidas, 10 procesos | 441,0 s (dentro de L4) |
| `run_all --perfil lote --jobs 6` (179 suites) | 202,3 s |
| `run_all --perfil completo --jobs 10` (180 suites) | **579,9 s (9,7 min)** |
| `run_all --perfil lote` serie (antes del pool) | 441,3 s |
| `run_all` completo, 6 procesos (antes del pool) | 1 645,5 s |

La pasada completa con `--jobs 10` y suite-pool está en medición final; la
proyección es ~11-12 min. La caché de `_cargar_programas` se adoptó el
2026-11-20: `cargar_catalogo` lee cada fragmento una sola vez por firma y
devuelve copia profunda; `CardDb.load` memoriza el parseo y copia los
diccionarios mutables. Ver §12.

## 9. Riesgos y compensación


- **Bugs raros de interacción:** se compensan con L3 de cobertura, L2 dirigidas
  por área, invariantes globales y L4 en cada cierre de pieza.
- **Paralelismo no determinista:** se valida serial vs paralelo antes de
  adoptarlo; si falla, se vuelve a serie sin cambiar la política.
- **Ventana de bisect:** un commit por pieza coherente; L4 en cada cierre.
- **Semillas de cobertura sesgadas:** se recalculan tras cambios grandes del
  catálogo y se guardan con fecha y métrica de cobertura.

## 10. Criterios de aceptación

1. Serial vs paralelo: mismos fallos y misma traza en 100 semillas.
2. L4 detecta los mismos fallos que el runner anterior en un commit con fallos
   conocidos.
3. `test_paso_d` pasa sin regenerar huellas.
4. Un fallo imprime semilla y comando de repetición.
5. L4 ≤10 min con 10 procesos (medido 9,7 min); núcleo L3 (300 + paso_d +
   robustez/fuzz) ≤2 min con 6 procesos; perfil `lote` completo ≤4 min (medido
   3,4 min).
6. Ninguna suite ni `test_cNNN_*` se elimina.
7. Las 300 semillas de L3 cubren ≥95 % de los diseños que aparecen en 2 500.
8. Auditor, validador y reimpresiones siguen en verde.

## 11. Flexibilidad permanente: optimizado por defecto, clásico cuando convenga

> **Decisión del usuario (2026-11-02), vigente por el resto del proyecto.**
> El método optimizado es **preferente, no obligatorio**. Esa flexibilidad es
> parte de la política, no una excepción tolerada.

### 11.1 Regla

1. **Por defecto** se usa el método optimizado: L0/L1 mientras se implementa,
   L3 (`--perfil lote --jobs 6`) al cerrar lote y L4
   (`--perfil completo --jobs 10`) en núcleo, cierres de pieza y cambios de
   huellas/CP.
2. **Cuando el riesgo lo justifique**, se escala al **método clásico**:
   `--jobs 1` (ejecución en serie) y/o `--con-fases` (fases internas completas
   de 80 partidas de fases, 160 de determinismo y 400 de legalidad).
3. No hace falta autorización adicional para escalar: la regla es
   **«preferir lo rápido, escalar a lo exhaustivo cuando convenga»**.
4. El motivo se anota en el registro del lote (una línea basta). Si no hay
   registro formal del lote, se anota en el mensaje de cierre.

### 11.2 Disparadores del método clásico

| Situación | Qué ejecutar |
|---|---|
| Cambio de núcleo delicado (costes, movimiento, APNAP, combate, control, estado) | L4 en serie (`--jobs 1`) |
| Duda de determinismo o de orden de hash | L4 con `--jobs 1` y `--con-fases` |
| Lote con muchas cartas o varias piezas a la vez | L4 completa con `--con-fases` |
| Defecto escapado de L3 | L4 en serie + test dirigido en `tests/regresiones/` |
| Se necesita el informe de trazabilidad de `test_regresion` | `test_regresion --jobs 1` |
| Máquina con poca capacidad (menos núcleos o poca RAM) | `--jobs 2`/`--jobs 1`, o método clásico |
| Sospecha de interacción no determinista entre suites | suites afectadas en serie (`--suite`, `--jobs 1`) |

### 11.3 Lo que **no** cambia

- La serie y el paralelo ejecutan **los mismos tests y las mismas semillas**.
- No se recorta la cobertura para ganar velocidad: 2 500 partidas en L4, fuzz
  completo y todas las suites siguen siendo obligatorios en su nivel.
- No se excluyen semillas ni se retiran tests para ponerse en verde.
- El resultado esperado es idéntico; si serie y paralelo discrepan, **manda la
  serie** y se investiga la discrepancia antes de seguir.

### 11.4 Criterio de revisión

La flexibilidad se revisa si aparece una discrepancia serie/paralelo, si un
defecto escapa de L3 de forma repetida o si cambia el hardware de referencia.
En esos casos se endurece el nivel por defecto; nunca se elimina la opción de
escalar al método clásico.

## 12. Verificación agrupada por lote y subagentes (usuario, 2026-11-03)

### 12.1 Motivo

La verificación por carta consumía el 60-70 % del tiempo de reloj:
medido en este árbol, **L3 ≈ 12-16 min** (`--perfil lote --jobs 6`) y
**L4 ≈ 20-35 min** (`--perfil completo --jobs 10`). Con 41 diseños sin
entrada y 75 parciales por delante, repetir L3+L4 por carta hacía inviable
terminar el catálogo en un plazo razonable.

Además, el propio §2 ya definía **L3 «al cerrar un lote»** y
**L4 «antes de commitear cambios de núcleo»**; la práctica de
ejecutar ambas por carta era más estricta que la norma, no menos.

### 12.2 Regla adoptada

| Situación | Verificación |
|---|---|
| Lote de hasta ~8 cartas que **no toca** `myl/engine/*` (solo `datos/programas/*.json`, tests y documentación) | Por carta: `test_cNNN_*` + `test_programas` + `test_catalogo_fragmentos` + suites dirigidas de impacto. **Una L3 al cerrar el lote** y **una L4 al cierre del lote**. |
| Lote que **toca el núcleo** (costes, movimiento, APNAP, combate, control, estado, continuas, elecciones) | **L3 y L4 inmediatas**, como antes. |
| Cambio exclusivamente documental o de comentarios | L0 + validador. |

Reglas de cierre de lote:

1. Las cartas se agrupan **por capacidad**, no por número (ver
   `PLAN_LOTES.md`).
2. El lote se anota en `TRASPASO_ARQUITECTO.md` con número de cartas,
   suites añadidas y **tiempos reales** de L3/L4.
3. Si un lote mixto toca el núcleo, se separa: primero el cambio de motor
   con su L3+L4, después las cartas que lo usan como lote de datos.

### 12.3 Subagentes en paralelo

Se autoriza lanzar subagentes para cartas **independientes**, con estas
condiciones:

- **Sin commits** y **sin tocar** `myl/engine/*` ni los ficheros compartidos
  (`tests/run_all.py`, `tests/test_programas.py`,
  `AMBIGUEDADES_Y_DEFAULTS.md`, `TRASPASO_ARQUITECTO.md`): los registra el
  arquitecto.
- Cada subagente entrega `datos/programas/<carta>.json` +
  `tests/test_<carta>.py` y el resultado de su propia suite.
- El arquitecto **revisa el diff**, integra y ejecuta **una única**
  verificación por lote. La calidad sigue siendo responsabilidad del
  arquitecto.
- Un subagente que necesite motor nuevo **se detiene y lo reporta**; no
  improvisa capacidades.

### 12.4 Lo que **no** cambia

- **Una prueba por cláusula** (`test_cNNN_*`) para cada carta, con casos
  válido, inválido y límite.
- No se retira ningún test ni se excluye ninguna semilla.
- L4 sigue siendo obligatoria **antes de commitear** cambios de núcleo.
- Un fallo aleatorio se registra en `tests/regresiones/` y se convierte en test
  dirigido.
- `test_costes` sigue siendo obligatoria si el cambio afecta a costes o a sus
  dependencias.

### 12.5 Medición de referencia (lote 1)

Lote 1 (cartas #263 y #092, con cambio de núcleo en `desterrar` y en
`perder_habilidad`):

| Comprobación | Resultado |
|---|---|
| Suites de carta + impacto | 6 + 7 tests, `test_programas` 2289 aserciones 0 fallos |
| L3 al cerrar | **214/214 suites, 703,3 s** |
| L4 al cerrar | ver `TRASPASO_ARQUITECTO.md` §5 (registro del lote) |

Frente a la práctica anterior (L3+L4 por carta), el ahorro medido en un lote
de 2 cartas es de una pasada completa de L4 (~20-35 min); en lotes de 6-8
cartas el ahorro es proporcional al número de cartas.

### 12.6 Riesgos y compensación

- **Fallo que aparece a mitad de lote:** se detecta en L3/L4 del cierre; el
  coste de localizarlo es mayor, pero el lote es pequeño (8 cartas) y cada
  suite de carta ya se ejecutó. Si aparece, se añade el test dirigido y se
  repite el cierre.
- **Subagente con criterio propio:** se neutraliza con la revisión del diff y
  con la prohibición de tocar motor y registros compartidos.
- **Carrera de ficheros con L4 en curso:** no se edita el árbol mientras
  corre una verificación; si hay que preparar trabajo, se hace en
  borradores fuera del repositorio y se aplican al terminar.

## 13. Optimización del runner (2026-11-20)

Se implementaron seis mejoras sin recortar semillas ni tests:

1. **Shards por semillas** en `robustez_f1`, `fuzz` y `determinismo_hashseed`
   (`--shard k/n`). El runner usa 2 shards en L3 y hasta 4 en L4. La cobertura
   de robustez se agrega de todos los shards antes de exigirla.
2. **Workers persistentes** para suites pequeñas en L3 y en el perfil `nuevo`
   (`tests/_runner_agrupado.py`). L4 las aísla salvo `--agrupar`.
3. **Caché por proceso** de `CardDb` y del catálogo, con invalidación por
   `mtime`/tamaño y copias independientes por llamada.
4. **Perfil `nuevo`** para las suites de Drácula (terreno, cobertura y lotes).
5. **Manifiesto de cobertura** de las 240 cartas
   (`tools/manifiesto_cobertura_dracula.py` + `DRACULA_COBERTURA.*`).
6. **Línea base de tiempos** por perfil (`tests/linea_base_tiempos.json`),
   con aviso >20 % y `--estricto-tiempos`.

Mandos nuevos:

```text
--perfil nuevo
--sin-fragmentar
--agrupar / --sin-agrupar
--actualizar-tiempos
--estricto-tiempos
```

Medición de esta máquina (Ryzen 5 7500F, 12 hilos):

| Pase | Antes | Ahora |
|---|---:|---:|
| L3 `--perfil lote --jobs 6` | ≥365,8 s (cota inferior) | **317,1 s** |
| L4 `--perfil completo --jobs 10` | ≥1 659 s (cota inferior) | **1 352,3 s** |
| `robustez_f1` (L4) | 521,7 s | **207,0 s** |
| `fuzz` (L4) | 206,7 s | **95,0 s** |
| `determinismo_hashseed` (L4) | 208,0 s | **116,8 s** |

La regresión de 2 500 partidas sigue siendo el 81 % de la pared de L4
(1 099,7 s); el troceo optimiza la cola del pool, no la regresión. El detalle,
los riesgos y las mediciones completas están en
`Documentacion/jugabilidad/OPTIMIZACION_PRUEBAS_2026_11_20.md`.
