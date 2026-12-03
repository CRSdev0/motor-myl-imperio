# ECL-007 — Objetivos de declaración: zonas privadas, candidatas inmunes, misma carta en dos ranuras y «resuelto sin efecto»
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no ruling oficial.
Consulta origen: dudas abiertas 1, 2, 3 y 6 de F1 etapa 3 (`Documentacion/jugabilidad/F1_etapa_3.md:36-43`), numeradas aquí Q1–Q4.

## Pregunta

1. **Q1 — Objetivos en zonas privadas.** ¿Un Talismán puede elegir en el Paso A como objetivo una carta de la Mano o del Castillo (propio o rival)? ¿O en zonas privadas no se eligen objetivos y la selección ocurre en E? Si se puede, ¿qué se revela al declarar, y a quién?
2. **Q2 — Candidatas inmunes en el Paso A.** Una carta «no puede ser afectada por…», Indestructible o Indesterrable frente a un Talismán que la destruiría o desterraría: ¿se puede declarar como objetivo (y falla en E) o no es elegible desde A? Coherencia con ECL-005 Q13.
3. **Q3 — La misma carta en dos ranuras** de un mismo Talismán, con o sin «otro».
4. **Q4 — «Resuelto sin efecto».** En «hasta N», si se eligen 0 objetivos, ¿la carta tuvo efecto? ¿Y un paso sin objetivo que no cambia nada («roba 0»)? ¿Se puede jugar un Talismán cuyo único efecto posible es elegir 0 objetivos (umbral del «más de un 0%»)?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR**
- `docs/dar/secciones/00_cambios_recientes.md:6-14` (cambios de zona fuera del juego en medida de lo posible; verificar legalidad aunque revele información privada).
- `docs/dar/secciones/02_zonas.md:12` (Castillo: fuera del juego, privado), `:41`, `:49` (Cementerio y Destierro: públicos), `:54` (Mano: fuera del juego, privada).
- `docs/dar/secciones/06_jugar_cartas.md:3-8` (jugar: resolver «más de un 0%», «que existan los objetivos necesarios»), `:10-12` (Paso A), `:34-36` (cartas siendo jugadas).
- `docs/dar/secciones/07_habilidades.md:47-53` (7.3, umbral y Paso A de habilidades), `:90-102` (7.6, legalidad de una jugada).
- `docs/dar/secciones/08_glosario.md`: `:10-28` (Afectar), `:45-49` (Barajar 0), `:66-70` (Buscar: zona privada no hace objetivo; zona pública sí), `:101-105` (Copia; cartas en zona privada indistinguibles), `:108-110` (Condición), `:199-204` (Descartar), `:211-212` (Desterrar de un Castillo = del tope), `:289-295` (Hasta), `:319-333` (Indesterrable, Indestructible), `:334-338` (Interactuar), `:344-346` (Luego no hace objetivo), `:349-370` (Mirar, Mostrar), `:375-376` (Mover: no objetivo si ya está en destino), `:377-386` (Objetivo), `:417-425` (Redirigir), `:458-466` (Respuesta, Red de Plata), `:485-491` (Resolver), `:630-651` (Resolver en la medida de lo posible: Mandjet, Goetia, cambio de zona fuera del juego).

**Criterios y documentos del proyecto**
- CP-041 (`Documentacion/criterios_provisionales/CP-041_objetivo_no_vigente_en_paso_e/caso.md`), ECL-006 Q6, ECL-005 Q13, `Documentacion/jugabilidad/F1_adopciones.md`, `Documentacion/jugabilidad/F1_etapa_3.md`.
- CP-007 y CP-018 (`antecedentes_especialista_A/inventario.md`): descartar desde la Mano física; mover desde la Mano rival no concede inspección, el tenedor físico elige en privado.
- `Documentacion/plan de implementacion de poner_en_castillo.md:255-257` (contrato de `hasta` y privacidad de Mano: elegir cero no revela; con filtro privado se muestran solo las seleccionadas).
- `Especialista/INFORME_puedes_habilidades_simultaneas.md:124,140` (hasta 0 = cumplido 100%, habilidad utilizada).
- Código, solo lectura: `myl/engine/game.py:8343-8430` (`_declarar_objetivos_talisman`).

**Cartas** (`myl_vigilantes.sqlite`, texto abreviado). Búsqueda de Talismanes con «mano» o «Castillo»: **ningún Talismán del catálogo elige como objetivo una carta concreta de la Mano o del Castillo en el Paso A.** Todas las interacciones con esas zonas son de estos tipos:
- *Coste o condición de juego desde la propia Mano:* #021/#040 Gran Diluvio («Descarta hasta dos cartas para reducir su coste…»); #167 Rugido de Titán («…muestres de tu mano de nombre Titán»); #195 Invocar Anfibios («Para jugar esta carta muestra tu mano»).
- *El rival elige en su propia Mano:* #021/#040 modo 2 («Tu oponente Descarta dos cartas de su mano»); #251 La Ira de Dios («tu oponente Destierra una carta de su mano»); #020/#039 Caída del Alba («tu oponente puede Desterrar una carta de su mano con ese nombre»).
- *Al azar:* #229 Santo, santo, santo («Descarta tres cartas al azar de su mano»).
- *Selección en la resolución:* #259 Golpe Solar («Descarta hasta dos cartas y juega un Aliado de tu mano o Cementerio…»); #019/#038 («puedes jugar una carta de coste 1 de tu mano o Cementerio»).
- *Castillo:* solo Buscar (#058, #061, #094, #099, #105, #192…), tope del Castillo (#021 «tres cartas del tope de un Castillo», #024, #101) o Mostrar hasta (#056, #103, #165, #277, #279).
- Aliado, como referencia: #016/#031 Semyazza («tu oponente muestra su mano. Baraja una carta de ahí que no sea Oro»): primero se hace pública la Mano y después se elige.

Varias ranuras:
- #042 Séptimo Sello: «Convierte un Oro y otra carta oponente… Una carta que controles gana Indestructible e Indesterrable».
- #137 Corromper: «Elige un Aliado que controles y uno oponente».
- #242 Hijo Mortal: «elige hasta dos efectos: Una carta en juego pierde su habilidad… / Destruye una carta de coste 2 o menos / Busca…».
- #302 Tentaciones Divinas: «Hasta tres Aliados ganan 1 de Fuerza… / Un Oro o carta de coste 2 o menos pierde su habilidad…».
- #241 Ardor Celestial: «Destierra una carta de coste 2 o menos / Baraja y/o Destierra hasta cuatro cartas de los Cementerios».

Inmunidades:
- #174 Mar de Azufre: «No puede ser afectado por Oros ni cartas oponentes de coste 1 o menos».
- #282 Guerrillero Rodríguez: «No puede ser afectado por Oros oponentes».
- #095 Orden Restaurado, segundo párrafo: «una carta no pueda ser afectada por efectos oponentes este turno y gane Indestructible».
- Indestructible/Indesterrable impresos: #006, #053, #076, #246, #249…
- Ninguna carta del catálogo dice «no puede ser objetivo». #183 Herácles solo encarece a los Talismanes que «hagan objetivo a un Héroe».

«Hasta» como único efecto con objetivo: #273 Pecado Original (además lleva «Busca dos cartas»), #037 («Baraja hasta una carta que no sea Oro», además de otras partes), #106 Cuarto Sello («Destruye hasta una carta de coste 4 o menos», además de Buscar).

## DAR literal (citas breves)

- **Objetivo (08:378-382):** cartas que te permiten «elegir, al momento de jugarlas, a qué elementos del juego afectarán».
- **Buscar (08:67-70):** «Buscar una carta en una Zona privada es una acción que no hace objetivo»; «Si se elige buscar en una Zona pública, esa acción requiere hacer objetivo».
- **Copia (08:103-105):** una carta en zona privada «se considera cualquier copia… no se diferencian ni se puede rastrear o identificar».
- **Afectar (08:19-21):** un cambio de zona no aleatorio no afecta a la carta «cuando vaya desde una zona privada a otra zona privada, sin ser mostrada».
- **Afectar (08:11-14):** afectar es «modificar las facultades… y/o las características».
- **Desterrar (08:211-212):** las cartas de un Castillo «son siempre del tope del Castillo a menos que se especifique lo contrario».
- **Legalidad (07:91-96; 00:11-14):** demostrar la legalidad «incluso si eso significa revelar información de una zona de juego privada»; ejemplo: «Baraja un Aliado de tu mano», se muestra que es un Aliado. En 07:97-101, con un solo Aliado en mano, «debes mostrar la mano» para demostrar que no había otro.
- **Mandjet (08:639-641):** «También podrías seleccionar una carta Indesterrable, en cuyo caso no desterrarías nada… pero lo puedes jugar por la parte del efecto que no recibes daño… por lo que se resolverá el efecto más de un 0%».
- **Goetia (08:642-645):** «no podrás hacerlo aunque puedas robar cartas… porque para jugar la carta necesitas hacer objetivos… si no tienes objetivos no podrás jugarla».
- **Umbral (06:5-6; 08:634-635):** resolver «en alguna medida, más de un 0%»; «de lo contrario no se puede intentar usar ese efecto».
- **Hasta (08:290-295):** «pudiendo incluso elegir 0. Si el jugador elige 0 para su efecto con "hasta", se considera cumplido en un 100% el efecto»; «En general las cartas elegidas, de ser mayor a 0, se eligen en el paso A».
- **Barajar (08:45-49):** «Baraja hasta tres cartas y Roba una carta» y el jugador «decide Barajar 0».
- **Fuera del juego (08:646-651; 00:7-10):** cambiar de zona una carta fuera del juego «siempre se considera en medida de lo posible aunque haga objetivo en el paso A»; «pudiendo elegir menos objetivos de los indicados si no existen más objetivos válidos (descartar, botar, barajar del cementerio…)».
- **Resolver (08:486-491):** «podría no cumplir su efecto… sin embargo, esta carta se considera resuelta sin efecto».
- **Redirigir (08:420-421):** «no se puede volver a elegir el mismo objetivo inicial».
- **Respuesta (08:460-466):** no se puede jugar Red de Plata contra un Aliado cuya habilidad no puede ser cancelada, «aunque otra parte del efecto pueda resolverse».

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **CP-041 / ECL-006 Q6:** se respeta. La revalidación en E (identidad, filtro, interactuabilidad, inmunidad) no cambia. Q2 añade la evaluación en A para el umbral; Q4 propone precisar qué cuenta como «otra parte» (ver Preguntas).
- **ECL-005 Q13 (adoptado):** se respeta. Q13 trata de **respuestas** (anular/cancelar), en las que el estado debe permitir la respuesta (08:460-466; 00:26-31): una carta inmune no puede elegirse como objetivo de una anulación. Q2 trata de **efectos ordinarios** de Talismán, para los que el DAR da otro ejemplo, Mandjet. Ambos cuadran: la inmunidad se comprueba al declarar y al resolver. Lo único que cambia es qué consecuencia tiene en la declaración (ver Q2).
- **CP-018, CP-007 y el contrato de `hasta` / privacidad de Mano** (`plan … poner_en_castillo.md:255-257`): se respetan y se reutilizan en Q1.
- **Implementación de F1 etapa 3:** zonas privadas rechazadas (coincide con Q1); candidatas inmunes no excluidas (coincide parcialmente con Q2: falta el umbral sobre la configuración declarada); misma carta en dos ranuras permitida (coincide con Q3, salvo las ranuras con «otro»); «hasta 0» no es «sin efecto» (coincide con Q4).
- **Posible conflicto técnico, no reglamentario:** `_declarar_objetivos_talisman` rechaza una ranura obligatoria con menos candidatas que `minimo` (= `n` por defecto). Para ranuras de **Cementerio/Destierro** (cambio de zona fuera del juego) esto contradice 08:646-651 y 00:7-10. Ver Q4 y el contrato.

## Interpretación y razonamiento

### Q1 — Zonas privadas

1. Hacer objetivo exige poder **identificar** el elemento elegido y que siga identificado hasta E. En zona privada las cartas «no se diferencian ni se puede rastrear o identificar» (08:103-105). Una carta de la Mano no puede ser un objetivo fijado en A y revalidado en E como pide CP-041, porque no hay identidad que revalidar.
2. El DAR contrapone expresamente zona privada y zona pública a propósito de la selección: buscar en zona privada «no hace objetivo»; en zona pública «requiere hacer objetivo» (08:67-70). Aplico la misma frontera a cualquier selección, no solo a Buscar. Además, el Castillo no admite selección libre: se usa el tope salvo que el texto diga otra cosa (08:211-212), Buscar no hace objetivo, y Mostrar o Mirar ocurren en la resolución.
3. El catálogo lo confirma: ningún Talismán elige en A una carta concreta de Mano o Castillo. Cuando el efecto toca la Mano, ocurre una de estas cosas:
   - es un **coste o condición** (#021 «Descarta hasta dos cartas para reducir su coste»; #167; #195), que se cumple en A/B como condición y no como objetivo;
   - **elige el tenedor** de la Mano (#021 modo 2, #251, #020), cosa que el DAR no trata como afectar por la elección (08:24-26);
   - es **al azar** (#229);
   - es una **selección de la resolución** (#259, #019), o va precedida de hacer pública la zona (#016 Semyazza: «muestra su mano. Baraja una carta de ahí»).
4. **Tensión textual.** 00:8-9 dice «pudiendo elegir menos objetivos… (descartar, botar…)». «Botar» es del tope y nunca hace objetivo, así que en ese pasaje «objetivos» se usa en sentido amplio («cartas a mover»), no en el técnico de 08:377-386. No basta para fundar objetivos en la Mano.
5. **Qué se revela.** No hay objetivo en A, así que no se revela nada al declarar por el hecho de elegir. En la resolución:
   - **(a)** si la carta va a una zona pública, se revela al llegar;
   - **(b)** si va de privada a privada y el texto tiene un filtro de características («Baraja un Aliado de tu mano»), se muestra **solo la carta seleccionada** al rival para demostrar la legalidad (07:93-96);
   - **(c)** si la cantidad es **obligatoria** y se elige menos de N, en medida de lo posible, se muestra la zona para demostrar la escasez (07:97-101);
   - **(d)** con «hasta» no se demuestra escasez (contrato vigente del proyecto);
   - **(e)** sobre la Mano **rival**, el controlador del efecto no ve nada salvo que el texto lo permita («mira», «muestra»). Si el texto no asigna el elector, elige el tenedor físico en privado (CP-018).

### Q2 — Candidatas inmunes

1. **Elegir no es afectar.** Afectar es modificar facultades o características (08:11-14). Declarar un objetivo no modifica nada; el efecto afectará, o no, en E. Por eso «no puede ser afectada por…» no prohíbe por sí misma la **elección**. Lo que prohíbe es el **resultado**.
2. **El DAR da el caso exacto:** Mandjet permite «seleccionar una carta Indesterrable» como objetivo de un destierro, con la condición expresa de que la jugada siga resolviendo «más de un 0%» por otra parte (08:639-641). La inmunidad a un resultado concreto no hace ilegal al candidato. Hace que **esa parte** valga 0%.
3. **Goetia (08:642-645)** separa dos requisitos que se comprueban en A:
   - **(i) existencia de objetivos.** Un efecto que necesita objetivos no se puede jugar sin ellos, aunque otra parte pudiera resolverse.
   - **(ii) umbral.** La jugada declarada debe resolver más de un 0%.

   La carta Indesterrable de Mandjet cumplía (i), porque era un objetivo seleccionable. Por eso la inmunidad cuenta en (ii), no en (i).
4. **Consecuencia operativa:**
   - Un candidato inmune al verbo **es elegible**.
   - La configuración declarada (modo + objetivos) **debe** superar el umbral. Si la única parte con efecto real de la jugada apunta a objetivos inmunes, la declaración es ilegal en A.
   - En un Talismán de un solo verbo y una sola ranura obligatoria («Destruye una carta de coste 2 o menos», sin más partes), esto equivale en la práctica a no poder elegir la carta Indestructible.
   - Si hay otras partes reales (#199: «Baraja hasta tres cartas de tu Cementerio»), sí se puede elegir.
5. **Tres clases de protección:**
   - **«No puede ser objetivo»** (no existe en el catálogo): la carta **no es elegible** en A. Es la única protección que actúa sobre la elección misma.
   - **«No puede ser afectada por [fuente]»** (#174, #282, #095): elegible si la fuente coincide; la parte que la usa vale 0% para el umbral y falla en E (CP-041, motivo `inmunidad`).
   - **Indestructible / Indesterrable / «no puede salir del juego»:** inmunidad a un resultado. Elegible; vale 0% solo frente al verbo correspondiente. Una carta Indestructible es un objetivo con efecto real para «Destierra» o «Baraja».
6. **Coherencia con ECL-005 Q13.** Para una **respuesta** (anular/cancelar) el DAR es más estricto. El estado debe permitir responder y la respuesta no se salva con otra parte (Red de Plata, 08:460-466). Por eso en Q13 la carta inmune «no puede elegirse». Para un **efecto ordinario** rige Mandjet. Los dos dictámenes comprueban la inmunidad al declarar y al resolver, y difieren solo en la consecuencia, por base literal distinta. Las inmunidades del objetivo se evalúan **vivas** en A (para el umbral) y en E (CP-041). La fijación de Q13 (puntos 3-4) solo afecta a la inmunidad de la **propia carta jugada**.

### Q3 — La misma carta en dos ranuras

1. **Dentro de una ranura** con N>1 («hasta dos cartas»), N cartas son N elementos distintos. Es la lectura natural y coincide con el invariante de selección del proyecto (sin duplicados).
2. **Ranuras con «otro/otra/distinto»** (#042 «un Oro y otra carta oponente»; «uno oponente» en #137, donde los filtros ya son disjuntos): el texto impreso exige elementos distintos.
3. **Ranuras de partes distintas sin «otro»** (#242 Hijo Mortal: «Una carta en juego pierde su habilidad» + «Destruye una carta de coste 2 o menos»; #302): el DAR no lo prohíbe. Las restricciones literales de repetir objetivo son específicas: Redirigir (08:420-421) y Mover hacia la zona de destino (08:375-376). Cada parte elige «a qué elementos afectará» (08:378-382), y nada impide que dos partes elijan el mismo. **Se permite.**
4. **Resolución con la misma carta en dos partes:** se aplican en el orden del texto. Si la primera parte cambia de zona la carta, esta pasa a ser una copia nueva (08:101-102) y la segunda parte falla por CP-041 (`no_vigente`), sin sustitución. Si la primera no la mueve («pierde su habilidad»), la segunda la encuentra vigente.
5. **Umbral:** cuando la misma carta ocupa dos partes y la primera la saca, la segunda vale 0% previsible. Esto no hace ilegal la jugada mientras la primera tenga efecto real.

### Q4 — «Resuelto sin efecto» y el umbral

1. **«Hasta» con 0 elegidos.** El DAR es literal y específico: «se considera cumplido en un 100% el efecto» (08:292-293). Por la regla del texto específico, esto prevalece sobre el umbral general (06:5-6). Además lo ilustra con «Baraja hasta tres cartas y Roba» con 0 (08:45-49). Por tanto:
   - **(a)** esa parte **no falla** y **no** cuenta como «sin efecto» (coincide con F1 etapa 3, nota 6);
   - **(b)** un Talismán cuyo único efecto es «hasta N» **se puede jugar eligiendo 0**, incluso sin candidatas, porque esa parte se cumple al 100%. Es poco intuitivo, pero literal; no se corrige por equilibrio.
2. **Paso sin objetivo que no cambia nada** («roba tantas como X» con X=0, robo impedido por Universalis): no es «hasta», así que no le alcanza la presunción del 100%. Para el umbral en A, una parte cuya cantidad es 0 obligatoria o cuyo resultado está impedido **vale 0%**. Es el ejemplo de Mandjet sin robar (08:636-638). Si es la única parte, el Talismán no se puede jugar (08:634-635).
3. **«Sin efecto» en E.** El Glosario lo define como la carta que «podría no cumplir su efecto» (08:489-491). Propongo una definición coherente con CP-041: la carta se resuelve sin efecto si **ninguna parte se cumplió en una medida mayor que 0%**. Las partes «hasta» con 0 elegidos cuentan como cumplidas (100%). Un paso sin objetivo que no produjo ningún cambio **no** cuenta como parte cumplida. Esto **precisa** la nota 6 de F1 etapa 3 («un paso sin objetivo cuenta como parte con efecto aunque no mueva nada»). No contradice el texto de CP-041 («no queda otra parte del efecto»), pero sí su implementación actual. Lo elevo como pregunta. El impacto en el catálogo es bajo: #275 «cuando se resuelva» se aplica igual, por F1_adopciones.
4. **Ranuras fuera del juego** (Cementerio, Destierro). 08:646-651 y 00:7-10 dicen que se resuelven en medida de lo posible aunque hagan objetivo. Hay que elegir `min(n, candidatas)`, **todas las que se pueda** (no es «hasta»), y la falta de candidatas no impide jugar si la parte resuelve más de 0%. Con 0 candidatas esa parte vale 0%. Para ranuras **en juego** sin «hasta», el contraste («Un caso particular…») indica que deben existir los N objetivos (requisito Goetia).

## Respuesta

**Q1.**
- No. En la Mano y en el Castillo **no se eligen objetivos en el Paso A**.
- La selección de cartas de esas zonas es una de estas: coste o condición (A/B); elección en la resolución (E); elección del tenedor de la zona; al azar; o tope del Castillo.
- Al declarar no se revela nada.
- En E:
  - lo que va a zona pública se revela al llegar;
  - en un movimiento de privada a privada con filtro, se muestra al rival **solo la carta seleccionada**;
  - si la cantidad es obligatoria y no se cubre, se muestra la zona para demostrar la escasez;
  - con «hasta» no se muestra nada más;
  - la Mano rival no se inspecciona salvo que el texto lo permita (CP-018).
- Mantener el rechazo de zonas privadas en `objetivos_declaracion`.

**Q2.**
- **«No puede ser objetivo»:** no es elegible en A.
- **«No puede ser afectada por [fuente]», Indestructible, Indesterrable:** **es elegible** (Mandjet, 08:639-641). La parte que la usa vale 0% para el umbral y falla en E (CP-041). La jugada declarada (modo + objetivos) debe resolver más de un 0% por alguna parte; si no, se rechaza en A.
- **Respuestas** (anular/cancelar): sigue rigiendo ECL-005 Q13 (no elegible). Ambos dictámenes son coherentes.

**Q3.**
- Dentro de una ranura: cartas distintas.
- Con «otro/otra/distinto», o con filtros disjuntos: distintas.
- Entre partes distintas sin «otro»: **se permite**. Se resuelve en el orden del texto. Si una parte anterior movió la carta, la posterior falla por CP-041 sin sustitución.

**Q4.**
- **«Hasta» con 0:** cumplido al 100%. No es «sin efecto», y un Talismán cuyo único efecto es «hasta N» se puede jugar eligiendo 0, incluso sin candidatas.
- **Parte obligatoria con resultado nulo** (cantidad 0, impedida): vale 0% en A. Si es la única, no se puede jugar.
- **«Sin efecto» en E:** ninguna parte cumplida más de 0%, contando «hasta 0» como cumplida y sin contar como cumplidos los pasos sin objetivo que no cambiaron nada (precisión propuesta; ver Preguntas).
- **Ranuras de Cementerio/Destierro:** en medida de lo posible, `min(n, candidatas)`.

## Confianza: media — por pregunta

- **Q1: media-alta.** Hay base literal convergente (08:67-70, 08:103-105, 08:211-212) y ningún Talismán del catálogo contradice la conclusión. El DAR no lo dice en una frase única, y 00:8-9 usa «objetivos» en sentido amplio.
- **Q2: media-alta** en que el candidato inmune es elegible (ejemplo literal de Mandjet). **Media** en evaluar el umbral sobre la configuración concreta declarada y no sobre la mejor configuración posible. Mandjet lo sugiere («lo puedes jugar por la parte…»), pero no lo formula como regla.
- **Q3: alta** dentro de una ranura y con «otro». **Media** para partes distintas sin «otro»: el DAR guarda silencio y es una inferencia por ausencia de prohibición.
- **Q4: alta** para «hasta 0» (literal). **Media** para los cambios de zona fuera del juego (literal, pero sin detallar la interacción con ranuras). **Baja** para «roba 0» y para la precisión de «sin efecto»: no hay texto específico.

## Alternativas descartadas y riesgo si fueran las correctas

- **Q1-a: se pueden elegir objetivos en la Mano en A, revelándolos.** Choca con 08:103-105 (no rastreables) y con 08:67-70. Si fuera correcta, el motor necesitaría identidad de objetivos privados y una revelación en A. Riesgo bajo hoy: ninguna carta del catálogo lo pide.
- **Q2-a: excluir siempre a las candidatas inmunes desde A.** Contradice Mandjet. Si fuera correcta, se negarían jugadas legales que el DAR pone como ejemplo. Riesgo moderado: es el comportamiento más «cómodo», pero va contra el texto.
- **Q2-b: permitir elegir inmunes sin umbral alguno.** Contradice 08:634-635. Permitiría jugar un Talismán de verbo único contra una carta Indestructible solo para ciclarlo o activar contadores de «jugaste». Es el comportamiento actual del motor (solo comprueba en E). Riesgo moderado.
- **Q2-c: umbral sobre la mejor configuración posible y no sobre la declarada.** Más permisivo. Contradice el condicional de Mandjet. Riesgo bajo-moderado.
- **Q3-a: prohibir siempre la misma carta en dos ranuras.** Sin base textual. Restringiría #242. Riesgo bajo.
- **Q4-a: «hasta 0» como único efecto no supera el umbral.** Contradice 08:292-293. Si fuera correcta, el motor dejaría jugar cartas que no deberían poder jugarse. Riesgo bajo, pero literalmente descartado.
- **Q4-b: un paso sin objetivo siempre cuenta como efecto** (implementación actual). Defendible por la redacción de CP-041 («otra parte»). Riesgo bajo: solo cambia el indicador `sin_efecto`.

## Contrato técnico sugerido para el motor (no normativo)

1. **Zonas privadas (Q1).**
   - Mantener `mano` y `castillo` rechazadas en `objetivos_declaracion`.
   - Modelar esas selecciones como pasos de E con `EleccionPendiente` **privada** del elector correcto: controlador para la propia Mano; tenedor físico para la Mano rival salvo texto expreso (CP-018).
   - Revelación en E: `mostrar` solo de las seleccionadas cuando hay filtro y el destino es privado; mostrar la zona solo para cantidad obligatoria incumplida; nada con `hasta`.
   - El Castillo solo por tope, Buscar o Mostrar/Mirar, ya existentes.
2. **Elegibilidad e inmunidad en A (Q2).**
   - `_candidatas_ranura_talisman` sigue **sin** excluir inmunes al verbo. Excluye solo un futuro `no_puede_ser_objetivo` (sin cartas hoy).
   - Añadir una función pura `_umbral_declaracion(inst, capturas, modo) -> bool`, sin log ni RNG. Debe ser cierta si alguna parte tiene efecto previsible mayor que 0%:
     - un objetivo vigente no inmune al verbo de su paso (reutilizar `_inmunidad_ante_verbo`);
     - una parte sin objetivo con cambio posible;
     - una ranura `hasta` (incluida la elección de 0).
   - Evaluarla tras la última ranura y **antes del pago**. Si es falsa, se rechaza sin mutar con un motivo público genérico.
   - `acciones_legales` puede aproximar con «existe alguna configuración que pasa el umbral».
3. **Distinción entre ranuras (Q3).**
   - Campo opcional `distinta_de: [clave, …]`. El validador de la elección excluye las UIDs capturadas en esas ranuras.
   - Sin el campo, se permite repetir.
   - Mantener la prohibición de duplicados dentro de una ranura.
   - Resolución en orden de texto con CP-041.
4. **«Sin efecto» y cantidades (Q4).**
   - Cada paso devuelve `cumplido: bool`: verdadero si hubo cambio de estado o si fue «hasta» con 0 elegidos.
   - `sin_efecto = not any(cumplido)` (pendiente de decisión; ver Preguntas).
   - Para ranuras de zonas públicas fuera del juego (`cementerio`, `destierro`) sin «hasta»: no rechazar por `len(candidatas) < n`. Exigir elegir `min(n, len(candidatas))`; 0 candidatas = parte 0%, sujeta al umbral.
   - Para ranuras en juego sin «hasta»: mantener el rechazo si faltan candidatas (Goetia).

## Casos de prueba sugeridos (entrada → resultado esperado)

1. **Validación.** Fixture con ranura `zonas: ["mano"]` o `["castillo"]` → rechazada en la validación estática, sin log.
2. **Mano propia con filtro (paso E).** «Baraja un Aliado de tu mano» como paso E → elección privada del controlador; se muestra al rival solo la carta elegida; ningún evento revela el resto de la Mano.
3. **Mano rival sin texto de mirar.** El paso «tu oponente Destierra una carta de su mano» → elige P1 en privado; P0 solo ve la carta al llegar al Destierro (zona pública).
4. **Inmune con otra parte.** «Destierra una carta. Roba una carta.»; el único candidato es Indesterrable → declaración legal; en E no se destierra (`objetivo_no_vigente`, `motivo=inmunidad`), se roba; `sin_efecto=False`.
5. **Inmune sin otra parte.** «Destruye una carta de coste 2 o menos» (sin más partes); el único candidato es Indestructible → no se ofrece en `acciones_legales`; jugar se rechaza antes del pago; estado, log y RNG intactos.
6. **Elección inmune pudiendo elegir otra.** Igual que el caso 5, con un candidato destructible y otro Indestructible; se elige el Indestructible → rechazo en A por umbral, sin pago; con el destructible → legal.
7. **Inmunidad a otro verbo.** «Destierra una carta» contra una carta Indestructible no Indesterrable → legal y se destierra.
8. **«No puede ser afectada por Oros oponentes»** (#282) frente a un Talismán oponente → elegible y afectada (la fuente no coincide). #174 frente a un Talismán oponente de coste 1 → parte 0%.
9. **Ranuras con «otro».** Ranuras A y B con `distinta_de: ["A"]` → la UID elegida en A no figura como candidata en B; con una sola candidata común y B obligatoria → jugada no ofrecida.
10. **Partes sin «otro».** Fixture «Una carta pierde su habilidad; Destruye una carta de coste 2 o menos», misma carta en ambas → pierde la habilidad y luego se destruye.
11. **La primera parte mueve la carta.** «Destierra una carta; Baraja una carta», misma carta → se destierra; la segunda parte da `objetivo_no_vigente` (`no_vigente`); `sin_efecto=False`.
12. **Hasta con cero candidatas.** Fixture con solo «Baraja hasta dos cartas que no sean Oro» y cero candidatas → jugable; elección de 0; `sin_efecto=False`; sin barajar el Castillo (08:45-49).
13. **Cantidad cero obligatoria.** Fixture con solo «Roba tantas cartas como Aliados controles» y 0 Aliados → no jugable (umbral).
14. **Cementerio con menos candidatas.** «Baraja tres cartas de tu Cementerio» con 2 cartas → jugable; elige obligatoriamente las 2. Con 0 cartas y sin otra parte → no jugable.
15. **Pureza.** Para todas las anteriores, la consulta (`acciones_legales`, `_umbral_declaracion`) no altera estado, log ni RNG.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **Definición de `sin_efecto`:** ¿adoptar la precisión de Q4 (los pasos sin objetivo que no cambiaron nada no cuentan como cumplidos) o mantener la implementación actual de CP-041 (cualquier paso sin objetivo evita `sin_efecto`)? El impacto en el catálogo es bajo.
2. **Umbral sobre la configuración declarada** (Q2, propuesta) frente a la mejor configuración posible (alternativa Q2-c).
3. **Ranuras de Cementerio/Destierro en medida de lo posible:** confirmar que se corrija el rechazo actual por `len(candidatas) < minimo` para cambios de zona fuera del juego (08:646-651). Es un cambio técnico que afecta a fixtures existentes.

— Especialista Claude
