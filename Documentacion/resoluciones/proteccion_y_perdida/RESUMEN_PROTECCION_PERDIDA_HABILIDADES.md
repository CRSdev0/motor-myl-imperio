# Resumen de criterios corregidos — Protección y pérdida de habilidades

**Proyecto:** motor de Mitos y Leyendas (formato Imperio; catálogo Ángeles y Demonios).  
**Fecha de consolidación:** 2026-11-09.  
**Base:** informe de auditoría de habilidades aportado por el usuario el 07-11-2026; correcciones reportadas en los commits `5f48d0e` y `ea5149a`, con antecedente `7586f9a`.  
**Propósito:** referencia reglamentaria y de contrato para el agente de desarrollo. No es un nuevo encargo de implementación ni una nueva ejecución de pruebas.

> **Regla fundamental:** **perder una habilidad**, **entrar sin habilidad**, **ser convertido en carta sin habilidad**, **no poder utilizar habilidades** y **no poder ganar habilidades** son operaciones diferentes. Una protección frente a **perder habilidad** no debe convertirse en inmunidad universal contra todas ellas.

## 1. Tabla central: qué sucede y qué impide la protección

| ID | Operación o estado | ¿La protección «no puede perder habilidad» la bloquea? | ¿La carta queda «silenciada»? | Persistencia |
|---|---|---|---|---|
| H-01 | **A. Pérdida de habilidad** por efecto puntual | **Sí**, si la protección cubre esa fuente, objetivo, zona y momento | Sí, si el efecto consigue aplicarse | Mientras dure el efecto |
| H-02 | **A. Pérdida continua** («los Aliados oponentes pierden habilidades») | **Sí**, con evaluación **por fuente** | Estado derivado, no marca fija | Se reevalúa con el estado de juego |
| H-03 | **A. Silencio de un nombre** con alcance «todas las zonas» | Sí, si la protección también alcanza esa zona y fuente | Silencio derivado donde corresponda | Mientras exista el efecto |
| H-04 | **B. Entrar expresamente sin habilidad** | **No** | **No**: es característica de entrada | No se deshace al cesar la protección |
| H-05 | **C. Ser convertido en carta sin habilidad** | **No**: la conversión se realiza | No debe confundirse con silencio A | La característica convertida permanece según su duración y reglas |
| H-06 | **D. No poder utilizar/activar habilidades** | **No** | **No**: la habilidad existe, pero usarla está restringido | Según la restricción |
| H-07 | **E. No poder ganar habilidades** | **No**: regula la **ganancia**, no la pérdida | No necesariamente | Mientras rija la prohibición de ganancia |
| H-08 | **Terminar de ganar** una habilidad temporal | **No**: el beneficio simplemente termina | No | Cesó el bono; no es pérdida A |
| H-09 | **Recuperación tras cesar silencio A** | No es una «ganancia» nueva | Deja de estar silenciada si no hay otra fuente | Derivada y reversible |

**Estado del proyecto:** H-01 a H-06 y H-09 corresponden al núcleo auditado y corregido. H-07 y H-08 son criterios complementarios adoptados después durante la investigación C2; **no se debe afirmar que ya tengan implementación completa sin comprobar el código**.

## 2. Pérdida de habilidad A: funcionamiento corregido

### H-01. La pérdida es un efecto, no la eliminación física de la habilidad

Cuando una carta pierde su habilidad por un efecto, el motor debe determinar su **habilidad efectiva** en el estado actual.

- La información base/impresa de la carta no debe destruirse ni sobrescribirse.
- El silencio puede provenir de un efecto sobre la instancia, de un efecto que nombra cartas o de una continua.
- En consultas posteriores, la habilidad puede volver si cesa el silencio o aparece una protección aplicable.
- La condición `silenciada` representa el estado derivado de pérdida A, **no** la ausencia de habilidad originada por B o C.

**Mecanismo reportado:** `_estado_silencio` recalcula el estado al consultar; no se usa una caché de silencio persistente e inmutable.

### H-02. El orden de entrada no debe decidir por sí solo la protección

Si hay un efecto continuo de pérdida de habilidad y una protección continua que la impide, la consulta del estado debe evaluar ambas **conforme a las reglas de precedencia**, independientemente del orden ingenuo de iteración de objetos.

Ejemplos que deben funcionar:

1. Primero existe un Arma/continua que hace perder habilidad; después aparece protección válida → la habilidad vuelve a resultar efectiva mientras esté protegida.
2. Primero existe la protección; después aparece el silencio continuo → la protección lo bloquea.
3. Cesa la protección mientras la fuente de silencio sigue activa → el silencio reaparece.
4. Cesa la fuente de silencio → vuelve la habilidad efectiva, salvo otra fuente de pérdida.

No almacenar «ya silenciada» como un hecho irreversible en una continua.

### H-03. La protección debe comprobarse respecto de **cada fuente concreta**

La protección frente a perder habilidad no es un simple booleano global. Debe comprobarse:

- **Qué fuente** intenta hacer perder habilidad.
- **Qué tipo** tiene esa fuente (si la restricción es selectiva).
- **Quién la controla**, cuando se trate de efectos oponentes.
- **Qué objetivo** intenta afectar.
- **En qué zona** se encuentra ese objetivo.
- **Si la fuente de protección conserva su habilidad efectiva**.

**Corrección importante de la regresión #117:** una protección/restricción «no puedes perder habilidad por Talismanes oponentes» **no** debe impedir un efecto de pérdida emitido por una fuente que no sea un Talismán oponente.

**Cambio reportado:** `_protegidas(..., fuente=...)` y `protegida(..., fuente=...)` verifican `fuentes_bloqueadas` contra la **fuente real**; `_paso_continuo` calcula la protección **por fuente** y `_silenciar_cartas` transmite la fuente del verbo.

### H-04. Una fuente silenciada no sigue protegiendo mediante una habilidad que perdió

Si la carta o continua que otorgaba «no puede perder habilidad» **está efectivamente silenciada**, esa habilidad protectora no debe seguir operando por una comprobación que ignore su estado.

**Error corregido:** la ruta `protegida` consultaba una hipótesis vacía y permitía que fuentes silenciadas siguieran protegiendo. Ahora consulta el estado real de silencio.

**Precaución:** conservar las reglas de precedencia y el mecanismo anti-bucle; no sustituirlo por recursión abierta entre `protegida` y `_estado_silencio`.

### H-05. Protección por continua y por restricción son rutas compatibles

La auditoría identificó dos expresiones implementadas:

- Continua `no_pierde_habilidad`.
- Restricción declarativa `prohibe: "perder_habilidad"`.

Ambas pueden impedir la pérdida **dentro de su propio alcance**. No extrapolar la protección a acciones de **convertir**, **entrar sin habilidad** o **no poder utilizar habilidades**.

## 3. Entrada B y conversión C: límites de la protección

### H-06. Entrada expresamente «sin habilidad» (B)

**Escenario verificado:**

- Un Aliado entra con `conversion={"a": "aliado", "sin_habilidad": True}`.
- Abu Simbel está activo y otorga protección contra pérdida de habilidad: `protegida == True`.
- El Aliado entra efectivamente **sin habilidad**.
- `silenciada == False`.
- Si Abu Simbel deja de proteger, el Aliado **sigue sin habilidad**.

**Dictamen:** aquí **no ocurrió la pérdida A**. La protección frente a perder habilidad no puede reponer una habilidad que la carta **no tenía al entrar por condición expresa**.

**Prueba citada:** `tests/test_auditoria_habilidades.py::test_entrada_expresa_sin_habilidad_no_la_bloquea_la_proteccion`.

### H-07. Conversión en carta sin habilidad (C)

**Criterio corregido y adoptado frente a la lectura anterior de CP-048:**

1. La conversión es un cambio de características de la carta.
2. Si la conversión especifica «sin habilidad», **la carta se convierte sin habilidad**.
3. Una protección «no puede perder habilidades» **no cancela la conversión C**.
4. Solo puede omitirse la **pérdida A** que estuviera protegida; la conversión se aplica igual.
5. La protección posterior tampoco deshace por sí sola la conversión.

**Ejemplo:**

> Un Aliado protegido por Abu Simbel es convertido en un Oro sin habilidad. La protección no conserva su estado anterior de Aliado con habilidad: queda convertido según el efecto. Al retirar Abu Simbel, la conversión no desaparece por ese solo hecho.

**Registro de la decisión:** `CP-048` y `AUDITORIA_HABILIDADES_2026-11-07.md` según el informe del usuario. Dos pruebas existentes de `tests/test_convertir.py` se ajustaron para representar este criterio.

**Importante:** la duración propia de una conversión se sigue respetando. No significa que todas las conversiones sean eternas.

### H-08. «No puedes utilizar habilidades» (D) no es silencio

La prohibición de uso/activación se maneja separada de la capacidad de tener la habilidad.

- La habilidad puede seguir existiendo y siendo visible.
- El motor puede impedir **usarla** en las zonas o momentos cubiertos.
- No debe marcar `silenciada = True` solo porque esté prohibido utilizarla.
- No aplicar una protección «no pierde habilidad» para omitir una prohibición de uso.

**Mecanismo reportado:** `prohibicion_activar_desde_zona` separado de `_estado_silencio`.

**Límite independiente:** si la redacción «utilizar habilidades» alcanza también disparadas automáticas requiere su propio criterio del DAR; este resumen **no** lo resuelve por analogía.

## 4. Silencio continuo multizona y por tipo

### H-09. Alcance histórico por defecto: solo cartas **en juego**

Una declaración de silencio continuo **sin** el campo `zonas` debe conservar el comportamiento anterior: no extender el efecto automáticamente a Mano, Cementerio, Destierro o Castillo.

### H-10. Declaración explícita «todas las zonas»

La auditoría añadió soporte al siguiente contrato:

```json
{
  "ambito": "cartas_oponentes",
  "zonas": ["todas"],
  "filtro": {"tipo": "aliado"},
  "efectos": [{"tipo": "silencia"}],
  "condiciones": []
}
```

**Interpretación:**

- `ambito`: determina quiénes pueden ser afectados (propias, oponentes o todas).
- `zonas`: define en qué zonas.
- `filtro.tipo`: delimita el tipo declarado, sin depender de una lista de nombres.
- `efectos: [{"tipo": "silencia"}]`: aplica pérdida A continua, siempre sujeta a protecciones.
- `condiciones`: condiciones habituales de la continua.

**Resultado verificado:** los Aliados oponentes pierden habilidades en Línea, Cementerio, Destierro, Mano y Castillo. Cambiar de zona **no** elimina el silencio si la nueva zona sigue cubierta; los demás tipos y las propias cartas quedan intactos si el filtro y ámbito no los incluyen.

### H-11. Ámbitos generales no implican «solo Aliados»

La implementación añadió:

- `cartas_propias`;
- `cartas_oponentes`;
- `cartas_todas`.

El tipo lo define el **filtro**, de modo que `{"tipo": "totem"}` silencia Tótems y `{"tipo": "aliado"}` silencia Aliados. No reutilizar ámbitos `aliados_*` u `oros_*` si el efecto exige abarcar otros tipos.

### H-12. Una zona concreta debe respetarse literalmente

Con `"zonas": ["Cementerio"]`, solo las cartas que cumplan el resto de condiciones **y estén en Cementerio** pierden habilidad. Una carta con el mismo nombre o tipo en Mano no queda afectada por esa declaración.

### H-13. Protección y silencio deben compartir el mismo alcance territorial

Dos escenarios documentados:

1. **Abu Simbel:** su protección general en juego **no** se extiende al Cementerio solo porque una fuente rival silencie en todas las zonas.
2. **Abraham («en ninguna Zona»):** la autoprotección que declara expresamente alcance fuera del juego puede resistir el silencio en Línea, Cementerio y Mano.

**Dictamen:** no existe una protección global implícita. La zona y el ámbito de la protección importan tanto como los de la fuente que silencia.

### H-14. La continua depende de su fuente

Si la fuente que impone silencio:

- sale del juego;
- pierde su propia habilidad;
- deja de cumplir condiciones;

el silencio continuo debe dejar de aplicarse a los objetivos que ya no cubra. No mantener marcas permanentes en cada carta objetivo.

**Prueba citada:** `test_silencio_multizona_se_reevalua_con_la_fuente`.

## 5. Silencio de instancia, nombre y múltiples fuentes

La auditoría distinguió tres fuentes:

| Fuente de pérdida A | Cómo se origina | Qué recalcular |
|---|---|---|
| Efecto de instancia | Efecto dirigido a una carta concreta | Duración, protección, fuente y alcance |
| Nombre silenciado en distintas zonas | Efecto que identifica un nombre de carta | Identidad/nombre, zonas cubiertas, duración |
| Continua `silencia` | Fuente con declaración activa | Controlador, condición, zona, tipo y protección por fuente |

**Consecuencias:**

- Puede haber más de una fuente de silencio aplicable.
- Proteger frente a **una** fuente no equivale a proteger frente a **todas**.
- Si se elimina una fuente, otra puede seguir silenciando.
- Un efecto de instancia puede quedar **latente** mientras opera una protección y volver a silenciar si dicha protección cesa **antes de que el efecto termine**.
- No eliminar físicamente el efecto de instancia solo porque fue temporalmente bloqueado.

## 6. Reglas complementarias adoptadas durante C2

Estas son **interpretaciones posteriores adoptadas para el proyecto**, relacionadas con protección/ganancia de habilidades. **No son parte del cierre técnico de las 16 pruebas originales** hasta que un agente compruebe su implementación.

| ID | Criterio adoptado | Alcance |
|---|---|---|
| C2-59 | «El portador no puede **ganar** habilidades» bloquea nuevas habilidades/keywords concedidas, pero no elimina las impresas | No equivale a silencio A |
| C2-60 | «No puede **perder**» y «no puede **ganar**» operan de forma independiente | Conservar lo existente no autoriza recibir lo nuevo |
| C2-E | Una habilidad temporal deja de otorgarse al terminar su duración | «Dejar de ganar» no es «perder» |
| C2-P1 | Una prevención directa («no puede ser destruido») puede ser distinta de conceder `Indestructible` | Analizar la sintaxis del efecto antes de clasificar |
| C2-P2 | Una concesión **continua** podría volver a ser efectiva al cesar `no puede ganar` | La ganancia instantánea pasada debe distinguirse |
| C2-P3 | Un Arma cuyo bono está impedido podría seguir siendo portada si cumple requisitos | Verificar legalidad específica de la jugada |

**Clave para evitar regresiones:** no agrupar `no_gana_habilidad`, `no_pierde_habilidad`, `silenciada` y `sin_habilidad` en una única marca.

**Fuentes oficiales análogas o directas:** aclaraciones sobre Sarcófago Impío/Abu Simbel, Gog y entrada «sin habilidad». [Aclaraciones de interacciones oficiales de Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/).

## 7. Contratos de prueba mínimos para el agente

| Caso | Preparación | Resultado que debe preservarse |
|---|---|---|
| T-01 | Silencio A + `no_pierde_habilidad` aplicable | Habilidad efectiva conservada |
| T-02 | Silencio A activo, aparece protección después | Habilidad efectiva recuperada mientras opera |
| T-03 | Cesa la protección, continúa la fuente de silencio | Silencio vuelve |
| T-04 | Fuente protectora silenciada | No protege mediante la habilidad perdida |
| T-05 | Restricción «solo Talismanes oponentes» y fuente no Talismán | Fuente no cubierta **no** queda bloqueada (#117) |
| T-06 | Entrada `sin_habilidad=True` bajo Abu Simbel | Sin habilidad, `silenciada=False` |
| T-07 | Retirar Abu tras T-06 | Continúa sin habilidad |
| T-08 | Conversión C a Oro sin habilidad bajo Abu | Conversión válida, protección no deshace C |
| T-09 | Restricción «no utilizar» | Bloquea uso, no crea silencio |
| T-10 | Continua sin `zonas` | Solo en juego |
| T-11 | Continua con `zonas=["todas"]`, ámbito oponentes, tipo Aliado | Solo Aliados oponentes en todas las zonas declaradas |
| T-12 | Continua limitada a Cementerio | Mano/Línea intactas |
| T-13 | Misma continua filtrada por Tótem | Se afectan Tótems, no Aliados |
| T-14 | Silencio multizona sobre Cementerio con protección solo «en juego» | Protección no alcanza Cementerio |
| T-15 | Autoprotección «en ninguna Zona» | Resiste en las zonas declaradas por esa protección |
| T-16 | La fuente de continua se silencia o abandona juego | Termina el silencio que otorgaba |
| T-17 | Dos fuentes A y protección específica para una | La otra fuente aún puede aplicar |
| T-18 | Silencio de instancia bloqueado temporalmente | Si la protección cesa antes que el efecto, el silencio puede volver |
| T-19 | C2: «no puede ganar» con Arma que da Indestructible | No obtiene ese keyword mientras dure la prohibición |
| T-20 | C2: termina una ganancia temporal bajo «no puede perder» | El bono termina igualmente |

**Separación de estados en aserciones:** comprobar tanto `habilidad_efectiva` como `silenciada`, `tipo_efectivo`, fuente, zona, controlador y duración cuando correspondan. No basarse solo en una cadena de texto de habilidad.

## 8. Implementación reportada y trazabilidad

### Componentes modificados según el informe original

- `_Declaracion.zonas_alcance` y parser de `continuas.zonas`.
- `Aura.zonas` y `alcanza_aura` para el silencio multizona.
- Ámbitos `cartas_propias`, `cartas_oponentes` y `cartas_todas`.
- `_protegidas(..., fuente=...)` y `protegida(..., fuente=...)`.
- Evaluación de protección por fuente en `_paso_continuo`.
- Paso de fuente del verbo en `_silenciar_cartas`.
- Estado real de silencio al consultar si la **fuente protectora** conserva su habilidad.

### Pruebas y métricas reportadas al cerrar esa auditoría

| Verificación | Resultado informado |
|---|---:|
| `tests/test_auditoria_habilidades.py` | **16/16** |
| `test_convertir` | 38/38 |
| `test_control_ganar` | 58/58 |
| `test_cartas_botar_nivel1` | 7/7 |
| L3 (lote, seis jobs) | **306/306 suites**, exit 0 |
| Auditoría semántica | **150/150** partidas, sin hallazgos |
| `metricas_catalogo --estricto` en esa fecha | 302 entradas, **293 completas** |

La actualización documental posterior del lote B.5 reportó **294 completas**, pero esa cifra pertenece a otra fecha y **no altera el cierre de habilidades** descrito aquí.

**Pruebas existentes ajustadas durante aquella corrección:**

- Dos de `tests/test_convertir.py`, por la interpretación de CP-048 respecto de conversión C.
- Una aserción obsoleta de catálogo en `tests/test_cartas_botar_nivel1.py`, por resolución previa de #170. **No se trataba de un error de motor**.

**Commits reportados:** `5f48d0e` (silencio multizona, protección por fuente); `ea5149a` (prueba obsoleta #170). El antecedente `7586f9a` ya había corregido otros puntos de habilidades.

## 9. Límites reconocidos; NO asumir cierre total

1. **Auras multizona no relacionadas con silencio:** se amplió el camino usado por el silencio. No está garantizado que toda aura de otro tipo funcione fuera del juego.
2. **Restricciones con zona Cementerio y fuentes específicas:** se informó soporte en la ruta del verbo; la interacción con una **continua de silencio de un Talismán** quedó como límite declarado.
3. **Reaparición de silencio de instancia:** el efecto queda latente durante protección activa; esto no implica rehacer una conversión B/C.
4. **Disparadas pendientes y silencio de la fuente:** pertenece al análisis de tiempos del bloque C3; no inferir que las 16 pruebas de habilidades resuelven automáticamente todas las ventanas de disparo.
5. **Protección ante efectos de Armas:** el permiso de portar, las inmunidades a efectos y el controlador del Arma son problemas distintos (C1); no mezclarlos con protección frente a pérdida A.
6. **Ganancia de habilidades (C2):** son criterios adoptados posteriormente, pero su integración concreta debe verificarse en el código.
7. **Revisiones del DAR:** las aclaraciones oficiales pueden distinguir «no puede perder», «sin habilidad», «dejar de ganar», «no puede utilizar», etc. Respetar el texto específico.

## 10. Reglas operativas de cierre

Cuando se vuelva a revisar este módulo:

1. Leer las fuentes oficiales vigentes: [DAR Imperio](https://blog.myl.cl/dar-agosto-2025-imperio/) y [Aclaraciones de interacciones](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/).
2. Contrastar este documento con `tests/test_auditoria_habilidades.py`, `tests/test_convertir.py`, `test_control_ganar` y las rutas del motor realmente presentes.
3. Añadir pruebas sintéticas de mecánicas, **sin agregar cartas ajenas a Ángeles y Demonios a `datos/programas/`**.
4. Si aparece una discrepancia, clasificarla como **fallo de motor**, **diferencia de criterio reglamentario** o **prueba obsoleta** antes de modificar nada.
5. Ejecutar suites dirigidas y regresión general después de cualquier cambio autorizado.
6. Documentar los cambios en criterios, pruebas y commits por separado; **no marcar como verificado un criterio únicamente por aparecer en esta lista**.

---

## Resumen en una frase

**La protección contra pérdida de habilidades impide únicamente la pérdida A que cubra por fuente y zona; no bloquea entrar sin habilidad B, convertirse sin habilidad C, no poder utilizar habilidades D ni dejar de ganar habilidades, y el silencio continuo se calcula dinámicamente por fuente, tipo y zona.**
