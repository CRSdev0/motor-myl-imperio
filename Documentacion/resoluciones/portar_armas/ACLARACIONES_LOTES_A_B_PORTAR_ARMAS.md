# Encargo al agente: correcciones de portar Armas — lotes A y B

**Fecha:** 2026-11-07  
**Proyecto:** simulador de Mitos y Leyendas, catálogo actualmente limitado a *Ángeles y Demonios*.  
**Insumo:** auditoría de 60 casos de portar Armas (`AUDITORIA_PORTAR_ARMAS_RESPUESTA.md`).  
**Autorización:** implementar y probar **solamente los lotes A y B** definidos aquí.

> **RESTRICCIÓN ABSOLUTA: EL LOTE C NO SE TOCA.** No implementes, corrijas, refactorices ni cambies pruebas para resolver preguntas del lote C. Si una tarea A/B depende inevitablemente de una decisión del lote C, documenta el bloqueo y deja esa parte pendiente; no inventes la respuesta ni amplíes el alcance por iniciativa propia.

## 0. Objetivo y método

Corregir la selección legal de portadores en jugadas de Armas (A) y completar una base genérica y acotada para requisitos, múltiples Armas, pérdida de portador válido y prioridad entre continua y entrada (B), conservando lo que el motor ya hace correctamente.

**Trabaja a partir del código existente.** Antes de modificar cada mecanismo, inspecciona sus funciones reales, pruebas y declaraciones. No escribas una segunda implementación paralela si la arquitectura actual puede ampliarse. No agregues cartas ajenas a Ángeles y Demonios ni excepciones por nombre/ID. Para representar habilidades futuras, usa **fixtures sintéticos dentro de los tests**, nunca entradas nuevas del catálogo.

### Fuentes y nivel de certeza

1. **Confirmación directa de jueces aportada por el usuario:** en una Vigilia normal puede jugarse un Arma propia sobre un Aliado oponente válido.
2. **DAR oficial de Imperio (abril de 2026):** [página de documentación vigente](https://blog.myl.cl/como-jugar-imperio/) y [PDF enlazado por MyL](https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view). **Verifícalo cuando puedas**; si contradice una aclaración antigua, no decidas silenciosamente: informa el conflicto.
3. **Aclaraciones oficiales de Imperio:** [interacciones y resoluciones](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/). Entre otras, tratan requisitos de Fuerza al portar, pérdida de capacidad para múltiples Armas y devolución del control de cartas.
4. **Documento anterior de MyL de otro formato:** [DAR Furia Extendido, enero de 2023](https://blog.myl.cl/wp-content/uploads/2023/01/DAR-FURIA-EXTENDIDO-Enero-2023.pdf). Respalda como referencia el control del Arma por el controlador del portador, pero no sustituye al DAR de Imperio 2026.

No confundas **resultado actual del motor**, **prueba automatizada** y **regla oficial**. En tu informe final cita por separado las tres cosas.

## LOTE A — Corregir la selección de portadores

**Casos de la auditoría:** 1, 2, 4 y 5, con regresiones relacionadas con 3 y 9–16.

### A1. Regla que debe respetarse

La jugada ordinaria de un Arma puede elegir **un Aliado propio o un Aliado oponente en juego**, siempre que sea legal según el texto del Arma y las demás restricciones aplicables.

El validador no debe imponer «solo Aliados propios» cuando el texto no exige que el jugador controle al portador.

Ejemplos exclusivamente con habilidades genéricas:

| Texto o situación | Resultado esperado |
|---|---|
| Arma sin limitación de controlador del portador | Permitir propio **u oponente**. |
| «Porta esta Arma a un Aliado» | Permitir propio **u oponente**. |
| «Esta Arma solo puede ser portada por un Aliado que controles» | Solo propio. |
| «Esta Arma debe ser portada por un Aliado oponente» | Solo oponente. |
| No hay ningún Aliado que cumpla los requisitos | No ofrecer jugada ilegal ni descontar coste. |

**Importante:** esta corrección no autoriza ignorar condiciones de portador, prohibiciones de portar, límites de cantidad ni requisitos normales de jugar una carta.

### A2. Rutas que deben compartir la misma regla de selección

Verifica y, cuando corresponda, adapta:

1. Jugar un Arma **normalmente desde la mano** pagando su coste en la Vigilia propia.
2. Una habilidad que permite **jugar un Arma sin pagar su coste**. La exención de coste no debería cambiar por sí misma los portadores válidos.
3. Jugar un Arma fuera de la Vigilia propia **solo cuando otro efecto habilita expresamente ese momento**. La autorización temporal y los portadores válidos son decisiones independientes.
4. Diferenciar **jugar** un Arma de **ponerla en juego** directamente. No apliques automáticamente a una ruta las restricciones temporales, respuestas o anulaciones de la otra.
5. Generación de **acciones legales** y **validación al resolver**. Deben coincidir: no ofrecer una opción que luego fracase por un defecto de alcance, ni aceptar una jugada que no pasaría por la validación.

Si existe un parámetro como `portadores="propios"`, comprueba sus consumidores antes de cambiar el valor por defecto. Separa explícitamente **restricción escrita en la habilidad** de **defecto general del motor**. Evita afectar otras clases de objetivos.

### A3. Comportamientos que NO hay que romper

El informe indica que el motor actualmente hace esto al equipar sobre un Aliado rival mediante una ruta especial:

- El **dueño del Arma** sigue siendo quien inició la partida con ella.
- El **controlador del Arma** pasa a ser el **controlador del portador**.
- «Tú», «tus Aliados», activaciones, pagos y disparadas del Arma se interpretan respecto del **controlador del Arma**, no de su dueño.
- Si cambia el controlador del portador, el Arma lo acompaña conforme a las reglas de control existentes.
- El acto de portar no se debe implementar como un evento ficticio de cambio de control si la carta ya entra bajo el controlador correspondiente.

**NO reescribas estas semánticas de control.** Las correcciones del lote A son sobre la **legalidad y selección del portador**, no sobre quién controla el Arma después de entrar.

### A4. Pruebas de aceptación obligatorias

Agrega pruebas persistentes dentro del repositorio (no solo sondas temporales):

- [ ] Arma normal, coste pagado, portador propio permitido.
- [ ] Arma normal, coste pagado, portador oponente permitido.
- [ ] El mismo Arma con restricción «que controles» rechaza un Aliado oponente.
- [ ] Restricción «Aliado oponente» rechaza uno propio.
- [ ] Sin portador válido: acción ausente, sin pago y sin entrada.
- [ ] Jugar Arma sin pagar coste sobre Aliado rival, respetando restricciones escritas.
- [ ] Permiso para jugar en otro momento: no amplía ilegalmente cuándo se puede jugar ni restringe arbitrariamente al portador.
- [ ] La lista de acciones legales y el ejecutor aceptan/rechazan los mismos escenarios.
- [ ] Al entrar en Aliado rival: dueño conservado, controlador del Arma = controlador del portador.
- [ ] Activación, disparada y efecto continuo de esa Arma utilizan correctamente al controlador.
- [ ] Mantener pruebas previas de límite de Armas, anulación y prohibición expresa de portar.

**Criterio de cierre A:** los casos 1, 2, 4 y 5 dejan de fallar en los escenarios legalmente autorizados, sin romper los controles ni los requisitos particulares.

## LOTE B — Completar mecanismos generales respaldados

**Alcance:** requisitos de portador (8 y 24), múltiples Armas (20–22), devolución de control que invalida al portador (18) y orden continua/entrada (48). El caso 23 puede recibir una prueba de regresión por la misma ruta, **sin modificar una regla no confirmada**.

### B1. Requisitos iniciales frente a restricciones continuas

**No implementes una revalidación universal.** Una aclaración oficial de Imperio distingue expresamente una condición de Fuerza evaluada **al portar inicialmente**: si después cambia la Fuerza, esa Arma permanece.

Diseña, si el motor lo necesita, dos categorías separadas:

1. **Requisito inicial de portador:** comprueba la característica al jugar/portar; una modificación posterior no deshace automáticamente la anexión.
2. **Restricción continua de portador:** solo cuando la regla o el texto exija mantenerla; se reevalúa al cambiar el estado y, si corresponde, deja al Arma sin portador válido.

Incluye el requisito estructural de ser un **Aliado válido** y las prohibiciones continuas expresas, sin confundirlos con un mínimo o máximo de Fuerza revisado solo al entrar.

**Pruebas mínimas:**

- [ ] Rechazar al jugar cuando no se cumple un requisito inicial de Fuerza/coste/raza.
- [ ] Una vez portada correctamente, modificar la Fuerza no la retira si esa condición era solo inicial.
- [ ] Un texto expresamente continuo sí se reevalúa, solo cuando haya respaldo para ese efecto.
- [ ] Si el portador deja de ser Aliado válido, se limpia la relación sin dejar un Arma colgada.
- [ ] El análisis identifica qué cambios son de datos declarativos y cuáles de reglas generales.

Si el soporte declarativo aún no permite saber si una condición es inicial o continua, no adivines: diseña un campo explícito y escribe pruebas de ambas clases.

### B2. Capacidad de portar múltiples Armas

La limitación por defecto debe mantenerse: normalmente un Aliado porta **una Arma**. Si una habilidad o efecto concede capacidad para más, el sistema debe permitir la cantidad autorizada.

Las aclaraciones de Imperio establecen para el caso de perder la capacidad de portar múltiples Armas que **permanece la última Arma jugada** y las adicionales correspondientes van al Cementerio de sus dueños.

Requisitos técnicos:

- No asumir que `portador.armas` como lista ya equivale a soporte funcional de múltiples Armas.
- Conservar el **orden real de juego/anexión** de las Armas, sin depender de orden incidental de iteración.
- Aplicar correctamente la capacidad vigente del Aliado al intentar anexar otra Arma.
- Al reducirse la capacidad, conservar la(s) Arma(s) que corresponda(n) según la aclaración y retirar las restantes a las zonas correctas de sus **dueños**.
- Soportar dueños distintos entre Armas del mismo portador, sin transferir propiedad.
- Recalcular si la capacidad dependía de una fuente que sale o pierde su habilidad.
- Evitar bucles de recalcular capacidad/revisar portador/cambiar habilidad.

**Pruebas mínimas:**

- [ ] Segunda Arma rechazada sin permiso especial.
- [ ] Segunda Arma aceptada cuando el límite aumenta a dos.
- [ ] Las dos Armas pueden tener distintos dueños y mantienen el controlador correcto.
- [ ] Al perder la capacidad adicional, permanece la última jugada cuando corresponda.
- [ ] Las Armas excedentes salen hacia el Cementerio de sus respectivos dueños.
- [ ] La capacidad desaparece correctamente cuando su fuente es silenciada o sale del juego.
- [ ] Ningún evento permite exceder transitoriamente el límite salvo autorización específica.

**Límite de este encargo:** si aparece una mecánica nueva para cambiar voluntariamente portadores, intercambiar Armas o inmunizar un Arma contra la salida, no la implementes aquí: eso requiere auditoría aparte.

### B3. Recuperación de control que deja un Arma sin portador válido

Caso de prueba con **habilidades hipotéticas**, sin nombrar cartas externas:

- A es dueño de un Aliado actualmente controlado por B.
- B es dueño de un Arma portada por ese Aliado.
- Se resuelve una habilidad equivalente a «Cada jugador gana el control de las cartas de las que sea dueño; los jugadores no pueden ganar el control de cartas de las que no sean dueños».

Existe una aclaración oficial para la interacción: si, debido a la recuperación de control y a la prohibición, el Arma ya no puede conservar un portador válido, va al **Cementerio de su dueño**.

**Implementa solo esta consecuencia respaldada**, utilizando las rutas genéricas de recuperar control, validar portador y desanexar Armas.

Pruebas mínimas:

- [ ] El Aliado regresa al controlador exigido por el efecto.
- [ ] El Arma ajena que no puede acompañarlo deja de estar portada.
- [ ] El Arma llega al Cementerio de su verdadero dueño.
- [ ] No se cambia la identidad de dueño ni se dejan referencias huérfanas.
- [ ] La misma situación sin prohibición adicional conserva correctamente la relación Arma/portador cuando las reglas lo permitan.

**FRONTERA CON LOTE C:** el caso 17 (si se puede jugar inicialmente un Arma sobre un jugador que tiene prohibido ganar control de cartas ajenas) sigue **abierto y prohibido en este encargo**. No lo resuelvas por analogía con la recuperación de control. Si las rutas de código están acopladas y no se puede corregir B3 aisladamente, informa el bloqueo.

### B4. Habilidades continuas antes de habilidades disparadas de entrada

Una aclaración oficial de Imperio señala que las habilidades continuas empiezan a producir efectos desde que la carta entra en juego, antes de que se disparen sus habilidades de entrada.

Escenario sintético:

- Arma: «El portador gana Indestructible».
- La misma Arma: «Cuando esta Arma entra en juego, destruye al portador».

Comprueba que, al entrar, se incorpora el efecto continuo antes de la resolución de la disparada. Si el motor ya lo hace, **añade prueba, no reescribas el motor**.

Pruebas mínimas:

- [ ] Continua de protección efectiva al resolver la disparada de entrada.
- [ ] Silenciar la fuente antes de que la continua pueda aplicarse produce la diferencia prevista por el sistema de prioridades ya auditado.
- [ ] La prueba no altera el mecanismo general de protección contra pérdida de habilidades ni las reglas de anulación.

**FRONTERA CON LOTE C:** no uses este cambio para decidir los casos 39, 50 o 54 (disparadas pendientes, salida de la fuente o una fuente previamente silenciada). Esos casos se investigarán aparte.

## C. LOTE C — CONGELADO / FUERA DE ALCANCE

**No implementar ni modificar:** casos **6, 17, 35, 36, 39, 50, 54, 55, 56, 57, 58, 59 y 60**, ni cualquier otra interacción no expresamente incluida en A/B cuya resolución reglamentaria permanezca abierta.

Esto incluye especialmente:

- Inmunidad a ser afectado por Armas frente a la legalidad de portar.
- Prohibición de ganar control aplicada al **momento inicial** de jugar un Arma.
- Cambios de reglas de destrucción/destierro **simultáneos** y su prioridad con protecciones de Armas.
- Disparadas ya pendientes, disparadas de salida y último estado conocido.
- Inmunidad a efectos oponentes cuando el dueño del Arma y el controlador difieren.
- Reglas generales nuevas de «no puede ganar habilidades», «no puede salir del juego» y conflictos derivados.

**No aproveches el trabajo de A/B para retocar esas rutas.** Si una prueba del lote C falla tras los cambios, repórtalo como posible regresión y detén la parte implicada, sin introducir un criterio reglamentario nuevo.

## D. Restricciones de desarrollo

1. No agregues cartas al catálogo. Mantén su alcance exclusivo a Ángeles y Demonios; fixtures de futuras mecánicas solo dentro de tests.
2. No hagas excepciones por nombre de carta o identificador; implementa semánticas declarativas generales.
3. No cambies el principio existente **dueño != controlador** cuando el Arma se porta en un Aliado rival.
4. No debilites, saltes ni elimines tests existentes. Actualiza una expectativa solo cuando exista evidencia de que la regla previa era incorrecta y documenta por qué.
5. Las pruebas nuevas deben vivir en el repositorio y ejecutarse en la suite habitual; no basta con una sonda dentro de un directorio temporal.
6. Divide el trabajo en commits diferenciados por A/B y por mecanismo, de manera que puedan revertirse cambios concretos sin perder los demás.
7. Respeta el estado actual del repositorio y cualquier cambio previo no relacionado.
8. Si una instrucción entra en conflicto con el DAR vigente, **no impongas una interpretación personal**. Deja el caso pendiente y solicita una aclaración, sin tocar C.

## E. Orden de trabajo recomendado

1. **Diagnóstico breve A:** rutas actuales de selección y validación de portador, alcance por defecto y llamadas desde efectos.
2. **Implementar A:** selección de Aliados propios/oponentes sin cambiar control, pago ni restricciones especiales.
3. **Verificar A:** pruebas nuevas y regresiones de juego, respuesta, anulación y control.
4. **Implementar B1:** requisitos iniciales/continuos, limitados a semánticas justificadas.
5. **Implementar B2:** múltiples Armas, orden de entrada y retiro del excedente.
6. **Implementar B3:** devolución de control y pérdida de portador válido, aislando el caso 17.
7. **Verificar B4:** orden continua/entrada; cambiar código solamente si la prueba demuestra un defecto.
8. **Ejecutar suites dirigidas + regresión general + métricas estrictas**. Una auditoría de partidas aleatorias puede complementar, pero no reemplaza las pruebas por contrato.

## F. Entregable de cierre

Al terminar, responde con un informe Markdown que contenga:

### 1. Matriz de casos A/B

| Caso | Regla esperada | Resultado anterior | Resultado nuevo | Test de regresión | Commit | Estado |
|---|---|---|---|---|---|---|

### 2. Código cambiado

Archivos, funciones y decisiones de diseño, especificando qué preservaste y por qué.

### 3. Pruebas realizadas

Comandos exactos, suites, cantidades de pruebas aprobadas, fallos y métricas del catálogo. No informes «sin regresiones» si faltan suites por ejecutar.

### 4. Pendientes y límites

Separa:

- Casos A/B que quedaron bloqueados por una regla no confirmada.
- Nuevas pruebas que aún falta incorporar.
- **Lote C intacto**, con lista de casos no modificados.

### 5. Confirmación de alcance

Declara expresamente:

> Se trabajó únicamente en los lotes A y B. No se añadieron cartas ajenas a Ángeles y Demonios. No se fijaron nuevas reglas ni se implementaron correcciones de los casos del lote C.

**Criterio final de éxito:** el motor permite las jugadas de Armas rivales confirmadas, conserva el control correcto, incorpora las capacidades A/B respaldadas y tiene pruebas permanentes que detectarán regresiones, sin anticipar decisiones del lote C.
