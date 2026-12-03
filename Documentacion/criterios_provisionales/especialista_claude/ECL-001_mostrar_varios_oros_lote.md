# ECL-001 — Mostrar y varias entradas en Oro Pagado: lote o carta a carta, y continua nueva
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no ruling oficial.
Consulta origen: BR-11/Q1 y BR-11/Q3 (`Documentacion/criterios_provisionales/blindaje_trazabilidad/br11_mostrar_oro_pagado.md`, «Preguntas pendientes», líneas 89-97; caso sintético, líneas 204)

## Pregunta

**Q1.** Un efecto muestra varias cartas y **después** ordena poner varias (p. ej. todos los Oros mostrados) en Oro Pagado. ¿Esas entradas forman un lote (todas se mueven antes de declarar o resolver ETB, como CP-020) o se mueven y resuelven ETB carta por carta? Se responde por separado para tres redacciones:
- (a) «Muestra N cartas… Pon los Oros mostrados en tu Oro Pagado».
- (b) «Por cada Oro mostrado, ponlo en tu Oro Pagado».
- (c) Dos instrucciones independientes: «Pon un Oro… Luego pon otro…».

También se indica dónde quedan los ETB respecto del barajado y del cierre del contenedor de Mostrar, y si eso es coherente con CP-037.

**Q3.** Si el Oro A introduce al entrar una continua que impide entradas posteriores, ¿entra el Oro B del mismo conjunto en (a), (b) y (c)?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

DAR local (`docs/dar/secciones/`):
- `08_glosario.md:361-370` Mostrar · `:339-348` Luego · `:289-310` Hasta (incluye ejemplos de Mostrar con «ponlas» y «pone todas esas cartas») · `:36-49` Barajar · `:99-102` Copia (características para disparar entrada) · `:222-232` Efecto · `:445-459` Respuesta · `:467-474` Restricción · `:485-491` Resolver · `:572-602` Anexo 2: secuencias de habilidades y de cartas jugadas (Bifrost / Rugido Intimidador / Seiryu) · `:179-182` y `:630-651` usos de «por cada» y «en medida de lo posible».
- `07_habilidades.md:30-36` 7.2 continuas · `:45-65` 7.3 · `:66-77` 7.4 simultáneas.
- `06_jugar_cartas.md:28-39` Paso E, cartas siendo jugadas.
- `02_zonas.md:11` (Castillo vacío: derrota) y `:18-21` (Oro Pagado: zona dentro del juego, pública).
- El DAR local **no tiene** entrada de glosario «Poner» ni «Oro Pagado». Lo comprobé con Grep sobre los encabezados del glosario. Solo existen la definición de zona (`02_zonas.md:18-21`) y usos sueltos del verbo.

Criterios y antecedentes del proyecto:
- `antecedentes_especialista_A/inventario.md:205-227` (CP-020, CP-021) y `:229-239` (CP-022).
- `CP-020_entradas_por_lote/caso_buscar_dos_oros.md` (completo) y `justificacion_especialista_C_buscar_dos_oros_entrada_por_lote.md` (completo).
- `CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md` (completo); `justificacion_especialista_tenshi_z_destinos_y_etb.md`; `blindaje_trazabilidad/respuesta_especialista_tenshi_z.md`.
- `blindaje_trazabilidad/br11_mostrar_oro_pagado.md` (completo, en especial `:12-16`, `:89-97`, `:103-139`, `:176-205`).
- `Documentacion/02_decisiones.md` D31 (`:702-708`); `criterios_provisionales/README.md:15`, `:95-96`.

Catálogo (`myl_vigilantes.sqlite`, tabla `cartas`, 302 filas, solo lectura). Recorrí todas las habilidades con «muestr/mostr», con «oro pagado» y con restricciones de poner o entrar. Textos relevantes:
- **#279 Activar Tenshi Z** (Talismán): «Muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem. Pon el Oro en tu Oro Pagado, la otra carta en tu mano y Baraja el resto.» Es el único Mostrar→Oro Pagado del catálogo, y lleva **un solo** Oro.
- **#284 Estrella de Kirin** (Oro): «…hasta mostrar un Oro y un Arma o Tótem y ponlos en tu mano.» Plural tras Mostrar, pero a Mano.
- **#053 Noé**, **#103 Ascenso de Enoc**, **#221 Was**, **#234 Alicia en Wonderland**, **#281 Diadema Celestial**, **#277/#293 Acabar la esperanza**: «muestra … hasta mostrar dos … y ponlos/ponlas en tu mano». Plural tras Mostrar, a Mano.
- **#301 Escritura Sagrada** (Oro): «…mostrando las primeras dos cartas de tu Castillo… Si muestras Oros, puedes ponerlos en el fondo de tu Castillo.» Varios Oros mostrados, pero al fondo del Castillo.
- **#203 Arco del Triunfo** (Tótem): «…hasta mostrar un Aliado o Tótem de coste 2. Ponlo en juego o en tu mano y Baraja el resto.» Mostrar → en juego, unitario.
- **#165 Falso Profeta** (Talismán): «Muestra la primera carta… Puedes repetir este efecto…, hasta un máximo de tres veces.» Repetición secuencial de Mostrar unitario.
- **#170 Daga del Bandido**: «cada jugador Bota tres cartas. Si se Botaron Oros, pon uno de ellos en tu Oro Pagado.» Botar, no Mostrar, y un solo Oro.
- **#025 Trono del Cielo** (Oro, ETB «mira tres cartas del tope de tu Castillo, pon una de ahí en tu mano, otra en el fondo de tu Castillo y ordena el resto»): el ETB del caso Q2.
- Cartas que reaccionan a entradas plurales de Oro: **#265 Incensario Seráfico** («Cuando tu oponente ponga Oros en juego, si ha puesto más de un Oro en juego este turno…»), **#179 Wyrm de la Plaga** («Cuando un Oro entre en juego bajo tu control…»), **#120 Raguel** (Aliado: «Los jugadores solo pueden poner un Oro en juego en su turno…»).
- **Ninguna carta del catálogo local tiene las redacciones (a), (b) o (c) con varios Oros a Oro Pagado.** Tampoco hay ningún Oro cuya continua impida entradas posteriores: el veto de Q3 sigue siendo sintético. La continua real más cercana es #120 Raguel, que es Aliado y restricción preexistente, no compañera de lote. En la fe de erratas (`Especialista/fe_de_erratas_extracted.txt`) no hay nada pertinente: solo aparecen búsquedas de un Oro de otras expansiones.

Código (solo lectura y una reproducción en memoria, sin escribir archivos): `myl/engine/efectos.py:2600-2660` y `:2860-2890` (Buscar→Oro Pagado).

## DAR literal (citas breves)

1. **Mostrar** (`08_glosario.md:362-365`): «Las cartas se muestran una a una, por lo que las habilidades que requieran Mostrar una determinada cantidad de cartas, se resuelven en medida de lo posible». Y en `:369-370`: «después de resolver el efecto que te permitía mostrar las cartas debes barajar tu Castillo». El «una a una» se predica **de mostrar**, no de la instrucción posterior de poner.
2. **Hasta** (`08_glosario.md:299-302`): el ejemplo oficial «Muestra cartas … hasta mostrar tres cartas de distinto tipo y ponlas en tu mano» usa un plural posterior que actúa sobre el conjunto mostrado. En `:307-308` está «muestra cartas … hasta mostrar un Tótem y pone todas esas cartas en su Destierro». El DAR no dice si ese movimiento es simultáneo o secuencial.
3. **Luego** (`08_glosario.md:340-343`): «se debe resolver lo que está antes del luego para hacer lo segundo, si no se puede resolver en su totalidad tampoco se podrá realizar lo que dice después del luego». Y en `:347-348`: no se puede responder a lo que ocurre después de un Luego.
4. **Continuas** (7.2, `07_habilidades.md:33-36`): «comienzan a funcionar desde que la carta entra en juego, incluso antes de que se disparen las habilidades de entrada de esa carta u otras».
5. **Simultáneas** (7.4, `07_habilidades.md:67-71`): si muchas habilidades se disparan al mismo tiempo, el jugador activo declara todas las suyas y las usa en el orden que quiera; luego el oponente. En `:72-75`, entre continuas que se contradicen prevalece la negativa.
6. **Secuencia de cartas jugadas** (`08_glosario.md:591-599`): Rugido Intimidador juega a Seiryu, «luego se intentan Desterrar cartas … por la segunda parte del efecto … y cuando se haya resuelto completamente el Talismán se termina de resolver Bifrost … Finalmente, se dispara la habilidad de Seiryu por haber entrado en juego». El texto contiene un «luego» entre la entrada y la parte siguiente, y aun así el disparo de entrada va al final.
7. **Respuesta** (`08_glosario.md:455-457`): la respuesta a un evento ya ocurrido «debe jugar directamente cuando se haya terminado de resolver el efecto o carta que tenía ese evento». Es un patrón paralelo, no una regla sobre ETB.
8. **Paso E** (`06_jugar_cartas.md:31-33`): el Talismán «resuelve su efecto y es puesto en el Cementerio».
9. **Copia** (`08_glosario.md:99-101`): para disparar habilidades de entrada se usan las características de la zona de origen.
10. **Castillo** (`02_zonas.md:11`): sin cartas en el Castillo, pierdes. **Oro Pagado** (`02_zonas.md:21`): zona dentro del juego.
11. **«Por cada»** solo aparece en el DAR local como multiplicador de cantidad (`08_glosario.md:179-182`). No hay definición de «por cada» como iteración con estados intermedios.
12. **No hay texto literal** que declare atómica o secuencial una instrucción plural de poner varias cartas, ni una entrada de glosario «Poner».

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

| Criterio | Contenido | ¿Se respeta? |
| --- | --- | --- |
| CP-020 (A, retrospectivo; inventario `:205-215`) | Una entrada múltiple mueve el lote permitido antes de los ETB; no se impone secuencia por orden de selección. | Sí. Se aplica a (a) y (b). |
| CP-021 (A; `:217-227`) | Se valida contra el estado previo; la continua nueva no bloquea a compañeras del lote y sí afecta entradas posteriores. No es lo mismo que un veto preexistente. | Sí. (a) y (b): B entra. (c): no hay lote. |
| Caso Buscar dos Oros (C), adoptado | «Busca dos… ponlos» es un lote. Dos instrucciones separadas, o con «Luego», son secuenciales: la continua de A puede bloquear B. Contrato de C: movimientos separados solo con «Luego», «una a una», una regla específica o una aclaración oficial. | Sí. Se aplica por analogía estructural a Mostrar: el conjunto se determina y luego se pone. |
| CP-037 (A, Tenshi Z) | Ambos destinos, barajado y cierre del Talismán preceden la declaración y resolución de los ETB capturados. Alcance limitado al perfil mixto. | Sí. El momento de los ETB que propongo para (a), (b) y (c) coincide con CP-037. **Pero aplicarlo fuera del perfil mixto es una extensión** que el director o el usuario deben adoptar. No la declaro vigente. |
| D31 | Declarar las obligatorias y un subconjunto de opcionales, y luego ordenar. Lote primero, ETB después. | Sí. |
| CP-022 | El ETB capturado sobrevive a la salida de su fuente. | Sin conflicto. |

**Posible incoherencia detectada (no contradice un CP, pero hay que elevarla).** En la ruta Buscar→Oro Pagado (CP-020/BR-10) el motor procesa los ETB del lote **antes** del barajado de la búsqueda. El código está en `efectos.py:2630-2660`, donde se llama `_registrar_y_disparar_etb_lote` y se suspende, y en `:2886-2887`, donde el barajado viene después. Lo reproduje en memoria: Buscar #025 hacia Oro Pagado abre la elección Mirar de Trono del Cielo sin ningún evento `barajar_castillo` previo. Es la misma paradoja que A señaló para Mostrar en CP-037: Trono ordena el tope y después Buscar baraja. Ni CP-020 ni la respuesta de C fijan la posición del barajado, así que no hay un criterio contradicho. Aun así, Buscar y Mostrar quedan tratados de forma distinta sin fundamento textual. No lo corrijo aquí: lo dejo como pregunta para el usuario.

## Interpretación y razonamiento

### 1. Dos ejes que conviene separar

La pregunta mezcla dos cuestiones independientes:

- **Eje E (simultaneidad de las entradas):** ¿A y B entran en el mismo instante (lote) o A entra y después B? Este eje decide CP-020 y CP-021: si B se valida antes o después de que exista la continua de A, cuántos eventos de entrada ven los observadores y si se emite CP-020.
- **Eje T (momento de los ETB):** ¿los disparos de entrada se declaran y resuelven al terminar cada movimiento o al cerrar el efecto contenedor? CP-037 ya respondió esto para el perfil de Tenshi Z, basándose en el precedente literal de Bifrost/Seiryu.

El precedente de Bifrost (`08_glosario.md:591-599`) incluye un «luego» entre la entrada de Seiryu y la parte siguiente, y aun así su disparo se procesa «finalmente». Por eso el eje T no depende del eje E. Ni la secuencialidad ni el «Luego» adelantan los ETB. Consecuencia práctica: con ETB diferidos al cierre, **B ya está en Oro Pagado cuando se resuelve el ETB de A en las tres redacciones**, siempre que B haya llegado a entrar. La diferencia observable entre lote y secuencia queda reducida a cuatro cosas: (i) continuas de A frente a la entrada de B (Q3); (ii) observadores de entrada «por lote» o «por carta» (p. ej. #265); (iii) emisión de CP-020/CP-021; (iv) consecuencias de «Luego» cuando la primera parte no se completa.

### 2. Eje E por redacción

**(a) «Muestra N cartas… Pon los Oros mostrados en tu Oro Pagado».** La revelación es una a una por mandato literal (`:363`). Termina y fija el conjunto S de Oros mostrados. Después hay **una sola** instrucción con objeto plural sobre S. El «una a una» del DAR está ligado al verbo Mostrar, igual que a Robar (`:479`), Botar (`:55`) y Mirar (`:354`). Ninguna regla lo extiende a poner. Es la misma estructura que C analizó para «Busca dos Oros… ponlos», que se adoptó como lote. Los ejemplos oficiales del glosario (`:299-302`, `:307-308`) también tratan el plural posterior como una operación sobre el conjunto mostrado. Además, CP-020 (A) ya dice que no se impone secuencia por orden de selección. Por tanto, (a) es un lote CP-020. Que el conjunto proceda de una revelación secuencial no lo convierte en secuencial: la secuencia afecta a cómo se **obtiene** S, no a cómo se **pone**. C hizo la misma distinción para Buscar (desde Mano las cartas ya están identificadas; desde Castillo primero se buscan).

**(b) «Por cada Oro mostrado, ponlo en tu Oro Pagado».** Hay dos lecturas posibles: distributiva (equivale a «pon cada uno de los Oros mostrados») o iterativa (un ciclo con estado intermedio entre iteraciones). El DAR local solo usa «por cada» como multiplicador de cantidad (`:179-182`), igual que el catálogo (#179 «Bota una carta por cada Oro en juego», #022/#044 «hasta dos cartas … por cada Tótem»). Ningún texto le da sentido temporal. El participio «mostrado» indica que S ya está cerrado: la instrucción no se intercala con la revelación. Si se intercalara, el texto diría algo como «cada vez que muestres un Oro, ponlo», que sería otra redacción con otra respuesta. Con el contrato de C (separar solo ante «Luego», «una a una», una regla específica o una aclaración oficial), (b) no tiene ningún marcador de separación. Mi lectura es que (b) **equivale a (a): lote**. La confianza es menor que en (a): el pronombre singular «ponlo» admite una lectura iterativa razonable y no hay carta real ni aclaración.

**(c) «Pon un Oro… Luego pon otro…».** El «Luego» obliga literalmente a resolver la primera parte antes de la segunda (`:340-343`). Hay dos lotes unitarios sucesivos. A ya está en juego cuando se intenta B. La respuesta adoptada de C dice lo mismo para Buscar. Sin «Luego» (dos frases independientes, «Pon un Oro… Pon otro…»), sigue habiendo dos instrucciones con objeto propio en orden escrito. La aclaración «Parche Pirata» que cita C apunta en la misma dirección, aunque no la he verificado. La entrada sigue siendo secuencial, pero sin la consecuencia especial de «Luego»: si falla la primera parte, la segunda igualmente se intenta.

### 3. Eje T: dónde quedan los ETB

Aplico el razonamiento de CP-037, que se apoya en el texto literal de Bifrost/Seiryu, el Paso E y el barajado de Mostrar `:369-370`. En las tres redacciones la secuencia es:

revelación una a una → movimientos que manda el texto (lote o secuencia, según E) → otros destinos del mismo efecto → **barajado del Castillo intervenido** → **cierre del contenedor** (Talismán al Cementerio, fin de la habilidad o del ETB que contenía el Mostrar) → **ventana única** donde se declaran y ordenan todas las tareas de entrada capturadas, según 7.4 y D31 (primero el jugador activo, luego el oponente; obligatorias completas, opcionales a elección).

Si el contenedor está anidado (un Mostrar dentro de un efecto mayor), la frontera es la que CP-037 ya implementó: la del contenedor existente.

Esto coincide con CP-037 y no contradice CP-020. CP-020 solo exige que el lote se mueva **antes** de los ETB. No dice que los ETB vayan inmediatamente después del lote. Las razones de A en CP-037 se aplican igual o más a varios Oros: si el ETB de un Trono del Cielo mirara y ordenara el tope antes de «Baraja el resto», el barajado posterior destruiría esa decisión. Aplicarlo a (a), (b) y (c) **excede el alcance adoptado de CP-037** (perfil mixto Oro + Arma/Tótem). Por eso lo presento como interpretación propia que necesita adopción.

### 4. Q3: continua nueva de A

- En **(a)** y **(b)**, con lote: A y B se validan contra el estado anterior al lote (CP-021) y entran en el mismo instante. 7.2 dice que la continua de A funciona «desde que la carta entra en juego». No hay ningún instante en que A esté en juego y B todavía no haya entrado. Es el argumento de C y la letra de CP-021. **B entra.** La continua de A sí se aplica a todo lo posterior: otros destinos del mismo efecto que constituyan entradas, entradas causadas por los ETB diferidos y efectos siguientes.
- Descarto aplicar aquí la regla del «negativo» de 7.4 (`07_habilidades.md:72-75`). Esa regla resuelve continuas que se contradicen entre sí. La entrada de B no es una habilidad continua, sino el resultado instantáneo del mismo efecto que pone a A. Si esa regla bloqueara a B, contradiría CP-021 en todas las rutas (Poner en Juego, Oro Pagado, Buscar). Eso sería un conflicto con un criterio adoptado, y no veo base literal suficiente para plantearlo.
- En **(c)**: A entra, su continua empieza a funcionar de inmediato (7.2 literal; no espera a su ETB, que está diferido) y la segunda instrucción intenta B contra el estado nuevo. **B queda bloqueado** si la continua lo prohíbe. B sigue en el Castillo y se baraja con el resto al cerrar. Además, con «Luego», si la primera parte no puede resolverse en su totalidad (no se mostró ningún Oro, o un veto **preexistente** impide A), **no se ejecuta la segunda** (`:342-343`). Si el texto de dos partes pone primero al Oro que no tiene la continua, ambos entran. El resultado de (c) depende del orden que establezca el texto o la elección que este permita, no del orden físico en el Castillo.
- Un veto **preexistente** (anterior al lote) se aplica a todas las integrantes y no es CP-021. Esto coincide con CP-021 («no confundir con veto ya activo») y con BR11-08.

### 5. Casos límite

- **Ambos jugadores y Castillo rival:** el destino es el Oro Pagado del tenedor del Castillo (BR11-18). Si el actor no es el tenedor, los ETB los controla el tenedor y se ordenan por 7.4 (activo primero). Nada cambia en el eje E.
- **Orden físico A/B:** en (a) y (b) es indiferente (CP-020: «no imponer secuencia por orden de selección»). En (c) manda el orden del texto.
- **Derrota:** si mover el lote vacía el Castillo, la derrota ocurre al completarse el lote (`02_zonas.md:11`). No hay ETB, barajado ni cierre posterior. Rige el contrato vigente de CP-020 de registrar tras el lote completo. En (c), si A vacía el Castillo, no se intenta B.
- **Cartas `jugandose`:** quedan fuera; es Q5, que no resuelvo.
- **Salida y reentrada / copia nueva:** es Q6, fuera de alcance. La identidad del conjunto S se fija al revelar.
- **Dueño distinto del controlador:** sin cambios respecto de los contratos vigentes.
- **Un solo Oro mostrado en (a) o (b):** se resuelve en la medida de lo posible (`:363-365`). Es un lote de uno, sin CP-020 y con ETB diferido.

## Respuesta

**Q1 (eje de entradas y momento de los ETB):**

| Redacción | Entradas | ETB |
| --- | --- | --- |
| (a) «Pon los Oros mostrados en tu Oro Pagado» | **Lote CP-020.** Se termina la revelación una a una, se fija S y se mueven todos los Oros permitidos de S a la vez. | Después del barajado del Castillo y del cierre del contenedor (Talismán al Cementerio o fin de la habilidad). Se declaran y ordenan juntos según 7.4/D31. |
| (b) «Por cada Oro mostrado, ponlo…» | **Lote, igual que (a)** («por cada» es distributivo, no temporal). | Igual que (a). |
| (c) «Pon un Oro… Luego pon otro…» | **Secuencial:** dos entradas unitarias en orden de texto. Con «Luego», si la primera no se completa, la segunda no se ejecuta. | **También** después del barajado y del cierre del contenedor. El «Luego» no adelanta los ETB (precedente Bifrost/Seiryu). |

La posición de los ETB es la misma que fija CP-037. Para (a), (b) y (c) es una **extensión** de CP-037 que necesita adopción. El motor actual, fuera del perfil mixto, procesa el ETB carta por carta y en el momento (BR-11, «Ruta histórica»).

**Q3 (continua de A que impide entradas posteriores):**
- (a): **B entra** (CP-021). La continua afecta solo a entradas posteriores al lote.
- (b): **B entra**, por la misma razón que en (a).
- (c): **B no entra** si la continua de A lo prohíbe. A ya está en juego y su continua funciona desde la entrada (7.2), aunque el ETB de A siga diferido.

**Catálogo:** no existe en `myl_vigilantes.sqlite` ninguna carta con Mostrar y varias entradas en Oro Pagado, ni con «por cada Oro mostrado», ni con dos instrucciones Mostrar→Oro Pagado. Tampoco hay un Oro con una continua que vete entradas. Los ejemplos más cercanos son #279 (un Oro a Oro Pagado), #284/#053/#103/#221/#234/#281/#277 (plural tras Mostrar, a Mano), #301 (varios Oros mostrados, al fondo), #203 (Mostrar → en juego, unitario) y #165 (repetición secuencial). Q1(a), (b) y (c) y Q3 siguen siendo **casos sintéticos**: hoy no bloquean ninguna carta real del catálogo.

## Confianza: media — por variante

- (a) lote: **media**. No hay texto literal, pero es coherente con dos criterios adoptados (CP-020 de A y Buscar de C) y con los ejemplos del glosario sobre «ponlas» tras Mostrar.
- (b) lote: **baja-media**. El singular «ponlo» admite una lectura iterativa, y no hay carta ni aclaración.
- (c) secuencial y B bloqueado: **alta**. Se apoya en el texto literal de Luego (`:340-343`) y de 7.2 (`:33-36`), y en el criterio adoptado de C.
- ETB tras barajado y cierre en las tres: **media**. Se apoya en el texto literal de Bifrost y en CP-037, pero se extiende fuera de su perfil adoptado.
- Q3(a)/(b) B entra: **media**. Depende de que se acepte el lote en Q1.

## Alternativas descartadas y riesgo si fueran las correctas

1. **El «una a una» de Mostrar se transmite a poner, con movimiento y validación carta por carta.** Si fuera correcta, en (a) y (b) la continua de A bloquearía a B cuando A va primero en el orden de revelación (el resultado dependería del orden físico). Habría dos eventos de entrada en vez de uno y no se emitiría CP-020/021. Con ETB diferidos, el efecto sobre los ETB sería nulo. Impacto acotado: solo afecta a Q3 y a los observadores.
2. **La regla del «negativo» de 7.4 bloquea a B incluso dentro del lote.** Si fuera correcta, invalidaría CP-021 en todas las rutas ya implementadas. Riesgo alto, pero sin base literal: 7.4 trata de continuas en conflicto, no de entradas.
3. **ETB inmediatamente después del lote y antes del barajado** (como hace hoy Buscar→Oro Pagado). Reproduce la paradoja de CP-037: un ETB que ordena el tope se borra con el barajado posterior. Si fuera correcta, CP-037 estaría mal fundado.
4. **ETB entre las dos instrucciones de (c).** Contradice la secuencia de Bifrost/Seiryu, que tiene un «luego» y aun así deja el disparo al final. Si fuera correcta, en (c) el ETB de A podría alterar el Castillo antes de que se intente B.
5. **(b) como iteración con estado intermedio.** Si fuera correcta, (b) se comportaría como (c) pero sin la cláusula de «Luego» (B se intenta aunque A falle) y la continua de A bloquearía a B. Riesgo bajo mientras no exista una carta con esa redacción.

## Contrato técnico sugerido para el motor (no normativo)

1. **Plural sobre el conjunto mostrado** (requisito con `n ≥ 2` o «todos los mostrados que cumplan el filtro» hacia el mismo destino): (i) fijar S al terminar la revelación; (ii) validar todo S contra el estado previo (veto preexistente, protección, presencia, identidad); (iii) mover a la vez todas las cartas permitidas; (iv) comprobar la derrota; (v) emitir CP-020 si entraron al menos dos y CP-021 solo si el veto posterior procede de una integrante. Esta lógica ya existe en Buscar (`efectos.py:2600-2628`) y conviene reutilizarla. Después, capturar las tareas con el mecanismo de CP-037 (`_preparar_etb_lote`) y despacharlas tras el cierre (`mostrar_despachar_capturadas`). No crear un coordinador ni una cola nuevos.
2. **«Por cada» distributivo:** no crear gramática mientras no haya una carta real. Si se crea, debe compilar al mismo paso de lote que (a).
3. **Instrucciones separadas** (pasos sucesivos del programa): un lote unitario por paso, revalidando el veto antes de cada uno. Las capturas se acumulan en el **mismo** alcance del contenedor y se despachan juntas en una sola declaración APNAP. Con `luego=True`, si el paso anterior no se completó, se omite el siguiente.
4. **Barajado:** una vez al cerrar el efecto que intervino el Castillo (`:369-370`). Dos Mostrar dentro del mismo efecto de carta no deberían barajar dos veces salvo que el texto lo diga. Ver la pregunta 4 abajo: BR11-07 hoy cierra y baraja dos veces porque modela instrucciones técnicamente independientes.
5. **Trazabilidad:** CP-037 es específico del perfil mixto. Si se adopta esta extensión, darle un ID propio (CP-038 o el que corresponda, según el README de ECL) con su escenario, y emitir CP-020/021 con sus condiciones propias. Audiencia interna para el diferimiento, como en CP-037.

## Casos de prueba sugeridos (entrada → resultado esperado)

| # | Entrada | Resultado esperado |
| --- | --- | --- |
| T1 | (a) Talismán, tope [Oro A con ETB que abre Mirar (fixture), X, Oro B, Y…], P0 y P1 | Cuando se abre la elección del ETB de A: A y B en Oro Pagado, un barajado ya hecho, Talismán en Cementerio sin `jugandose`, CP-020 ×1. |
| T2 | (a) A con veto sintético de «no poner cartas en juego por efectos»; órdenes [A,B] y [B,A] | A y B entran en ambos órdenes; CP-021 ×1. Una entrada provocada por el ETB diferido o un paso exterior posterior queda vetada. |
| T3 | (a) veto preexistente activo | Ninguno entra; sin CP-020/021; barajado ×1. |
| T4 | (a) solo un Oro mostrado | Una entrada, sin CP-020, ETB tras barajado y cierre. |
| T5 | (a) el lote contiene las últimas cartas del Castillo | Derrota tras completar el lote; CP-020 según el contrato vigente; sin ETB, barajado ni exterior. |
| T6 | (b) mismas variantes que T1 y T2 | Resultados idénticos a (a). |
| T7 | (c) «Pon un Oro… Luego pon otro», A con veto va primero | A entra, B queda en el Castillo y se baraja; ETB de A tras barajado y cierre; sin CP-020/021. |
| T8 | (c) el Oro sin veto va primero | Ambos entran (secuencia); los ETB se declaran juntos tras el cierre, ordenados por 7.4/D31; sin CP-020. |
| T9 | (c) la primera parte falla (ningún Oro, o veto preexistente sobre A) | La segunda parte no se ejecuta («Luego»). |
| T10 | (a) sobre Castillo rival, actor P0 y P1 | Oros al Oro Pagado del tenedor; los ETB los controla el tenedor y se ordenan por 7.4 (activo primero). |
| T11 | (a) dos ETB que abren elecciones | El controlador declara y ordena (D31); ambas elecciones tras el barajado; una sola mezcla; exterior una vez. |
| T12 | Observador por lote del tipo #265 frente a (a) y (c) | (a) un evento de entrada con dos Oros; (c) dos eventos. Ver la pregunta 5 sobre cómo evaluar su condición. |

## Preguntas que solo el usuario puede decidir

1. **Extensión de CP-037:** ¿se adopta que, en todo Mostrar que ponga cartas en juego u Oro Pagado (incluidos un Oro solo, (a), (b), (c) y #203 Arco del Triunfo), los ETB se declaren después del barajado y del cierre del contenedor? Hoy solo rige para el perfil mixto de #279.
2. **Incoherencia Buscar→Oro Pagado (BR-10):** el motor resuelve los ETB del lote **antes** del barajado de la búsqueda; lo reproduje con #025 en memoria. ¿Se alinea con el criterio de CP-037 (barajado y cierre antes de los ETB) o se mantiene la diferencia? Afecta a CP-020 implementado, así que lo elevo y no lo resuelvo.
3. **Redacción (b):** ¿se confirma la lectura distributiva (lote), o se pospone hasta que aparezca una carta real con «por cada … ponlo»?
4. **Dos Mostrar en un mismo efecto separados por «Luego»:** ¿un barajado al final del efecto (según la letra de `:369-370`) o uno por instrucción (como modela hoy BR11-07)?
5. **Observadores de entradas plurales (#265 Incensario Seráfico) y cupos preexistentes (#120 Raguel, «solo pueden poner un Oro en juego en su turno»):** quedan fuera de Q1/Q3. Si un lote supera el cupo de Raguel, ¿quién elige qué Oro entra? ¿Cuenta como «poner un Oro en juego» la entrada a Oro Pagado? Recomiendo una consulta aparte.

— Especialista Claude
