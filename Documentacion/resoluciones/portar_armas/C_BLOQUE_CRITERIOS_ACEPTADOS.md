# Bloque C — Criterios aceptados para el simulador de MyL

**Proyecto:** simulador de Mitos y Leyendas (MyL), formato Imperio, catálogo Ángeles y Demonios.  
**Fecha de consolidación:** 08-11-2026.  
**Alcance:** investigaciones C1, C2, C3 y C4 sobre Armas, portadores, control, habilidades y salidas del juego.  
**Decisión de proyecto:** **18 criterios ACEPTADOS como comportamiento objetivo del simulador**: 11 dictámenes de confianza alta y 7 interpretaciones más probables adoptadas para avanzar.  
**Estado de implementación:** **POR AUDITAR**. «Aceptado» no significa «implementado», «probado» ni «confirmado oficialmente».

> **Instrucción para el agente de desarrollo:** este documento es la especificación de comportamiento acordada para una futura auditoría e implementación autorizada. Contrasta primero código y pruebas actuales con cada criterio. No conviertas incertidumbres excluidas en reglas nuevas, no alteres el catálogo `datos/programas/` y conserva los cierres de A, B y B.5. No presupongas que la auditoría del 07-11-2026 representa el estado actual tras B.5.

## 1. Decisión y alcance de la aceptación

Se reúnen los dos grupos investigados previamente:

| Origen | Cantidad | Significado de «aceptado» | Identificación |
|---|---:|---|---|
| Seguridad **alta** | **11** | Dictamen reglamentario de alta confianza, con sus límites explícitos | `ALTA` |
| Seguridad **media** | **7** | Se elige la **hipótesis más probable como regla operativa del simulador**, aun faltando confirmación oficial específica | `ADOPTADA` |
| **Total** | **18** | Comportamientos objetivo que podrán pasar a contratos y pruebas tras la auditoría técnica | `ACEPTADO` |

La confianza porcentual expresa una **estimación razonada** de la investigación anterior. **No** equivale a probabilidad estadística, dictamen oficial ni porcentaje publicado por MyL. Adoptar una hipótesis no cambia su nivel de evidencia: se acepta **para desarrollar este simulador**, y se reabrirá ante una fuente oficial que la contradiga.

**Exclusión expresa:** `C1-57` («esta Arma no puede cambiar de controlador» cuando cambia el control del portador) **NO está aceptado**. El 80 % de confianza respaldaba una distinción general, pero no elegía un desenlace completo entre mantener el Arma anexada, enviarla a Cementerio o impedir el cambio del Aliado. Permanece en investigación.

### Fuentes de referencia y precedencia

1. [DAR oficial de Imperio](https://blog.myl.cl/dar-agosto-2025-imperio/), usando la edición efectiva de **abril de 2026** al efectuar cambios transversales.
2. [Aclaraciones oficiales de interacciones del formato Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/).
3. [Presentación oficial de cambios Imperio 2026](https://blog.myl.cl/imperio-2026-estas-preparado-para-lo-que-viene/).
4. Documentos de investigación originales: `C_LOTES_01_SEGUROS.md`, `C_LOTES_02_MEDIANAMENTE_SEGUROS.md` y `C_LOTES_03_CON_DUDAS.md`.
5. `AUDITORIA_PORTAR_ARMAS_RESPUESTA.md` (07-11-2026) e informe del cierre B.5 (`816e168`, `63ebc23`), **solo como antecedentes de código o reportes de cambios**, no como prueba de la regla oficial.

**Precedencia:** una regla oficial posterior y aplicable prevalece sobre una hipótesis adoptada. Los resultados actuales del motor no constituyen evidencia reglamentaria.

## 2. Matriz maestra de los 18 criterios aceptados

| ID | Lote | Origen | Confianza | Resultado objetivo resumido |
|---|---|---|---:|---|
| **C1-55** | C1 | ALTA | 97 % | Inmunidad válida frente a **efectos** de Armas impide que tales efectos afecten al protegido. |
| **C1-56** | C1 | ALTA | 99 % | «Tú», «tus», «tu oponente» y activaciones del Arma se interpretan desde su **controlador efectivo**, no su dueño. |
| **C1-17** | C1 | ADOPTADA | 90 % | Prohibir «ganar control de cartas ajenas» no invalida **por sí solo** jugar un Arma propia sobre un Aliado rival. |
| **C1-06L** | C1 | ADOPTADA | 80 % | «No puede ser afectado por Armas» bloquea efectos, **no automáticamente la anexión**, si no hay otra restricción. |
| **C2-59** | C2 | ALTA | 96 % | «No puede ganar habilidades» impide nuevas habilidades otorgadas, pero no borra las impresas ni impide portar por sí mismo. |
| **C2-60** | C2 | ALTA | 97 % | «No puede perder» y «no puede ganar» regulan operaciones distintas; ninguna anula a la otra. |
| **C2-E** | C2 | ALTA | 99 % | El fin de la duración de una habilidad otorgada es «dejar de ganar», no un evento de «perder habilidad». |
| **C2-P1** | C2 | ADOPTADA | 85 % | Una protección **directa** («no puede ser destruido»), sin concesión de habilidad, sigue funcionando aunque el Aliado no pueda ganar habilidades. |
| **C2-P2** | C2 | ADOPTADA | 88 % | La concesión **continua** de una habilidad vuelve a aplicarse cuando cesa «no puede ganar», si la fuente sigue vigente. |
| **C2-P3** | C2 | ADOPTADA | 85 % | Un Arma puede jugarse y quedar anexada si cumple requisitos estructurales, aunque su única bonificación resulte impedida. |
| **C3-39A** | C3 | ALTA | 99 % | Al salir el Arma, termina su aura antes de resolver su disparada posterior de salida. |
| **C3-50** | C3 | ALTA | 97 % | Silenciar una fuente **después de declarada válidamente** su disparada no cancela automáticamente esa disparada. |
| **C3-54** | C3 | ALTA | 99 % | Si la fuente carece de habilidad en la ventana pertinente de salida, no genera su propia disparada «cuando salga». |
| **C3-39B** | C3 | ADOPTADA | 85 % | La disparada «cuando salga» que menciona «su portador» puede referirse al **último portador legítimo** antes de salir. |
| **C4-35** | C4 | ALTA | 95 % | En destrucción **realmente simultánea** de portador y Arma que da Indestructible, se salva el portador y sale el Arma afectada. |
| **C4-36** | C4 | ALTA | 95 % | Mismo principio para destierro verdaderamente simultáneo e Indesterrable concedido por el Arma. |
| **C4-58A** | C4 | ALTA | 98 % | «No puede salir del juego» impide cualquier salida del juego cubierta, no solo destruir o desterrar. |
| **C4-58B** | C4 | ADOPTADA | 90 % | En una **única salida atómica** del Arma fuente y su portador, «no puede salir» se verifica con el estado previo y protege al portador. |

**Distribución:** C1 = 4 criterios; C2 = 6; C3 = 4; C4 = 4. Los 18 son **criterios**, no necesariamente 18 fallos distintos de la auditoría original.

## 3. Contratos aceptados por lote

Cada contrato describe **precondición → efecto esperado**. Los escenarios son *sintéticos* y no crean cartas reales ni nuevas entradas de catálogo.

### C1 — Inmunidad, anexión y control (4 criterios)

#### C1-55 — Protección contra efectos de Armas [ALTA, 97 %]

**Regla aceptada.** Si un Aliado no puede ser afectado por efectos de Armas, una habilidad de Arma no puede cambiar sus habilidades, Fuerza, estado, restricciones ni zona en la medida cubierta por esa inmunidad. El motor debe verificar la protección **al aplicar el efecto**, no únicamente al elegir el portador.

**Contratos:**

1. A es inmune a efectos de Armas; X intenta concederle +2 Fuerza → A no recibe +2.
2. X intenta quitar habilidades a A inmune → A conserva las habilidades protegidas.
3. Una habilidad de X afecta a A inmune y a B no inmune → se previene solo la parte dirigida a A, si el efecto permite resolver el resto.
4. Si la inmunidad dice «Armas oponentes», se utiliza el **controlador efectivo** de X para determinar si X es oponente.

**Límite:** la inmunidad **al efecto** no resuelve por sí sola una prohibición textual de ser **objetivo** o de **portar**. La elección de permitir anexión sin aplicar la habilidad se adopta específicamente en C1-06L.

#### C1-56 — Pronombres y controlador efectivo del Arma [ALTA, 99 %]

**Regla aceptada.** «Tú», «tus Aliados», «tu oponente», «durante tu Vigilia» y quién utiliza las habilidades de X se determinan desde quien **controla X**, no desde su propietario. Dueño y controlador se almacenan de forma distinta. Si X va a Cementerio, Destierro, Mano o Castillo, usa las zonas de su **dueño**, según corresponda.

**Contrato:** P1 es dueño de X; P2 la controla. «Tu oponente Bota 2» afecta a P1; «tus Aliados» alude a los de P2. Si X sale al Cementerio, va al Cementerio de P1.

**Límite:** este criterio define cómo interpretar referencias **una vez determinado el controlador**; C1-17 adopta una regla operativa específica sobre entrada de Armas sobre Aliado rival, pero C1-57 sigue abierto para transferencias restringidas.

#### C1-17 — Abu Simbel y jugar Arma sobre Aliado rival [ADOPTADA, 90 %]

**Regla operativa aceptada.** Una restricción «no puedes ganar control de cartas de las que no eres dueño» no vuelve ilegal, **por sí sola**, jugar un Arma propia sobre un Aliado que controla el oponente. **Jugar, anexar, controlar y ganar control no son eventos equivalentes**. Al entrar, el Arma se asocia a un portador válido y su controlador se determina por la regla aplicable a Armas, sin inventar una activación de «ganar control» solo por esa asignación inicial.

**Contratos:**

1. Sin restricción adicional: P1 juega X propia sobre A de P2 en momento legal → X queda anexada a A, su dueño sigue siendo P1 y su controlador efectivo se determina por la relación de Armas/portador.
2. Con la restricción genérica «no ganar control» presente: la jugada anterior **no se rechaza exclusivamente por esa frase**.
3. No emitir un evento artificial de `ganar_control` por la mera asignación inicial de controlador de X.

**Límites pendientes:** si Abu Simbel o una carta concreta impone **otra** condición adicional, se aplica su texto; no se resuelve aquí toda secuencia de **devolución posterior** de control, ni el caso C1-57 de Arma que tiene prohibido cambiar controlador. Mantener el comportamiento de B.5 para portadores que efectivamente pierden validez.

#### C1-06L — Inmunidad a Armas y legalidad de anexar [ADOPTADA, 80 %]

**Regla operativa aceptada.** «No puede ser afectado por Armas» **no se interpreta como** «no puede portar Armas». Si el Aliado es un portador estructuralmente válido, el Arma puede quedar anexada, pero los efectos de X cubiertos por la inmunidad no se aplican a ese Aliado.

**Contratos:**

1. A inmune a efectos de Armas; X solo le otorga Indestructible → X se anexa legalmente; A **no gana** Indestructible mientras la inmunidad le impida ser afectado.
2. Si X además tiene un efecto independiente sobre B no protegido, ese efecto puede operar conforme a su texto.
3. Si la inmunidad aparece después de anexada X, la relación de portar no desaparece **por esa sola inmunidad**; se impiden los efectos cubiertos.
4. Si la inmunidad cesa y X continúa anexada con una concesión continua, la concesión vuelve a evaluarse.

**Límite:** «no puede portar Armas» es una prohibición distinta y obliga a evaluar la legalidad del portador conforme a B.5. «No puede ser objetivo» puede impedir elegir A cuando el texto efectivamente exige un objetivo; **no** se equipara a «no puede ser afectado». La jugada con beneficio totalmente impedido se admite mediante C2-P3.

### C2 — Habilidades impresas, ganadas y protecciones (6 criterios)

#### C2-59 — Bloqueo de ganancia de habilidades [ALTA, 96 %]

**Regla aceptada.** «El portador no puede ganar habilidades» impide incorporar habilidades o palabras clave nuevas, como Indestructible concedida por X. No elimina habilidades ya impresas ni prohíbe por sí sola portar. La habilidad de X que **permanece en X** tampoco desaparece automáticamente por esa frase.

**Contratos:** A conserva su habilidad impresa; no obtiene Indestructible de una concesión bloqueada; si no cuenta con otra protección puede ser destruido; X puede seguir anexada si la jugada cumple las condiciones de C2-P3.

#### C2-60 — «No puede perder» no es «puede ganar» [ALTA, 97 %]

**Regla aceptada.** «No puede perder habilidades» protege contra operaciones cubiertas de pérdida de habilidades que ya existen. «No puede ganar habilidades» impide nuevas concesiones. Ninguna disposición anula la otra.

**Contratos:**

- Con ambas restricciones: A conserva una habilidad impresa protegida, pero **no recibe** una nueva Indestructible concedida por un Arma.
- «No puede ganar» no borra una habilidad que A ya tenía.
- Una conversión o entrada «sin habilidad» no se revierte automáticamente por una protección contra **perder** habilidades. Sus casos combinados más complejos siguen pendientes en C2-D4.

#### C2-E — Terminar duración no equivale a perder habilidad [ALTA, 99 %]

**Regla aceptada.** Si un efecto temporal otorgó Furia, Indestructible u otra habilidad hasta cierto instante, el fin de su duración hace que el Aliado **deje de ganarla**. No cuenta como efecto separado de «perder habilidad», y «no puede perder habilidades» no eterniza el bono.

**Contrato:** A gana Furia hasta fin de turno y luego adquiere «no puede perder habilidades» → al terminar el turno la Furia concedida termina normalmente, salvo otra fuente válida.

#### C2-P1 — Protección directa sin concesión de habilidad [ADOPTADA, 85 %]

**Regla operativa aceptada.** Una fuente X que diga «el portador **no puede ser destruido**» o que **prevenga** directamente la destrucción protege mediante una restricción/prevención del efecto, **sin añadir necesariamente Indestructible a las habilidades del portador**. Por tanto, «no puede ganar habilidades» **no** desactiva por sí sola esa protección directa.

**Contratos:**

1. A no puede ganar habilidades; X dice «el portador gana Indestructible» → A no obtiene Indestructible (C2-59).
2. Mismo A; Y dice directamente «el portador no puede ser destruido» → la destrucción cubierta se impide, **sin** añadir Indestructible a `habilidades_efectivas(A)` por mera equivalencia.
3. X dice «esta Arma es Indestructible» → la restricción de A para ganar habilidades no afecta esa habilidad propia de X.

**Límite:** aplicar el texto literal y las clasificaciones del DAR. No traducir indiscriminadamente **todas** las prevenciones o «no puede salir» a un bono de Indestructible; las redacciones particulares potencialmente ambiguas aún requieren inspección.

#### C2-P2 — Reanudación de concesión continua [ADOPTADA, 88 %]

**Regla operativa aceptada.** Una concesión continua como «el portador gana Indestructible mientras porte esta Arma» depende del estado **actual**: se suspende mientras «no puede ganar habilidades» impida el bono y **se reanuda** al cesar esa prohibición si la fuente sigue en juego y el portador sigue siendo válido.

**Contratos:**

1. X concede Indestructible → aparece «no puede ganar» → desaparece la concesión → cesa «no puede ganar» → vuelve Indestructible por X.
2. La prohibición ya existe al anexar X → no hay bono inicialmente → cesa prohibición con X todavía anexada → aparece bono sin reanexar.

**Límite:** este acuerdo **solo cubre concesiones continuas**. El destino de una concesión de **una sola resolución** bloqueada en el instante de aplicación permanece abierto (C2-D1); no se reactivará mediante una regla genérica inventada.

#### C2-P3 — Arma cuya única bonificación está impedida [ADOPTADA, 85 %]

**Regla operativa aceptada.** Es legal **jugar y anexar** un Arma a un portador que reúne los requisitos de juego y anexión aun si, por una restricción de ese portador, el efecto concedido por el Arma resulta completamente ineficaz. La legalidad estructural y la efectividad del bono son verificaciones separadas.

**Contratos:**

1. X solo dice «el portador gana Indestructible»; A puede portar Armas, pero no ganar habilidades → X puede jugarse y anexarse; A no gana Indestructible.
2. Si A recupera la capacidad de ganar habilidades y X concede continuamente el bono → el bono se reevalúa según C2-P2.
3. Si A **no puede portar** X, o no se cumple un requisito explícito de elección/jugada → la anexión es inválida; C2-P3 **no** permite saltarse el requisito.

**Límite:** los efectos que dicen «poner en juego» en vez de «jugar» deben conservar sus condiciones específicas. Este acuerdo no declara legal cualquier jugada con **objetivos exigidos inválidos**, costes impagables o prohibiciones expresas.

### C3 — Disparadas, silencio y último portador (4 criterios)

#### C3-39A — La continua del Arma cesa al salir [ALTA, 99 %]

**Regla aceptada.** Al salir X del juego, X deja de otorgar Indestructible u otra concesión continua a A. Si X tiene una habilidad válida «cuando salga, destruye a su portador» que se **resuelve después de la salida**, la concesión de X ya no protege a A en esa resolución.

**Contrato:** A solo es Indestructible por X → X sale legalmente → cesa la continua → la disparada de salida válida intenta destruir a A → A puede ser destruido si no está protegido por otra fuente.

**Límite:** esta conclusión sobre **orden y protección** usa C3-39B para fijar la referencia al antiguo portador. No implica que toda salida de X sea una «destrucción».

#### C3-50 — Silencio posterior a una disparada declarada [ALTA, 97 %]

**Regla aceptada.** Silenciar la fuente **después de que una habilidad disparada haya sido declarada correctamente** no elimina automáticamente el efecto ya declarado. Solo una cancelación, prevención o condición válida y específica podría cambiar su resolución.

**Contratos:** X declara válidamente «cuando su portador ataca, roba» → X pierde habilidades como respuesta → la habilidad declarada sigue el proceso de resolución. Si X **ya estaba silenciada al momento que permite disparar**, no genera esa habilidad.

**Límite:** no determina si existe una ventana entre **detección y declaración** donde el silencio evita generar la disparada (C3-D2).

#### C3-54 — Fuente sin habilidad en la ventana de salida [ALTA, 99 %]

**Regla aceptada.** Si X carecía de su habilidad de salida en el **momento reglamentario de referencia**, no crea «cuando esta Arma salga» al salir. La futura recuperación de texto en otra zona no crea retroactivamente una disparada.

**Contratos:** X silenciada antes de su salida → X sale → no ejecuta «cuando salga». Si ya había generado y declarado una disparada válida antes del silencio, evaluar mediante C3-50.

**Límite:** la instrumentación debe respetar la ventana concreta del DAR vigente y no consultar mecánicamente solo el texto de la carta ya en Cementerio.

#### C3-39B — Referencia al último portador [ADOPTADA, 85 %]

**Regla operativa aceptada.** Una habilidad de X «cuando esta Arma salga del juego, [efecto sobre] su portador» puede identificar al **último portador legítimo inmediatamente anterior a la salida**. El evento de salida conserva esa identidad antes de borrar la relación de anexión.

**Contratos:**

1. X está anexada a A; X sale individualmente; A sigue en juego → la disparada válida identifica a **A**, no `null`.
2. Si X fue movida de A a B antes de salir, la referencia registrada al salir es **B**.
3. Salida de X por pérdida sobrevenida de portador válido, conforme a B.5 → conservar el portador que correspondía al estado inmediatamente anterior, **si existe**, y generar «cuando salga» cuando la fuente tenía esa disparada habilitada.
4. Una referencia recordada no anula otras reglas de elegibilidad, zona, protección ni objetivos al resolver: si A ya no es afectable, no se fuerza el resultado.

**Límite:** no se establece aquí el orden general de múltiples disparadas simultáneas, ni cómo encadenar salidas simultáneas de fuente y portador cuando ninguna identidad resulta inequívoca (C3-D3/D4).

### C4 — Eventos simultáneos y restricciones de salida (4 criterios)

#### C4-35 — Destrucción realmente simultánea e Indestructible [ALTA, 95 %]

**Regla aceptada.** Si **un evento atómico inequívoco** intenta destruir A y X al mismo tiempo y X concede Indestructible a A en el estado de referencia previo, A se salva; X sale por destrucción si X no está protegida. El fin posterior del bono de X **no** reabre retroactivamente la destrucción ya evaluada.

**Contratos:** `destruir_varias([A, X])` y `destruir_varias([X, A])` deben producir la misma salida: A en juego; X en Cementerio de su dueño. Si X tiene protección propia, se evalúa por separado.

**Límite:** «destruye X **y luego** A» es secuencial y puede destruir a A en el segundo paso. **No** se afirma que todo «y» equivalga a simultaneidad (C4-D1).

#### C4-36 — Destierro realmente simultáneo e Indesterrable [ALTA, 95 %]

**Regla aceptada.** Para un evento atómico que intenta desterrar A y X juntos, si X concede Indesterrable a A en el estado anterior, A permanece y X va a Destierro si puede. La pérdida posterior de Indesterrable no revive el destierro prevenido.

**Contratos:** `desterrar_varias([A, X])` y `desterrar_varias([X, A])` producen el mismo resultado; un **segundo** destierro, expresamente posterior a la salida de X, puede afectar a A.

**Límite:** Indesterrable no equivale a Indestructible. No convertir secuencias de verbos distintos en un lote atómico sin base textual/reglamentaria.

#### C4-58A — «No puede salir del juego» [ALTA, 98 %]

**Regla aceptada.** Mientras se aplique, «el portador no puede salir del juego» impide cambios de zona que lo **saquen del juego**: destruir, desterrar desde el juego, devolver a Mano, barajar al Castillo y equivalentes cubiertos. La restricción no protege automáticamente a X ni prohíbe todo desplazamiento que permanezca dentro del juego.

**Contratos:** intentar enviar A desde juego a Cementerio/Destierro/Mano/Castillo → se impide en el alcance de la restricción; intentar retirar únicamente X → X puede salir si carece de protección propia.

#### C4-58B — Fuente y portador en un mismo evento atómico [ADOPTADA, 90 %]

**Regla operativa aceptada.** Si X concede continuamente «A no puede salir del juego» y **un solo evento de salida verdaderamente simultáneo** incluye a X y A, la imposibilidad de sacar A se evalúa con el **estado anterior al evento**. A permanece; X sale si puede; después deja de operar la protección de X.

**Contratos:**

1. Un lote atómico `[A, X]` → A permanece, X sale, siempre que X sea extraíble.
2. El mismo lote invertido `[X, A]` → **resultado idéntico**.
3. Dos eventos escritos expresamente en secuencia («retira X y luego A») → al segundo paso A puede salir, pues X ya no lo protege.
4. Si X también está protegida y no sale, debe evaluarse que su efecto continuo sigue activo para los eventos posteriores.

**Límite decisivo:** este acuerdo **no identifica por sí solo qué redacciones de cartas constituyen un evento atómico**. Esa cuestión sigue pendiente en C4-D1; tampoco resuelve reemplazos y múltiples destinos complejos (C4-D3/D4).

## 4. Compatibilidad obligatoria entre decisiones

Estas reglas deben funcionar juntas sin que un atajo convierta una mecánica en otra:

| Separación | Exigencia de implementación |
|---|---|
| **Dueño / controlador / portador** | Campos y referencias separados; zonas de salida del dueño, pronombres del controlador, asociación al portador. |
| **Portar / ser afectado / ser objetivo** | Una inmunidad al efecto no equivale a incapacidad de portar ni necesariamente a prohibición de elección de objetivo. |
| **Ganar / perder / dejar de ganar habilidad** | Operaciones independientes con duraciones y fuentes identificables. |
| **Concesión continua / efecto de una sola resolución** | Reevaluar continuas; no reejecutar retroactivamente efectos resueltos. |
| **Habilidad de X / habilidad otorgada a A** | El bloqueo de habilidades de A no borra por defecto la habilidad propia de X. |
| **Destruir / salir / perder portador** | Perder portador válido por B.5 lleva X al Cementerio del dueño, sin evento «destruida», pero sí «salió» cuando corresponda. |
| **Disparada detectada / declarada / resuelta** | C3-50 solo asegura permanencia tras declaración válida; no decidir ventanas intermedias sin fuente. |
| **Simultáneo / secuencial** | Usar estado previo para evaluar un lote atómico real; no usar el orden de la lista como orden reglamentario. |

**Regresión B.5 que no debe romperse:** la pérdida sobrevenida de portador válido hace salir el Arma al Cementerio de su **dueño**; ello **no** es destruir el Arma; las disparadas «cuando salga» y «cuando sea destruida» siguen diferenciadas, bajo las condiciones que les correspondan.

## 5. Frontera explícita: qué NO queda aceptado

Aceptar los siete criterios medios selecciona el núcleo más probable de varias preguntas antiguamente abiertas, **pero no cierra todas sus variantes**. Este documento prevalece como decisión operativa **solo dentro del alcance escrito** de cada criterio.

| ID de duda original | Estado tras esta consolidación |
|---|---|
| **C1-D1** | Núcleo resuelto operativamente por C1-06L; siguen distintas las prohibiciones textuales de **objetivo** y **portar**. |
| **C1-D2** | **ABIERTO**: `C1-57`, Arma impedida de cambiar controlador cuando cambia el portador. |
| **C1-D3** | Entrada inicial resuelta operativamente por C1-17; devoluciones/cambios **posteriores** y restricciones adicionales requieren evaluación separada. |
| **C2-D1** | Reevaluación de **continua** resuelta por C2-P2; concesión de una sola resolución bloqueada sigue **ABIERTA**. |
| **C2-D2** | Distinción entre bono de habilidad y protección **directa** adoptada por C2-P1; textos concretos ambiguos siguen sujetos a revisión. |
| **C2-D3** | Jugada de Arma con bono impedido aceptada en C2-P3; no habilita objetivos ilegales, prohibiciones de portar ni otras jugadas inválidas. |
| **C2-D4** | **ABIERTO**: combinaciones complejas de conversión, entrada sin habilidad, silencio y prohibiciones. |
| **C3-D1** | Núcleo de último portador aceptado en C3-39B; elegibilidad posterior y salidas combinadas pueden requerir reglas adicionales. |
| **C3-D2** | **ABIERTO**: silencio entre detección y declaración de disparada. |
| **C3-D3** | **ABIERTO**: salida simultánea de fuente y portador con disparadas encadenadas. |
| **C3-D4** | **ABIERTO**: orden de varias disparadas de salida de controladores distintos. |
| **C4-D1** | **ABIERTO**: decidir si «y», «todas», «luego» o puntuación generan realmente un lote atómico. |
| **C4-D2** | Núcleo **atómico verdadero** aceptado por C4-58B; falta clasificar la redacción/evento concreto. |
| **C4-D3** | **ABIERTO**: efectos multiverbo, múltiples destinos y reemplazos. |
| **C4-D4** | **ABIERTO**: disparadas de «cuando fuera a salir» antes de una salida efectiva. |

**Prohibiciones mientras existan estos pendientes:** no imponer un destino arbitrario al Arma en C1-57; no inventar prioridades de disparadas ni estados anteriores genéricos; no convertir todas las conjunciones «y» en simultaneidad; no modificar `datos/programas/`; no reescribir pruebas de otros lotes para hacer pasar una hipótesis.

## 6. Plan de auditoría y aceptación técnica posterior

El siguiente proceso es **un plan para una etapa de desarrollo posterior**, no trabajo ejecutado al generar este documento:

1. **Inventario técnico actual:** localizar implementación relevante en `myl/engine/game.py`, `myl/engine/state.py`, cálculo de continuas, protecciones, disparadas, cambio de controlador y salida de Armas. Comprobar el estado real posterior a B.5.
2. **Matriz por criterio:** para cada uno de los 18 IDs, registrar: función(es), prueba existente, diferencia observada, contrato sintético mínimo, resultado, alcance, estado y commit. No inferir corrección solo porque una carta haya aparecido en simulaciones.
3. **Contratos aislados:** crear pruebas sintéticas (sin altas en las 302 cartas) con variantes de controlador/dueño, orden invertido de listas atómicas, fuentes silenciadas y condiciones de protección. Mantener las zonas verificables.
4. **Separación de resultados:** `ACEPTADO / NO AUDITADO`, `COINCIDE`, `NO COINCIDE`, `CORREGIDO Y PROBADO` o `BLOQUEADO POR DUDA EXCLUIDA`. Una decisión reglamentaria aceptada puede seguir sin soporte técnico.
5. **Ejecución controlada:** primero pruebas dirigidas, después suites pertinentes L3/L4 y regresión B.5, y solo entonces auditoría semántica más amplia, si el usuario autoriza cambios.
6. **Cierre individual:** anotar criterio, función, prueba, resultado observado, fuente del comportamiento y commit. Una prueba que no alcanza el escenario **no** permite marcarlo completo.

### Plantilla de registro técnico

| Campo | Valor a completar durante la auditoría |
|---|---|
| ID / criterio | `C?-??` |
| Decisión | `ALTA` o `ADOPTADA` |
| Contrato observado | Precondición → zonas / controlador / portador / habilidad / disparada |
| Ruta de motor | Archivo + función(es) reales |
| Prueba | Nombre + escenario cubierto |
| Estado técnico | `NO AUDITADO` / `COINCIDE` / `NO COINCIDE` / `CORREGIDO Y PROBADO` |
| Regresiones | Resultados de B.5 y suites pertinentes |
| Evidencia de cierre | Commit y ejecución reproducible |

## 7. Cierre documental

**Quedan aceptados para el simulador:** `C1-55`, `C1-56`, `C1-17`, `C1-06L`, `C2-59`, `C2-60`, `C2-E`, `C2-P1`, `C2-P2`, `C2-P3`, `C3-39A`, `C3-50`, `C3-54`, `C3-39B`, `C4-35`, `C4-36`, `C4-58A` y `C4-58B` (**18**).

**No aceptado:** `C1-57` y los subcasos expresamente abiertos en la sección 5. La eventual investigación conjunta de pendientes de A/B/B.5/C se realizará por separado.

**Sin cambios realizados al simulador:** este Markdown consolida decisiones de comportamiento; no afirma haber modificado, compilado ni probado el motor o el catálogo.
