# CP-038 — Mostrar: lote hacia Oro Pagado y ETB tras el cierre del contenedor (BR-11/Q1, Q3)

Versión documental: **2026-10-06**. Procedencia: Especialista Claude ([ECL-001](../especialista_claude/ECL-001_mostrar_varios_oros_lote.md)); adopción provisional del director por delegación del usuario (2026-10-06). Interpretación de IA, no ruling oficial.

## Escenario

Un efecto muestra cartas del Castillo y una sola instrucción plural pone las mostradas en Oro Pagado (API: `mostrar(n>=2, filtro=…, destino="oro_pagado")` o varios requisitos con destino `oro_pagado` en la misma aplicación). Variante: el Oro A introduce al entrar una continua que impide entradas posteriores (Q3). Caso sintético: no hay carta real en `myl_vigilantes.sqlite` con esa redacción; #279 Activar Tenshi Z (un solo Oro) sigue cubierta por [CP-037](../CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md).

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:362-365` (Mostrar): las cartas «se muestran una a una»; el «una a una» se predica de mostrar, no de poner.
- `08_glosario.md:369-370`: barajar el Castillo «después de resolver el efecto».
- `08_glosario.md:591-599` (Bifrost/Rugido/Seiryu): el disparo de entrada se procesa al terminar el contenedor.
- `07_habilidades.md:33-36` (7.2): las continuas funcionan desde que la carta entra en juego.
- `08_glosario.md:340-343` (Luego). El DAR no declara atómica ni secuencial una instrucción plural de poner.

## Decisión adoptada

1. Una instrucción plural sobre el conjunto mostrado hacia Oro Pagado es un **lote CP-020**: todas las integrantes se validan contra el estado previo, se mueven las permitidas y solo después se capturan sus ETB. La continua nueva de una integrante no bloquea a sus compañeras (CP-021) y sí rige lo posterior; un veto previo bloquea a todas.
2. En **todo** Mostrar que ponga cartas en Oro Pagado, los ETB capturados se despachan después de los destinos, el barajado y el cierre del contenedor (Talismán al Cementerio, fin del programa/habilidad). Generaliza el perfil CP-037, que conserva su ID en su perfil.
3. Instrucciones separadas (pasos sucesivos) siguen secuenciales: la continua de A bloquea a B. Sus ETB se acumulan en el mismo contenedor.
4. No se implementa la gramática «por cada»; Buscar→Oro Pagado no cambia (elevado al usuario en ECL-001).

## Contrato técnico

- `efectos._mover_lote_oro_pagado_mostrar`: veto congelado antes del lote; `_mover_a_oro_pagado_comun(comprobar_prohibicion=veto_previo)`; el lote se resuelve en la posición de su primera integrante dentro del orden de revelación; derrota comprobada tras el lote.
- Captura con `Game._preparar_etb_lote(entrantes)` en un único contexto (declaración/orden conjuntos, D31) y despacho por el alcance `_alcance_mostrar_diferido` existente. Sin cola global ni coordinador nuevo. La ruta histórica de suspensión carta a carta dejó de usarse.
- CP-020 se registra si entraron al menos dos cartas (también si el lote causó derrota); CP-021 solo con partida activa, sin veto previo y con un veto posterior procedente de una integrante. A diferencia de Buscar, no se exige «paquete completo»: una integrante omitida por CP-040 o bloqueada individualmente no impide el aviso del lote efectivo.

## Emisor y audiencia

- **CP-038:** `Game._continuar_disparadores_entrada`, al comenzar la primera tarea válida de un contexto capturado por Mostrar fuera del perfil CP-037. Escenario `MOSTRAR-ETB-TRAS-CIERRE-DEL-CONTENEDOR`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = actor de Mostrar. Ningún aviso en captura, bloqueo, ausencia de tareas, opcionales omitidas o derrota previa; no se repite al reanudar.
- **CP-020/021 en Mostrar:** escenarios `MOSTRAR-ORO-PAGADO-LOTE-ANTES-DE-ETB` y `MOSTRAR-ORO-PAGADO-CONTINUA-LOTE-NO-RETROACTIVA`, versión 2026-10-05, privados al actor (misma audiencia que Buscar).

## Pruebas

`tests/test_mostrar_auditoria.py::BR11Cierre`: `test_cp038_dos_oros_lote_y_etb_tras_cierre` (P0/P1, propio/rival), `test_cp038_continua_nueva_de_integrante_no_bloquea_al_lote` (ambos órdenes), `test_cp038_un_oro_etb_tras_exterior_sin_cp020`, `test_cp038_lote_que_vacia_castillo_derrota_sin_etb`, `test_cp038_instrucciones_separadas_secuenciales_etb_al_final`, `test_cp038_dos_etb_un_orden_y_un_barajado`, `test_cp038_sin_tareas_no_emite_y_perfil_tenshi_conserva_cp037`. Regresión roja: [br11_cierre_rojo.txt](../blindaje_trazabilidad/br11_cierre_rojo.txt).

## Extensión a Buscar (decisión del usuario 2026-10-06)

El usuario decidió alinear Buscar con Mostrar; no se crea un CP nuevo. Los ETB de las cartas que Buscar pone en Oro Pagado (un lote CP-020/021 de Especialista C o una sola carta) ya no se despachan antes del barajado: se capturan con `Game._preparar_etb_lote` y se despachan después de los movimientos, del barajado del Castillo intervenido, del cierre de Buscar y del cierre del contenedor (un Talismán en resolución ya está en el Cementerio). Se reutiliza la captura/despacho de Mostrar (`_mostrar_diferido_actual`), sin cola global.

- Conserva: lote CP-020/021 y su audiencia privada al buscador, corte por derrota (sin ETB, barajado ni exterior), Buscar→jugar sin cambios (no es Oro Pagado), dos instrucciones Buscar separadas secuenciales (sus ETB se acumulan en el contenedor).
- Consecuencia a vigilar: el programa exterior y «Luego» ya no esperan al ETB; un ETB que abra elección se resuelve al final. Un aborto del ETB llega con Buscar ya cerrado (`estado=realizada_con_movimientos`).
- Emisión: CP-038 con escenario `BUSCAR-ETB-TRAS-CIERRE-DEL-CONTENEDOR` (versión 2026-10-06), audit-only, una vez por aplicación al iniciar la primera tarea válida, por el mismo emisor de Mostrar.
- Pruebas: `tests/test_buscar_oro_pagado.py::BuscarEtbTrasCierre`, pruebas de orden adaptadas de `BuscarOroPagado` y `tests/test_buscar_jugar_talismanes.py` (ETB anidado tras el cierre de la jugada).
