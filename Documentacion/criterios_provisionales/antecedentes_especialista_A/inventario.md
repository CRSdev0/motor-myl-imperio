# Inventario retrospectivo — Especialista A

Fecha: 2026-10-05. Incorporación solicitada por el usuario a partir del chat y documentación local.

La autoría «Especialista A» es una atribución retrospectiva explícita del usuario, no una identificación comprobada a partir de nombres de los documentos. No se aportó un informe de fuentes dedicado por caso para esta incorporación. Hay referencias, adjuntos y dictámenes históricos existentes: no se afirma que nunca existieron documentos ni se borra evidencia local. No se verifican nuevas fuentes externas en este trabajo documental.

Se incluyen todas las situaciones reconstruidas, incluso preguntas pendientes y contratos técnicos relacionados, pero se separan sus estados. Consultar a un especialista no demuestra por sí solo una ambigüedad real ni que la respuesta sea interpretativa: algunas consultas aclaraban texto expreso. Los casos C permanecen CP-001–003; las opiniones contradictorias sobre opcionalidad anteriores a C permanecen antecedentes sustituidos/no verificados en CP-001, sin reasignación que oculte su retractación.

## Cobertura y límites

Este inventario cubre las consultas recuperables de la conversación, Mecanicas y reglas confusas, decisiones D17–D32, planes de los verbos y auditoría de Oro. El catálogo separado `consultas_historicas.md` conserva además cada respuesta identificada en los dictámenes 02 y 03. No es una garantía de reconstrucción de conversaciones externas no aportadas. No se marcan como PASS casos solo por estar documentados.

<a id="cp-004"></a>
## CP-004 — Mostrar la última carta del Castillo

- **Escenario / consulta:** Castillo de una carta; Mostrar sin moverla frente a moverla después.
- **Criterio o conducta documentada:** Revelar no vacía el Castillo; la derrota ocurre al retirar físicamente la última carta.
- **Estado y límite:** Aclaración recibida; implementada según documentación, sin auditoría nueva.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 07_verbos.md; estado_verbos.md; conversación sobre Mostrar.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-005"></a>
## CP-005 — Buscar ajena con destino Mano implícito

- **Escenario / consulta:** A busca un Aliado de B en el Castillo de B sin destino expreso.
- **Criterio o conducta documentada:** La carta permanece en origen; no se redirige a Mano de B; se cierra y baraja el Castillo intervenido.
- **Estado y límite:** Interpretación adoptada y pruebas históricas documentadas.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** Mecanicas y reglas confusas.md §1; 07_verbos.md Buscar.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-006"></a>
## CP-006 — Buscar ajena con destino Mano explícito

- **Escenario / consulta:** Busca en Castillo rival y pon la carta en tu Mano.
- **Criterio o conducta documentada:** Permiso textual permite Mano ajena; owner permanece y controller es None fuera del juego. No autoriza otras excepciones globales.
- **Estado y límite:** Interpretación adoptada; jurisprudencia invocada no verificada independientemente.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** Mecanicas y reglas confusas.md §1; test_cartas_ajenas_buscar_descartar.py.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-007"></a>
## CP-007 — Descartar cartas ajenas de la Mano física

- **Escenario / consulta:** Carta propiedad de B en Mano de A por Corromper; descarte por efecto, coste o límite.
- **Criterio o conducta documentada:** A puede descartar desde su Mano física; destino Cementerio de B. Se adopta lectura armónica frente a la frase Mano de su dueño.
- **Estado y límite:** Interpretación adoptada; sin referencia verificable a jurisprudencia alegada.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** Mecanicas y reglas confusas.md §2; 07_verbos.md Descartar.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-008"></a>
## CP-008 — Talismán en resolución: Robar y Buscar su Castillo

- **Escenario / consulta:** T jugandose=True permanece en Castillo; su efecto roba o busca allí.
- **Criterio o conducta documentada:** Robar omite T y toma las siguientes interactuables; Buscar excluye T. T sigue contando para Castillo vacío; su cierre puede producir derrota.
- **Estado y límite:** Interpretación adoptada documentada; no extender a todos los verbos.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D25-D26; Mecanicas y reglas confusas.md §4.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-009"></a>
## CP-009 — Costes Botar/Desterrar desde tope protegido

- **Escenario / consulta:** T protegido en el tope y coste de N cartas con Oro adicional.
- **Criterio o conducta documentada:** Omitir todas las protegidas y exigir N elegibles en orden del Castillo. Escasez impide el coste entero antes de cobrar. No usar C-1 si hay varias protegidas.
- **Estado y límite:** Interpretación adoptada; bloqueo preventivo anterior sustituido.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D27; AGENTS.md; Mecanicas y reglas confusas.md §4.10.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.to literal del DAR ni verificación oficial.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-010"></a>
## CP-010 — Mirar bajo una protegida en el tope

- **Escenario / consulta:** Castillo [T,A,B,C]; Mirar dos y distribuir A/B.
- **Criterio o conducta documentada:** Omitir T al Mirar; las cartas devueltas al tope van debajo de T; T no se selecciona ni envía al fondo.
- **Estado y límite:** Interpretación adoptada; compatible con caso interior siguiente, no anclaje geométrico general.
- **Procedencia:** La atribución retrospectiva a Especialista A no acredita por sí sola este criterio. El criterio aplicado proviene de la consulta/confirmación del usuario y especialista sobre Mirar; no es verificación oficial independiente.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_castillo.md §§14-17; 07_verbos.md Mirar.
- **Implementación / pruebas:** CP-010: evento de auditoría interna tras resolver el reordenamiento en `efectos._resolver_reorden_mirar`; CP-011: evento de auditoría interna tras resolver el reparto en `efectos._resolver_reparto_mirar`. `tests/test_trazabilidad_criterios.py::test_mirar_registra_cp010_y_cp011_solo_al_resolver` verifica ambas ramas, la ausencia de eventos en consultas/preparación y que no aparecen en vistas de jugadores.pendientes_y_cp012_solo_auditoria` cubre emisión, privacidad y control negativo; no es texto literal del DAR ni verificación oficial.
- **Extensión técnica (F1 etapa 2, 2026-10-06; no es criterio nuevo):** por coherencia con este criterio, `mirar` y `mostrar` sobre la Mano (propia o rival) omiten las cartas `jugandose=True`; `tests/test_f1_control.py::Mirar_MostrarOmitenCartaJugandose`.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-011"></a>
## CP-011 — Mirar alrededor de una protegida interior

- **Escenario / consulta:** [A,T,B,C]; mirar A/B y ordenar B,A o enviar A al fondo.
- **Criterio o conducta documentada:** Orden B,A produce [B,T,A,C]; enviar A al fondo produce [B,T,C,A]. Protección impide interacción directa, no congela toda geometría del mazo.
- **Estado y límite:** Interpretación adoptada tras precisión del especialista.
- **Procedencia:** La atribución retrospectiva a Especialista A no acredita por sí sola este criterio. El criterio aplicado proviene de la consulta/confirmación del usuario y especialista sobre Mirar; no es verificación oficial independiente.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_castillo.md §§14-17; test_mirar_continuacion.py.
- **Implementación / pruebas:** evento CP-012 solo interno tras barajado efectivo con protegidas. `tests/test_trazabilidad_criterios.py::test_mirar_aplicaciones_independientes_y_cp012_solo_auditoria` cubre emisión, privacidad y control negativo; no es texto literal del DAR ni verificación oficial.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-012"></a>
## CP-012 — Barajar resto con protegidas

- **Escenario / consulta:** Mirar solicita barajar_resto y el resto incluye T protegido.
- **Criterio o conducta documentada:** Mezclar interactuables en sus huecos vigentes conservando las protegidas; no cambiar globalmente Barajar ordinario.
- **Estado y límite:** El usuario eligió expresamente “barajar solo interactuables en sus huecos” al responder el caso Mirar/barajar_resto. Criterio de proyecto adoptado; no es ruling oficial ni respuesta atribuible a Especialista A.
- **Procedencia:** elección explícita del usuario (2026-10-05); la atribución histórica a Especialista A no prueba esta elección.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 01_arquitectura.md; 07_verbos.md Mirar; plan de implementacion de poner_en_castillo.md.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-013"></a>
## CP-013 — Actor que ordena objetivos enviados al Castillo

- **Escenario / consulta:** Pon X/Y rivales frente a tu oponente pone sus cartas, como Asmodeus.
- **Criterio o conducta documentada:** Ordena el actor de la instrucción: controlador por mandato directo, rival por delegación. De su dueño solo determina destino.
- **Estado y límite:** Interpretación adoptada; explicación inicial generalizada sustituida.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.A no prueba esta elección.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_castillo.md §3; 07_verbos.md.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-014"></a>
## CP-014 — Arrastre de Armas al extremo del Castillo

- **Escenario / consulta:** Aliado al tope/fondo con Arma portada, incluso con dueños distintos.
- **Criterio o conducta documentada:** Arma va al mismo extremo del Castillo de su propio dueño; no al fondo por defecto si el Aliado va al tope.
- **Estado y límite:** Interpretación adoptada de misma zona como mismo extremo.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.plícita del usuario (2026-10-05); la atribución histórica a Especialista A no prueba esta elección.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_castillo.md §4; 07_verbos.md.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-015"></a>
## CP-015 — Orden mixto de objetivos directos y Armas arrastradas

- **Escenario / consulta:** A fija X antes que Y; X porta W de B, todos al Castillo de B.
- **Criterio o conducta documentada:** A fija precedencia directa; B intercala W: WXY, XWY o XYW, sin invertir X/Y. No atribuir a B todo el bloque.
- **Estado y límite:** Interpretación adoptada; consultas sucesivas conciliadas.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_castillo.md §§3-4; test_poner_en_castillo_orden.py.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-016"></a>
## CP-016 — Elección de créditos de Oro virtual compatibles

- **Escenario / consulta:** Crédito libre y crédito para Aliados compatibles con una misma jugada.
- **Criterio o conducta documentada:** Jugador elige crédito; prioridad virtual sobre físico no establece prioridad entre créditos virtuales.
- **Estado y límite:** Interpretación adoptada; selección y planes documentados.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D29; 07_verbos.md Generar Oro.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-017"></a>
## CP-017 — Coste impreso para restricción de Oro virtual

- **Escenario / consulta:** Oro para Aliados de coste 3 o más; impreso 3 reducido a 1 o impreso 2 aumentado a 3.
- **Criterio o conducta documentada:** Elegibilidad usa coste impreso, no coste efectivo pagado.
- **Estado y límite:** Aclaración adoptada; fuentes alegadas por especialista no revalidadas en este inventario.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D29; 07_verbos.md Generar Oro.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-018"></a>
## CP-018 — Mano rival: movimiento no concede inspección

- **Escenario / consulta:** Poner/Descartar desde Mano rival sin Mira/Muestra ni elección expresamente asignada.
- **Criterio o conducta documentada:** No revelar Mano por permiso de mover. Tenedor físico elige en privado bajo contrato documentado; al azar es ciego; permisos explícitos se evalúan por texto.
- **Estado y límite:** Interpretación recibida; motor exige elector explícito, no inferir universalmente cualquier redacción.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_oro_pagado.md; plan de implementacion de poner_en_juego.md §privacidad; conversación.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-019"></a>
## CP-019 — Castillo: elección libre y acceso limitado

- **Escenario / consulta:** Poner desde Castillo con una UID conocida o elegir libremente todo el mazo.
- **Criterio o conducta documentada:** Poner no otorga inspección libre. Búsqueda completa usa Buscar y barajado; cartas autorizadas por Mirar/Mostrar mantienen acceso limitado propio.
- **Estado y límite:** Criterio recibido; no afirmar que toda inspección limitada sea Buscar ni autenticar UID conocida.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_oro_pagado.md; 07_verbos.md.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-020"></a>
## CP-020 — Entradas múltiples antes de los ETB

- **Escenario / consulta:** A+B desde Mano; ETB de A abre elección o mueve B.
- **Criterio o conducta documentada:** Mover lote permitido antes de ETB; durante elección de A, B ya está en juego. No imponer secuencia por orden de selección.
- **Estado y límite:** Interpretación adoptada; coordinador común documentado.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_oro_pagado.md; plan de implementacion de poner_en_juego.md; 02_decisiones.md D31.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-021"></a>
## CP-021 — Continua nueva no bloquea compañeras del lote

- **Escenario / consulta:** A+B entran; A tiene continua que prohíbe poner por efectos.
- **Criterio o conducta documentada:** Validar contra estado previo; A/B entran conjuntamente; veto nuevo afecta entradas posteriores, no retroactivamente B.
- **Estado y límite:** Interpretación adoptada; no confundir con veto ya activo antes del lote.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 07_verbos.md Poner; plan de implementacion de poner_en_juego.md PJ-25/PJ-26.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-022"></a>
## CP-022 — ETB capturado sobrevive a salida de su fuente

- **Escenario / consulta:** ETB de A mueve B al Cementerio antes del ETB ya capturado de B.
- **Criterio o conducta documentada:** ETB de B conserva copia, controlador y contexto; salida no cancela. Requisitos expresos de presencia se revalidan para pasos dependientes.
- **Estado y límite:** Interpretación adoptada; alcance específico de tareas capturadas, no activaciones sin iniciar.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** auditoria_final_poner_en_oro_pagado.md; 07_verbos.md; plan de implementacion de poner_en_juego.md PJ-22/PJ-31/PJ-32.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-023"></a>
## CP-023 — Fuerza de última existencia para Bota tantas como su Fuerza

- **Escenario / consulta:** B entra con Fuerza 2; antes de su ETB gana +3 y sale con Fuerza 5.
- **Criterio o conducta documentada:** ETB bota 5 usando Fuerza efectiva de copia original justo antes de salir; si sigue en juego, consultar vigente. No generalizar a otras características.
- **Estado y límite:** Interpretación adoptada; no tratar como cita literal de LKI universal.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 07_verbos.md Oro Pagado; plan de implementacion de poner_en_juego.md PJ-23.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-024"></a>
## CP-024 — Arma: ausencia inicial frente a pérdida de Portador

- **Escenario / consulta:** Sin Portador inicial frente a Portador designado válido que desaparece durante intento.
- **Criterio o conducta documentada:** Inicial: permanece en origen; pérdida tras inicio legal: Cementerio del dueño sin ETB.
- **Estado y límite:** Criterio anterior atribuido a A; precisión P+W rectificada por C en CP-003, que prevalece para ese caso.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_juego.md PJ-35; CP-003.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-025"></a>
## CP-025 — Conversión a Aliado conserva Fuerza existente

- **Escenario / consulta:** Behemot Colosal #052 pone Aliado como Bestia sin habilidad; carta original con Fuerza 3.
- **Criterio o conducta documentada:** No sobreescribir con cero si ya tenía Fuerza; carta sin Fuerza convertida a Aliado sin valor expreso usa cero.
- **Estado y límite:** Aclaración recibida; conversiones fuera de etapas actuales de Poner, no implementado certificado aquí.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** conversación: tres precisiones antes de poner_en_juego; docs/dar/secciones/08_glosario.md Convertir.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-026"></a>
## CP-026 — Orden directo de habilidades simultáneas

- **Escenario / consulta:** Disparadores de ambos jugadores al mismo evento.
- **Criterio o conducta documentada:** Activo resuelve bloque en orden elegido, después oponente; no resolución LIFO. Opcionalidad y declaración detallada se rigen por CP-001 de C.
- **Estado y límite:** Aclaración anterior de A; no sustituye autoría del contrato posterior CP-001.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** docs/dar/secciones/07_habilidades.md §7.4; plan de implementacion de poner_en_juego.md; CP-001.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-027"></a>
## CP-027 — Subir desde Cementerio y notificación de salida

- **Escenario / consulta:** Coste autorizado de Subir desde Cementerio; glosario dice se considera sale del juego.
- **Criterio o conducta documentada:** Motor no dispara salida desde Cementerio; alcance requiere autorización expresa. La tensión de la frase permanece sin confirmación normativa.
- **Estado y límite:** CONSULTA PENDIENTE; contrato del usuario, no respuesta confirmada de A.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D28; 07_verbos.md Subir.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-028"></a>
## CP-028 — Fallo voluntario de Buscar antes de Luego

- **Escenario / consulta:** Búsqueda privada obligatoria con candidatas que el jugador falla voluntariamente.
- **Criterio o conducta documentada:** No hay dictamen reconstruido sobre cumplimiento de Luego; motor registra indeterminado y no ejecuta segunda parte.
- **Estado y límite:** CONSULTA PENDIENTE; default conservador, no atribuir respuesta a A.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D20; 07_verbos.md Luego.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-029"></a>
## CP-029 — Actor no expreso en poner desde Mano rival

- **Escenario / consulta:** Pon un Aliado de la Mano de tu rival en juego sin identificar quién elige.
- **Criterio o conducta documentada:** Acceso privado no se infiere. Selector actual exige elector explícito; redacción concreta sin actor sigue pendiente de precisión.
- **Estado y límite:** CONSULTA PENDIENTE; relacionar con criterio general de privacidad sin fingir respuesta específica.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** plan de implementacion de poner_en_juego.md §privacidad y contrato etapa 2.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.uditoria` cubre emisión, privacidad y control negativo; no es texto literal del DAR ni verificación oficial.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-030"></a>
## CP-030 — Cada jugador y derrota del primero

- **Escenario / consulta:** Ambos deben Robar/Botar; activo vacía Castillo primero.
- **Criterio o conducta documentada:** D17 aplica secuencia activo primero y corte inmediato.
- **Estado y límite:** Contrato local documentado; respuesta concreta del especialista no reconstruida, atribución general del usuario no prueba autoría original.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D17; 07_verbos.md Desterrar.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-031"></a>
## CP-031 — Robo natural frente a veto de poner en Mano

- **Escenario / consulta:** Jinete de la Peste #266 y robo natural de Fase Final.
- **Criterio o conducta documentada:** D18 conserva robo natural; veto afecta efectos de carta, no ese paso estructural.
- **Estado y límite:** Contrato local documentado; no hay respuesta concreta de A reconstruida.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D18.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-032"></a>
## CP-032 — Suma de imposiciones de Oro adicional a Buscar

- **Escenario / consulta:** Dos restricciones añaden Oro al mismo Buscar.
- **Criterio o conducta documentada:** Sumar importes y validar/pagar conjunto; no se determina oficialmente composición universal.
- **Estado y límite:** Contrato técnico D19; ampliación a otros pagadores/costes pendiente. No respuesta de A localizada.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D19.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-033"></a>
## CP-033 — Momento de expiración de Oro al próximo inicio

- **Escenario / consulta:** Generación para beneficiario y comienzo_proximo_turno.
- **Criterio o conducta documentada:** Vencer por siguiente inicio del beneficiario antes de nuevas acciones; generación posterior pertenece al siguiente comienzo.
- **Estado y límite:** Contrato temporal del motor D29; no dictamen independiente.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D29; test_generar_oro_expiracion.py.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-034"></a>
## CP-034 — Armas y/o Caballeros de coste 2 o más

- **Escenario / consulta:** Clamor de los Justos #098 y gramática de créditos.
- **Criterio o conducta documentada:** Tipo Arma OR raza Caballero; coste impreso mínimo aplicado a alternativas.
- **Estado y límite:** Lectura del texto local, no respuesta específica de A localizada.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** auditoria_generar_oro.md; 02_decisiones.md D29.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-035"></a>
## CP-035 — Poner al Castillo como coste: orígenes autorizados

- **Escenario / consulta:** Coste Poner tope/fondo desde cinco zonas en juego.
- **Criterio o conducta documentada:** Alcance fijado por usuario en D30; no autorizar otras zonas por inferencia.
- **Estado y límite:** Contrato del usuario, no ruling del especialista.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D30; plan de implementacion de poner_en_castillo.md.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

<a id="cp-036"></a>
## CP-036 — Buscar a Oro Pagado: secuencia histórica frente al lote

- **Escenario / consulta:** Ruta antigua procesa ETB de cada movimiento antes de siguiente; consultas posteriores definen lote de Poner.
- **Criterio o conducta documentada:** Conservar como antecedente de arquitectura/alcance; no extrapolar regla de lote automáticamente a instrucciones distintas de Buscar/Jugar.
- **Estado y límite:** Diferencia de alcance pendiente de auditoría específica si se pretende unificar; no nuevo dictamen de A.
- **Procedencia:** Esta ficha forma parte de la reconstrucción retrospectiva atribuida por el usuario a Especialista A. La atribución no acredita por sí sola autoría, adopción vigente ni verificación oficial independiente; revisar la decisión vigente enlazada.
- **Informe de fuentes:** no se aportó un reporte dedicado para esta incorporación. Los documentos locales referenciados existen como antecedentes; no son verificación oficial independiente ni se eliminan.
- **Referencias de reconstrucción:** 02_decisiones.md D21; 07_verbos.md Buscar; criterios de lote de Poner.
- **Implementación / pruebas:** Conservar la evidencia histórica de los documentos citados. Este inventario no ejecuta ni certifica escenarios del motor y no convierte las respuestas atribuidas en reglas oficiales.
- **Uso futuro en avisos:** evaluar la rama concreta antes de instrumentar; un asunto pendiente o una regla textual aclarada no debe emitir automáticamente aviso de interpretación adoptada.

## Incorporación posterior, sin reescribir el inventario retrospectivo

CP-037: [Mostrar destinos mixtos y ETB diferido](../CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md), especialista A identificado posteriormente y expresamente por el usuario. Es un caso recibido en 2026-10-06, no una atribución automática de las fichas retrospectivas de 2026-10-05. Maestro vigente 94 registros; la atribución de Buscar dos Oros a C permanece.
