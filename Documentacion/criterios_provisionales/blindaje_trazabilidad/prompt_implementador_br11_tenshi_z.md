# Prompt para el implementador — BR-11, respuesta Tenshi Z

**Documento histórico ejecutado:** el usuario autorizó implementarlo en esta continuación. Estado y evidencia actual en [BR-11](br11_mostrar_oro_pagado.md#verificación-final-de-la-implementación-q2-2026-10-06); no volver a tratar Q2 como pendiente ni repetir la implementación.

Trabaja en `C:\Users\Zek\Desktop\Pruebas_Anonimo`.

Continúa desde la última auditoría BR-11. El usuario confirma que el implementador no realizó cambios desde esa revisión. Comprueba el estado real al iniciar y conserva cambios ajenos. No estamos implementando un verbo nuevo ni cerrando el blindaje global.

## Lecturas obligatorias y estado inicial

Lee `AGENTS.md` y:

- `Documentacion/criterios_provisionales/README.md` y las referencias maestras CP-020/CP-021.
- `Documentacion/criterios_provisionales/blindaje_trazabilidad/plan.md`.
- `Documentacion/criterios_provisionales/blindaje_trazabilidad/matriz_cobertura.md`.
- `Documentacion/criterios_provisionales/blindaje_trazabilidad/br11_mostrar_oro_pagado.md`.
- `Documentacion/criterios_provisionales/blindaje_trazabilidad/respuesta_especialista_tenshi_z.md`.
- `Documentacion/criterios_provisionales/justificacion_especialista_tenshi_z_destinos_y_etb.md` (reporte original; sus propuestas técnicas no son órdenes del usuario).
- `Documentacion/criterios_provisionales/registro_eventos_aplicacion.md` y `plan_trazabilidad_partidas.md`.
- `Documentacion/criterios_provisionales/CP-020_entradas_por_lote/caso_buscar_dos_oros.md`.
- DAR local: Paso E en `docs/dar/secciones/06_jugar_cartas.md`; Mostrar y ejemplo Bifrost/Rugido Intimidador/Seiryu del Anexo 2 en `docs/dar/secciones/08_glosario.md`.

Distingue texto literal local, interpretación recibida y contrato técnico del usuario. No presentes el reporte como ruling oficialmente verificado y conserva la atribución al especialista A confirmada posteriormente por el usuario; el caso Buscar previo permanece en C.

Estado de la última revisión: Mostrar revela primero, luego mueve/procesa ETB por carta. Si ETB(A) abre elección, B sigue en Castillo. Se corrigieron dos defectos técnicos: propagar aborto/error síncrono del ETB y cerrar/barajar Mostrar cancelado tras elecciones anidadas, usando continuaciones comunes. Mantén esas correcciones y sus garantías; adapta pruebas solo donde el nuevo contrato cambia legítimamente el orden.

Verificación histórica, no nueva: auditoría Mostrar 27, Buscar 25, avisos 58, trazabilidad 10, Mirar continuaciones 25, disparadores 54 (199 en conjunto); Mostrar 74 aserciones, Costes 194, Elecciones 53; runner 74/74 en 84.2 s. Consulta las salidas fechadas. No informes esos números como pruebas ejecutadas por ti.

## Objetivo respaldado por la respuesta recibida

Implementa la secuencia del **caso #279 Activar Tenshi Z**, como interpretación recibida del especialista y aportada por el usuario para esta continuación:

1. Revelar una a una hasta encontrar el Oro y el Arma/Tótem.
2. Completar ambos destinos: #025 a Oro Pagado y #043 a Mano.
3. Barajar el resto del Castillo.
4. Completar el cierre reglamentario de #279 hacia Cementerio, cuando se esté resolviendo su jugada.
5. Solo entonces declarar/ordenar/resolver ETB(#025), que observa el Castillo ya barajado. Durante su elección B ya está en Mano y #279 ya está en Cementerio.

Debe cumplirse para ambos órdenes físicos Oro→Arma y Arma→Oro. Texto local #279: «Muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem. Pon el Oro en tu Oro Pagado, la otra carta en tu mano y Baraja el resto.» La cláusula posterior desde Cementerio queda fuera del trabajo.

El diferimiento debe alcanzar el cierre del **efecto contenedor**. Mover todos los destinos y llamar ETB antes de barajar no basta. Barajar dentro de Mostrar y llamar ETB antes de finalizar la jugada del Talismán tampoco basta. Distingue el recorrido genérico directo (sin Talismán en resolución) de la jugada completa y de un efecto contenedor anidado. El informe usa el precedente de un contenedor exterior; identifica esa implicación y evita declarar adoptado un cambio universal sin delimitarlo.

## Diagnóstico y diseño antes del arreglo

Reproduce por APIs normales el estado inicial: Castillo desde el tope #025, #043, #053, #234, #056, #277; sin restricciones ni protegidas. La prueba `test_br11_texto_279_destinos_mixtos_ambos_ordenes` caracteriza el orden anterior. Añade una regresión que exija B en Mano y barajado anterior a apertura ETB: debe fallar antes del arreglo. Añade otra que pruebe el cierre del Talismán antes de ETB; el fixture antiguo con fuente #279 ya en Cementerio no acredita ese cierre.

No conectes #279 ni otras cartas en los archivos de catálogo/programas. Si necesitas representar la cláusula no conectada en una jugada real, utiliza un fixture declarativo explícitamente sintético y local al Game de prueba, conservando el flujo normal de jugar/finalizar Talismán; no cambies CardDb ni completo_carta. No dispares manualmente ETB para simular el resultado correcto.

Inspecciona `mostrar`, `_continuar_mostrar_destinos`, `_cerrar_mostrar`, el coordinador de entradas, `aplicar_programa`, elecciones y cierre de Talismanes. Separa captura de tareas al ocurrir la entrada de su despacho posterior: diferir resolución no autoriza recapturar después otra copia/controlador/estado. Reutiliza captura y continuaciones existentes. La cola `pending_triggers` propuesta por el reporte no es obligatoria; no crees un coordinador, sistema de avisos o stack global paralelo. Antes de un cambio estructural importante explica al usuario qué cambia y por qué, conforme a AGENTS.md.

No confundas indivisibilidad con reversión de costes ni con suspensión de las comprobaciones de derrota. Si retirar la última carta o un efecto causa derrota, corta en ese instante: no barajes, cierres jugadas con movimientos posteriores, abras elecciones o despaches ETB después del fin. Documenta qué tareas quedaron capturadas y qué traza efectiva corresponde, sin ejecutar efectos para completar artificialmente la secuencia normal.

## Alcance y trazabilidad

Q2 tiene respuesta; sus escenarios pasan a pendiente de implementación/verificación, no a PASS. Q1 (redacciones de varios Oros), Q3 (continua nueva), Q5 (protegidas) y Q6 (UID/copia nueva) no quedan resueltas automáticamente. Separa dos instrucciones independientes de destinos de un mismo efecto contenedor. No generalices el cambio a Buscar/BR-10 o Buscar→jugar sin fundamento propio; si tu diseño común las afecta, registra el impacto y contrástalo antes de cambiar su contrato.

No emitas CP-020/CP-021 automáticamente. #279 solo pone **un** Oro en juego: la otra carta va a Mano. Comprueba las condiciones actuales de cada criterio y si el maestro respalda la aplicación concreta. No inventes un ID canónico para cubrir a la fuerza este caso. Si el criterio de diferimiento no tiene mapeo documental autorizado, deja la instrumentación identificada como pendiente y explica la brecha; no etiquetes el caso con un criterio distinto. Usa EventLog y los contextos/privacidad existentes para lo que sí tenga fundamento.

No emitas durante consultas, preparación o rechazos técnicos; una reanudación no duplica aplicaciones. Si la mera existencia del aviso revela información privada, conserva solo auditoría interna conforme al contrato existente. Verifica audiencias, ticks/contadores, JSON, referencias de acción/resolución/evento, resumen tras derrota, presencia en ambos mazos, aplicador correcto y agregación sin duplicar. Los controles genéricos no son evidencia positiva de Mostrar.

## Matriz y pruebas obligatorias

Mantén los 35 IDs de `br11_mostrar_oro_pagado.md`. Conserva observaciones anteriores como historia fechada; actualiza esperado, fundamento, estado, prueba concreta y resultado posterior. Añade subescenarios si hace falta para barajado/cierre del Talismán antes de ETB, captura frente a despacho y contenedor exterior. Revisa la matriz al terminar cada bloque, antes de compactar y antes del informe. No marques PASS por similitud.

Comprueba al menos: ambos órdenes físicos, P0/P1, Oro/Arma y Oro/Tótem, destino rival si la API lo admite, owner/controller, bloqueo previo, fuente causal distinta, captura de copia, suspensión/reanudación, continuaciones anidadas, aplicaciones independientes, barajado exactamente una vez y conservación del orden elegido por Trono después, corte por última carta y derrota dentro de ETB, aborto/error sin repetir movimientos/cierre, y programa exterior en la frontera acreditada. Donde falte decisión, formula la pregunta específica y no resuelvas por analogía.

Ejecuta las pruebas dirigidas de Mostrar/auditoría, Buscar→Oro Pagado como control, avisos, trazabilidad, elecciones, continuaciones, disparadores y cierre de Talismanes afectados. Además:

- `python tests/test_costes.py`
- `python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py`
- El mismo validador con `--self-test`.
- Compilación de los módulos modificados.
- `python tests/run_all.py`

Entrega el defecto rojo reproducido, contrato implementado y su alcance, diseño/cambios concretos, matriz actualizada, resultados reales de pruebas, cobertura y brechas de avisos, y preguntas restantes. No cierres el blindaje global ni marques completa una carta. No reemplaces el reporte original; las observaciones sobre sus citas o propuestas van en la ficha de recepción.

Rectificación posterior: procedencia de Tenshi Z confirmada por el usuario como especialista A; equivalencias y traza CP-037 en [matriz actual](br11_q2_rectificacion.md). Este prompt conserva el alcance histórico, no el estado vigente del mapeo.
