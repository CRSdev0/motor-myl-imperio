# Plan de implementación de `poner_en_castillo`

Fecha: 2 de octubre de 2026.

Estado: etapas 1, 2, 3 y 4 implementadas con correcciones de revisión y pendientes de revisión independiente. Este plan conserva la información y criterios recibidos; la implementación no cierra el verbo ni el catálogo.

## 1. Propósito, fuentes y alcance

Proyecto: `C:\Users\Zek\Desktop\Pruebas_Anonimo`.

Nombre canónico: **`poner_en_castillo`**, con posición explícita **`tope`** o **`fondo`**. `mover_castillo` es el adaptador histórico y delega a la misma ruta; no se mantienen dos implementaciones independientes ni selección aleatoria.

Fuentes:

- Explicación del especialista aportada por el usuario en `C:\Users\Zek\.codex\attachments\1ce9804b-3c80-41f0-8921-1558289ce1cc\Texto pegado.txt`.
- Aclaraciones posteriores del especialista transmitidas por el usuario sobre actor, orden y Armas arrastradas. Se conservan en las secciones 3 y 4, incluyendo el ejemplo completo que resuelve la duda principal.
- DAR local: `docs/dar/secciones/02_zonas.md`, `03_tipos_de_carta.md`, `06_jugar_cartas.md`, `07_habilidades.md` y `08_glosario.md`.
- Auditoría previa del código existente y las reproducciones descritas en la sección 5.

**Distinción de autoridad:** las explicaciones y procedimientos del especialista son criterios interpretativos aportados por el usuario. No se les atribuye verificación oficial independiente. Las referencias al DAR dadas por el especialista deben contrastarse con el texto local antes de citarlas como fundamento literal. En particular, la regla de Armas habla de la misma zona de destino; su aplicación al mismo extremo y el procedimiento de intercalación son criterios recibidos.

El catálogo, `CardDb` y `completo_carta` no se amplían ni modifican en estas etapas. Mazo Soporte está fuera de alcance. Las ventanas de activación, condiciones y conexión individual de cartas son trabajo distinto del verbo genérico.

## 2. Información mecánica recibida

### Movimiento posicional

- Poner al tope o fondo coloca cartas en una posición exacta. **No es Barajar** y no mezcla el Castillo por sí mismo.
- El orden de las cartas que ya estaban en el Castillo se conserva. Una instrucción adicional de barajar es una acción separada.
- El tope determina la próxima carta accesible para Robar, Botar o Desterrar del tope, sujeto a las reglas existentes de cartas protegidas en resolución.
- El fondo es el extremo más profundo. No garantiza protección frente a efectos que destierran desde el fondo.
- El destino ordinario es el Castillo del **dueño**, independientemente del controlador previo. `owner` no cambia; fuera del juego, `controller` queda en `None`.
- No deducir excepciones a pertenencia por conveniencia de la API. Cualquier autorización textual excepcional requeriría análisis específico.

### Origen y salidas

- Desde una zona en juego, el movimiento constituye salida del juego. Deben considerarse las cinco zonas en juego, incluida Línea de Ataque.
- Desde Mano o Cementerio, no se genera una salida del juego porque la carta ya estaba fuera del juego.
- Reordenar cartas que permanecen en el mismo Castillo no debe simular una salida y reentrada ni reiniciar su estado de copia. La manipulación de cartas conocidas por Mirar conserva su contrato propio.

### Protecciones

- No es Destruir ni Desterrar: Indestructible e Indesterrable no impiden por sí solas este movimiento.
- Sí deben respetarse inmunidades aplicables y prohibiciones de salir del juego o de realizar el movimiento.
- Las cartas `jugandose=True` quedan excluidas de interacciones ordinarias, conforme al contrato vigente. No retirar bloqueos existentes sin analizar sus excepciones reconocidas.

### Información privada

- Si se exige una característica de una carta de Mano —por ejemplo, «pon un Aliado de tu mano en el fondo»—, se demuestra la legalidad mostrando la carta antes de moverla.
- «Pon dos cartas de tu mano en el fondo», sin condición sobre sus características, no revela sus identidades al rival.
- Reutilizar Mostrar y las vistas filtradas de eventos; no entregar el historial crudo a jugadores.
- La demostración de escasez en una zona privada debe seguir el contrato vigente de legalidad; no inventar una excepción propia para este verbo.

### Ejemplos de uso aportados

- Asmodeus: el rival pone sus cartas de coste 2 o menos en el fondo.
- Adán: poner hasta dos cartas de Mano en el fondo y robar esa misma cantidad. La dependencia de la cantidad efectivamente movida pertenece a la composición del efecto.
- Trono del Cielo: Mirar, mover una carta a Mano, otra al fondo y ordenar el resto.
- Libro de Revelaciones / Infernum vox: ordenar cartas previamente miradas en tope y/o fondo.
- Asmodeus, Samael, Lucifer, Nephilim Titánico y Azazel ejemplifican interacciones posteriores con el fondo.

Los números de carta de la explicación recibida no se usan como identificadores certificados del catálogo local: deben cotejarse antes de cualquier integración.

## 3. Quién decide el orden: criterio final recibido

La explicación inicial atribuía el orden al controlador de forma general, apoyándose en el glosario de Mirar. **Las aclaraciones posteriores precisan y sustituyen esa generalización:** la cita de Mirar no basta para atribuir todas las decisiones de este verbo.

| Situación | Quién decide | Alcance de su decisión |
| --- | --- | --- |
| «Pon dos Aliados oponentes en el tope del Castillo de su dueño» | A, controlador y actor de la instrucción | Orden relativo de las cartas afectadas directamente |
| «Tu oponente pone sus cartas…» | B, rival al que se delega la acción | Orden relativo de sus cartas afectadas directamente |
| Arma que acompaña al portador por regla de arrastre | Dueño del Arma | Posición del Arma dentro del bloque, respetando el orden directo previamente fijado |

«De su dueño» identifica el Castillo de destino; **no transfiere por sí solo la decisión de orden** al dueño del mazo.

La decisión del rival sobre el orden de entrada en su Castillo es privada. Que las cartas provengan de una zona pública no autoriza a publicar automáticamente el orden final del Castillo.

## 4. Armas, simultaneidad y ejemplo que resuelve el caso mixto

### Arrastre al mismo extremo

El criterio recibido exige que un Arma portada acompañe al Aliado al **mismo extremo**, pero en el Castillo del dueño del Arma:

- Portador al tope → Arma al tope.
- Portador al fondo → Arma al fondo.
- Dueños distintos → cada carta va a su Castillo correspondiente.

Las cartas que llegan simultáneamente al mismo extremo del mismo Castillo forman un bloque. Se decide su orden antes de colocarlo, conservando el resto del mazo.

Con un Aliado y su Arma pertenecientes a B, B puede decidir cuál queda arriba. Esto no otorga a B potestad para alterar el orden de otros objetivos directos de A.

### Caso mixto definitivo: X, Y y W

A controla el efecto «Pon dos Aliados oponentes en el tope del Castillo de su dueño». A afecta directamente a los Aliados X e Y, de B. X porta el Arma W, también de B.

1. **A fija primero el orden relativo de X e Y.**
2. **B posiciona W dentro del bloque.**
3. B debe conservar la precedencia fijada por A: no puede reordenar todo el bloque.

Las listas siguientes se leen desde el tope hacia el fondo:

| Orden directo fijado por A | Órdenes finales permitidos para B |
| --- | --- |
| X antes que Y | `[W, X, Y]`, `[X, W, Y]`, `[X, Y, W]` |
| Y antes que X | `[W, Y, X]`, `[Y, W, X]`, `[Y, X, W]` |

Si A fijó X antes que Y, `[Y, X, W]` es inválido. El arrastre de W no anula la potestad de A sobre sus objetivos directos.

**Invariante de implementación:** la subsecuencia de cartas directas del orden final debe coincidir exactamente con el orden directo confirmado. Las Armas arrastradas se intercalan sin cambiar esa subsecuencia.

Si ambas decisiones corresponden al mismo jugador, puede simplificarse la interfaz manteniendo el mismo resultado legal. No extender este dictamen automáticamente a conflictos entre varios actores o a otros tipos de arrastre no consultados.

## 5. Estado del código observado antes de implementar

Estos hallazgos son la línea base histórica, reconfirmada con las cuatro reproducciones rojas antes de implementar la etapa 1.

- `efectos.mover_a_castillo`, registrado como `mover_castillo`, solo toma cartas de Mano y usa `game.rng.choice()`. No ofrece selección ni orden al jugador.
- No dispone del selector genérico completo de orígenes, filtros, UID y actor delegado.
- Las cantidades y posiciones no tienen una validación estricta completa: una cantidad negativa puede aceptarse como ninguna iteración y una booleana como una carta.
- **Defecto prioritario:** un extremo inválido puede llegar al movimiento después de extraer la carta. La reproducción produjo una carta con zona Castillo que ya no estaba en ninguna colección física. Validar el destino antes de extraer es indispensable.
- Mover varias cartas al tope mediante inserciones sucesivas puede invertir el orden declarado.
- `GameState.mover()` puede barajar por defecto al trasladar desde juego al Castillo. La nueva ruta posicional debe desactivar ese comportamiento explícitamente; no cambiar globalmente una regla que utiliza Barajar.
- El arrastre existente coloca Armas en el fondo, incluso si el portador fue al tope. Falta aplicar el mismo extremo y resolver el orden del bloque.
- El movimiento de Castillo hacia el mismo Castillo retorna sin reubicar. No confundir esa ruta con una operación de reordenación de cartas conocidas.
- La pertenencia por dueño y la limpieza de controlador ya existen en la primitiva y deben preservarse.
- El movimiento de bajo nivel no sustituye el despacho de salidas de una ruta de `Game`.
- Hay restricciones existentes para interacciones con el Castillo de un Talismán en resolución. Deben revisarse en su contexto, sin eliminarlas como efecto secundario de este trabajo.

Que la suite general estuviera verde no cubría estos defectos posicionales. La línea base observada era de 62 suites; usar el ejecutor vigente, sin fijar ese número como requisito permanente.

## 6. Plan de implementación por etapas

### Etapa 0 — Reconfirmación y regresiones — completada

Leer `AGENTS.md`, arquitectura, verbos, decisiones y este documento. Reconfirmar las rutas actuales y reproducir los defectos antes de corregirlos.

Prioridad: posición inválida sin pérdida de carta; ausencia de mezcla; selección sin azar; arrastre al mismo extremo. Avisar al usuario antes de cambios estructurales importantes.

### Etapa 1 — Ruta común de movimiento posicional — implementada

- Definir una sola ruta de resolución que puedan usar el verbo y sus alias.
- Validar parámetros y presencia física antes de revelar o mover. Posiciones canónicas: `tope` y `fondo`; no aceptar índices interiores por coerción.
- Mantener `owner`, localizar por colección real y limpiar controlador al salir del juego.
- Respetar protecciones; capturar origen, controlador previo y fuente antes del movimiento.
- Preparar cartas directas y Armas arrastradas por Castillo de destino, evitando duplicar una carta que aparezca como objetivo y arrastre.
- No barajar ni consumir RNG. Conservar el orden previo del Castillo.
- Resolver las entradas de un solo objetivo directo como bloques y notificar salidas efectivas una vez, usando el despachador y las continuaciones existentes si hay elecciones o disparadores. Si las Armas del portador comparten dueño, su dueño ordena privadamente el bloque antes del traslado; no se pide elección si solo hay un orden posible.

Una implementación limitada a cartas sin Armas debe declararse parcial; no presentar el arrastre como resuelto hasta comprobarlo.

### Etapa 2 — Selector genérico del verbo — implementada

- Orígenes predeterminados: Mano; explícitos: Mano, Cementerio y las cinco zonas en juego. Castillo y Destierro quedan fuera. El alcance predeterminado es propio; en juego usa controlador y fuera del juego la colección física. `ambos` comparte un solo `n`; `cada_jugador` se rechaza.
- La llamada genérica acepta `n`, `origen`, `a`/`alcance`, `filtro`, `hasta`, `seleccion` y posición `tope`/`fondo`. `mover_castillo` conserva su adaptador histórico limitado a una sola candidata de Mano.
- Reutiliza normalizadores y filtros de Subir. Cantidades, modalidades, filtros y UID estrictas se validan completamente antes de consultar candidatas o abrir elecciones. `None` distingue selección ausente de la selección vacía.
- La cantidad obligatoria mueve todas las candidatas cuando no superan `n`; con alternativas, el actor elige exactamente `min(n, candidatas)`. «Hasta» permite de cero al máximo. `n=0` no consulta candidatas, revela, elige, mueve ni consume RNG.
- Excluye `jugandose=True`, pero mantiene como objetivo una carta cuya protección solo bloquea el movimiento. Revalida copia, presencia, zona, colección/control, filtro y relaciones de Armas al confirmar; no sustituye objetivos. Si el movimiento queda protegido, esa carta y su arrastre se bloquean sin impedir el movimiento de los demás objetivos legales elegidos; si todos quedan bloqueados, no hay salidas.
- La elección sobre Mano es privada. Sin filtro no revela identidades; el filtro sobre características privadas muestra solo la carta elegida. Una insuficiencia obligatoria demuestra la Mano consultada antes de la resolución parcial. Una acción `hasta` no demuestra escasez al elegir cero o no tener candidatas.
- El plan suspendido conserva el contexto del selector por invocación. Antes de mover y al reanudar cada orden, revalida filtro, origen, alcance, presencia física e identidad de copia para cada objetivo directo; el filtro no se impone a Armas arrastradas. Si una condición o copia deja de ser válida, se rechaza el plan completo y no se ejecuta el programa exterior; los errores del predicado se propagan con contexto.
- Distingue controlador del efecto, actor que decide y dueño del Castillo destino. Prepara una única operación conjunta para todos los objetivos seleccionados y las Armas arrastradas, agrupada por dueño; no hace una cadena de llamadas unitarias.
- Conserva en un único plan los objetivos directos y Armas arrastradas de cada Castillo. El orden de varios objetivos directos y su intercalación con Armas se implementa en la etapa 3.

### Etapa 3 — Orden privado y bloques con arrastre — implementada

- Agrupa por dueño del Castillo y conserva por separado los objetivos directos y las Armas que llegan por arrastre. Una carta seleccionada explícitamente sigue siendo directa aunque esté vinculada a un portador; entra y se notifica una sola vez.
- Si el actor y el dueño del Castillo son distintos, el actor confirma primero el orden de los objetivos directos y el dueño confirma después el bloque final con las Armas intercaladas. Si la misma persona decide ambas cosas, puede ordenar el bloque completo en una elección, con las precedencias confirmadas todavía obligatorias.
- Se reutiliza `EleccionPendiente.ORDEN` de forma incremental: se elige una UID por acción. Los validadores de prefijo solo exponen/aceptan pasos que aún tienen una terminación legal, sin enumerar permutaciones.
- La subsecuencia directa del bloque final coincide con el orden confirmado. Las Armas van al mismo extremo que el portador y al Castillo de su propio dueño. La lista se lee de tope hacia fondo; al fondo, la última carta es la más profunda. Esta convención es contrato técnico de la API, no cita del DAR.
- Se revalida el plan al terminar cada fase de orden y antes del movimiento. Cambio de copia, pérdida de filtro o selección no válida rechazan el plan entero; una protección que solo bloquea movimiento conserva el objetivo y permite los movimientos restantes. Si una protección desaparece y activa un objetivo directo cuyo orden no está confirmado, se solicita la decisión faltante antes de mover.
- Todas las cartas efectivas del lote se mueven antes de despachar salidas. El programa exterior espera selección, orden, intercalación y salidas; abortos, errores y derrota cortan la continuación sin revertir movimientos legítimos. Las decisiones son privadas y el orden de eventos de movimiento no codifica el orden elegido.

### Etapa 4 — Continuaciones y compatibilidad

- Probar llamadas directas, alias, listas de verbos y programas con elecciones anidadas.
- Reutilizar resultados por invocación, sin buzones compartidos que contaminen otra resolución.
- Esperar el despacho de salidas antes de ejecutar pasos exteriores; cortar ante aborto, error o derrota conforme al contrato existente.
- Revisar la convivencia con Mirar sin reemplazar su reordenación privada por movimientos que reinicien copias.
- Conservar el comportamiento separado de Barajar, Buscar y Mostrar.

### Etapa 5 — Auditoría y cierre del alcance

Construir una matriz de cláusulas locales que compruebe si el contrato genérico representa los casos necesarios, sin conectar nuevas cartas. Actualizar arquitectura, verbos, estado y decisiones una vez implementado y probado.

**Costes de poner al tope/fondo:** si se incorporan, tratarlos como una etapa explícita posterior. Exigen pago completo, consulta pura, selección estricta y validación de todos los componentes antes del cobro. No quedan certificados por probar solo el efecto.

### Resultado observado de la etapa 1

Antes del arreglo, la suite de regresión enfocada reportó 0/4 para las cuatro reproducciones: posición inválida dejó una carta sin colección física; mover desde juego mezcló el Castillo y consumió RNG; un Arma arrastrada al fondo no acompañó al portador al tope; el alias histórico escogió mediante azar entre cartas de Mano. Después se implementó `Game.resolver_poner_en_castillo()` como ruta compartida por `poner_en_castillo` y el adaptador `mover_castillo`, con validación previa, movimiento explícito sin mezcla, bloque de Armas, resultados por llamada y continuaciones de salida. `tests/test_poner_en_castillo.py` pasó 45/45; `tests/test_costes.py`, 194 aserciones; `tests/test_arrastre_armas.py`, 35; `tests/test_luego_buscar.py`, 20; `tests/test_barajar_en_juego.py`, 40; y `tests/test_desterrar.py`, 78. `python tests/run_all.py` pasó 63/63 suites en 63.5 s, incluidas 640.000 operaciones de fuzz y 2.500 partidas de regresión. La primera ejecución general mostró 62/63 por el texto contractual “sin extremo” en `test_desterrar`; se preservó esa frase sin cambiar la validación y la ejecución repetida terminó en verde.

### Resultado observado de la etapa 2

La nueva suite se ejecutó primero contra la API vigente: sus llamadas de selector fallaron porque la etapa 2 todavía no existía (`poner_en_castillo()` no aceptaba `n`), no por un defecto previo del selector. Tras implementarla, `tests/test_poner_en_castillo_selector.py` pasó 22/22 y la regresión de etapa 1 `tests/test_poner_en_castillo.py` pasó 56/56. También pasaron `tests/test_elecciones.py` (53 aserciones), `tests/test_arrastre_armas.py` (35), `tests/test_luego_buscar.py` (20/20), `tests/test_mirar.py` (61) y `tests/test_mirar_continuacion.py` (8). La última ejecución de `python tests/run_all.py` terminó con **64/64 suites en 64.0 s**, incluidas las 640.000 operaciones de fuzz y 2.500 partidas de regresión. La suite nueva cubre cantidades/`hasta`, orígenes, alcance físico frente a controlador, filtros, privacidad y Mostrar, cambio de copia, protecciones, Armas, elecciones y continuación del programa exterior.

El selector usa una sola preparación conjunta para mover todas las cartas confirmadas y sus Armas arrastradas. Los objetivos directos que llegan a Castillos distintos pueden resolverse juntos; si más de un objetivo directo comparte destino, se rechaza antes de revelar o mover, porque esta etapa no implementa el orden relativo general. La llamada histórica `mover_castillo` conserva su contrato estrecho. No se modificó CardDb ni se conectaron cartas. La etapa 2 no cierra el verbo.

## 7. Pruebas mínimas para aceptar las etapas

| Área | Casos necesarios |
| --- | --- |
| Validación | Extremo inválido, cantidad negativa/booleana/no entera, UID duplicadas o inexistentes; rechazo sin carta huérfana ni cambios previos |
| Cero | Sin movimiento, mezcla, evento de acción, elección ni RNG |
| Posición | Una y varias cartas al tope/fondo; orden exacto del bloque y del resto del Castillo |
| Pertenencia | Carta controlada por rival y carta ajena en Mano física; destino del dueño y `controller=None` |
| Orígenes | Mano, Cementerio y las cinco zonas en juego; salida solo desde juego |
| Protecciones | Indestructible/Indesterrable no bloquean por sí solas; inmunidad/prohibición pertinente sí; `jugandose=True` excluida |
| Armas | Tope y fondo, dueños iguales/distintos, varias Armas representadas por el motor, objetivo y arrastre sin duplicación |
| Actor | «Pon…» decide el controlador; «tu oponente pone…» decide el rival |
| Orden mixto | Las seis alternativas de X/Y/W; rechazo de inversión de la subsecuencia directa |
| Privacidad | Mano sin filtro no revela; con filtro demuestra legalidad; orden del rival no aparece en vista pública |
| Suspensión | Elecciones de cartas, orden y salidas anidadas; paso posterior exactamente una vez |
| Cambios durante espera | Revalidación sin sustitución silenciosa ni cobro indebido |
| Misma zona | Reordenación autorizada no vacía transitoriamente el Castillo, no causa derrota ni reinicia copia |
| Regresión | Barajar sigue mezclando cuando corresponde; Mirar y otros verbos mantienen sus contratos |

Ejecutar pruebas específicas y `python tests/run_all.py`. Ejecutar también `tests/test_costes.py` cuando se afecten costes o sus dependencias. Comparar estado, log y RNG donde se exige pureza o rechazo sin mutación.

## 8. Dudas que requieren consulta antes de ampliar

El caso X/Y/W **ya está resuelto por el criterio recibido**; no volver a bloquearlo preguntando lo mismo.

Consultar al especialista si aparece una cláusula no cubierta, por ejemplo: varios actores fijando precedencias incompatibles, arrastres distintos de Armas o una autorización textual excepcional de destino. No inventar prioridades generales a partir del caso simple.

Si las cartas cambian de legalidad mientras se decide el orden, definir la adaptación de la elección bajo las reglas existentes; cualquier consecuencia reglamentaria ambigua debe consultarse antes de implementarse.

## 9. Punto de reanudación tras etapa 3 (registro histórico)

Al terminar la etapa 3, `poner_en_castillo` era el nombre canónico y `mover_castillo` seguía como adaptador histórico, nunca aleatorio. En ese punto no se incorporaban costes, conexión con Mirar ni cartas del catálogo. La etapa 4 que sigue amplía el estado desde ese punto; auditoría final y revisión independiente siguen pendientes.

No declarar el verbo cerrado hasta auditar la ruta implementada y sus límites. Una suite verde no certifica por sí sola todos los textos de cartas, combinaciones o reglas del DAR.

## 10. Correcciones de revisión independiente de la etapa 1

Esta sección registra el estado de la etapa 1 antes de que se implementara la etapa 2.

### Identidad de copia en continuaciones suspendidas

Una UID no basta para revalidar un orden pendiente: una carta puede salir y volver a la misma zona, colección, controlador y relación de Armas, pero ser una copia nueva. Cada `CardInst` recibe un token de identidad monotónico dentro de su partida, separado de UID, referencia Python, turno y ubicación. Al preparar el plan se guardan los tokens del objetivo directo y de cada Arma arrastrada; al resolver la elección se comparan antes de mover. Si alguno cambió, se cierra esa operación pendiente, no se sustituyen objetivos y no se ejecuta el programa exterior.

`GameState._renovar_identidad_copia()` es el asignador común. La transición por `GameState.mover()` lo usa después de insertar la carta en el destino. También lo invocan las rutas internas que actualizan directamente las colecciones: Robo, Botar/daño al Castillo y Agrupar. El ordenamiento de un bloque recién llegado y `reordenar_tope_castillo()` no renuevan el token: son reordenaciones en sitio, no salidas/reentradas.

### Proyección privada de los bloqueos

`poner_en_castillo_bloqueado` conserva los campos diagnósticos completos en el evento interno. Para un origen privado se registra mediante `EventLog.add_privado()` dirigido al jugador cuya colección física contiene la carta; las proyecciones pública y rival excluyen el evento y sus campos indirectos (`carta`, `nombre` y `protege`). El bloqueo desde una zona pública mantiene su identidad pública. `jugandose=True` no se trata como prueba de una revelación anterior y no se emite Mostrar para justificar la identidad.

### Reproducciones y límite vigente

La revisión agregó primero tres reproducciones de cambio de copia (portador, Arma y ambos) y una de filtración desde Mano. Antes de la corrección, la suite registró **46/50** verificaciones: las cuatro regresiones nuevas fallaron; los casos antiguos pasaron. Tras el cambio, la suite enfocada pasó **50/50**. Se añadieron además verificaciones de renovación en las rutas internas de cambio de zona y de preservación de identidad al reordenar dentro del Castillo; la última ejecución enfocada pasó **56/56**.

Esta corrección solo endurece la revalidación de la etapa 1 y la privacidad del evento de bloqueo. No implementa selector múltiple, costes, cartas del catálogo ni resuelve las cuestiones reglamentarias de etapas posteriores. El verbo sigue pendiente de revisión independiente y no se declara cerrado.

Verificación final de esta corrección: `tests/test_poner_en_castillo.py` pasó 56/56; `tests/test_costes.py`, 194 aserciones; `tests/test_arrastre_armas.py`, 35; `tests/test_elecciones.py`, 53; `tests/test_mirar.py`, 61; `tests/test_mirar_continuacion.py`, 8; y `tests/test_robar_botar_barajar.py`, 123. `python tests/run_all.py` pasó 63/63 suites en 70.1 s, con 640.000 operaciones de fuzz y 2.500 partidas de regresión.

## 11. Correcciones de revisión independiente de la etapa 2

### Contrato de `hasta` y privacidad de Mano

Una cantidad opcional no implica demostrar escasez. Elegir cero bajo `hasta=True`, o iniciar un `hasta` sin candidatas, termina sin Mostrar, evento de revelación, movimiento, elección pendiente ni consumo de RNG. Esto incluye una Mano no vacía cuyo filtro deja cero objetivos. La demostración de escasez sigue limitada a cantidades obligatorias. Si un filtro sobre características privadas exige justificar la legalidad, se muestran solo las cartas seleccionadas; el filtro no autoriza revelar toda la Mano en una resolución opcional.

### Bloqueos de movimiento dentro de un efecto

El selector de efecto no es un coste de pago completo. El plan conjunto separa la legalidad técnica de una selección de la capacidad actual de mover cada objetivo. Inmunidad y prohibiciones de salir del juego pueden dejar una carta elegida bloqueada en su zona; no se sustituye por otra y sus Armas no viajan si el portador permanece. Los demás objetivos elegidos que sí pueden moverse se trasladan dentro del mismo plan y sus salidas se notifican una sola vez. Si no se mueve ninguna carta, no se despacha ninguna salida. Los resultados identifican `movidas`, `arrastradas` y `bloqueadas`.

Los rechazos técnicos no son parciales: selección mal formada, cambio de copia, pérdida de origen/alcance/filtro, predicado fallido y orden múltiple aún no soportado detienen el plan antes de mover. `jugandose=True` sigue siendo una prohibición de interacción ordinaria y no se transforma en una protección parcial de movimiento. No se implementó el orden de varios objetivos directos para un mismo Castillo.

### Contexto del filtro y reanudación

La continuación de orden conserva una función de validación propia del plan/invocación, con instantáneas de cada objetivo directo y el contexto normalizado del selector. Antes de resolver cada orden y del traslado final se revalidan identidad de copia, presencia física, zona, alcance, interacción y filtro. Las Armas que llegan por arrastre no se filtran como objetivos directos. Si el filtro deja de cumplirse, no hay reemplazo ni movimiento y el programa exterior no se ejecuta. Una excepción interna del predicado se propaga una vez con UID y nombre de la carta; no se vuelve a invocar bajo otra firma.

### Reproducciones y verificación

Las regresiones se ejecutaron primero contra el código anterior a la corrección: la suite del selector reportó **8 fallos** entre subcasos y pruebas. `hasta` reveló la Mano al no tener candidatas en tres variantes; una protección de movimiento detuvo también al objetivo legal; una protección adquirida durante una elección impidió mover a los demás; un portador bloqueado no permitía mover otro bloque con Arma; un filtro que perdió validez durante una orden no se revisó y el programa exterior avanzó; y un error interno de predicado no se propagó al reanudar.

Después del cambio, `tests/test_poner_en_castillo_selector.py` pasó **36/36** pruebas y `tests/test_poner_en_castillo.py` pasó **56/56** verificaciones. También pasaron `tests/test_mostrar.py` (74 aserciones), `tests/test_mostrar_auditoria.py` (12), `tests/test_elecciones.py` (53), `tests/test_arrastre_armas.py` (35), `tests/test_mirar_continuacion.py` (8) y `tests/test_luego_buscar.py` (20). `python tests/run_all.py` pasó **64/64 suites en 70.1 s**, incluidas 640.000 operaciones de fuzz y 2.500 partidas completas.

Esta corrección no implementa el orden general de varios objetivos directos en un mismo Castillo, costes, reordenación de cartas ya en Castillo/Mirar, ni conexiones del catálogo. El verbo sigue abierto a revisión independiente y no se declara alineado universalmente con el DAR.

## 12. Etapa 3: orden de objetivos directos e intercalación de Armas

### Reproducción del límite antes de implementar

La primera regresión ejercitó la selección de dos objetivos directos rivales para un mismo Castillo cuando uno llevaba un Arma. Contra el código previo falló **1/1**: la operación terminaba con `orden_multiple_no_soportado`, sin abrir la elección directa. Se trataba de capacidad pendiente de etapa 3, no de un defecto que la etapa 2 hubiera afirmado cubrir.

### Contrato y solución

El orden X/Y/W se basa en el criterio interpretativo que entregó el usuario: el actor decide el orden directo y el dueño del Arma decide dónde insertar sus Armas, sin alterar la subsecuencia directa. No se presenta como dictamen oficial independiente. El literal local del DAR 3.2 sobre acompañar al Aliado a la misma zona de destino y al Castillo del dueño del Arma se mantiene citado por separado; que “misma zona” exija mismo extremo y el procedimiento de intercalación proceden del criterio recibido.

El plan guarda grupos por Castillo, con campos separados para objetivos directos, Armas arrastradas, precedencias directas y orden final. Con decisores distintos, el actor ordena los objetivos directos antes de que el dueño intercale el bloque. Si ambos son la misma persona, una sola lista final representa ambas decisiones. La selección explícita de un Arma lo mantiene como objetivo directo y evita registrarlo como arrastre duplicado.

Cada fase reutiliza `ORDEN`, que acumula una UID por acción. Un validador de prefijos verifica que una elección parcial aún pueda completarse legalmente. En intercalación deja insertar Armas en cualquier espacio permitido por la subsecuencia directa. Las opciones inválidas se rechazan antes de mutar la selección acumulada o registrar la acción. El orden se conserva como estado privado del plan; las vistas públicas no reciben la lista y las entradas `mover` se registran en orden estable por UID, no según la elección.

Las decisiones directas forman un grafo dirigido por Castillo que dura toda la invocación, incluso si una carta está temporalmente bloqueada. La ruta calcula alcanzabilidad transitiva para validar prefijos, generar las mismas acciones legales y reconocer un orden único sin pedir decisiones redundantes. Antes de agregar una decisión comprueba que el grafo resultante siga acíclico y solo entonces compromete las aristas. Una decisión que formaría un ciclo se rechaza sin alterar el grafo, la elección acumulada ni el estado del juego; la ruta defensiva también detiene cualquier plan incoherente antes de mover cartas o reanudar el programa exterior.

Si una protección de movimiento aparece después de confirmar un orden directo, el plan filtra la carta y el arrastre bloqueados, y conserva la precedencia de los objetivos movibles. Si una protección desaparece mientras el plan sigue suspendido y entra un objetivo que no figura en el orden confirmado, se pide una decisión adicional antes de colocar nada. La validación técnica, de copia, zona, control, filtro y relaciones de Armas permanece distinta de un bloqueo de movimiento.

### Reproducciones y verificación

La nueva suite cubre las seis intercalaciones X/Y/W, el rechazo de una inversión directa, actor delegado, tope/fondo, varios portadores y Armas, Arma seleccionada además de vinculada, protección adquirida/desaparecida, revalidación de copia y filtro, privacidad, continuación exterior única y salidas con elección, aborto, error o derrota. La regresión que detectó el límite previo falló 1/1 antes de implementar esta capacidad; la suite actual pasó 14/14. También pasaron `tests/test_poner_en_castillo_selector.py` (37/37), `tests/test_poner_en_castillo.py` (56/56), `tests/test_costes.py` (194 aserciones), `tests/test_elecciones.py` (53), `tests/test_arrastre_armas.py` (35), `tests/test_mostrar.py` (74), `tests/test_mirar_continuacion.py` (8) y `tests/test_luego_buscar.py` (20). `python tests/run_all.py` pasó **65/65 suites en 69.1 s**, incluidas 640.000 operaciones de fuzz y 2.500 partidas de regresión. No declara cerrado el verbo.

### Corrección de precedencias transitivas durante protecciones variables

Una regresión reprodujo el defecto anterior: con X → Y confirmado, Y → Z confirmado y Y temporalmente bloqueado, el orden activo X/Z no veía la relación transitiva. `acciones_legales()` ofrecía Z como primer elemento, permitiendo finalmente el ciclo X → Y → Z → X y un orden final incoherente. La prueba falló antes de corregirlo porque ofrecía la UID de Z (103).

Ahora la relación confirmada se trata como grafo completo por Castillo. La alcanzabilidad transitiva atraviesa objetivos bloqueados, no se descartan aristas durante los cambios de protección, y los prefijos deben seguir admitiendo una extensión topológica válida. La lista de acciones usa el mismo validador que `Game.aplicar()`. El orden directo se deriva sin elección adicional solo cuando todas las cartas activas quedan ordenadas transitivamente; si hay más de una extensión, decide el actor. La incorporación de aristas es atómica y comprueba ciclos antes de escribirlas. Tanto la revalidación como la ruta de movimiento comprueban la coherencia del grafo antes de mover o continuar; la intercalación de Armas sigue preservando la subsecuencia directa.

La prueba roja ofrecía antes la UID 103 (Z) como primer paso legal pese a X → Y → Z, con Y bloqueado. Tras corregirlo, `tests/test_poner_en_castillo_orden.py` pasó **18/18**; `tests/test_poner_en_castillo_selector.py`, **37/37**; `tests/test_poner_en_castillo.py`, **56/56**; `tests/test_costes.py`, **194 aserciones**; `tests/test_elecciones.py`, **53 aserciones**; `tests/test_mirar_continuacion.py`, **8/8**; y `tests/test_luego_buscar.py`, **20/20**. `python tests/run_all.py` pasó **65/65 suites en 70.3 s**, con 640.000 operaciones de fuzz y 2.500 partidas de regresión.

No se amplió `CardDb`, `completo_carta` ni el catálogo. No se incorporó una integración nueva con Mirar, costes ni selección/ordenamiento de cartas que ya estuvieran en Castillo. La auditoría de alcance y la revisión independiente siguen pendientes.

## 13. Etapa 4: Mirar y reordenar cartas dentro del mismo Castillo

### Soporte previo y reproducción

Mirar ya ofrecía reordenar al tope, enviar cartas al fondo y repartir entre ambos extremos. `resolver_reparto_mirado_castillo()` ya reordenaba en el mismo `deque`, conservaba el sufijo no observado y usaba `mover()` únicamente para cartas que iban realmente a Mano o Cementerio. Las decisiones eran privadas, no se barajaba salvo parámetro explícito y una salida real que vaciaba el Castillo mantenía la derrota inmediata. Esas propiedades se conservaron.

Se añadieron primero dos regresiones contra la continuación anterior. Ambas fallaron antes de la corrección: una elección aceptaba una carta que había salido y reingresado con la misma UID, zona y disposición; la otra aplicaba el orden antiguo y continuaba el programa aunque el prefijo había sido reordenado mientras esperaba. La API protegía el conjunto de UID, pero no la copia concreta ni la disposición observada. Durante la auditoría se añadió otra regresión antes de corregirla: si la segunda carta de un plan Mano+Cementerio adquiría `jugandose=True`, `mover()` rechazaba ese movimiento después de que el primero ya se había aplicado.

### Autorización, validación y continuación

Al iniciar Mirar Castillo, `GameState` emite un contexto privado a partir de las referencias físicas `CardInst` realmente observadas. El contexto liga el jugador, dueño del Castillo, UID e identidad de copia de cada carta mirada y la disposición completa `(UID, identidad_de_copia)` del Castillo de tope a fondo. La ruta de estado requiere esa capacidad para reordenar o repartir; conocer o enviar una UID no basta para autorizar la operación.

Al completar cada cadena de elección, se valida de nuevo la capacidad, las cartas y su copia, y se compara la disposición completa antes de cambiar una colección. Una salida/reentrada, una carta añadida o retirada, o un orden incompatible cierra la operación sin reemplazar objetivos, reconstruir desde una instantánea vieja, mover o ejecutar el programa exterior. La misma autorización pasa por las elecciones anidadas; no se repite Mirar ni la continuación. Los movimientos reales a Mano/Cementerio también revalidan `puede_interactuar()` para todas las cartas del paquete antes del primer movimiento; si una carta adquiere `jugandose=True`, se aborta el paquete completo. Esto conserva la prohibición común de `mover()` sin cambiar la regla existente de reordenar cartas que permanecen en el Castillo. Si el contexto sigue vigente, reordenar al tope/fondo conserva las mismas instancias, identidad, estado de copia y `deque`, sin notificar entradas/salidas ni consumir RNG. Mano/Cementerio siguen siendo movimientos reales y conservan la derrota inmediata.

### Consulta planteada durante la implementación y límites

Al cerrar originalmente la etapa 4 todavía no se había cambiado la política que Mirar aplicaba a una carta `jugandose=True` que permanece en el Castillo. La consulta posterior sobre el Talismán protegido en el tope quedó respondida en la sección 14; la aclaración de posiciones interiores consta en la sección 15. Ambas se implementaron y probaron según las secciones 16 y sus actualizaciones; no se presentan como verificación oficial independiente.

### Verificación

La suite de continuaciones añade regresiones de reentrada con la misma UID, cambio del orden durante la espera, reanudación anidada, protección adquirida durante un paquete de movimientos y Castillo de una carta. Antes de corregir, fallaron las dos reproducciones originales y la de paquete protegido. Después pasaron `tests/test_mirar_continuacion.py` (13 pruebas), `tests/test_mirar.py` (61 aserciones), `tests/test_mirar_trono.py` (4 pruebas), `tests/test_poner_en_castillo.py` (56 verificaciones), `tests/test_poner_en_castillo_selector.py` (37 pruebas) y `tests/test_poner_en_castillo_orden.py` (18 pruebas). La ejecución final de `python tests/run_all.py` pasó **65/65 suites en 76.5 s**, incluidas 640.000 operaciones de fuzz y 2.500 partidas completas.

Esta etapa no implementa costes ni conexiones del catálogo. No se declara cerrado `poner_en_castillo`, Mirar ni el motor respecto de todo el DAR.

## 14. Criterio recibido: Mirar con un Talismán protegido en el tope

### Fuente y estado

Respuesta del especialista transmitida por el usuario después de la revisión independiente de la etapa 4. Se registra como **criterio interpretativo recibido**, separado del texto literal del DAR y sin atribuirle verificación oficial independiente.

El especialista cita DAR 6.34–36 para la protección durante la jugada, Glosario Interactuar y DAR 6.31–33 para el cierre del Talismán. La omisión de cartas protegidas y la reconstrucción del tope disponible corresponden al procedimiento interpretativo recibido.

**Estado:** criterio recibido y resuelto para estos ejemplos. El código anterior permitía enviar T al fondo; la implementación y las pruebas correspondientes se registran en la sección 16. La cobertura ejecutada no es una verificación oficial independiente ni cierra el verbo.

### Caso y respuesta conservados

Castillo leído desde el tope hacia el fondo: `[T, A, B, C]`. T es un Talismán que se está jugando desde el Castillo y tiene `jugandose=True`. Un efecto genérico permite Mirar dos cartas y distribuirlas entre tope y fondo.

1. **T no forma parte de las cartas miradas ni elegibles para repartir.** Reubicarlo dentro de la misma zona también sería interactuar con él. Este efecto genérico no contiene una autorización textual expresa para afectar una carta que se está jugando.
2. **Mirar omite T y observa A y B.** La protección afecta a la carta individual y no clausura el Castillo como reserva de cartas disponibles.
3. **T conserva el tope físico.** Las cartas devueltas al tope disponible quedan inmediatamente debajo de T; no pueden colocarse por encima de él mediante esta reordenación.
4. **El cierre reglamentario de T es una operación distinta.** Al terminar su resolución, su destino ordinario es el Cementerio de su dueño. La protección no impide ese cierre. Esta corrección no redefine excepciones expresas ni otros contratos de resolución ya existentes.

Ejemplos del estado mientras T sigue en resolución:

| Decisión sobre A y B | Castillo resultante |
| --- | --- |
| Ambas al tope disponible, en orden B y A | `[T, B, A, C]` |
| A al tope disponible y B al fondo | `[T, A, C, B]` |
| Ambas al fondo, en orden A y B | `[T, C, A, B]` |

Después del cierre ordinario de T, este pasa al Cementerio y el resto conserva el orden elegido. Si retirar T vacía realmente el Castillo, sigue aplicando la comprobación existente de derrota inmediata.

### Requisitos derivados (implementados según secciones 16 y 17)

- Mirar selecciona las primeras N cartas interactuables, no las primeras N cartas físicas incluyendo T.
- No emite información de T como carta mirada ni ofrece su UID en elecciones de reparto u orden.
- La autorización de Mirar admite posiciones no contiguas y conserva referencias, identidad de copia, jugador, dueño y disposición completa.
- El orden y el reparto reconstruyen el Castillo alrededor de cartas protegidas según los criterios de las secciones 14 y 15, sin cambiar su copia ni simular cambios de zona.
- Se conservan validaciones de contexto obsoleto y movimientos reales a Mano/Cementerio; una carta que adquiere protección durante una elección no puede moverse.
- Las pruebas cubren el flujo real de Talismán en resolución y su cierre, además de fixtures con `jugandose=True`, Castillo con solo cartas protegidas, menos de N disponibles, Castillo rival y distintos repartos.

El ejemplo de esta sección sitúa T en el tope físico. La aclaración posterior sobre posiciones interiores está conservada en la sección 15. No trasladar automáticamente todas las cartas protegidas al tope ni inventar un anclaje universal de sus índices.

La respuesta inicial se registró antes de modificar el motor. La implementación actual se describe en la sección 16 y sigue pendiente de revisión independiente.

## 15. Aclaración recibida: carta protegida en una posición interior

### Fuente y principio

Respuesta posterior del especialista transmitida por el usuario. Se conserva como **criterio interpretativo recibido**, sin atribuirle verificación oficial independiente del DAR. Complementa el caso del prefijo protegido de la sección 14.

Según el criterio recibido, la protección impide seleccionar, mirar o manipular directamente T mediante una interacción ordinaria, cambiar sus atributos o zona y utilizarlo como coste o condición. **No congela geométricamente todo el Castillo ni exige mantener un índice numérico universal para T.** Las otras cartas pueden reordenarse, salir o entrar a su alrededor.

Reubicar T explícitamente al fondo sigue prohibido para un efecto genérico, aunque técnicamente el fondo y el tope sean posiciones dentro de la misma zona. Eso se distingue de una variación incidental de su índice cuando se mueven otras cartas legales. Las excepciones textuales expresas y el cierre reglamentario mantienen su contrato separado.

### Casos interiores expresamente resueltos

Estado inicial, leído de tope hacia fondo: `[A, T, B, C]`. T tiene `jugandose=True`. Mirar pide dos cartas interactuables y observa A y B; T no se observa ni se ofrece como candidata.

| Instrucción sobre A y B | Resultado mientras T se resuelve | Resultado después del cierre ordinario de T |
| --- | --- | --- |
| Ordenar B antes que A, ambas en el tope disponible | `[B, T, A, C]` | `[B, A, C]` |
| Poner A al fondo y devolver B al tope disponible | `[B, T, C, A]` | `[B, C, A]` |

**No se rechazan estos casos por la presencia interior de T.** No se concentra T con otras cartas protegidas en el tope. Aunque T conserve su índice en los dos ejemplos, esa coincidencia no establece una regla general de índice fijo.

### Implicaciones de implementación (aplicadas según secciones 16 y 17)

- El selector de Mirar omite las cartas protegidas y obtiene las primeras N interactuables en orden físico.
- La autorización puede abarcar cartas observadas no contiguas; debe conservar las validaciones de referencias, copias, jugador, dueño y disposición completa.
- El reordenamiento distingue cartas afectadas directamente y cartas protegidas no seleccionadas. Debe reproducir tanto los ejemplos del tope de la sección 14 como los dos ejemplos interiores de esta sección.
- No se cambian dueño, controlador, estado ni identidad de copia de T mediante esta acción; no se genera una salida o entrada de T.
- Los cambios incidentales del mazo no autorizan seleccionar T como recurso ni reubicarlo directamente por una instrucción genérica.
- La cobertura anterior probaba el orden simple B,A y el reparto con A al fondo/B al tope, pero no el camino de reparto con fondo vacío y B,A al tope. La sección 17 registra la regresión que encontró esa ausencia y su arreglo. La suite también cubre privacidad, ausencia de RNG en repartos que no solicitan barajar, continuación exterior única y el cierre real del Talismán.

Estos ejemplos no especifican por sí solos cada distribución posible con varias cartas protegidas y varios segmentos. Si un caso adicional admite reconstrucciones distintas que cumplen las restricciones recibidas, describirlo y consultar antes de inventar una prioridad. No volver a consultar los dos casos ya respondidos aquí.

**Estado:** los criterios del tope y los ejemplos interiores están implementados y documentados en las secciones 16 y 17; requieren revisión independiente. El ejemplo de fondo vacío quedó sin cobertura hasta la regresión de la sección 17. Este registro no atribuye los criterios al DAR literal ni declara cerrado el verbo.

## 16. Implementación de Mirar con cartas protegidas en el Castillo

### Ajuste de `barajar_resto`

El usuario confirmó que, ante cartas `jugandose=True` en el Castillo, `barajar_resto` debe barajar solo las cartas interactuables y conservar las protegidas en los huecos que ocupan en el Castillo superviviente al comenzar la mezcla. Esta es una interpretación recibida del especialista transmitida por el usuario; no se presenta como verificación oficial independiente del DAR. No cambia el barajado general ni otras rutas de `barajar_castillo`.

`GameState.barajar_castillo(..., solo_interactuables=True)` implementa el modo acotado y lo usa únicamente el cierre de reparto de Mirar con `barajar_resto`. Forma una lista de posiciones interactuables, aplica el RNG compartido a esas cartas y las escribe de vuelta en los mismos índices. Conserva el `deque`, referencias, identidad de copia, estados y log de barajado existente. El modo ordinario sigue mezclando el Castillo completo. Si el efecto deja el Castillo vacío, la derrota existente evita tanto el barajado como pasos exteriores.

### Reproducción y verificación

La regresión nueva empezó roja contra el código vigente: un Castillo superviviente `[A,T,C]` entregaba `[A,T,C]` al RNG, por lo que la mezcla podía desplazar T. Tras el cambio, el RNG recibe solo `[A,C]`; T conserva su índice en el Castillo superviviente y continúa `jugandose=True`. Se añadió además una prueba por la API real de Buscar/Jugar Talismán que verifica la mezcla de Mirar antes del cierre y el barajado posterior propio de Buscar, cada uno una vez.

Después de la corrección, `tests/test_mirar_continuacion.py` pasó 23/23, `tests/test_buscar_jugar_talismanes.py` 39/39 y `python tests/run_all.py` 65/65 suites en 66.9 s (640.000 operaciones de fuzz y 2.500 partidas). Las suites de Mirar y las tres etapas previas de `poner_en_castillo` también pasaron; los resultados detallados están en `Documentacion/estado_verbos.md`. Las secciones 14 y 15 conservan por separado los criterios de tope y de posición interior, y esta sección registra su implementación; no se declara cerrado `poner_en_castillo`, Mirar ni el motor completo.

## 17. Corrección de Mirar → reparto con fondo vacío

### Reproducción roja y causa

La nueva regresión se ejecutó primero por la API normal: `aplicar_programa()` inició `mirar(n=2, de="propio", reparto_tope_fondo=True)` seguido de un efecto exterior; luego `Game.aplicar(Action.elegir_cartas(()))` confirmó cero al fondo y dos acciones `Action.elegir_orden()` eligieron B,A al tope. Con `[A,T,B,C]` y T `jugandose=True`, el código anterior terminó `[B,A,T,C]`, aunque la decisión acordada requiere `[B,T,A,C]`. La prueba falló antes del cambio en la aserción de disposición física.

La causa estaba en `GameState.resolver_reparto_mirado_castillo()`: quitaba todas las cartas miradas y reconstruía `prefijo_protegido + cartas_tope + sufijo + cartas_fondo`. El grupo completo al tope saltaba una protección interior. El orden simple ya usaba posiciones físicas capturadas, y el reparto mixto A al fondo/B al tope también daba el resultado acordado; los tests anteriores no pasaban el caso de fondo vacío por la ruta de reparto, por lo que no detectaban la divergencia.

### Reconstrucción corregida

La reconstrucción común ahora asigna el orden del tope a las primeras posiciones capturadas de `contexto.posiciones_miradas`, conserva en su orden relativo las cartas no miradas y añade al final las cartas elegidas para el fondo. Las cartas elegidas para Mano o Cementerio también dejan sus posiciones miradas, después de completar las validaciones y movimientos vigentes. Se conserva el mismo `deque` y las referencias/identidades de copia; no se simulan movimientos para el reordenamiento. Esta política satisface los cinco ejemplos explícitos de las secciones 14 y 15, sin fijar un índice universal para T ni concentrar protecciones en el tope.

### Contrato, privacidad y verificación

Las regresiones por Castillo propio y rival confirman que T no se registra como mirada ni candidata; el orden B,A produce `[B,T,A,C]`. Conservan instancia del `deque`, identidad y atributos de T, no generan eventos de movimiento ni barajado y no consumen RNG. La elección de fondo y las dos elecciones de orden mantienen suspendido el programa exterior; al completar la cadena, el efecto posterior se ejecuta una vez. La prueba rival verifica además que los eventos de mirada y UID/nombres privados no aparecen en vistas del dueño rival ni públicas. Las pruebas existentes de contexto obsoleto y protecciones adquiridas durante la espera siguen vigentes.

El arreglo implementa un criterio interpretativo transmitido por el usuario y conservado en la sección 15; no lo atribuye al texto literal del DAR ni a una verificación oficial independiente. Después del cambio pasaron `tests/test_mirar.py` (61 aserciones), `tests/test_mirar_continuacion.py` (25/25), `tests/test_mirar_trono.py` (4/4), `tests/test_luego_buscar.py` (20/20), `tests/test_buscar_jugar_talismanes.py` (39/39), las tres suites de `poner_en_castillo` (56/56, 37/37 y 18/18) y `tests/test_costes.py` (194 aserciones). `python tests/run_all.py` pasó 65/65 suites en 78.6 s, con 640.000 operaciones de fuzz y 2.500 partidas. No se amplía el catálogo ni se declara cerrado `poner_en_castillo`.

## 18. Etapa 5: `poner_en_castillo` como coste de habilidad activada

### Base reglamentaria y contrato

El DAR local, en 7.1 y 7.3, exige que el coste se pague completo antes del efecto posterior. El Glosario «Coste» incluye cartas en juego entre los recursos posibles. El texto consultado no define expresamente `poner_en_castillo` como coste ni fija los orígenes u orden para pagarlo. El siguiente alcance es el **contrato de implementación solicitado por el usuario**, no una interpretación normativa oficial independiente:

- La forma canónica es `Coste(accion="poner_en_castillo", n=N, posicion="tope"|"fondo")`; la posición es obligatoria y no se interpreta como Barajar.
- El origen por defecto comprende las cinco zonas en juego y cartas controladas por el pagador. `zona` solo restringe ese grupo. No se habilitan Mano, Castillo, Cementerio ni Destierro.
- La elegibilidad exige cantidad válida, filtro, presencia y coherencia física, interacción permitida y movimiento realizable. `jugandose=True` y las protecciones que bloquean el movimiento no son recursos pagables.
- Las cartas van al Castillo de su dueño. Las Armas acompañan a su portador conforme al plan posicional compartido; un portador y un Arma arrastrada no se cuentan como dos recursos. Un Oro físico que se cobra en el mismo paquete tampoco puede contarse como carta.
- La consulta comprueba existencia de un paquete completo sin seleccionar UID, ordenar, cobrar, abrir elecciones, escribir eventos o consumir RNG. El pago síncrono valida selección exacta con UID enteras estrictas y sin duplicados; solo autoselecciona si existe un único conjunto completo. Con alternativas exige `Coste.seleccion` y rechaza sin sustitución.
- `n=0` no ordena, mueve ni consume RNG; una selección no vacía invalida el paquete antes del cobro. Oro independiente conserva su pago.

### Plan, compromiso y continuaciones

El coste reutiliza el plan conjunto, las decisiones privadas y las precedencias ya usadas por el efecto. El paquete completo de cartas y Oro se valida antes del cobro. Si el plan todavía espera el orden, no se cobra ni compromete la habilidad; al confirmar se revalidan recursos, copias, zona, control, filtro y vínculos de Armas. Luego se compromete el uso, cobra Oro y mueve el lote antes de despachar sus salidas. Si hay elecciones de salida, estas y sus continuaciones concluyen antes del efecto posterior, que solo se ejecuta una vez. Aborto, error o derrota sobrevenidos detienen el efecto exterior sin revertir recursos legítimamente pagados. Una copia nueva no hereda las marcas de la copia que pagó.

La implementación se integra en `Game.aplicar(Action.habilidad(...))` mediante el resultado estructurado del coste y el callback previo al movimiento del plan común. No ejecuta dos veces el pago para validarlo, no usa un buzón compartido y no amplía la pila general de respuestas ni el selector interactivo de costes. No se conectaron cartas ni se modificó `completo_carta`. D30 registra por separado la decisión técnica y el alcance autorizado por el usuario; D28 conserva su contrato específico de Subir desde Cementerio y no se modifica.

### Corrección: fuente que cambia mientras espera orden (2026-10-03)

La regresión por la API normal `Game.aplicar(Action.habilidad(...))` confirmó que el plan revalidaba los recursos, pero el callback de compromiso seguía cerrando sobre la instancia mutable sin verificar que la solicitud original continuara autorizada. Con el Tótem fuera de juego o reingresado como copia nueva, al completar el orden se cobraba y movía el lote; la marca podía terminar en la copia nueva o en la instancia aún en Cementerio. Las pruebas rojas de ambos recorridos fallaron antes del cambio: los Aliados del coste sí llegaban al Castillo. Una prueba adicional falló al detectar que el Oro físico fuente se movía antes del callback y recibía la marca en la copia nueva.

Desde la solicitud se conserva la referencia exacta a la fuente y cualquier token de copia ya existente. Si una activación Poner no tiene token, la validación del paquete concreto no materializa identidad: esta solo se crea/captura tras validar cartas y Oro, antes de abrir elecciones de Oro virtual u orden. Así, un rechazo previo no altera la fuente. La referencia y el token validado viajan juntos por elecciones encadenadas. Antes del compromiso, cada reanudación y el punto de pago vuelven a comprobar presencia física y coherencia de zona, zona de juego, controlador original, que el jugador siga activo/autorizado, declaración de habilidad aún disponible, límite de uso y restricciones de `puede_activar_habilidad()`. Si cualquiera cambió, se consume/cierra la solicitud pendiente y no hay cobro, movimiento de cartas del coste, efecto ni marca de uso. El evento/rechazo asociado a una acción de elección ya abierta puede quedar registrado conforme al contrato de elecciones; no se registra un pago ni `habilidad_activada`.

El contexto original deja de restringir la fuente después del compromiso. Así, una fuente legalmente seleccionada puede ir al Castillo como recurso o a Oro Pagado como Oro físico; sus cambios de copia y las salidas suspendidas posteriores no reciben validaciones ni marcas tardías destinadas a la copia anterior. El compromiso ocurre antes del cobro físico y del primer movimiento del lote que puede producir reentrada. Se preservan las salidas y sus continuaciones, sin repetir el coste o el efecto.

La suite específica `tests/test_coste_poner_en_castillo.py` pasó 38/38 e incluye fuente ausente, cambio de copia, control/autorización y restricciones cambiadas, límite consumido, crédito seguido de orden, fuentes pagadas como carta u Oro y `n=0` con Oro. También pasaron `tests/test_costes.py` (194 aserciones), `tests/test_coste_subir.py` (41/41), `tests/test_limite_activacion.py` (54 aserciones), `tests/test_generar_oro_seleccion.py` (13/13), `tests/test_poner_en_castillo_orden.py` (18/18), `tests/test_poner_en_castillo_selector.py` (37/37), `tests/test_poner_en_castillo.py` (56/56), `tests/test_elecciones.py` (53 aserciones) y `tests/test_continuas.py` (39 aserciones). `python -m py_compile` terminó correctamente para los módulos y pruebas modificados. `python tests/run_all.py` pasó 66/66 suites en 66.1 s, incluidas 640.000 operaciones de fuzz y 2.500 partidas de regresión.

### Reproducción y verificación

La primera ejecución de la suite específica se hizo con la capacidad todavía ausente y produjo 19 fallos de interfaz/soporte; esto se registra como trabajo nuevo pendiente, no como defecto preexistente. Después del cambio, `tests/test_coste_poner_en_castillo.py` pasó **26/26**. Pasaron también `tests/test_costes.py` (**194 aserciones**), `tests/test_coste_subir.py` (**41/41**), `tests/test_poner_en_castillo.py` (**56/56**), `tests/test_poner_en_castillo_selector.py` (**37/37**), `tests/test_poner_en_castillo_orden.py` (**18/18**), `tests/test_limite_activacion.py` (**54 aserciones**) y `tests/test_elecciones.py` (**53 aserciones**). `python -m py_compile` terminó correctamente para los módulos modificados y la suite nueva. `python tests/run_all.py` pasó **66/66 suites en 66.6 s**, con 640.000 operaciones de fuzz y 2.500 partidas de regresión.

Esta verificación cubre los casos documentados, no todos los textos ni todos los costes posibles del DAR. La etapa 5 queda pendiente de revisión independiente y `poner_en_castillo` sigue abierto; los criterios de Mirar de las secciones 14–17 continúan registrados como criterios interpretativos recibidos.

### Corrección de Oro físico protegido durante la elección de orden (2026-10-03)

La regresión se añadió primero y se ejecutó por `Game.aplicar(Action.habilidad(...))` seguido de las acciones normales `Action.elegir_orden()`. Con un crédito virtual y un Oro físico para un coste de dos Oros, al marcar el Oro físico `jugandose=True` durante la espera, la versión anterior llegó a `GameState.mover()` y lanzó `ErrorDeInvariante`: el flujo había comprometido la habilidad y consumido el crédito antes de descubrir que el Oro físico no podía moverse. No se trata de un fallo posterior a un pago completo; el Oro ya era inválido antes del primer débito.

La elegibilidad común del Oro físico ahora exige presencia única y coherente en la Reserva del pagador, zona declarada, control del pagador, tipo Oro e interacción ordinaria por `puede_interactuar()`. La consulta pura, los planes de pago, la espera de asignación virtual y `Game._pagar_coste()` comparten esa comprobación. Antes del compromiso, la continuación vuelve a validar todas las UID físicas concretas y sus identidades de copia, y la ruta de cobro repite la validación completa antes de consumir créditos. No se elige un sustituto si un Oro fijado pierde legalidad. El componente físico se deja vacío cuando el Oro virtual compatible paga íntegramente el importe, por lo que un Oro protegido que no participa no bloquea el paquete. La fuente Oro que se paga sigue comprometiéndose antes de moverse, una vez validado el conjunto.

Las regresiones cubren el crédito virtual más Oro físico protegido durante el orden, Oro físico protegido antes y durante la espera, un Oro posterior inválido sin pago parcial, ausencia de sustitución aunque exista otro Oro legal, pago íntegramente virtual con Oro protegido ajeno, consultas puras, pago directo, incoherencia de zona/control/tipo/presencia, `n=0` con Oro independiente y la fuente utilizada como Oro físico.

Antes del cambio, `python -m pytest tests/test_coste_poner_en_castillo.py -k 'oro_fisico_protegido_durante_orden' -q` falló en la traza de `GameState.mover()` al intentar mover el Oro protegido después del débito virtual. Después, la suite específica pasó 47 pruebas con 26 subcasos; `tests/test_costes.py` pasó 194 aserciones; `tests/test_coste_subir.py` pasó 41 pruebas y 23 subcasos; las suites de Generar Oro y juego/Buscar/Jugar pasaron; `python tests/run_all.py` pasó **66/66 suites en 72.1 s**, incluidas 640.000 operaciones de fuzz y 2.500 partidas completas. La etapa 5 no se cierra y el verbo sigue pendiente de revisión independiente.

## 19. Corrección del doble conteo de Oro físico en costes mixtos

### Regresión y causa

Se reprodujo por consulta y API real una habilidad que paga un Oro y pone un Oro en el fondo del Castillo. La Reserva era `[P protegida con jugandose=True, G legal]`, y `Coste.seleccion=(G.uid,)`. Antes de la corrección, la consulta decía pagable y `Game.aplicar(Action.habilidad(...))` aceptaba la habilidad: G se movía a Oro Pagado y después al Castillo. En la auditoría equivalente de Subir, la consulta también consideraba pagable el mismo recurso compartido. Se inicializaron las identidades de copia de las cartas del fixture antes de activar para que el resultado no dependiera de una identidad todavía no asignada.

La causa en Poner era que el selector común ignoraba P por `puede_interactuar()` y preparaba G como Oro físico, pero `_candidatas_poner_en_castillo_coste()` excluía el prefijo bruto `reserva_oro[:oro_fisico]`, es decir, P. Subir repetía el patrón y además revalidaba Oro desde un prefijo de Reserva. Por ello, G quedaba disponible de nuevo para pagar la acción.

### Contrato corregido

`_PlanPagoOro` agrupa el plan virtual con las instancias físicas concretas seleccionadas por `_seleccionar_oro_fisico_para_pago()`. Poner y Subir excluyen de sus candidatas exactamente esas UID, conservan UID e identidades de copia en planes pendientes, y vuelven a validar esas mismas cartas antes del cobro. `Game._pagar_coste()` recibe el paquete exacto para debitar; un Oro fijado que pierde legalidad no se sustituye silenciosamente. El mecanismo cubre consulta, preparación, selección de acciones legales de Subir, revalidación y pago.

Oro virtual compatible conserva prioridad. Si cubre íntegramente el importe, el conjunto físico participante es vacío; por tanto, un Oro físico legal puede seguir siendo carta de Poner/Subir, y un Oro protegido que no participa no bloquea el pago. En pagos parcialmente virtuales se excluye solo el recurso físico restante. No se añadió una elección estratégica de Oro físico ni se alteraron reglas de filtro, zona, Cementerio o movimiento.

### Evidencia y verificación

Antes del arreglo fallaron estas expectativas: consulta Poner devolvió `True`, la activación Poner no lanzó `GameError`, y consulta Subir devolvió `True`. Después pasaron `tests/test_coste_poner_en_castillo.py` (50/50), `tests/test_coste_subir.py` (43/43), `tests/test_costes.py` (194 aserciones), Oro virtual (69/69), activaciones/Subir (68 pruebas más 54 aserciones de límite) y Buscar/Jugar/continuaciones (142/142). `python tests/run_all.py` terminó con **66/66 suites en 75.0 s**, 640.000 operaciones de fuzz y 2.500 partidas completas.

La decisión es técnica y no cambia el texto literal del DAR ni D28. El contrato de Poner como coste y el verbo completo permanecen abiertos a revisión independiente; no se conectaron cartas ni se cambió `completo_carta`.

## 20. Auditoría final del verbo genérico (2026-10-03)

La matriz de [`auditoria_final_poner_en_castillo.md`](auditoria_final_poner_en_castillo.md) recorrió los 72 escenarios solicitados mediante efectos, acciones y elecciones normales. Cada fila conserva el fundamento aplicable (contrato técnico, texto literal del DAR o criterio interpretativo recibido), prueba/reproducción, resultado observado y verificación posterior. Cierre: 72 PASS; cero pendientes, en revisión, fallidos, bloqueados o fuera de alcance; ningún defecto abierto.

### Mutación de identidad en rechazo inicial

La auditoría amplió las instantáneas para capturar identidad de copia y usos, además de estado, recursos, log, elecciones y RNG. Una regresión por `Game.aplicar(Action.habilidad(...))` descubrió que un coste Poner con selección concreta inválida materializaba perezosamente identidad de copia en la fuente, pese a no cobrar, elegir ni mover. La prueba falló antes del arreglo. La ruta ahora conserva la referencia exacta desde la solicitud y no crea un token ausente durante la validación fallida. Una vez que el paquete completo de cartas y Oro pasa, captura la identidad antes de abrir decisiones y la conserva a través de continuaciones. El rechazo previo queda sin mutaciones en la fuente; una copia que luego cambie de zona tampoco puede satisfacer una solicitud antigua.

### Verificación final y conclusión

Después del arreglo pasaron `tests/test_poner_en_castillo.py` (57 verificaciones), `tests/test_poner_en_castillo_selector.py` (40), `tests/test_poner_en_castillo_orden.py` (18), Mirar (`test_mirar.py`: 61 aserciones; `test_mirar_continuacion.py`: 25; `test_mirar_trono.py`: 4; `auditoria_mirar_cartas.py`: 10), Buscar/Jugar Talismán (39), coste Poner (52), coste Subir (43), `tests/test_costes.py` (194 aserciones), selector/auditoría Subir (25 y 43), Oro virtual (26, 13 y 16), límite de activación (54 aserciones), elecciones (53) y continuaciones (39). `python tests/run_all.py` terminó en **66/66 suites en 72.0 s**, con 640.000 operaciones de fuzz y 2.500 partidas de regresión.

El verbo genérico se considera cerrado **bajo el contrato auditado del proyecto**. El DAR consultado fija costes completos y su precedencia al efecto, pero no define expresamente `poner_en_castillo` como coste de activación ni determina todos los criterios interpretativos de Mirar. Esa distinción permanece explícita; no se atribuye el contrato del usuario al texto literal ni a una verificación oficial independiente. El cierre no conecta cartas, no cambia `CardDb` ni `completo_carta` y no certifica cumplimiento universal del motor con todo el DAR.

## Corrección posterior: identidades perezosas en paquetes de coste (2026-10-03)

La revisión reabrió las filas 54, 55, 56, 61, 62 y 71. Sin inicializar la fuente manualmente, la API normal rechazó los costes de una fuente Oro perezosa porque el plan había guardado `None` y la activación luego asignó token a esa misma fuente. La reproducción roja incluyó `n=0`, una carta, un lote ordenado y un paquete mixto de Oro virtual/físico. Otra regresión mostró que un Oro no fuente del paquete tampoco tenía token materializado al abrir el orden.

Después de la preparación pura y solo tras aceptar todo el paquete, la activación captura identidades de la fuente y de los objetivos/Oros físicos fijados, actualiza las expectativas del plan y conserva referencias/tokens de los objetivos durante la elección de créditos. La reanudación comprueba que siguen siendo las mismas copias; el pago con orden hace lo mismo para cada recurso. La consulta y los rechazos previos no materializan tokens. Pasaron Poner-coste (61/61), Subir-coste (43/43), `tests/test_costes.py` (194 aserciones), Oro virtual (26/13/16), límite (54 aserciones), elecciones (53), continuas (39), selector/auditoría Subir (25/43) y movimiento/selector/orden Poner (57/40/18); `python tests/run_all.py` pasó 66/66 suites en 72.8 s, 640.000 operaciones de fuzz y 2.500 partidas. La matriz completa se releyó: 72 PASS y ningún defecto abierto. Esto es un detalle técnico, no una regla DAR, y no modifica cómo una transición real de zona renueva copia.

La regresión demuestra el fallo únicamente en la configuración reproducida con identidad perezosa mediante la API del motor; no establece su frecuencia o aparición en partidas normales.
