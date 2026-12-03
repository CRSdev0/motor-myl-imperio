# Optimización de pruebas y suites — 2026-11-20

**Alcance:** runner de pruebas, caché de catálogo/base, perfil de la edición
Drácula y manifiesto de cobertura. No cambia reglas ni cartas.

## 1. Resumen

| # | Mejora | Estado | Dónde |
|---:|---|---|---|
| 1 | Troceo por semillas + shards en paralelo | Hecho | `test_robustez_f1.py`, `test_fuzz.py`, `test_determinismo_hashseed.py`, `run_all.py` |
| 2 | Agrupación de suites pequeñas en workers persistentes | Hecho | `tests/_runner_agrupado.py`, `run_all.py` |
| 3 | Caché por proceso de `CardDb` y del catálogo | Hecho | `cards.py`, `catalogo.py` |
| 4 | Perfil `nuevo` para Drácula | Hecho | `run_all.py` |
| 5 | Manifiesto de cobertura de las 240 cartas | Hecho | `tools/manifiesto_cobertura_dracula.py`, `DRACULA_COBERTURA.*` |
| 6 | Medición por suite y por partida + línea base | Hecho | `run_all.py`, `test_regresion.py`, `linea_base_tiempos.json` |

## 2. Troceo por semillas

Las tres suites largas aceptan `--shard k/n` y reparten su trabajo:

```text
python tests/test_robustez_f1.py --partidas 100 --shard 1/4 --json salida.json
python tests/test_fuzz.py --seeds 80 --shard 1/4
python tests/test_determinismo_hashseed.py --shard 1/4
```

- `robustez_f1` usa rangos contiguos y balanceados; cada shard escribe su
  cobertura y sus fallos en JSON. El runner suma los contadores de todos los
  shards y comprueba la cobertura **agregada** (`jugada_anulada`,
  `habilidad_cancelada`, `etb_dispara`, `respuestas_en_ventana`): trocear no
  rebaja el criterio de cierre.
- `fuzz` reparte semillas por saltos (`k, k+n, ...`) para no sesgar razas.
- `determinismo` reparte las 24 partidas y compara las cuatro semillas de hash
  dentro de cada shard; la comprobación del auditor se hace una sola vez.
- En L3 se usan 2 shards; en L4 hasta 4 (nunca más que `--jobs`).

## 3. Agrupación en workers persistentes

`tests/_runner_agrupado.py` ejecuta varias suites pequeñas en un mismo proceso
con `runpy.run_path(..., run_name="__main__")`, captura su salida y escribe una
línea JSON por suite (con `flush`), de modo que un timeout conserva lo ya
ejecutado.

- Se activa por defecto en `lote` y `nuevo`; en `completo` cada suite sigue
  aislada salvo `--agrupar`.
- No se agrupan las suites largas ni las que ya reparten su propio trabajo.
- Las suites de Ángeles y Demonios y las de Drácula van en grupos separados:
  `filtros.construir_grupos` es estado global del proceso.
- Si una suite falla dentro del grupo, el runner imprime su salida y se puede
  reproducir con `python tests/<archivo>.py`.

## 4. Caché por proceso

Medido en esta máquina (20 llamadas):

| Operación | Antes | Después |
|---|---:|---:|
| `cargar_catalogo()` | ~44 ms/llamada | ~13 ms/llamada |
| `CardDb.load()` | ~6,8 ms/llamada | ~0,7 ms/llamada |
| `_cargar_programas(db)` | ~45 ms/llamada | ~12,8 ms/llamada |

Cambios:

- `catalogo.py` lee cada fragmento **una vez** por firma `(nombre, mtime, tamaño)`.
  Antes lo leía tres veces (cartas, `reemplaza`, `extensiones`): con 125
  fragmentos eran ~375 aperturas por partida.
- `cargar_catalogo` memoriza la fusión y devuelve `copy.deepcopy`, para que cada
  partida pueda mutar sus entradas sin contaminar la caché.
- `CardDb.load` memoriza el parseo del SQLite y copia `_defs`, `edicion` y
  `ediciones` por instancia; los `CardDef` son inmutables y se comparten.
- `tests/test_cache_catalogo_db.py` fija aislamiento e invalidación por cambio
  en disco.

## 5. Perfil `nuevo`

```text
python tests/run_all.py --perfil nuevo --jobs 6
```

Selecciona las suites cuyo nombre o archivo contiene `dracula`
(`dracula_terreno`, `dracula_cobertura` y los futuros `test_lote_dracula_XX`).
No ejecuta Ángeles y Demonios. Agrupa las suites pequeñas en un worker de la
edición.

## 6. Manifiesto de cobertura

```text
python tools/manifiesto_cobertura_dracula.py
python tools/manifiesto_cobertura_dracula.py --check
python tools/manifiesto_cobertura_dracula.py --check-actualizado
```

Cruza `myl_dracula.sqlite`, `datos/programas_dracula/` y los
`test_cNNNN_<clausula>` de `tests/`. Genera:

- `Documentacion/jugabilidad/DRACULA_COBERTURA.json`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.md`

`tests/test_dracula_cobertura.py` verifica 240 cartas, numeración 1001..1240,
catálogo sin sobrantes/faltantes, que no haya completas sin un test por
cláusula, que los textos de las completas coincidan con el impreso y que el
manifiesto esté al día. **Si un lote implementa una carta y no regenera el
manifiesto, la suite falla con la instrucción exacta.**

Estado actual: 240 pendientes, 0 completas, 0 cláusulas declaradas.

## 7. Medición

- El runner imprime el tiempo de cada suite y, al final, suma y **pared**.
- `test_regresion` imprime `ms/partida`; robustez y fuzz imprimen
  `ms/partida` y `ops/s`.
- `tests/linea_base_tiempos.json` guarda la línea base por perfil y máquina
  (`cpu`, `jobs`, fecha, tiempos). En cada pase se avisa si una suite sube
  >15 % (robustez/fuzz/determinismo) o >20 % (resto) y tarda >2 s más;
  `--estricto-tiempos` lo convierte en fallo.
- Las suites troceadas se comparan por el **mayor shard** (coste real de la
  unidad de trabajo), no por la suma.

## 8. Resultados

### L3 — `--perfil lote --jobs 6` (final)

| Métrica | Antes (árbol previo) | Ahora |
|---|---:|---:|
| Suites | 315 | 317 |
| Suma del resumen | 1 388,0 s | 807,9 s |
| Pared | ≥365,8 s (cota inferior) | **317,1 s** |
| `robustez_f1` | 169,8 s | **99,1 s** |
| `fuzz` | 45,5 s | **19,8 s** |
| `regresion` (300) | 161,6 s | 191,2 s |

La L3 queda verde: **317/317**, con 39 grupos de suites pequeñas y 3 suites
troceadas. La regresión de 300 partidas domina la pared y varía con la carga de
la máquina; el resto del pool baja porque robustez y fuzz se trocean y las
suites pequeñas comparten proceso.

### L4 — `--perfil completo --jobs 10` (final)

| Métrica | Antes (árbol previo) | Ahora |
|---|---:|---:|
| Suites | 316 | **318/318** |
| Suma del resumen | 3 200,1 s | 2 194,6 s |
| Pared | ≥1 659 s (cota inferior) | **1 352,3 s** |
| `regresion` (2 500) | 1 137,1 s | 1 099,7 s |
| `robustez_f1` | 521,7 s | **207,0 s** |
| `fuzz` | 206,7 s | **95,0 s** |
| `determinismo_hashseed` | 208,0 s | **116,8 s** |
| `f3_cierre` | 112,2 s | 99,6 s |
| `mostrar_auditoria` | 103,2 s | 45,2 s |
| `batalla` | 59,5 s | 73,5 s (varianza de carga) |

Lectura:

- El troceo reduce la cola del pool: robustez −60 %, fuzz −54 %,
  determinismo −44 %. El shard más lento es ahora el límite, no la suite entera.
- La caché de catálogo/base recorta trabajo en todas las partidas, pero la
  regresión sigue siendo el **81 % de la pared** (1 099,7 s de 1 352,3 s).
- La siguiente optimización de verdad debe atacar la regresión (más procesos,
  menos coste por partida o menos partidas con la misma cobertura), no añadir
  más shards a las suites ya pequeñas.

> La «suma del resumen» no es CPU total cuando hay shards: para una suite
> troceada se cuenta el shard más lento, no la suma de shards. Sirve para
> comparar la cola de trabajo, no como suma de CPU.

### L4 — `--perfil completo --jobs 10`

Completar con la medición final.

## 9. Cómo usar

```text
# ciclo normal
python tests/run_all.py --perfil lote --jobs 6

# cierre exhaustivo
python tests/run_all.py --perfil completo --jobs 10

# solo Drácula
python tests/run_all.py --perfil nuevo --jobs 6

# una suite larga, troceada
python tests/run_all.py --perfil completo --jobs 10 --suite robustez_f1

# sin trocear / sin agrupar (método clásico)
python tests/run_all.py --perfil completo --jobs 10 --sin-fragmentar --sin-agrupar

# actualizar la línea base tras un cambio deliberado
python tests/run_all.py --perfil completo --jobs 10 --actualizar-tiempos
```

## 10. Límites y riesgos

- **La regresión sigue siendo el cuello.** En L4 son 2 500 partidas y se
  ejecutan antes del pool porque ya usan todos los procesos. El troceo de las
  otras suites reduce la cola, no el coste de la regresión.
- **Los tiempos dependen de la máquina y de la carga.** La comparación se salta
  si cambia `cpu_count`; el umbral del 20 % es una alerta, no una medida física.
- **La agrupación comparte proceso.** Se excluyen las suites que mutan el árbol
  de ficheros o reparten su propio trabajo; si una suite nueva no es segura en
  grupo, añadirla a `SUITES_SIN_AGRUPAR`. El método clásico sigue disponible con
  `--sin-agrupar --sin-fragmentar`.
- **La caché se invalida por mtime/tamaño.** Un cambio de contenido que preserve
  ambos en el mismo proceso no se detectaría; en la práctica los tests escriben
  ficheros nuevos o cambian el tamaño.

## 11. Ficheros tocados

- `myl/engine/catalogo.py`
- `myl/engine/cards.py`
- `myl/engine/game.py` (solo `programas_dir`, ya del terreno Drácula)
- `tests/run_all.py`
- `tests/_runner_agrupado.py`
- `tests/test_robustez_f1.py`, `tests/test_fuzz.py`,
  `tests/test_determinismo_hashseed.py`, `tests/test_regresion.py`
- `tests/test_cache_catalogo_db.py`, `tests/test_dracula_cobertura.py`,
  `tests/test_runner_suites.py`
- `tools/manifiesto_cobertura_dracula.py`
- `tests/linea_base_tiempos.json`
- `Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
