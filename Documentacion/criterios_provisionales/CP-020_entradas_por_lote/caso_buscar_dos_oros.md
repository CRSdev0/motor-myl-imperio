# CP-020/CP-021 — Buscar dos Oros y ponerlos en Oro Pagado

Fecha de recepción: 2026-10-05. Especialista: **C**, identificado por el usuario.

## Problema y escenario

La instrucción «Busca dos Oros en tu Castillo y ponlos en tu Oro Pagado» encuentra A y B. Antes de la corrección de BR-10, Buscar movía y procesaba cada carta antes de continuar, a diferencia del selector directo de Poner en Oro Pagado, que movía el lote antes de procesar ETB. La consulta original al especialista se centró en la secuencia por lote; la revisión de trazabilidad añadió aparte la variante donde completar el lote vacía el Castillo.

Se consultó si B ya debe estar en Oro Pagado mientras el ETB de A abre una elección, y si una continua de A que impide poner cartas por efectos puede impedir la entrada de B del mismo grupo.

## Respuesta recibida del especialista C

- Corresponde el mismo criterio de lote: se buscan A y B y después entran juntas en Oro Pagado. Mientras se procesa el ETB de A, B ya está en esa zona.
- La continua nueva de A no bloquea retroactivamente a B: aplica sobre el estado resultante y sobre entradas posteriores.
- «Busca un Oro y ponlo… Luego, busca otro Oro y ponlo…» son dos etapas: A ya está en juego al intentar poner B y su continua sí puede bloquear esa segunda entrada.
- El especialista identifica el criterio como **interpretación derivada**, no como una frase literal del DAR. Alega que Buscar no está definido una a una y distingue el ruling de Napoleón sobre jugar cartas de ponerlas directamente en juego.

## Procedencia y confiabilidad

Se recibió la respuesta transcrita en el chat y el [informe aportado](justificacion_especialista_C_buscar_dos_oros_entrada_por_lote.md). El informe se copió sin alterar su contenido desde `C:/Users/Zek/Downloads/myl_buscar_dos_oros_entrada_por_lote.md`, cambiando únicamente su nombre en el archivo de destino; el original se conserva.

Por petición del usuario no se leyó ni auditó exhaustivamente el informe. Las fuentes y afirmaciones atribuidas al DAR no fueron verificadas independientemente en esta incorporación. El enlace aportado por C es [aclaraciones de interacciones de Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/). No se presenta como ruling oficial exacto del caso.

## Estado y alcance

**Criterio interpretativo recibido y adoptado provisionalmente; implementación corregida y verificada en la ruta Buscar→Oro Pagado.** La decisión no es una frase literal del DAR ni un ruling oficial específico del caso. La evidencia actual está en `tests/test_buscar_oro_pagado.py`: la regresión roja `test_lote_buscar_oro_pagado_mueve_todo_antes_del_primer_etb` y los controles de lote/continua, orden, privacidad, suspensión, derrota y búsquedas separadas. El detalle de ejecución y resultados se registra en la actualización BR-10 de `blindaje_trazabilidad/matriz_cobertura.md`.

La trazabilidad CP-020 se registra después de mover el lote completo incluso si el último movimiento provoca derrota inmediata. Esa salida de la partida no autoriza procesar ETB, consultar el veto posterior para CP-021, abrir elecciones, barajar o ejecutar pasos exteriores. Este es un contrato técnico de emisión/corte aplicado a la interpretación adoptada; no altera el texto atribuido al especialista.

Se vincula a CP-020 (movimiento del lote antes de ETB), CP-021 (continua nueva no retroactiva) y BR-10. No crea un criterio canónico nuevo ni altera los 93 IDs del inventario. No resuelve BR-11, Mostrar hacia Oro Pagado, ni generaliza automáticamente a otros destinos o a Buscar → jugar.

## Historial

- 2026-10-05: respuesta e informe recibidos del Especialista C, archivados y enlazados al maestro; sin modificación del motor en esa incorporación documental.
- 2026-10-05: BR-10 reproducido antes del arreglo; la prueba observó B aún en Castillo al suspenderse el ETB de A. Se corrigió Buscar→Oro Pagado para mover el lote antes de llamar al coordinador común de ETB. Se conservó la secuencia entre instrucciones Buscar separadas y no se extendió el criterio a Mostrar ni Buscar→jugar.
- 2026-10-06: una nueva reproducción encontró cero CP-020 cuando mover el lote completo vaciaba el Castillo. Se separó el registro de CP-020 del procesamiento posterior, preservando el corte de derrota. La regresión cubre P0/P1, ambos órdenes, audiencia, EventLog JSON y agregación; `tests.test_buscar_oro_pagado` pasó 25/25, los controles de avisos 58/58, trazabilidad 10/10 y `tests/run_all.py` 74/74. Evidencia detallada en BR10-D01–D09; la roja observó cero avisos en sus cuatro variantes antes de la corrección.

## Extensión de orden (decisión del usuario 2026-10-06)

El lote de Buscar→Oro Pagado (CP-020/021) y su audiencia no cambian. Cambia únicamente cuándo se despachan los ETB del lote: después de los movimientos, del barajado del Castillo y del cierre del contenedor, no antes del barajado (ver [CP-038](../CP-038_mostrar_lote_oro_pagado_etb_tras_cierre/caso.md#extensión-a-buscar-decisión-del-usuario-2026-10-06) y [CP-039](../CP-039_mostrar_omite_protegidas_baraja_en_huecos/caso.md#extensión-a-buscar-decisión-del-usuario-2026-10-06)). La afirmación anterior de que el ETB de A termina «antes de barajar» deja de regir. Dos instrucciones Buscar separadas siguen secuenciales.
