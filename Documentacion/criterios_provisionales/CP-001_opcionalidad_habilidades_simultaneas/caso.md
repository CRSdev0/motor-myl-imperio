# CP-001 — Opcionalidad y costes en habilidades simultáneas

Fecha: 2026-10-04. Relación: D31, etapa 4 de `poner_en_juego`, P4-12.

## Estado y procedencia

**Contrato provisional adoptado por el usuario a partir del Especialista C, complementado por sus decisiones explícitas sobre declaración, uso por turno y recursos compartidos. No es un ruling oficial específico.** La implementación actual está registrada y probada por escenario en [la matriz CP-001](matriz_implementacion.md). No se modifica el catálogo ni la completitud de cartas; la verificación no convierte la interpretación en oficial.

Especialista C es el tercer especialista consultado, identificado así por el usuario. No se acredita aquí una identidad, cargo arbitral o autoridad oficial. Su informe completo se conserva sin modificaciones en [justificacion_especialista_C.md](justificacion_especialista_C.md). Archivo recibido: `C:/Users/Zek/Downloads/analisis_myl_lamec_paladin_habilidades_simultaneas.md`.

## Problema

El DAR 7.4 pide declarar las habilidades que se utilizarán cuando el estado permita su posterior utilización. El DAR 7.3 también tiene una declaración individual en el Paso A. La cuestión es si la legalidad y la decisión opcional se fijan para todo el bloque antes de resolver la primera tarea, o si una tarea posterior puede habilitarse o rechazarse después de observar el resultado de las anteriores.

Esto afecta a selección y orden de tareas, disponibilidad de costes, elección de modos, límites por turno y efectos que reaccionan a utilizar habilidades. No debe confundirse el disparo con la declaración, el pago o la resolución exitosa.

## Cartas y escenarios

Texto del catálogo local `datos/habilidades_6b.json`, con puntuación editorial; no contrastado aquí con carta física.

**#131 Lamec, ID 21088:** Puedes pagar un Oro y Desterrarlo de tu mano o Cementerio para prevenir que un Oro sea puesto en juego por un efecto oponente. Cuando entra en juego puedes hacer que cada jugador Destierre dos cartas de su mano.

**#150 Paladín del Fuego Blanco, ID 21107:** Cuando entra en juego puedes Descartar una carta para generar un Oro para Armas o buscar en tu Castillo o Cementerio un Arma de coste 1 y ponerla en tu mano.

### Escenario 1: recurso inicialmente disponible y perdido después

Un efecto pone simultáneamente ambas cartas bajo control de A, durante el turno de A. A tiene una carta en Mano y un Arma de coste 1 en Cementerio. Declara Lamec y Paladín en ese orden. Lamec destierra la única carta; cuando llega Paladín no queda recurso para Descartar.

**Decisión comunicada por el usuario / Especialista C:** ambas pueden declararse inicialmente. Paladín no puede continuar cuando ya no puede pagar; no admite pago parcial ni ejecuta generar Oro/buscar. Si A empezó con tres cartas y queda una tras Lamec, debe continuar con Paladín: no puede retractarse voluntariamente de lo declarado mientras siga siendo legal.

### Escenario 2: recurso generado por una tarea anterior

Paladín entra simultáneamente con una carta de prueba cuya habilidad obligatoria es «Cuando entra en juego, Roba una carta». Esta segunda carta es hipotética. A empieza sin cartas en Mano y tiene un Arma de coste 1 en Cementerio; quiere resolver Robo antes que Paladín.

**Decisión comunicada por el usuario / Especialista C:** Paladín no es declarable al formar el bloque porque no puede pagar entonces. Resolver Robo no permite añadirlo retroactivamente a ese bloque, aunque ahora exista una carta para Descartar.

## Contrato provisional propuesto y límites

1. Capturar las habilidades disparadas sin equiparar captura a utilización.
2. Comprobar legalidad con el estado al declarar el bloque del jugador correspondiente, sin anticipar recursos que producirán tareas anteriores.
3. Elegir las opcionales que se utilizarán y su orden; conservar las obligatorias legalmente utilizables. No interpretar esto como permiso para omitir tareas obligatorias.
4. No añadir retroactivamente una tarea descartada por falta inicial de recursos.
5. Revalidar cada tarea antes de su utilización/pago; si perdió requisitos, no pagar parcialmente ni ejecutar su beneficio.
6. Una opcional aceptada no admite retractación voluntaria mientras siga legal.
7. Para Paladín, C interpreta Descartar como coste del Paso B; el modo generar Oro/buscar se elige en Paso A. No generalizar que cualquier «para» del catálogo sea automáticamente coste sin análisis.

### Decisión adicional del usuario: declarar subconjunto y ordenar

Ante la pregunta de si el bloque debía seleccionar un subconjunto o solo ordenar todas las tareas capturadas, el usuario respondió: **«Elegir un subconjunto y ordenarlo»**. El contrato implementado ofrece todas las obligatorias más cualquier subconjunto de las opcionales legalmente declarables; después ordena las aceptadas. Incluso una opcional única pide aceptar u omitir. Esta es una interpretación adoptada por el usuario, no un dictamen oficial independiente.

Los puntos anteriores registran el criterio recibido. La implementación de este contrato provisional se documenta en la sección de estado y en la matriz por escenario; las pruebas verifican el comportamiento técnico, no convierten la interpretación en regla oficial.

## Confiabilidad del respaldo

| Afirmación | Procedencia | Evaluación |
| --- | --- | --- |
| Costes y condiciones completos; efectos pueden resolverse parcialmente | DAR local 7.1 | Texto normativo verificado localmente |
| Modos en A, costes en B; utilización desde A hasta E | DAR local 7.3 | Texto normativo verificado; no exige que el efecto tenga éxito para hablar de utilización |
| Declaración y orden activo primero, después oponente, con estado correcto para posterior utilización | DAR local 7.4 | Texto normativo; el procedimiento exacto de doble comprobación es interpretación |
| Rechazar una entrada opcional puede describirse como no utilizarla | Artículo oficial sobre Paladín Harker | Referencia verificada; apoyo concreto, no ruling exacto Lamec/Paladín |
| Descartar de Paladín es coste; legalidad inicial impide esperar al Robo; compromiso no retractable | Informe C y conclusión recibida | Interpretación sustentada, provisional; no se encontró en esta revisión un ruling exacto |
| No consumir uso si pierde recursos antes del Paso A individual; no reintentar el mismo disparo | Decisión explícita del usuario, complementaria al informe C | Contrato provisional adoptado; respaldo oficial general verificado, sin ruling exacto del escenario |

No se asigna un porcentaje numérico de certeza. El respaldo del DAR es directo para los pasos generales y parcial para la solución concreta. C distingue interpretación y fuente; esa transparencia mejora la trazabilidad, no transforma su interpretación en oficial.

## Fuentes y verificación independiente

- [DAR local, sección 7](../../../docs/dar/secciones/07_habilidades.md), §§7.1, 7.3 y 7.4.
- [El temple del acero](https://blog.myl.cl/el-temple-del-acero-primer-vistazo-a-los-nuevos-caballeros-de-dracula/), publicación 21/09/2026, consultada 04/10/2026. Su explicación de Paladín Harker propone no utilizar su entrada opcional y utilizar la habilidad posteriormente al atacar. Esto no prueba el momento exacto de cada decisión en un bloque Lamec/Paladín.
- [Últimas aclaraciones de interacciones para Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/), consultada 04/10/2026. Contiene ejemplos de objetivos previamente disponibles y costes, pero no se acredita aquí una solución explícita del ejemplo planteado. Analogías de objetivos no equivalen automáticamente a reglas sobre disponibilidad inicial de recursos.
- El informe C enlaza también el DAR en Google Drive y «Cómo jugar Imperio». Se conservan sus enlaces como referencias del autor; no se verificó independientemente cada enlace ni la edición del archivo remoto en esta actualización.

## Antecedentes y evidencias retiradas

Los dos especialistas anteriores no reciben aquí los nombres A/B como identificación acreditada. El primer informe reconocía incertidumbre sobre declaración global frente a individual. El especialista alternativo atribuyó al blog citas sobre decidir al resolver y al arbitraje un consumo por turno al rechazar; después reconoció que esas frases eran una síntesis propia influida por Magic/otros TCGs, no citas publicadas. Esas atribuciones quedan retiradas y no deben reutilizarse como evidencia oficial. Su rectificación tampoco acredita una discrepancia histórica entre jueces.

Los informes anteriores no se copian como justificaciones completas sin disponer y verificar su versión exacta. Este resumen conserva el antecedente comunicado en la conversación.

## Estado de implementación y límites

- La aptitud para que una habilidad disparada ocurra se captura cuando ocurre el evento; una supresión que aparece después no cancela retroactivamente esa tarea. Antes de cada Paso A se revalidan las condiciones y el coste declarado. Esta distinción técnica conserva P4-28 y no se presenta como regla universal para otras habilidades.
- Los costes del perfil implementado admiten Oro y Descartar. La consulta usa `puede_pagar_accion()` y no reserva recursos; el paso `op="pagar_coste_disparador"` usa el pago común. No hay paquete conjunto entre tareas distintas.
- El contexto interno fuente/clave/coste viaja en la elección existente cuando se reejecuta un constructor de Paso A. Cada utilización con coste conserva su estado de pago aislado; solo parámetros inyectados por el motor se restauran al reanudar y no se eliminan argumentos ordinarios homónimos.
- Siguen fuera de alcance una pila general de respuestas, otras acciones de coste no probadas y reglas automáticas para cualquier aparición de «para». No se conectan cartas del catálogo.

## Implementación, pruebas y revisión

Rutas implementadas: `Game.registrar_habilidades_de()`, `_preparar_declaracion_bloque()`, `_abrir_declaracion_bloque_entrada()`, `_continuar_disparadores_entrada()`, `_tarea_disparador_legal()` y `_aplicar_pago_coste_disparador()`, con el contexto de constructor pendiente en `EleccionPendiente`. Suite dedicada: `tests/test_poner_en_juego_disparadores.py`. La matriz CP-001 enlaza evidencia ejecutada por escenario.

La suite cubre clasificación explícita, opcionales únicas y múltiples, obligatorias no omitibles, subconjuntos y orden, selección inválida, uso por turno, recursos compartidos con una o dos cartas, impagabilidad inicial, modo antes del pago, elección de coste, fallo posterior, copia capturada y consulta pura. La nueva `test_43` reprodujo que ORDEN reincluía una opcional omitida y verifica la corrección. Ese resultado (P4 43/43, matriz CP-001 27/27, suites cruzadas de Poner 109/109, costes 194 aserciones y `tests/run_all.py` 71/71 en 86,8 s) es el corte anterior a la revisión CP-001 que sigue como antecedente histórico.

La revisión independiente posterior reprodujo tres variantes técnicas: `test_44` permitió 4 Oros de beneficio sin pagar el coste; `test_45` cobró dos descartes cuando el Paso B estaba duplicado; y `test_46` permitió una segunda tarea de la misma copia/clave luego de que la fuente salió. Las regresiones adicionales `test_47`–`test_54` cubren modos, créditos y cartas con elecciones encadenadas, pagos anidados, cuota tras salida/reentrada, otra oportunidad de copia nueva, espera, claves distintas y ambos jugadores. La solución mantiene un contexto de pago por utilización y exige que el coste declarado esté pagado exactamente una vez antes del beneficio. El límite se almacena por `(identidad de copia capturada, clave, turno)` al iniciar la tarea y no se escribe sobre una copia nueva. Corte actual: P4 54/54, CP-001 34/34, etapas 2–4 120/120, `tests/test_costes.py` 194 aserciones y `tests/run_all.py` 71/71 en 79,1 s. Estos resultados verifican implementación contra el contrato adoptado; no convierten CP-001 en ruling oficial.

Revisar al recibir aclaración oficial específica, una nueva edición del DAR, un informe contradictorio con evidencia verificable o un caso que exceda este alcance. Registrar sustitución por fecha y conservar este historial.

## Historial

- 2026-10-04: usuario aporta conclusión y archivo del Especialista C; se conserva informe original, se registra criterio provisional y se verifican dos artículos oficiales de apoyo.
- 2026-10-04: usuario elige declaración por subconjunto y orden de aceptadas; elige ambas tareas declarables si comparten recurso y descartar la que pierde legalidad. Contrato implementado bajo CP-001; evidencia y límites en matriz. Sin conexión de catálogo ni confirmación oficial independiente.
- 2026-10-04: revisión independiente reabre el coste y el uso por turno; `test_44`–`test_46` fallan antes del arreglo. Contexto de pago por utilización y registro estable por copia implementados; `test_44`–`test_54`, P4 54/54, matriz CP-001 34/34, costes 194 aserciones y runner general 71/71 pasan. Se conserva el contrato provisional y el informe original del Especialista C.


## Decisión complementaria adoptada: uso por turno (2026-10-04)

El usuario fija que **Paladín no consume su uso por turno** si, incluido en el bloque de simultáneas, pierde los recursos necesarios antes de comenzar su Paso A individual. La declaración colectiva no basta para marcar uso. No vuelve a intentarse por el mismo evento; un evento legítimo posterior puede proporcionar otra oportunidad conforme a la legalidad y las reglas de copia. Si inicia efectivamente su proceso A–E, se compromete el uso; esta decisión no autoriza reembolsarlo por fallos posteriores.

La fundamentación recibida y la verificación del artículo oficial se registran en [decision_usuario_uso_por_turno.md](decision_usuario_uso_por_turno.md). Se conserva intacta la justificación original C; esta adenda no se le atribuye como un informe nuevo ni como una confirmación oficial exacta.

Historial añadido: 2026-10-04, decisión adoptada provisionalmente por el usuario y verificada por pruebas CP-001; no es un ruling oficial independiente.


## Decisión complementaria adoptada: recursos compartidos (2026-10-04)

El usuario eligió «Ambas declarables; la segunda se descarta si pierde legalidad». La comprobación inicial es individual, sin reservar recursos ni exigir pagos disjuntos para el bloque. Cada tarea se revalida antes de A; una tarea que pierde pagabilidad no consume uso, no cobra y no ejecuta el beneficio. Las restricciones de un coste individual permanecen intactas. La [justificación complementaria](decision_usuario_recursos_compartidos.md) distingue recomendación del asistente, decisión del usuario y falta de ruling oficial exacto.

Historial añadido: decisión adoptada y pregunta sobre recurso compartido resuelta provisionalmente; cobertura de un recurso que se agota y dos recursos suficientes en la matriz CP-001. No se acredita confirmación oficial.
