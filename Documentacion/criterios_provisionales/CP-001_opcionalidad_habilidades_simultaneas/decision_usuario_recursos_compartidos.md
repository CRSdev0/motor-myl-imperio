# CP-001 — Dos costes y un recurso compartido

Fecha de adopción: 2026-10-04.

## Procedencia y confiabilidad

Decisión explícita del usuario: «Ambas declarables; la segunda se descarta si pierde legalidad». El asistente recomendó esta opción y el usuario confirmó su adopción. Es una extensión del contrato provisional CP-001; no se atribuye al Especialista C como una respuesta adicional ni a un ruling oficial verificado.

## Contrato adoptado

Al declarar un bloque de habilidades simultáneas, cada tarea se evalúa individualmente contra el estado actual. Si existe un pago completo legal para cada una, ambas son declarables aunque sus posibles pagos compartan un mismo recurso.

Declarar no reserva cartas ni Oro. No se exige que los recursos posibles de las distintas tareas sean disjuntos y no se prepara ni cobra un paquete conjunto para todo el bloque.

Antes de comenzar el Paso A individual de cada tarea, se revalida su legalidad y la disponibilidad de su coste completo. La primera paga cuando corresponde. Si la segunda ya no tiene un pago completo legal, se descarta esa oportunidad: no inicia utilización, no paga parcialmente, no ejecuta el beneficio ni consume su uso por turno. No se reintenta por ese mismo disparo.

Si la segunda todavía dispone de otro pago completo legal, debe continuar cuando fue aceptada. No se sustituye una selección explícita inválida: respetar la semántica de selecciones concretas y revalidación ya documentada. La consulta inicial confirma existencia, no selecciona ni inmoviliza un recurso concreto para tareas futuras.

Esta decisión no permite utilizar una misma carta en dos componentes de un único pago. Las reglas de compatibilidad, selección estricta, Oro y ausencia de doble conteo dentro de cada paquete de coste siguen vigentes.

## Ejemplo

A tiene una carta en Mano. Dos habilidades simultáneas requieren cada una Descartar una carta para obtener un beneficio. Ambas se pueden declarar porque cada coste es pagable individualmente al formar el bloque. La primera descarta la carta. La segunda, al llegar su turno, ya no puede pagar: se descarta la tarea sin beneficio ni consumo de uso.

«Descartar la tarea» significa cerrar esa oportunidad de habilidad; no ejecutar el verbo Descartar sobre otra carta.

Si A tiene dos cartas legales, ambas tareas pueden completar sus pagos sucesivamente. Si un efecto anterior aporta otro recurso antes de la segunda, una tarea ya declarada puede ser revalidada con los recursos entonces disponibles; esto no autoriza añadir tareas que eran impagables en la declaración inicial.

## Estado y evidencia de implementación

Adoptado por el usuario e implementado bajo CP-001. `test_33_dos_costes_declarables_comparten_recurso_y_segundo_se_descarta` cubre el recurso único: ambas tareas se incluyen en orden, la primera paga y la segunda se descarta sin consumo de uso ni beneficio. `test_39_dos_costes_compartidos_con_dos_recursos_resuelven_ambos` cubre dos recursos y pagos completos sucesivos, con elección explícita en el primer pago ambiguo. Las pruebas de coste individuales siguen cubriendo que no se duplique una carta dentro de un solo pago. El criterio continúa siendo una interpretación del usuario, sin ruling oficial específico.

Revisar si aparece evidencia oficial específica o un escenario que exceda este contrato. Las pruebas de uno y dos recursos pasaron dentro del corte final CP-001; esto no constituye un ruling oficial.
