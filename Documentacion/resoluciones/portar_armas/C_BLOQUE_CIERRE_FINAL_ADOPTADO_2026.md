# Bloque C — Cierre final de criterios problemáticos

**Proyecto:** simulador de Mitos y Leyendas (MyL), formato Imperio, catálogo Ángeles y Demonios.  
**Fecha de decisión:** 09-11-2026.  
**Estado:** **ACEPTADO COMO ESPECIFICACIÓN DEL SIMULADOR; PENDIENTE DE AUDITORÍA E IMPLEMENTACIÓN.**  
**Decisión del responsable del proyecto:** adoptar los casos de confianza alta como seguros y escoger explícitamente la interpretación más probable para los casos de confianza media o baja. No continuar paralizando el bloque por falta de una respuesta oficial.

## 1. Alcance y precedencia documental

Este documento **complementa** `C_BLOQUE_CRITERIOS_ACEPTADOS.md` (18 criterios anteriores) y **cierra cinco asuntos que quedaron abiertos** tras investigar C1–C4. Los cinco pasan a ser criterios operativos aceptados; el conjunto administrativo alcanza **23 criterios aceptados** (18 anteriores + 5 de este cierre). No se afirma que los 23 sean reglas oficialmente confirmadas ni que ya estén implementados.

**Precedencia para el agente:** cuando las notas anteriores indiquen «congelado», «excluido» o «NO IMPLEMENTAR» para **C1-D2/C1-57, C2-D1, C3-D4, C4-D1 o C4-D3**, esta resolución posterior **sustituye exclusivamente ese estado de incertidumbre**. No altera otros criterios de A, B, B.5 o C ni autoriza cambios no relacionados.

**Importante:** los porcentajes son estimaciones de confianza en la interpretación, **no avales oficiales**. Las elecciones de baja confianza constituyen reglas **convencionales y reversibles del simulador**. Si aparece un DAR o fallo oficial posterior que las contradiga, prevalecerá la autoridad oficial y se revisará el contrato correspondiente.

| ID | Lote | Confianza | Clasificación de origen | **Estado definitivo de proyecto** |
|---|---|---:|---|---|
| C1-D2 / C1-57 | C1 | 82 % | Interpretación razonada | **ACEPTADO** |
| C2-D1 | C2 | 94 % continua / 63 % puntual | Parte corroborada, parte interpretada | **ACEPTADO** |
| C3-D4 | C3 | 97 % | Regla documental | **ACEPTADO** |
| C4-D1 | C4 | 97–98 % extremos / 82 % «y» | Parte corroborada, parte interpretada | **ACEPTADO** |
| C4-D3 | C4 | 95–98 % reglas básicas / 50 % desempate | Parte corroborada, desempate convencional | **ACEPTADO** |

## 2. Resoluciones normativas para el simulador

### C1-D2 / C1-57 — El Arma no puede cambiar controlador pero su portador sí

**Decisión adoptada:** el cambio de controlador **del Aliado** se realiza si es legal por sí mismo. El Arma que no puede cambiar de controlador **no impide automáticamente** ese cambio. Como no puede acompañar al nuevo controlador y el controlador del Arma debe corresponder al de su portador, el Arma pierde una relación válida de portar y **es enviada al Cementerio de su dueño** por mecánica de juego.

**Consecuencias:**

1. La salida del Arma **no es destrucción**. No activar condiciones que exijan «cuando sea Destruida».
2. La salida **sí es salida del juego**; puede originar disparadas «cuando salga» si la fuente tenía la habilidad en la ventana correspondiente.
3. La referencia al controlador previo para esas disparadas debe conservarse antes de abandonar la mesa, según los contratos ya aceptados en B.5 y C.
4. La prohibición de cambiar controlador del Arma sigue teniendo eficacia; nunca se configura un Arma portada por A bajo controlador P1 mientras A está controlado por P2.
5. **Excepción de procedimiento:** si la acción declarada es un **intercambio** que exige cambiar efectivamente el control de todas las cartas especificadas, se comprueba su legalidad completa al declarar. No se convierte automáticamente un intercambio ilegal en una transferencia parcial: antecedente Arturo Prat-SP.

**Contrato mínimo:** P1 controla A con Arma X. X no puede cambiar controlador. P2 gana legalmente el control de A mediante un efecto unilateral. Resultado: A bajo P2; X en Cementerio de su dueño; evento `sale_del_juego(X)` y **no** `destruida(X)`.

**Justificación:** DAR Imperio septiembre 2025, §3.2 y glosario «Portar», más aclaraciones oficiales **Abu Simbel**, **Sariel** y **Arturo Prat-SP**. El desenlace exacto es una **inferencia**, no un fallo textual idéntico.

### C2-D1 — Ganancia de habilidad impedida, continua frente a puntual

**Decisión adoptada (dos modelos distintos):**

- **Concesión continua:** «El portador gana Indestructible mientras porte esta Arma». La fuente permanece activa. Si «no puede ganar habilidades» impide la bonificación, esta queda **sin efecto mientras dure la restricción**. Al cesar la prohibición, se recalcula la continua y el portador **vuelve a recibir** Indestructible automáticamente.
- **Concesión puntual o de una sola resolución:** «Un Aliado gana Indestructible este turno». Si en el momento de **resolver** ese efecto la ganancia está impedida, la concesión **fracasa**; **no se almacena un beneficio latente** que reaparezca cuando la restricción termine, aunque aún no haya concluido el turno.

Si el efecto puntual **sí** concedió la habilidad cuando se resolvió y solo **después** aparece una prohibición, deberá comprobarse el texto específico de esa prohibición; no equiparar automáticamente «no puede ganar» con «pierde habilidad». Este cierre se aplica **solo a la concesión inicialmente impedida**.

**Contratos mínimos:**

1. A no puede ganar habilidades. Porta X que concede continuamente Indestructible. X no protege. Se elimina la restricción, X sigue portada: A obtiene Indestructible.
2. A no puede ganar habilidades. Un efecto le concede puntualmente Indestructible «este turno». No lo gana. Se elimina la restricción ese turno: A **sigue sin** Indestructible por ese efecto.
3. Una concesión temporal ya vigente termina por duración: el Aliado **deja de ganarla**; no se genera artificialmente un evento de «perder habilidad».

**Justificación:** reevaluación de continuas según FAQ **Gog**; diferencias de origen y duración según **Flidais** y **Sarcófago Impío**. La no reaparición de la concesión puntual es una **elección interpretativa**, de menor confianza (63 %).

### C3-D4 — Orden de habilidades disparadas simultáneas de ambos jugadores

**Decisión adoptada:** si distintas habilidades disparadas se originan **en un mismo evento**, se sigue el orden de **jugador activo antes que inactivo**:

1. El jugador **activo** declara y utiliza sus disparadas en **el orden que elija**.
2. Después, el jugador **inactivo** declara y utiliza las suyas en **el orden que elija**.
3. Se respetan las verificaciones de legalidad, respuestas y pasos aplicables a cada disparada; no reemplazar esas ventanas por una única resolución masiva.
4. No usar el **dueño** de una carta que ya salió como sustituto de quién controlaba su habilidad en juego; conservar el controlador previo cuando corresponda.
5. No ordenar por índice de un arreglo, ID de carta, orden de Cementerio o antigüedad como criterio prioritario de estas **disparadas**. Requiere elección del jugador cuando haya varias alternativas de orden.

**Contrato mínimo:** durante turno de P1, salen a la vez X y Z controladas por P1 e Y controlada por P2. P1 elige el orden de las disparadas X/Z; después se tramita la disparada de Y de P2.

**Justificación:** DAR Imperio septiembre 2025 §7.3(C) y §7.4, respaldado por la guía Imperio 2026 de Códice TCG. **No importar** reglas de alternancia de Primera Era o Primer Bloque.

### C4-D1 — Qué redacciones crean una única salida simultánea

**Decisión adoptada:** clasificar por **operación de juego**, **cantidad de objetos** y **conectores**, no solo por el carácter «y».

| Redacción modelo | Semántica del simulador |
|---|---|
| «Destruye **todas** las cartas no Oro» | **Una destrucción simultánea** del conjunto elegible. |
| «Destruye **el Arma y a su portador**» | **Una destrucción simultánea** sobre dos objetivos bajo el mismo verbo «Destruye». Interpretación elegida (82 %). |
| «Destruye el Arma **y luego** a su portador» | **Dos acciones secuenciales** y una **dependencia formal** del conector «Luego»; si la primera no se completa como exige la regla, la segunda no ocurre. |
| «Destruye el Arma. Destruye a su portador» | **Dos acciones secuenciales independientes** en el orden de lectura, sujetas a resolución en medida de lo posible, sin inventar un «Luego». |
| «El Arma pierde habilidad **y** es Destruida» | **Dos verbos/operaciones**, en orden de texto: primero pierde habilidad, después se intenta Destruir. |

**Semántica de un grupo simultáneo:** todos los miembros se comprueban respecto del estado previo a **esa misma transición**. Si X concedía Indestructible a A y un único evento pretende destruir **a X y A simultáneamente**, A conserva la protección para ese chequeo; X puede salir. No volver a evaluar retrospectivamente la destrucción de A después de que X haya salido. Cada carta puede tener su prevención o reemplazo particular: que una no salga **no convierte el conjunto en una secuencia**.

**Semántica secuencial:** después de la primera operación, las continuas se actualizan para la siguiente. Esto **no crea por sí solo una ventana de respuesta entre verbos dentro de una misma habilidad**; las respuestas se rigen por el procedimiento general.

**Contratos mínimos:**

1. X concede Indestructible a A; «Destruye X y A» (un verbo, dos objetivos) → sale X, permanece A.
2. Mismas condiciones; «Destruye X y luego A» → si se completó la primera operación, A pierde el beneficio antes del intento de destrucción posterior; se aplica dependencia del «Luego».
3. Mismas condiciones; «X pierde habilidad y es destruida; destruye A» → A puede quedar desprotegido por el orden explícito de las acciones.
4. «Destruye todas» → no aplicar destrucción por iteración con recomputación entre elementos del mismo grupo.

**Justificación:** FAQ oficiales **Gurzil** y **Wurm Calavera** para operaciones de conjunto; **Parche Pirata**, **Padre Dagón/Aho**, **Shaggai** y **Batalla de Qadesh** para orden de acciones. La inferencia sobre «Destruye X y Y» queda marcada **adoptada por criterio del proyecto**, no oficialmente textual.

### C4-D3 — Reemplazos sobre destinos diferentes y competencia sobre el mismo evento

**Decisión adoptada:**

1. **Granularidad:** un reemplazo sobre la salida de un objeto solo modifica **esa salida**, no las demás acciones del efecto de origen. Las acciones restantes continúan en la medida de lo posible. Ejemplo oficial: **Mesa del Té**.
2. **No encadenar:** un reemplazo se selecciona respecto del **acontecimiento original**; las acciones creadas por sustituirlo **no activan una segunda cadena de reemplazos** de ese mismo acontecimiento. Ejemplo: `Descartar → Desterrar`; no aplicar después `Desterrar → Barajar` al destierro que solo nació del primer reemplazo.
3. **Conflicto en un mismo acontecimiento:** si **dos reemplazos incompatibles** quieren sustituir exactamente el **mismo cambio original** y ninguno prevalece expresamente por su texto, el simulador aplicará **el reemplazo cuya fuente o efecto de duración se estableció primero**. Se aplica solo uno. Esta es una **convención propia del proyecto**, con evidencia directa insuficiente (~50 %).
4. **Desempate de simultaneidad:** si ambos efectos nacieron realmente en la misma transición y no es posible establecer cuál comenzó antes, el **jugador activo** tendrá la primera elección entre sus reemplazos aplicables; luego el inactivo. Si un único jugador controla varias opciones todavía equivalentes, **ese jugador elige**. Este desempate es **convencional**, inspirado en el criterio de prioridad de continuas y de disparadas, **no presentado como norma oficial de reemplazos**.
5. **Prioridades especiales:** un texto explícito que establezca precedencia o una regla de reemplazo específica de la carta prevalece sobre esta convención. No aplicar el orden del arreglo del motor como desempate oculto.

**Contratos mínimos:**

1. Un efecto intenta Destruir X, Desterrar Y y Subir Z. Solo Y tiene «si fuera a Desterrarse, en vez de eso súbelo»: X se destruye; Y se sube; Z se sube si es legal.
2. Evento original `Descartar X`, con R1 `Descartar → Desterrar` y R2 `Desterrar → Barajar`: X termina Desterrada, **no** Barajada por R2.
3. Evento original `Destruir X`; R1 antigua `Destruir → Mano`, R2 posterior `Destruir → Destierro`: elegir R1; X va a Mano de su dueño.
4. Si R1 y R2 aparecieron en el mismo evento, solicitar elección según el desempate convencional anterior y registrar qué opción se tomó.

**Justificación:** DAR Imperio septiembre 2025, glosario «Reemplazo»; FAQ oficial **Mesa del Té**, **Sem** y **Marca de los Justos**. El desempate por antigüedad se **adopta para evitar indefinición** y se debe poder corregir localmente si cambia la información oficial.

## 3. Requisitos técnicos para la futura auditoría

El agente implementador deberá **inspeccionar antes de modificar**, y separar las siguientes abstracciones:

- `owner` y `controller` efectivos de Aliado y Arma; captura del estado anterior de una salida.
- `salir_del_juego` frente a `destruir`: enviar Arma a Cementerio por portador inválido **no** es destrucción.
- Concesiones de habilidades **continuas** frente a **puntuales** de duración determinada.
- Una **acción atómica** con varios objetivos frente a varias **acciones secuenciales** dentro del mismo efecto.
- Resolución de habilidades disparadas por el jugador activo/inactivo con decisión de orden.
- Reemplazos **por objeto y por evento original**, con política explícita de desempate, sin sustitución en cadena.

Cada criterio tendrá pruebas positivas y negativas y, donde exista una convención de proyecto, una prueba de la alternativa descartada como **contrato comparativo**, no necesariamente como prueba que deba pasar. La lógica convencional debe estar **centralizada y ser reversible**, sin hardcodear casos por identificador de carta ni editar `datos/programas/` para forzar resultados.

**No se autoriza por este documento a modificar código:** la decisión acepta la especificación; una auditoría/implementación posterior verificará las funciones reales y propondrá los cambios necesarios.

## 4. Fuentes y calidad de evidencia

### Fuentes aplicables a Imperio

1. **Mitos y Leyendas, aclaraciones oficiales de interacciones**, con actualizaciones hasta octubre de 2026: https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/
2. **MyL, Imperio 2026 y DAR actualizado de abril de 2026:** https://blog.myl.cl/imperio-2026-estas-preparado-para-lo-que-viene/
3. **DAR Imperio septiembre de 2025**, reproducción pública del texto: https://es.scribd.com/document/1015755389/DAR-SEPTIEMBRE-2025-Imperio
4. **Códice TCG, guía de Imperio 2026**, fuente comunitaria no oficial: https://codicetcg.org/como-jugar?bloque=IMP
5. **Códice TCG, referencia al DAR abril de 2026:** https://codicetcg.org/IMP/reglas/dar/2026-04

### Limitación histórica

No se verificó el texto completo del PDF de abril de 2026 durante la última investigación. El DAR 2025 proporciona fundamentos directos para algunas reglas, pero puede diferir en detalles del documento vigente. Por eso las inferencias y desempates de este archivo se declaran **reglas de simulador** y no se atribuyen falsamente a un arbitraje oficial.

### Fuentes comparativas no vinculantes

Los reglamentos antiguos de Primera Era, Primer Bloque, Segundo Bloque y Furia Extendido se consultaron **solo para detectar precedentes y diferencias**. No se importan reglas de prioridad, turnos ni cambios de controlador desde otros formatos cuando Imperio tenga criterio propio.

---

## 5. Decisión final

**Los cinco criterios pasan a estado `ACEPTADO`.**

- **Seguro:** C3-D4.
- **Adoptado por interpretación más probable:** C1-D2, C4-D1.
- **Adoptado pese a incertidumbre residual (regla convencional del simulador):** parte puntual de C2-D1 y desempate de C4-D3.

No queda ninguna de estas cinco cuestiones congelada para **definir la especificación**. Esto **no implica** que se haya completado la auditoría, implementado el motor, validado el catálogo o resuelto automáticamente todo el archivo histórico de 15 subdudas: los criterios anteriores siguen rigiéndose por sus respectivos documentos y decisiones.
