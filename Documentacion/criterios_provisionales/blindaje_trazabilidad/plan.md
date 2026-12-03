# Blindaje de trazabilidad reglamentaria — plan de fases

**Estado:** Fase 1 documentada y verificada; blindaje global continúa en curso. La fase 1 no cambió motor ni reglas; la revisión localizada BR-11 corrige únicamente propagación/cierre técnico, sin adoptar lote para Mostrar.  
**Corte inicial:** 2026-10-05; auditoría localizada BR-11: 2026-10-06.  
**BR-11:** cerrada el 2026-10-06 con CP-037 (Q2) y CP-038/039/040 (Q1/Q3, Q5, Q6; ECL-001–003); ver [cierre](br11_mostrar_oro_pagado.md#cierre-br-11-2026-10-06). Las demás brechas y el blindaje global siguen en curso.  
**Alcance:** decisiones que pueden influir en partidas del motor actual; no certifica alineación universal con el DAR.

## 1. Objetivo y límites

El propósito es poder localizar resoluciones donde una interpretación adoptada influyó en una partida y comparar su presencia con resultados de mazos. La instrumentación actual tiene cobertura parcial. Un resumen sin eventos significa **«sin aplicaciones interpretativas registradas»**, no que ninguna interpretación se aplicó.

Esta fase inventaría los 93 registros canónicos de [la matriz maestra](../matriz_integracion_avisos_maestro.md), vuelve a contrastarlos con decisiones, implementación, emisores, audiencias y pruebas, y busca decisiones vigentes fuera de esos registros. El inventario detallado es [matriz_cobertura.md](matriz_cobertura.md). No se añaden emisores, pruebas funcionales ni lógica de juego en esta fase.

**Cierre de fase 1:** los 93 IDs fueron revisados individualmente y se ejecutaron las comprobaciones documentales y suites registradas en la matriz. Esto valida el inventario y las rutas cubiertas que las aserciones realmente prueban; no acredita la cobertura de todas las interpretaciones aplicadas por el motor. Las brechas BR-01–BR-11 y la cobertura parcial siguen abiertas para la fase siguiente.

Se mantienen separados:

- **DAR literal:** regla o texto consultado en `docs/dar/secciones`; solo se afirma literalidad cuando la fuente concreta lo establece.
- **Interpretación recibida:** respuesta atribuida al usuario/especialista; no implica confirmación oficial independiente.
- **Adopción del usuario:** criterio que el usuario decidió aplicar al proyecto.
- **Contrato técnico:** representación, validación, privacidad o secuenciación del motor; no se eleva automáticamente a regla ni a ambigüedad reglamentaria.
- **Estado de evidencia:** código inspeccionado, aserción existente, prueba ejecutada y cobertura de rama son cosas distintas.

Las respuestas atribuidas retrospectivamente al Especialista A no demuestran autoría ni verificación oficial. Se conserva el antecedente y se considera vigente solo la adopción que esté documentada en las decisiones actuales.

## 2. Contrato operativo de cobertura

### 2.1 Qué cuenta como aplicación

Una aplicación trazable ocurre cuando una resolución efectiva usa una decisión interpretativa adoptada para escoger, permitir, excluir, ordenar, redirigir o impedir un resultado concreto. Debe anotarse la rama y el contexto suficiente para encontrar el evento/resolución en el registro interno. Una decisión puede tener ramas cubiertas y ramas silenciosas; el estado se atribuye a la rama probada, nunca automáticamente al criterio entero.

Una consulta de pagabilidad, cálculo repetible de Fuerza/inmunidad, enumeración de acciones legales, preparación de un plan, revalidación técnica rechazada o vista de candidatas no es por sí sola una aplicación registrable. Las consultas permanecen puras. Si el resultado de una consulta alimenta después una decisión efectiva, el punto posible de registro es esa resolución, después de saber qué rama ocurrió.

Un evento exclusivamente interno (`solo_auditoria`) cubre trazabilidad de auditoría aunque no pueda mostrarse al jugador. La seguridad visual no se presume por omitir UID/nombres: criterio, escenario o mera existencia de un evento pueden revelar cartas, recursos o elecciones privadas.

### 2.2 Identidad, repetición y audiencia

Se conserva el contrato ya implementado de `EventLog`: referencia de evento propia; referencias de resolución compartidas por una misma resolución; relación padre/hija para anidamiento; acción iniciadora separada de la acción actual; captura/restauración al suspender y reanudar. Dos avisos de una operación pueden compartir resolución y conservar eventos distintos. Dos aplicaciones independientes del mismo criterio producen ocurrencias distintas. No se deduplica globalmente por criterio, turno o partida.

La audiencia se fija al emitir y no se amplía retrospectivamente por revelaciones posteriores. Vistas de jugador y pública omiten por completo eventos privados no autorizados, sin marcador, hueco de tick, contador o resumen global que filtre su existencia. En duda, la auditoría interna es preferible a un aviso visual inseguro.

### 2.3 Cobertura y análisis

El agregado distingue: (a) presencia de criterio/versión en una partida para cada mazo participante; (b) aplicación atribuida únicamente al mazo del jugador que la ejecutó; y (c) ocurrencias globales, una por evento. Partidas se cuentan una vez por ID; participaciones y resultados por asiento, incluidos espejos. Una ocurrencia no equivale a una partida. La asociación es descriptiva: no demuestra causalidad ni exploit.

Todo reporte debe incluir estado/versión de cobertura y `ausencia_garantizada=false` mientras quede una rama conocida sin instrumentar o la cobertura global sea parcial. No se interpretan datos faltantes como cero aplicaciones.

## 3. Inventario contrastado

Se revisaron individualmente los **93 IDs** actuales: 36 CP canónicos y 57 antecedentes A-D. Se conserva la clasificación documental de origen; la nueva matriz distingue esa categoría de la cobertura operacional de cada rama. La distribución de las filas maestras se mantiene como 1=20, 2=3, 3=1, 4=6, 5=28, 6=2, 7=2, 8=25, 9=6 (93 en total). Esa clasificación no es un porcentaje de cobertura.

La rama registrada para D14/D7.2 no es exhaustiva: el aviso actual se produce cuando el +1 general del Trono afecta el uso de Fuerza del bloqueador al construir el plan de daño. La bonificación también entra en `f_a` del atacante y puede cambiar daño/comparación; ese efecto no recibe actualmente su propio registro. El helper `fuerza_efectiva()` no debe emitir porque se consulta repetidamente y también sirve a vistas/cálculos. La brecha está identificada en `BR-01`; no se corrige en esta fase.

El inventario adicional identifica decisiones vigentes no representadas como CP emitidos: D15 (alcance de restricciones sin “oponentes”), D17 (secuencia de cada jugador/corte), D25 (veto preventivo del mismo Castillo de un Talismán) y D28 (contrato de Subir desde Cementerio conforme a instrucción del usuario, con pregunta normativa todavía abierta). Se registran en BR-02–BR-05. D18 y la duración técnica de D29 quedan expresamente clasificados como distinciones estructurales/contratos y no como nuevas interpretaciones solo por afectar el resultado. La revisión de ramas añadió BR-08–BR-11 para CP-020/021 en Poner en Oro Pagado y sus consumidores: BR-08/09 conservan las brechas históricas del selector directo, BR-10 fue corregida para Buscar→Oro Pagado y BR-11 sigue pendiente para Mostrar. No se crean criterios canónicos nuevos. Las referencias A-D históricas no generan una segunda etiqueta cuando el criterio vigente ya es CP canónico.

## 4. Revisión por ramas de verbos

La matriz por ID aporta rutas y evidencia. Esta tabla cruza los 14 verbos auditados con sus ramas relevantes; «sin emisor» no significa que nunca exista una interpretación, y una ruta no hereda la cobertura de otra ruta del mismo verbo.

| Verbo | Ramas operativas examinadas y trazas vigentes | Ramas sin aviso / alcance de la evidencia |
| --- | --- | --- |
| Barajar | `barajar_resto` dentro de Mirar: CP-012 se registra solo en auditoría después de mezclar interactuables con cartas protegidas conservadas en sus huecos. | Barajar genérico y selección de costes siguen contratos técnicos D27; no se registra una interpretación provisional por selección técnica. La preparación/consulta no emite. |
| Mirar | Resolución de orden (CP-010/011) y mezcla efectiva con protegidas (CP-012), `efectos._resolver_reorden_mirar` / `_resolver_reparto_mirar`. | Los tres son audit-only por privacidad. Captura/elección pendiente no emite; la cobertura corresponde al cierre efectivo probado, no a todo patrón de carta o cierre reglamentario. |
| Botar | Pago efectivo del coste Botar/Desterrar que omitió cartas protegidas (CP-009); Botar efectivo con snapshot LKI de Fuerza del ETB (CP-023). | No avisar desde cantidad/Fuerza consultiva, suficiencia, selección o pago rechazado. D17 secuencial se inventaría aparte; el aviso CP-023 no cubre otros atributos LKI. |
| Robar | Robar que omite el propio Talismán causal protegido en el Castillo (CP-008); pruebas del recorrido directo. | Robar normal, Talismán ajeno, consultas y robo natural de Fase Final no etiquetados como CP-008. D18 se clasifica como regla estructural/contrato, no como CP nuevo. |
| Destruir | Salidas pueden participar en tareas capturadas CP-001/CP-022, pero no hay emisor universal «destruir provisional». | La acción/destrucción ordinaria no hereda un aviso por disparar tareas; cada aplicación de criterio debe localizarse en su rama concreta. |
| Desterrar | Pago efectivo del coste que omite protegidas (CP-009). | El efecto ordinario de desterrar no hereda CP-009; validar recursos/protecciones no emite. Secuenciación `cada_jugador` D17 no tiene evento específico. |
| Mostrar | CP-004 es una aclaración textual: mostrar no retira ni vacía el Castillo. D25 restringe ciertas interacciones del Talismán. | Mostrar→Oro Pagado mueve y dispara ETB de forma secuencial; una elección suspende antes de mover la siguiente carta (BR-11). No se ha establecido que CP-020/021 cambien ese contrato de Mostrar; revisar su alcance antes de instrumentar. No se emite criterio por Mostrar genérico ni se extienden avisos de Buscar/Mirar a otra inspección. |
| Descartar | Descarte efectivo de una carta ajena desde la Mano física, en lote común (CP-007). CP-001 puede aparecer en su posterior bloque de tareas, bajo su propio contexto. | La selección y revelación previas no emiten. No atribuir al actor una carta cuyo tenedor físico es otro. D17 no tiene emisor propio. |
| Buscar | Movimiento efectivo de carta ajena del Castillo **a Mano** sin destino explícito/permiso (CP-005/006); Talismán causal propio omitido (CP-008); costes adicionales D19 son contrato técnico. | CP-005/006 siguen limitados a Buscar→Mano. En una única búsqueda con destino Oro Pagado y varias cartas, Buscar mueve el conjunto seleccionado que puede entrar antes de llamar al coordinador de ETB, según la interpretación provisional CP-020/021 recibida del Especialista C; el lote completo emite avisos privados delimitados. Si el ETB abre elección, todo el lote legal ya está en destino. CP-020 también se registra si completar ese movimiento causa derrota inmediata; ETB, CP-021 y pasos posteriores siguen cortados. Dos instrucciones Buscar separadas por «Luego» siguen siendo secuenciales. BR-10: discrepancia funcional y brecha de traza corregidas; no generalizar a Mostrar (BR-11) ni a Buscar→jugar. |
| Subir | Coste con origen Cementerio opera conforme al contrato explícito del usuario en D28. | CP-027 conserva consulta normativa pendiente; no hay emisor de aplicación. No declarar resuelta oficialmente la tensión del Glosario ni generalizar a cualquier salida. |
| Generar Oro | Elección efectiva del pagador entre lotes compatibles distintos (CP-016) después de débito. | Consulta de compatibilidad, coste impreso, expiración y saldo no emiten. El saldo/vista agregada no representa una elección. |
| Poner en Castillo | Orden/intercalación/arrastre efectivos después del plan confirmado (CP-013/014/015). | Preparación, selección inválida o continuación obsoleta no emite. Cubierto solo el modo de orden probado y su elector; no cada movimiento unitario. |
| Poner en Oro Pagado | El selector directo de `poner_en_oro_pagado(n>1)` y una búsqueda única hacia Oro Pagado con varias cartas mueven primero sus entradas permitidas y después llaman al coordinador común de ETB. Ambas ramas aplican los criterios provisionales CP-020/021 en los límites instrumentados y con audiencia privada. | BR-08/09 permanecen como antecedente de la brecha de traza del selector directo y sus correcciones previas. Una llamada unitaria no representa una entrada múltiple; Reserva ya está en juego y no genera ETB. Buscar→Oro Pagado queda corregido por BR-10. Mostrar→Oro Pagado conserva su secuencia propia bajo BR-11 y no hereda automáticamente CP-020/021. Ninguna ruta hereda CP-005/006, que siguen limitados a Buscar→Mano. Lotes parciales no avisan si eso pudiera revelar objetivos retenidos. |
| Poner en Juego | CP-002/003 al resolver competencia/falta inicial de Portador; CP-020/021 tras el lote efectivo de este verbo; CP-022 al iniciar ETB capturado cuya fuente ya cambió; CP-023 en el Botar LKI específico. | AV-38 identifica únicamente la rama de Poner en Juego. No cubre el selector directo de Poner en Oro Pagado ni Buscar/Mostrar a ese destino. Los eventos se restringen por privacidad y rama. La selección, preparación, bloqueos técnicos y mera captura de ETB no emiten. |

Los nombres de pruebas, predicados y emisiones existentes se enlazan por ID en [matriz_cobertura.md](matriz_cobertura.md) y en el [registro de emisores](../registro_eventos_aplicacion.md).

## 5. Decisiones D01–D32 fuera del maestro: clasificación

Se inspeccionaron las decisiones vigentes para no convertir una convención técnica o texto literal en nueva ambigüedad:

| Decisiones | Clasificación de fase 1 |
| --- | --- |
| D1–D4, D6–D7, D9, D16, D20, D24, D26 | Distinciones respaldadas por texto/regla o contratos técnicos con un punto de aplicación ya localizado. D27/CP-009, D24/CP-002/003 y D9/DAR se cruzan donde corresponde; no crear etiquetas adicionales. |
| D5 y D8 | Cálculo/normalización compartidos. Son consultas repetibles; emitir allí causaría eventos repetidos. Aplicar solo si una decisión operativa específica requiere la interpretación; D14 es una instancia especial con brecha. |
| D9-histórico | Selección automática sustituida; no usar como criterio actual. |
| D10–D13, D19, D21–D23, D30 | Contratos de arquitectura, integridad, validación o datos. No son interpretaciones reglamentarias por el mero hecho de cambiar un resultado técnico. |
| D14 | Única decisión conservadora provisional D7.2 no cubierta íntegramente por un CP canónico; detalle y emisión parcial en BR-01. El especialista respondió «NO DETERMINADO POR EL DAR»; el bono general/protección solo al atacar es default del proyecto, no regla oficial. |
| D15 | Decisión explícita del usuario sobre alcance de restricciones, registrada en BR-02. No atribuirla al Especialista A ni emitir en `restricciones_activas()`/consultas. |
| D17 | Secuencia de “cada jugador” y corte de derrota, registrada en BR-03 como contrato del proyecto con fundamento parcial en derrota inmediata; no se eleva a criterio de especialista. |
| D18 | Distinción de robo obligatorio de turno frente a efectos: se mantiene como regla estructural/contrato existente, sin nueva interpretación/evento provisional en esta fase. Evidencia debe seguir citada en su suite de Robo. |
| D25 | Interpretación recibida sobre Talismán que permanece en Castillo (CP-008 ya cubre el caso propio Robar/Buscar); el veto preventivo para otros verbos es una rama separada de BR-04 y no emite. |
| D27 | Criterio del tope protegido en costes ya está representado por CP-009. La validación de selección de Barajar es contrato técnico; no emitir por consulta. |
| D28 | Criterio de contrato aportado explícitamente por el usuario en Subir-coste; CP-027 deja abierta la confirmación normativa de “sale del juego” desde Cementerio. BR-05 separa ejecución y pregunta. |
| D29 | Texto literal del DAR respalda prioridad y fin de turno salvo instrucción expresa. CP-016 cubre la elección estratégica de créditos; la duración especial es interfaz/contrato temporal declarado, no una interpretación adicional por sí sola. |
| D31–D32 | Criterios de lote/APNAP/Armas/Oros ligados a CP-001–003/020–023; no abrir emisores duplicados. |

No hay un D12 vigente en `02_decisiones.md`; no se recrea una decisión ausente.

## 6. Persistencia y reproducción: estado real

La infraestructura suficiente para **localizar** una aplicación existe: `Game.partida_id`; `EventLog` con `criterio_provisional_aplicado`, versión/escenario, evento, resolución, padre, acción iniciadora/actual, turno, audiencia privada y aplicador; JSON de `EventLog.to_json()`/`desde_json()`; resumen exportable por partida; agregado de simulaciones con presencia por cada mazo participante, aplicación solo al mazo del ejecutor y ocurrencias globales contadas una vez.

No existe serializador completo de `Game` ni replay autoritativo a partir del EventLog. El resumen usa huella del multiconjunto de `deck_ids` y resultado, no conserva el estado ordenado completo del mazo, `CardDb`/catálogo versionado ni decisiones externas. `Game.aplicar()` conserva acciones en forma de texto legible, no un registro de entrada suficiente para reejecutar todas las decisiones. El runner de regresión deriva mazos y usa un RNG externo/política de bot; esas semillas, elecciones y versión/configuración de política no están incluidas en el resumen. La semilla del RNG del motor no basta para una reproducción completa.

Propuesta para etapa posterior: conservar/referenciar de forma durable (1) ID/resultado/turnos, (2) decklists ordenadas o referencia inmutable a ellas, (3) semilla y configuración de cada fuente de azar, (4) acciones y elecciones en forma estructurada, (5) versión del motor, reglas/DAR local, catálogo y criterios, (6) versión de cobertura y lista de ramas instrumentadas. Mantener el EventLog interno como fuente de aplicación y no duplicar un registro paralelo. Si no se adopta replay, declarar una política explícita de «recuperación de evidencia» basada en snapshots/log y sus límites.

## 7. Fases y estado

| Fase | Trabajo | Estado |
| --- | --- | --- |
| 1. Inventario y contrato de cobertura | Contrastar 93 IDs, decisiones y 14 verbos; identificar interpretaciones fuera del maestro, vacíos de rama, privacidad, persistencia y evidencia. Crear y validar la matriz. | Verificada documentalmente y con las suites indicadas en §8; no implica cobertura universal. |
| 2. Diseño de cobertura de brechas | Definir puntos efectivos seguros para BR-01–BR-11; decidir qué queda solo interno; distinguir cada aplicación de rechazo/consulta; añadir pruebas de ramas sin cobertura. No cambiar criterios. | Pendiente; no iniciar en esta entrega. |
| 3. Instrumentación localizada | Añadir eventos solo en decisiones efectivas, conservar contextos y audiencias; evitar emitir desde consultas o reanudaciones repetidas. | Pendiente de fase 2 y revisión de diseño. |
| 4. Recuperación/reproducibilidad | Completar metadatos y referencias para reconstruir evidencia; elegir serialización completa o recuperación explícitamente limitada; preservar presencia/aplicación separadas. | Pendiente; EventLog/resumen actual no es replay completo. |
| 5. Auditoría independiente de trazabilidad | Revisar una por una ramas instrumentadas/no instrumentadas, persistencia, privacidad, agregados y controles negativos. | Pendiente; no se declara cerrado el blindaje. |

### Prioridades de etapa 2

1. **BR-01 D14/D7.2 atacante:** diseñar registro posterior al plan efectivo de daño, que cubra bono del atacante solo si interviene en daño/comparación; no registrar consultas ni repetición del valor.
2. **BR-02 D15 y BR-03 D17:** clasificar si son decisiones reglamentarias provisionales o contratos secuenciales/técnicos; si se instrumentan, hacerlo en la rama de acción resuelta y con audiencia conservadora. Agregar pruebas afirmativas y controles de consulta.
3. **BR-04 D25:** distinguir intentos efectivamente rechazados por el veto del mismo Castillo de la prevalidación/predicción. Candidato inicial: auditoría interna sin identidad pública.
4. **BR-05 D28:** mantener CP-027 como consulta normativa abierta; considerar solo auditoría interna de un coste de Subir desde Cementerio autorizado, sin afirmar dictamen oficial ni disparar evento de salida.
5. No abrir D18/D29 como nuevos criterios hasta demostrar una lectura realmente provisional diferente de su contrato textual/técnico vigente.
6. **BR-08/09, `poner_en_oro_pagado` directo:** evaluar traza audit-only CP-020/021 al resolver el lote de entradas efectivo; no emitir durante selección/revalidación. Tratar lotes parciales por separado y no publicar que una carta privada quedó retenida. Mantener CP-020/021 como IDs canónicos, sin duplicarlos.
7. **BR-10, Buscar → Oro Pagado:** corregido conforme a CP-020/021, incluido CP-020 cuando el lote completo provoca derrota inmediata; no consultar ni procesar CP-021/ETB después del corte. Mantener las regresiones del lote, orden, continua, suspensión, derrota y avisos privados. Dos instrucciones Buscar separadas siguen secuenciales. **BR-11, Mostrar → Oro Pagado:** continúa pendiente de revisión funcional propia; no extender la respuesta del Especialista C ni el cambio de Buscar por analogía. Buscar→jugar también queda fuera de esta decisión.

## 8. Matriz de evidencia y validación de fase 1

La [matriz](matriz_cobertura.md) lleva el estado individual de 93 filas y las brechas BR. En este corte se comprobó automáticamente la integridad de sus IDs, columnas y enlaces locales; las suites citadas verifican únicamente las aserciones que ejecutaron. No se marca una rama como verificada solo por estar descrita en el código o documento.

| Control | Evidencia ejecutada | Resultado de este corte |
| --- | --- | --- |
| 93 IDs canónicos únicos y consistencia de matriz | Parseo estructural de matriz operativa contra maestro | PASS — 93/93 IDs únicos e iguales; filas y columnas uniformes; 151 enlaces locales con destinos/anclas válidos. |
| Referencias locales citadas en filas del inventario | Comprobador de enlaces de la matriz operativa | PASS — destinos locales y anclas resuelven. |
| CP-avisos positivos/negativos y privacidad | `python -m unittest tests.test_criterios_provisionales_eventos` | PASS — 58/58. Solo cubre aserciones ejecutadas; no extiende cobertura a otros escenarios. |
| Referencias persistentes y agregación | `python -m unittest tests.test_trazabilidad_criterios` | PASS — 10/10; no demuestra replay completo de `Game`. |
| D14 cálculo puro/aviso actual | `python tests/test_continuas.py` | PASS — 48 aserciones, 0 fallos; aviso en rama de defensor y consulta pura. La rama atacante sigue sin traza (BR-01). |
| Restricciones y Trono | `python tests/test_continuas.py`; revisión del caso nominal D15 | Suite PASS; D15 sin aserción nominal de alcance global localizada, por tanto evidencia conductual específica insuficiente (BR-02). |
| Talismanes del mismo Castillo | `python tests/test_buscar_jugar_talismanes.py` | PASS — 39/39; veto de otros verbos sin emisor independiente (BR-04). |
| Costes y verbos relacionados | `python tests/test_costes.py`; `tests/test_coste_subir.py`; `tests/test_selector_subir.py`; auditorías Robar/Descartar/Desterrar; `tests/test_reglas_dictamen.py` | PASS — 194 aserciones de costes, 43/43, 25/25, 10/10, 25/25, 29/29 y 74 aserciones sin fallos, respectivamente. |
| Validador documental, normal y `--self-test` | `python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py` y la misma ruta con `--self-test` | PASS — 93 filas, 12 columnas, TR 33/33, 59/59 enlaces y resumen concordante; controles negativos del self-test rechazados. |
| Rutas Oro Pagado (corte previo a resolver BR-10) | Reproducción por API normal del selector directo para P0/P1; suites históricas `tests.test_poner_en_oro_pagado_selector`, `tests.test_buscar_oro_pagado`, `tests.test_mostrar_auditoria`; `python tests/test_costes.py` | Registro histórico: 68 + 19 + 12 tests y 194 aserciones de costes. La reproducción directa observó el lote en Oro Pagado antes del primer ETB y cero eventos CP-020/021, lo que originó BR-08/09. El resultado secuencial de Buscar→Oro Pagado descrito en ese corte quedó superado por la respuesta de C y la corrección BR-10 que sigue; Mostrar (BR-11) conserva revisión separada. |
| Estructura de inventario y enlaces actualizados | Comprobación en memoria de `plan.md` y `matriz_cobertura.md`; validador de matriz maestra normal y `--self-test` | PASS — 93 IDs canónicos únicos; BR-01–BR-11 únicos; bloques de tabla uniformes; 156 enlaces locales entre ambos Markdown con destinos/anclas válidos; validador maestro y controles negativos pasan. |
| Suite general `python tests/run_all.py` | Ejecución final de esta revisión | PASS — 74/74 suites en 140.5 s; fuzz 640,000 operaciones; regresión 2,500 partidas y 120,000 operaciones, determinismo 80/80 semillas. Una ejecución previa del mismo corte también pasó 74/74 en 172.4 s. |

### Dudas abiertas

- CP-027/D28: interpretación textual del Glosario «Subir» cuando la carta ya está en Cementerio; el contrato del usuario vigente guía el motor, pero la confirmación normativa sigue pendiente.
- CP-028 y CP-029: consulta/fallo voluntario de Buscar y elector de Mano rival en redacciones que no indican quién decide.
- BR-10: resuelto en la corrección de Buscar→Oro Pagado documentada al final: una búsqueda múltiple mueve su lote antes de los ETB; dos instrucciones separadas siguen secuenciales. BR-11/Mostrar sigue pendiente de revisión independiente y no se generaliza la respuesta del Especialista C.
- D14/D7.2: mantener el default conservador hasta una aclaración; no inferir que el bono solo aplique al defensor por el estado actual del emisor.

No se requiere respuesta del usuario para completar este inventario; estas preguntas no bloquean la documentación de rutas independientes. La fase 1 concluye con el inventario y la verificación ejecutada que se consigna arriba; no inicia automáticamente la fase 2.


## Actualización BR-10: respuesta recibida del especialista C (2026-10-05)

La consulta sobre Buscar dos Oros y ponerlos en Oro Pagado recibió respuesta: corresponde el movimiento por lote antes de ETB y la continua nueva no bloquea al otro integrante. Dos búsquedas expresamente separadas por «Luego» son secuenciales. Véase el [caso y estado](../CP-020_entradas_por_lote/caso_buscar_dos_oros.md) y el [informe archivado](../CP-020_entradas_por_lote/justificacion_especialista_C_buscar_dos_oros_entrada_por_lote.md).

Esta actualización sustituyó el estado «consulta sin respuesta» del corte anterior: respuesta interpretativa recibida; la implementación todavía no estaba corregida en ese corte. La frase pendiente anterior es histórica y queda sustituida por el resultado de la corrección registrado en matriz_cobertura.md. BR-11/Mostrar sigue separado y pendiente. No aumenta los 93 IDs canónicos ni cambia su clasificación.

## Actualización BR-10: corrección funcional y de trazabilidad en Buscar→Oro Pagado

La reproducción roja `tests.test_buscar_oro_pagado.BuscarOroPagado.test_lote_buscar_oro_pagado_mueve_todo_antes_del_primer_etb` fallaba antes del arreglo: durante la elección abierta por ETB(A), B seguía en Castillo. `_continuar_movimientos_buscar()` procesaba cada ETB dentro del bucle de movimientos. La ruta ahora captura el veto antes del lote, mueve las cartas seleccionadas que pueden entrar, y llama una sola vez a `_registrar_y_disparar_etb_lote()` para las entradas efectivas. De ese modo una elección de ETB encuentra B ya en Oro Pagado y una continua nueva no bloquea a B retroactivamente.

El mismo lote completo emite CP-020, y CP-021 si el veto posterior procede de una continua introducida por el lote. Los eventos son privados al buscador, solo se emiten después del movimiento efectivo y no se duplican al reanudar la búsqueda. Dos instrucciones Buscar separadas conservan evaluación secuencial: la primera continua puede bloquear la segunda entrada. No se cambia Mostrar→Oro Pagado (BR-11) ni Buscar→jugar.

Evidencia posterior: `test_lote_buscar_oro_pagado_mueve_todo_antes_del_primer_etb`, `test_lote_y_continua_nueva_no_bloquea_a_su_companera_en_ningun_orden`, `test_busquedas_separadas_siguen_siendosecuenciales_frente_a_la_continua`, además de los controles de aborto, derrota, barajado y costes del módulo `tests.test_buscar_oro_pagado`. La regresión roja y el recuento final de ejecución están asentados en la fila BR-10 de `matriz_cobertura.md`.

## BR-10: traza de CP-020 si completar el lote causa derrota inmediata (2026-10-06)

Una regresión nueva por `Game.aplicar(Action.habilidad(...))` confirmó para P0 y P1, y para ambos órdenes explícitos, que las dos cartas llegan a Oro Pagado y el buscador pierde cuando el movimiento vacía su Castillo, pero el emisor no registra CP-020. La causa era la guarda `st.ganador is None` alrededor del bloque que emitía CP-020 y después procesaba ETB.

La corrección separa ambos momentos: la traza CP-020 se añade después de comprobar que el lote completo se movió, aunque el movimiento ya haya establecido ganador; CP-021 solo se evalúa mientras la partida sigue activa. El corte de derrota conserva ETB, elecciones, barajado y pasos exteriores sin ejecutar. Se conserva la audiencia privada singleton del buscador y el EventLog existente.

Evidencia roja: la prueba observó cero CP-020 en 4/4 variantes. Verificación final posterior (2026-10-06): `tests.test_buscar_oro_pagado` 25/25; `tests.test_criterios_provisionales_eventos` 58/58; `tests.test_trazabilidad_criterios` 10/10; `tests/test_costes.py` 194 aserciones; `py_compile` correcto; validador normal y `--self-test` aprobados; `tests/run_all.py` 74/74 suites en 84.8 s. El detalle de cada escenario está en BR10-D01–D09 de `matriz_cobertura.md`. **Estado de esta subbrecha: corregida; la cobertura global del blindaje sigue parcial.** No cambia el criterio provisional del Especialista C ni amplía su alcance a Mostrar o Buscar→jugar.


## Auditoría localizada BR-11 (2026-10-06)

El diagnóstico y los 35 escenarios están en [br11_mostrar_oro_pagado.md](br11_mostrar_oro_pagado.md). Mostrar revela todo el recorrido requerido antes de mover; después mueve/procesa ETB por carta. La cláusula real #279 Activar Tenshi Z distingue revelación y asignación posterior de destinos. Con Oro primero, el Arma sigue en Castillo durante ETB(Oro); con Arma primero, ya está en Mano. El catálogo local no ofrece las tres redacciones exactas propuestas con dos Oros a Oro Pagado. No se traslada la respuesta de C para Buscar ni se presenta esta secuencia como defecto reglamentario confirmado.

La revisión identificó y corrigió dos defectos de transporte/cierre independientes de la simultaneidad: aborto/error síncrono del ETB se ignoraba, dejando ejecutar destinos siguientes y exterior; tras dos elecciones anidadas el corte funcionaba, pero faltaba cerrar/barajar Mostrar. Ambos tienen pruebas rojas previas y positivas posteriores. Se reutilizan coordinador, resultados y continuaciones comunes, conservando movimientos legítimos y corte por derrota. Sin nuevas reglas, emisores, IDs canónicos, conexiones, CardDb o cambios de completo_carta.

Estado de los 35 escenarios: 20 PASS técnicos acotados y 15 bloqueados por consulta de alcance/diseño de aviso, incluidos la UID que sale/reentra con copia nueva y el recorrido que revela una protegida. La aserción de no-movimiento de la protegida no basta para acreditar toda la protección. Los controles de privacidad, JSON/referencias y agregación genéricos pasan, pero no acreditan un aviso BR-11 todavía no adoptado.

Verificación actual: Mostrar auditoría 27/27 (15 tests nuevos); Buscar→Oro Pagado 25/25 como control; avisos 58/58; trazabilidad 10/10; Mirar continuaciones 25/25; disparadores 54/54: 199/199 en la ejecución conjunta. Mostrar 74 aserciones, elecciones 53 y costes 194, cero fallos; compilación correcta; validador normal y --self-test correctos. `python tests/run_all.py`: 74/74 suites en 84.2 s, 640.000 operaciones de fuzz y 2.500 partidas. Salidas completas enlazadas en la matriz específica. Revisión estructural propia: BR11-01–35 únicos, seis columnas, enlaces y nombres de pruebas existentes.

**BR-11 sigue abierto:** consulta concreta preparada con texto completo #279 y estado reproducible por API; falta decidir el movimiento posterior, alcance CP-020/021 y diseño seguro de aviso. No se declara completo el blindaje global.


## Incorporación de respuesta del especialista para #279 (2026-10-06)

El usuario aportó [respuesta y reporte sobre Tenshi Z](respuesta_especialista_tenshi_z.md). El especialista exige completar destinos, barajado y cierre del Talismán antes de declarar/resolver ETB(#025), en ambos órdenes físicos. La consulta Q2 del caso concreto tiene respuesta; se sustituye para ese caso el estado «sin criterio» por **respuesta recibida, implementación pendiente**. La atribución de indivisibilidad y su aplicación a #279 siguen como interpretación recibida; el cotejo del DAR fue local y no certifica un ruling externo.

Según el usuario, no hubo trabajo del implementador después de la última revisión. Esta incorporación modifica solo documentos. El reporte original se conserva íntegro. El [prompt siguiente](prompt_implementador_br11_tenshi_z.md) exige probar también el cierre de la jugada del Talismán: la reproducción anterior con fuente ya en Cementerio no verifica esa frontera. No basta con mover el conjunto antes de ETB ni con posponerlo solo hasta barajar Mostrar.

Q1/Q3/Q5/Q6 y el mapeo de trazabilidad siguen pendientes; no se amplía a Buscar/BR-10 ni se adopta la propuesta `pending_triggers` como arquitectura obligatoria. No se crean IDs canónicos o emisores y no se modifican los 93 registros ni sus clasificaciones. El detalle de BR11-06 pasa a pendiente de implementación; la matriz principal conserva 20 PASS técnicos previos, 14 bloqueados por consulta y 1 pendiente de implementación. Esos PASS y sus conteos son evidencia histórica de la auditoría, no certificación del nuevo orden. BR-11 y el blindaje global siguen abiertos.

## Implementación acotada BR-11/Q2 (2026-10-06)

El usuario autorizó implementar la respuesta recibida sobre Tenshi Z. El perfil de dos requisitos unitarios Oro→Oro Pagado y Arma/Tótem→Mano ahora completa destinos, barajado y cierre de Talismán antes de declarar/resolver ETB. Captura inmediata de copia/controlador, despacho en el contenedor mediante intérprete/coordinador y `programa_restante` existentes; sin cola global. Las APIs directas y programas anidados comparten esa frontera. No se cambia el criterio de Buscar/BR-10, varios Oros de Mostrar, CardDb, conexiones o completo_carta.

[Regresión roja](br11_tenshi_rojo.txt): dos tests y seis subcasos fallaban por Arma aún en Castillo, barajado ausente o Talismán aún en origen. La [matriz actualizada](br11_mostrar_oro_pagado.md#implementación-q2-autorizada-por-el-usuario-2026-10-06) conserva BR11-01–35 (21 PASS acotados, 14 bloqueados) y agrega quince subescenarios con pruebas concretas del perfil Q2. Se verifica cierre/mezcla antes de ETB, orden final conservado, P0/P1, ambos órdenes, propio/rival, Arma/Tótem, protección/bloqueo, derrota, errores/abortos, copia/controlador capturados, elecciones y anidamiento. Las observaciones previas son historia y no sustituyen evidencia del nuevo contrato.

No hay mapeo canónico adoptado para avisar el diferimiento Q2. Cero CP-020/021 en el perfil; no se inventa ID. El coordinador mantiene CP-022 cuando se resuelve una tarea capturada cuya fuente salió, con audiencia original y persistencia comprobadas. Esa cobertura no equivale a un aviso de diferimiento. Q1/Q3/Q5/Q6 y el mapeo/audiencia Q4 siguen pendientes. BR-11 y el blindaje global permanecen abiertos.

Verificación final nueva de Q2: **252/252 pruebas dirigidas; costes 194, Mostrar 74 y elecciones 53 aserciones; compilación y validador normal/--self-test correctos; runner 74/74 suites en 85.4 s**. [Salidas y revisión final de matriz](br11_mostrar_oro_pagado.md#verificación-final-de-la-implementación-q2-2026-10-06). El reporte original conserva su SHA256. El maestro mantiene 93 criterios; 21 PASS acotados y 14 bloqueados en las 35 filas originales, más quince subescenarios específicos de Q2. No se declara completo el blindaje global.

## Rectificación de Q2, procedencia y CP-037 (2026-10-06)

La autoría de Tenshi Z fue confirmada posteriormente por el usuario como **especialista A**. [CP-037](../CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md) cubre exclusivamente el diferimiento del perfil mixto; no se fuerza CP-020 ni se cambia Buscar de C. Las frases anteriores de mapeo/autoría pendientes son históricas. Se corrigió la dependencia de forma sintáctica: filtros declarativos de tipos equivalentes reciben Q2, sin eliminar condiciones extra ni evaluar predicados para detectar perfil. Inventario vigente 94 (37 CP + 57 A-D); corte anterior 93 preservado como historia.

[Rectificación, roja y matriz BR11-R01–R18](br11_q2_rectificacion.md): traza únicamente interna al comenzar primera tarea diferida válida, un evento por aplicación, referencias y actor persistentes. La captura pendiente no se etiqueta como despacho realizado; bloqueo, sin tareas, opcionales omitidas, error/derrota previos al despacho no avisan. Las vistas pública/P0/P1 no reciben eventos ni huecos de ticks/contadores. Resúmenes y agregados internos identifican aplicación sin inferir causalidad. Q1/Q3/Q5/Q6 siguen pendientes; BR-11 y blindaje global abiertos.

Verificación final de esta rectificación CP-037: **267 pruebas dirigidas PASS** (56 de Mostrar/auditoría, incluidas 15 nuevas Q2 y 960 variantes), costes 194, Mostrar 74 y elecciones 53 aserciones sin fallos; validador normal y `--self-test` correctos (94 IDs, 60 enlaces, 33 TR); runner posterior a la corrección del validador **74/74 suites en 90.9 s**. [Matriz de 18 escenarios y salidas finales](br11_q2_rectificacion.md#verificación-de-la-rectificación). Revisión final específica realizada; los conteos anteriores son históricos. BR-11 permanece abierto y no se resuelven Q1/Q3/Q5/Q6.
