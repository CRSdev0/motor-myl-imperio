# BR-11 — Respuesta recibida: Tenshi Z, destinos y ETB

Fecha de recepción e incorporación: 2026-10-06. Especialista: **A**, identificación confirmada posteriormente por el usuario en la continuación de rectificación BR-11/Q2. Al recibir originalmente el informe no se había comunicado identificador; se conserva ese hecho histórico sin mantener la autoría como desconocida.

## Procedencia y estado

Respuesta transcrita por el usuario en este chat y [reporte aportado](../justificacion_especialista_tenshi_z_destinos_y_etb.md), existente en el proyecto. Se conserva el reporte íntegro, sin corregir su contenido, títulos o calificaciones de oficialidad. Las instrucciones de diseño de ese archivo son propuestas del especialista, no instrucciones del usuario para ejecutar cambios en esta entrega.

Integridad comprobada antes/después de la incorporación: SHA-256 del reporte original `2BF3245FD08D981269D3452F508BE7A80761F34FF06D60D0E8B95451B7432DC8`.

**Estado de la recepción inicial (histórico):** criterio recibido y registrado para preparar la siguiente implementación. El usuario solicita incorporación al maestro y un prompt; esta entrega no cambia motor ni declara implementado/verificado el dictamen. No se documenta una adopción universal para todos los efectos, verbos o destinos por inferencia. El caso concreto de #279 tiene respuesta; su implementación continúa pendiente. Según el usuario, el implementador no ha realizado cambios desde la última revisión.

## Respuesta transcrita del usuario

Se normaliza únicamente el formato de listas/espacios del mensaje; se conserva el contenido de la respuesta:

> **SÍ, deben completarse obligatoriamente ambos destinos (#025 a Oro Pagado y #043 a Mano), además del barajado del Castillo, ANTES de abrir y resolver la habilidad ETB de #025 (Trono del Cielo).**
>
> 1. **Principio de indivisibilidad de efectos (DAR 6 — Paso E):** Un Talismán o efecto en resolución ejecuta todas sus instrucciones de texto de principio a fin como una unidad atómica. No se interrumpe a la mitad para procesar habilidades disparadas generadas por sus propios pasos intermedios.
> 2. **Precedente literal en el DAR (Sección 8 — Anexo 2, líneas 591–599):** Cuando un efecto pone en juego una carta con habilidad disparada de entrada (ejemplo oficial: Rugido Intimidador jugando Seiryu), el efecto continúa resolviendo sus partes posteriores y el efecto contenedor termina; textualmente el DAR establece: «Finalmente, se dispara la habilidad de Seiryu por haber entrado en juego».
> 3. **El orden físico no altera la regla:** Da igual si en el mazo apareció primero el Oro o el Arma: ambos movimientos y el barajado pertenecen al mismo efecto contenedor.
> 4. **Prevención de paradojas:** Si el ETB de Trono del Cielo abriera su elección antes de mover #043 y barajar:
>    - #043 aún estaría en el Castillo y podría ser vista/movida por Trono del Cielo, violando la instrucción de Tenshi Z de ponerla en mano.
>    - El jugador ordenaría el tope del mazo con Trono del Cielo, e inmediatamente después Tenshi Z reanudaría su texto y diría «Baraja el resto», destruyendo el orden recién elegido.
>
> **Secuencia correcta:**
> 1. Revelar hasta Oro (#025) y Arma (#043).
> 2. Mover #025 a Oro Pagado (su ETB queda encolada/pendiente).
> 3. Mover #043 a Mano.
> 4. Barajar el resto del Castillo y enviar Tenshi Z al Cementerio.
> 5. Solo ahora se abre la ventana para declarar y resolver el ETB de #025 sobre el Castillo ya barajado.

## Separación de fuentes

**Texto literal local comprobado en esta incorporación:** `docs/dar/secciones/06_jugar_cartas.md`, líneas 28–33, contiene Paso E y el cierre del Talismán tras resolver su efecto. `docs/dar/secciones/08_glosario.md`, líneas 591–599, contiene el ejemplo Bifrost/Rugido Intimidador/Seiryu y la frase final de disparo de Seiryu. Mostrar, líneas 361–370, contiene revelación una a una y barajado después del efecto. El cotejo es con la copia local: no es verificación externa de vigencia/oficialidad, ni auditoría exhaustiva del informe. La frase que el reporte presenta en §3.C como cita del barajado no coincide literalmente con la redacción de la copia local; se conserva como formulación del reporte, no como transcripción local exacta.

**Interpretación recibida:** aplicar ese precedente a #279 exige terminar destinos, barajado y cierre reglamentario de #279 antes de declarar/resolver ETB(#025), en ambos órdenes físicos. Las expresiones «unidad atómica», «secuencia oficial» y las generalizaciones del informe son afirmaciones del especialista; no se elevan a verificación oficial independiente por registrarlas.

**Contratos técnicos vigentes del proyecto:** corte inmediato por derrota; costes legítimamente pagados no se revierten automáticamente; captura de tareas/copia/controlador, contextos de resolución, continuaciones y EventLog existentes; privacidad y resúmenes de cobertura parcial. «Atómico» en este dictamen describe secuencia de resolución, no rollback transaccional ni permiso para ejecutar barajado/ETB después de una derrota. La propuesta `pending_triggers` del reporte no adopta una arquitectura nueva; el implementador debe evaluar reutilización de la infraestructura común y avisar antes de cambios estructurales importantes.

## Alcance y límites

- Responde **Q2** de [la matriz BR-11](br11_mostrar_oro_pagado.md), caso concreto #279, ambos órdenes Oro/Arma. No convertir la respuesta en PASS de implementación: la conducta previa sigue discrepando con el dictamen recibido.
- El estado inicial es el documentado: tope #025, #043, #053, #234, #056, #277; sin bloqueos/protegidas. La reproducción genérica anterior tenía la fuente #279 ya en Cementerio; sirve para demostrar destinos/ETB, pero **no demuestra el orden del cierre de una jugada real de Talismán**. La siguiente prueba debe cubrir esa frontera.
- No decide automáticamente Q1 para redacciones sintéticas de dos Oros, Q3 sobre una continua que bloquea entrada de compañeras, Q5 sobre recorrido de protegidas ni Q6 sobre UID/copia nueva. El diferimiento del ETB y la no retroactividad de una continua son cuestiones distintas.
- No cambia por analogía BR-10/Buscar, Buscar→jugar, dos instrucciones independientes, ni toda la secuencia de efectos contenedores anidados. Si la solución técnica exige tocar esas rutas, presentar el impacto y distinguir el contrato acreditado de una extensión pendiente.
- CP-020 y CP-021 conservan condiciones propias. #279 aporta un Oro a juego y otra carta a Mano: no es por sí solo el lote de al menos dos entradas que hoy habilita CP-020. No emitir ambos avisos por compartir helper ni crear un ID canónico nuevo en esta incorporación. El eventual mapeo de trazabilidad requiere revisión del maestro y fundamento específico.

## Siguiente paso

[Prompt preparado para el implementador](prompt_implementador_br11_tenshi_z.md). Debe reproducir primero el incumplimiento del contrato recibido, diseñar la frontera efectiva del contenedor y añadir pruebas de destinos/barajado/cierre antes de ETB, preservando el corte técnico ya corregido. BR-11 y el blindaje global siguen abiertos.

## Verificación de esta incorporación documental

El validador normal y `--self-test` pasan: 93 registros canónicos, TR 33/33, enlaces 59/59 y resúmenes concordantes. Se comprobaron los enlaces nuevos, la integridad del reporte original y los 35 IDs/seis columnas de la matriz BR-11. Su revisión final conserva 20 PASS técnicos históricos, 14 bloqueados y 1 pendiente de implementación; no se añade un PASS para el orden recibido.

`python tests/run_all.py` pasó 74/74 suites en 85.1 s en esta entrega: [salida completa](br11_registro_respuesta_run_all.txt). Es control de integridad tras cambios documentales, no verificación de una implementación del nuevo dictamen. No se modificaron motor, pruebas ni datos de cartas.

## Rectificación posterior de procedencia y estado

El usuario confirmó expresamente que esta última interpretación de Tenshi Z fue aportada por **el especialista A**. Es confirmación posterior de autoría, no verificación oficial del dictamen. El informe original y su hash se conservan intactos. El caso Buscar dos Oros sigue atribuido al especialista C.

Estado actual: Q2 implementada; equivalencias declarativas y trazabilidad incorporadas bajo [CP-037](../CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md). [Matriz de esta rectificación](br11_q2_rectificacion.md). Las afirmaciones anteriores de implementación/mapeo pendientes describen los cortes históricos de recepción e implementación inicial. No se adopta indivisibilidad universal ni se resuelven Q1/Q3/Q5/Q6.
