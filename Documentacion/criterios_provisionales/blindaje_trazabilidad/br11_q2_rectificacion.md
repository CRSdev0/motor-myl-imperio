# Rectificación BR-11/Q2 y CP-037

Fecha: 2026-10-06. Especialista A: confirmado posteriormente por el usuario; interpretación provisional, no ruling oficial. Fuente original intacta. Q1/Q3 y pendientes de protegidas/copias no se resuelven aquí.

| ID | Escenario | Esperado/fundamento | Estado | Prueba | Observado |
| --- | --- | --- | --- | --- | --- |
| BR11-R01 | Representación oro P0/P1 | Igual contrato para P0/P1; ambos destinos y mezcla antes de elección | PASS verificado | `test_q2_representacion_oro_ambos_actores` | P0/P1: ambas formas aceptadas sin error; Arma en Mano, mezcla una vez y elección abierta |
| BR11-R02 | Órdenes físicos | Ambos órdenes Oro/Arma conservan la frontera Q2 | PASS verificado | `test_q2_equivalencias_y_ordenes` | 960 subcasos cruzan ambos órdenes físicos con equivalencias, categorías, actores y requisitos |
| BR11-R03 | Arma/Tótem | Arma #043 o Tótem #044 en Mano durante ETB del Oro | PASS verificado | `test_q2_equivalencias_y_ordenes` | Mismos cruces: ambas categorías llegan a Mano; Oro en Oro Pagado antes de elección |
| BR11-R04 | String/objeto Oro | "oro" y {"tipo":"Oro"} semánticamente equivalentes | PASS verificado | `test_q2_representacion_oro_ambos_actores` | Roja en P0/P1 para objeto Oro; posterior idéntico estado y una aplicación CP-037 |
| BR11-R05 | Otras formas admitidas | Tipos puros en diez formas de Oro y seis de Arma/Tótem, sin ejecutar predicados para detectar | PASS verificado | `test_q2_equivalencias_y_ordenes` | Diez × seis × dos actores × dos órdenes × dos categorías × dos órdenes requisitos = 960 PASS |
| BR11-R06 | Tipos inversos | Alternativas Arma/Tótem con orden inverso tienen igual semántica | PASS verificado | `test_q2_equivalencias_y_ordenes` | Lista tipo [Arma,Tótem] y [Tótem,Arma] dentro de los 960 subcasos PASS |
| BR11-R07 | Requisitos inversos | Requisitos invertidos conservan destino por grupo y frontera Q2 | PASS verificado | `test_q2_equivalencias_y_ordenes` | Cada combinación de los 960 se prueba con orden normal e invertido de requisitos |
| BR11-R08 | Condiciones adicionales/predicados | Coste/predicado/distinto adicionales no se reducen; error de predicado no se reintenta | PASS verificado | `test_q2_restricciones_y_predicados_no_se_reducen` | Restricciones de coste, predicado y distinto mantienen ruta histórica sin CP-037; predicado falla una vez y no mueve |
| BR11-R09 | Entrada bloqueada | Entrada rechazada no captura ni despacha ni aplica CP-037 | PASS verificado | `test_q2_sin_aplicacion_en_bloqueos_o_sin_tareas` | Veto previo: Oro queda, Arma llega a Mano, cero ETB/CP-037 |
| BR11-R10 | Sin tareas ETB | Sin tareas no hay diferimiento trazado; detección/rechazos no emiten | PASS verificado | `test_q2_sin_aplicacion_en_bloqueos_o_sin_tareas` | #227 sin tareas: cero evento/elección; rechazo y detección pura tampoco emiten ni alteran RNG/log |
| BR11-R11 | Suspensión/reanudación | Captura pendiente no emite; inicio posterior registra una vez; no repetir movimientos/mezcla | PASS verificado | `test_q2_captura_pendiente_y_despacho_unico` | Antes de resolver menú: cero CP-037; después uno con resolución original, acción actual; un ETB/cierre/mezcla |
| BR11-R12 | Cierre Talismán | Jugada autorizada por API común cierra #279 antes de evento/ETB | PASS verificado | `test_q2_talisman_evento_tras_cierre_con_accion` | P0/P1 por Buscar/Jugar desde Destierro con fixture local: mezcla y cierre anteriores al evento; refs de partida/acción actual/resolución/evento |
| BR11-R13 | Aborto/error/derrota | Cortes antes del despacho no avisan; cortes tras inicio conservan aplicación | PASS verificado | `test_q2_cortes_preservan_aplicacion_efectiva`; `test_q2_error_anidado_reanudado_conserva_evento_unico` | Aborto/error del contenedor y última carta: cero CP-037; aborto/error/derrota en ETB iniciado: uno. Tras dos elecciones anidadas no se duplica |
| BR11-R14 | Independientes/anidadas | Una aplicación por contexto Q2, sin contaminación al anidar o ejecutar otra invocación | PASS verificado | `test_q2_independientes_y_anidadas` | Dos contextos anidados y uno independiente: tres aplicaciones, tres refs; scope liberado al terminar |
| BR11-R15 | Evento/criterio/versión únicos | CP-037, versión 2026-10-06, código estable; una emisión por aplicación iniciada | PASS verificado | `test_q2_aplicacion_tiene_evento_unico`; `test_q2_varias_tareas_comparten_aplicacion`; `test_q2_opcional_no_avisa_hasta_iniciar_tarea` | Evento único antes/después de reanudar; dos tareas con orden normal/inverso P0/P1 producen una sola aplicación; opcionales solo al iniciar |
| BR11-R16 | Privacidad/ticks/contadores | Audiencia vacía, ausente en pública/P0/P1; ningún hueco/tamaño visible por evento | PASS verificado | `test_q2_evento_interno_json_y_proyecciones` | Vistas idénticas con/sin evento interno y tras JSON; ticks consecutivos, mismas longitudes; ningún CP-037 en pública/P0/P1 |
| BR11-R17 | Persistencia JSON | JSON mantiene audiencia interna y referencias estables | PASS verificado | `test_q2_evento_interno_json_y_proyecciones` | Recarga JSON preserva datos, audiencia vacía y auditoría/referencias exactamente |
| BR11-R18 | Resumen/agregación | Actor de Mostrar atribuido, ambos mazos con presencia y global una vez; sin causalidad | PASS verificado | `test_q2_resumen_y_agregado_por_actor`; `test_q2_castillo_rival_atribuye_actor_no_controlador` | Resumen finalizado P0/P1; presencia en huellas de ambos mazos (dos participaciones); aplicación/ocurrencia global una vez. Castillo rival conserva actor distinto del controlador |

Bloque 1 revisado: roja previa `br11_q2_rectificacion_rojo.txt`: dos fallos de representación en P0/P1 y dos de evento ausente. Inventario revisado: CP-020 es lote, CP-022 conservación de tarea; ninguno cubre Q2. Se incorpora CP-037 sin sustituirlos. Audiencia exclusivamente interna ante falta de prueba de conocimiento integral de observadores/tareas.

Bloque 2 revisado: 12 pruebas específicas pasan, incluyendo 960 variantes de filtros/órdenes (10 formas de Oro × 6 de Arma/Tótem × 2 actores × 2 órdenes físicos × 2 categorías × 2 órdenes de requisitos). Los escenarios de las 18 filas tienen aserciones propias. La prueba adicional `test_q2_opcional_no_avisa_hasta_iniciar_tarea` distingue declarar/omitir de comenzar una tarea; el aviso no aparece al abrir la declaración ni al omitir. Antes de runner final no se heredan conteos antiguos.

Bloque 3 revisado: 15 pruebas nuevas Q2 específicas, 960 variantes de equivalencia y aserciones específicas de cada fila. Se añadieron omisión/aceptación de opcionales, dos tareas y orden elegido, cortes reanudados y actor distinto del controlador. La tabla se revisó con resultados concretos; estado PASS dirigido no sustituye la verificación integrada final. Q1/Q3/Q5/Q6 siguen separados.

## Verificación de la rectificación

| Comprobación | Resultado | Salida concreta |
| --- | --- | --- |
| Roja anterior al arreglo | 2 métodos, 4 fallos: objeto Oro en P0/P1 deja Arma en Castillo; aplicación sin evento en P0/P1 | [Roja](br11_q2_rectificacion_rojo.txt) |
| Mostrar/auditoría, Buscar→Oro Pagado, avisos, trazabilidad, Mirar, disparadores y Buscar/jugar Talismanes | 267 pruebas PASS; 56 de Mostrar/auditoría, incluidas las 15 nuevas Q2 y sus 960 variantes | [Suites dirigidas](br11_q2_rectificacion_suites.txt) |
| Costes | 194 aserciones, cero fallos | [Costes](br11_q2_rectificacion_costes.txt) |
| Mostrar | 74 aserciones, cero fallos | [Mostrar](br11_q2_rectificacion_mostrar.txt) |
| Elecciones y continuaciones | 53 aserciones, cero fallos | [Elecciones](br11_q2_rectificacion_elecciones.txt) |
| Validador documental normal | 94 IDs únicos, 12 columnas; 33 TR; 60/60 enlaces/anclas; resúmenes concordantes | [Validador](br11_q2_rectificacion_validador.txt) |
| Validador --self-test | Seis mutaciones inválidas rechazadas; sin escribir archivos | [Autoprueba](br11_q2_rectificacion_validador_self_test.txt) |
| Runner completo posterior al arreglo del validador | 74/74 suites, 90.9 s | [Runner final](br11_q2_rectificacion_run_all.txt) |

Se corrigió también la autoprueba del validador: su mutación negativa del resumen estaba ligada al conteo histórico clase 1 = 20. Ahora altera el conteo vigente mediante patrón y comprueba que realmente se alteró; las validaciones permanecen estrictas. Compilación de efectos, Game, tests y validador correcta. Comprobación específica de la matriz: 18 IDs únicos, seis columnas y todas sus pruebas existentes; enlaces/anclas de ficha, caso y matriz comprobados.

Bloque final revisado: las 18 filas tienen evidencia propia en la suite dirigida y fueron revisadas tras el runner final y antes del informe. PASS verificado se limita al escenario y contrato descritos, no certifica todas las interpretaciones de Mostrar. El reporte original conserva SHA256 `2BF3245FD08D981269D3452F508BE7A80761F34FF06D60D0E8B95451B7432DC8`. Q1/Q3, revelación de cartas protegidas (Q5) y sustitución de copias pendientes (Q6) continúan abiertos, al igual que BR-11 y el blindaje global.
