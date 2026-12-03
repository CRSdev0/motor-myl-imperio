# F4 etapa 0: infraestructura del catálogo y Lote 0

Fecha: 2026-10-07. Sin commits (los hace el director). Autorización: `AGENTS.md` §1.1 (F4).

## Alcance

1. **F4-0**: catálogo en fragmentos, generador de reimpresiones, plantilla de test por cláusula y métrica.
2. **Lote 0**: #150 Paladín del Fuego Blanco, #227 Vigilantes, #066 (reimpresión de #026). #226 Hidromiel queda como hueco.

## Cambios

- **Fragmentos.** `datos/programas_6b.json` se eliminó. Ahora: `datos/programas/_comun.json` (`_nota`, `_verbos`, `_constructores`), `base.json` (las 36 entradas anteriores, sin cambios), `lote0.json` (#150, #227) y `reimpresiones.json` (generado: #012, #065, #066).
- **Cargador.** Nuevo `myl/engine/catalogo.py` (`cargar_catalogo`, `cargar_fragmentos`, `ErrorCatalogo`): orden determinista (`base.json` primero, el resto por nombre), error claro si un número está en dos fragmentos (compara sin ceros: `0026` = `026`), error si un fragmento no es JSON o no tiene `cartas`. `game.py` (solo `_cargar_programas`, import y comentarios) lo usa; un catálogo roto ya no se traga en silencio. `_cargar_programas` también admite `"sin_habilidades": true` (carta sin texto de habilidad, sin programa).
- **Equivalencia con el JSON original** (comprobada una vez): `cargar_catalogo()` sobre `_comun.json` + `base.json` es `==` al contenido de `programas_6b.json` (mismos valores y mismo orden de claves). Huella: SHA-256 del `json.dumps(sort_keys=True, ensure_ascii=False)` = `f8ac2e0cfa3223ebd4208e70f7c525eab56f3112d14093956b7f715b78f2baa3` (41848 bytes originales, en el commit `74a0ec8`). No hay test permanente porque los lotes irán modificando entradas.
- **Referencias actualizadas**: tests que abrían el JSON (`test_cartas_robar_nivel1/2`, `test_cartas_botar_nivel1`, `test_mirar`, `test_mirar_trono`, `test_programas`) usan `cargar_catalogo()`; `tools/corregir_127.py` y `tools/corregir_dagon.py` (scripts de un solo uso ya aplicados) apuntan a `datos/programas/base.json`; docs vivas (`01_arquitectura`, `02_decisiones`, `04_reglas`, `CONTEXTO_AGENTES`). Los registros históricos (`estado_verbos.md`, `F1_etapa_*`, matrices) conservan el nombre antiguo a propósito. `AGENTS.md` §1.1 también cita el archivo antiguo (texto del usuario; no se tocó).
- **Reimpresiones.** `tools/generar_reimpresiones.py` (+ `--check`, `--regenerar-mapa`) y mapa `datos/reimpresiones.json`: 28 diseños con 29 reimpresiones (normalización: minúsculas, sin puntuación). El diseño es el miembro que tiene entrada; una reimpresión con entrada manual debe ser igual (salvo la nota `pendiente`; #294 difiere solo en ella). Idempotente. Efecto lateral esperado: #012 (Mammon), #065 (Trono del Cielo) y #066 ganan programa al ser copias de #069/#025/#026.
- **Plantilla y métrica.** `tests/plantilla_cartas.py` (`partida`, `colocar`, `relleno`, `jugar_desde_mano`, `poner_oro_en_reserva`, `eventos`, `PlantillaCartas`) y `tools/metricas_catalogo.py` (`--estricto`): convención `test_c<NNN>_<clausula>`; cuenta cláusulas por entrada. `base.json` y `reimpresiones.json` quedan fuera del modo estricto (anteriores a la convención; Dagon #073 aparece con 0 tests nombrados).
- **Tests de infraestructura**: `tests/test_catalogo_fragmentos.py` (fusión, duplicados, fragmentos rotos, determinismo, `--check` de reimpresiones, 28/29, métrica). `tests/test_programas.py` acepta `completo_carta` en {#073, #150, #227} y el caso `sin_habilidades`. `tests/paso_d_escenarios.py` fija un catálogo congelado (`_comun` + `base.json`) porque sus huellas de referencia son del motor previo a F4; si un lote modifica `base.json`, hay que regenerar esas referencias.

## Lote 0

- **#150** (`completo_carta: true`): una cláusula, ETB opcional con coste Descartar una carta (declarado en `coste`, pagado por `pagar_coste_disparador`) y `elegir_entre`: (a) `generar_oro` 1 con restricción «Armas»; (b) `buscar` un Arma de coste 1 (`filtro: arma_coste_1`) en `castillo_propio` o `cementerio_propio` a la mano. Criterio aplicado: CP-001 (modo en Paso A, Descartar como coste de Paso B; sin carta que descartar no es declarable; el coste pagado no se devuelve si la búsqueda no halla Arma). 9 tests `test_c150_*`.
- **#227** (`completo_carta: true`): Oro sin texto, `sin_habilidades: true`, 0 cláusulas. 2 tests `test_c227_*`.
- **#066**: entrada generada, idéntica a #026, `completo_carta: false` (duda D7.2 «mientras atacan» sin dictamen; #026 igual). Tests `test_c066_*` sobre su ETB (baraja 2, roba 3) y su continua cargada.
- **Archivo de pruebas**: `tests/test_cartas_lote0.py`, registrado en `run_all.py` junto con `test_catalogo_fragmentos.py`.

## Hueco: #226 Hidromiel (no conectada)

> **Cerrado el 2026-10-07** (ECL-011 P1): `barajar` admite `de: "elegir"` y `hasta`, y #226 está conectada y completa en `datos/programas/ecl011.json`. Ver `F4_ecl011.md`. El texto siguiente es el estado original.

«Baraja hasta tres cartas **de un Cementerio** y Roba dos»: el verbo `barajar` (`objetivo: "cementerio"`) solo toma el Cementerio **propio** (`efectos.py`, `barajar`: el mapa de orígenes no tiene Cementerio rival ni elección de Cementerio), y `repartir` exige dos verbos «Baraja y/o Destierra». Conectarla con el Cementerio propio sería un programa falso del texto, y ampliar `barajar` toca una función compartida. Se deja sin entrada y un test (`test_c226_hueco_registrado_no_esta_conectada`) lo vigila. Mismo hueco afecta a #233, #115, #062 y similares («de Cementerios»). Pasa a la cola de infraestructura (propuesta: parámetro de origen `cementerio_rival` / elección de Cementerio en `barajar`).

## Pruebas

- **Roja resumida**: con `lote0.json` apartado, `test_cartas_lote0.py` fallaba (6 failures, 2 errors); las suites del paso D fallaron al conectar cartas (huellas de partidas reales) hasta congelar el catálogo de referencia.
- **Resultados finales**: ver el cierre en el resumen de la etapa (run_all 86/86, test_costes, unittest de criterios, validador y `--self-test`, py_compile, `auditar_partidas` sin hallazgos).

## Dudas y huecos

1. **#226**: hueco descrito arriba (decisión del director: ampliar `barajar` o aceptar el criterio «un Cementerio = propio»).
2. **#150**: el texto dice «Oro para Armas»; se usa la restricción histórica `"Armas"` (Oro para jugar Armas, duración fin de turno por defecto). Si el director quiere otra duración, es un parámetro del verbo. Sin dictamen sobre si la búsqueda en «Castillo o Cementerio» debe ofrecer ambos orígenes cuando solo uno tiene Armas (el motor pregunta el origen y la búsqueda puede fallar voluntariamente en zona privada).
3. **#026/#066**: D7.2 sin dictamen; se mantiene `completo_carta: false`.
4. **Orden de elecciones de #150**: con una sola carta que descartar el pago es automático y la elección de origen aparece antes; con varias, primero se paga. Los tests lo toleran; no se juzgó como defecto.
