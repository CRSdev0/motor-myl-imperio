# CP-037 — Mostrar destinos mixtos y ETB diferido (BR-11/Q2)

Versión documental: **2026-10-06**. Especialista **A**, identificación confirmada posteriormente y expresamente por el usuario en esta continuación. Interpretación recibida, adoptada provisionalmente e implementada; no ruling oficial ni verificación normativa independiente. CP-020/CP-021 y el caso Buscar dos Oros del especialista C conservan su atribución y alcance.

## Escenario y fuentes

#279 Activar Tenshi Z: «Muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem. Pon el Oro en tu Oro Pagado, la otra carta en tu mano y Baraja el resto.» Texto local `myl_vigilantes.sqlite`, `CardDef.habilidad`, consultado con `CardDb.load()` en lectura. Se utiliza #025 Trono del Cielo y #043 Espada del Juicio; alternativa #044 El Arca como Tótem a Mano, sin resolver su habilidad. Textos completos y procedencia en [BR-11](../blindaje_trazabilidad/br11_mostrar_oro_pagado.md#textos-locales-y-procedencia).

DAR literal local: Mostrar revela una a una y baraja después del efecto (`docs/dar/secciones/08_glosario.md`, 361–370); Paso E resuelve efecto y envía Talismán al Cementerio (`06_jugar_cartas.md`, 28–33); precedente Bifrost/Rugido/Seiryu termina el contenedor antes del disparo final (`08_glosario.md`, 591–599). Aplicar esos pasajes a Tenshi Z y denominarlo indivisibilidad es **interpretación recibida de A**, no texto literal universal verificado.

[Respuesta recibida y rectificación de autoría](../blindaje_trazabilidad/respuesta_especialista_tenshi_z.md). El [reporte original](../justificacion_especialista_tenshi_z_destinos_y_etb.md) permanece intacto, SHA256 `2BF3245FD08D981269D3452F508BE7A80761F34FF06D60D0E8B95451B7432DC8`.

## Decisión y alcance adoptados

Se revela, se completan ambos destinos, se baraja y se termina el contenedor/cierre de Talismán antes de declarar/resolver las tareas de entrada capturadas del Oro. No depende del orden físico Oro/Arma, orden de requisitos, orden de tipos alternativos ni representación declarativa equivalente de tipos. Un Oro a Oro Pagado y un Arma/Tótem a Mano, ambos requisitos unitarios sin `distinto`. La llamada directa a Mostrar tiene su frontera en su cierre; programas/verbos/secuencias y jugadas anidadas conservan la frontera del contenedor ya implementada en Q2. No se crea una regla universal para otros efectos.

Equivalencia estática: alias de tipos puros del motor, `tipo` escalar/lista/tupla/conjunto, OR por lista/tupla o `o`/`or`, AND por `y`/`and`, negación `no`/`not`; tipo_actual/tipo_param solo con tipo explícito validado. Se calcula un conjunto de tipos usando únicamente esta gramática y alias acreditados. Condiciones de coste, nombres, otros filtros o predicados no se eliminan ni evalúan para deducir equivalencia. La resolución ordinaria sigue evaluando sus predicados una sola vez por carta cuando corresponda; los errores se propagan sin reintentos. Configuraciones inválidas conservan el rechazo previo.

Q1/Q3 (varios Oros/continua nueva), Q5 (revelación de protegidas) y Q6 (selección pendiente que sustituye copia) permanecen separadas y sin resolver. CP-037 no es un lote CP-020 ni justifica CP-021. No hay cambios a catálogo, conexiones ni completo_carta.

## Contrato técnico de aplicación y audiencia

Capturar tarea/copia/controlador al entrar no equivale a registrar aplicación ejecutada. El coordinador existente revalida la tarea individual; **al comenzar el primer despacho efectivo** del contexto marcado Q2 registra una sola aplicación CP-037. Preparación, detección del perfil, entrada bloqueada, ausencia de tareas, opcionales omitidas, tareas invalidadas antes de comenzar y contenedor cancelado antes del despacho no emiten. Un error/aborto/derrota durante una tarea ya iniciada conserva la aplicación; no afirma que su efecto terminara exitosamente. El evento no se duplica al reanudar, declarar/ordenar otras tareas o resolver elecciones del ETB.

Emisor: `Game._continuar_disparadores_entrada`, después de `_evaluar_tarea_disparador_legal` y antes de `_disparar`, marcado solo por una captura originada en el perfil Q2. Escenario estable: `MOSTRAR-DESTINOS-MIXTOS-ETB-DIFERIDO`. Usa `criterio_provisional_aplicado`, versión `2026-10-06`, `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = actor de Mostrar (puede diferir del controlador capturado al actuar sobre Castillo rival).

**Audiencia exclusivamente interna.** El estado de las tareas/observadores, recursos o cartas adicionales puede ser privado; haber mostrado algunas cartas no acredita que otros jugadores conozcan todo el contexto. No se publica aviso, placeholder, contador ni hueco de tick en pública/P0/P1. El evento no contiene UID/texto/fuente; sus referencias de partida, acción, resolución y evento están en auditoria_interna y persisten mediante JSON. El motor conserva EventLog, contextos y continuaciones existentes, sin sistema paralelo.

Resúmenes y agregados internos incluyen CP-037 con actor correcto, presencia para cada mazo participante, aplicación solo al mazo del actor y ocurrencia global una vez. No se atribuye causalidad al resultado. Ausencia de eventos mantiene «sin aplicaciones interpretativas registradas», sin garantizar ausencia de interpretaciones.

## Evidencia

[Rectificación y matriz BR11-R01–R18](../blindaje_trazabilidad/br11_q2_rectificacion.md), regresiones en `tests/test_mostrar_auditoria.py::BR11Q2Correccion`. La roja previa acredita ambos fallos; la verificación final y las salidas se actualizan allí. El blindaje global y BR-11 permanecen abiertos.

Las APIs directas a `aplicar_programa` que no provienen de una acción de Game conservan referencias de acción nulas cuando corresponde; no se fabrica una acción iniciadora. La acción de confirmación posterior tiene su referencia actual, mientras se restaura la resolución capturada. La prueba de jugada cubre la referencia efectiva de Game.aplicar.
