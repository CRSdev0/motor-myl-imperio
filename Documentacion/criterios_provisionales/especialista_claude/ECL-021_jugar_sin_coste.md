# ECL-021 — Verbo «jugar» por efecto: cuándo se elige la carta, #094 Juramento y #208 Camino del Inca
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-12. Interpretación de IA; no ruling oficial.
Consulta origen: dudas 1–4 de `Documentacion/jugabilidad/F3_etapa_5.md:65-70`.

## Pregunta
1. «Juega una carta desde tu Cementerio/Mano…»: ¿la carta se elige como objetivo en el Paso A de la carta/habilidad fuente o en el Paso E? Zona pública frente a privada.
2. #094: ¿«Desterrarlo» es el propio Juramento o el Aliado jugado?
3. #208: ¿el recargo afecta a ambos jugadores?
4. #094 «desde un Cementerio»: ¿cualquiera de los dos?

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/06_jugar_cartas.md:3-8` (umbral >0 %, «que existan los objetivos necesarios»), `:10-12` (Paso A: objetivos), `:19-22` (B2: adicionales aunque se juegue sin pagar su coste), `:28-33` (E), `:34-39` (siendo jugada; «Juega un Aliado y Roba una carta»).
- `docs/dar/secciones/07_habilidades.md:46-53` (7.3: umbral y objetivos en A).
- `docs/dar/secciones/02_zonas.md:41,49,54` (Cementerio y Destierro públicos; Mano privada).
- `docs/dar/secciones/05_fases.md:31-32` (Aliados solo en Vigilia «excepto por efectos de cartas»).
- `docs/dar/secciones/08_glosario.md:67-70` (buscar: privada no hace objetivo; pública «requiere hacer objetivo»), `:103-105` (copias en zona privada no se identifican), `:129-131` y `:220-221` (control de quien juega; vuelve a zonas del dueño), `:230-232` (efectos sin sujeto afectan a cada jugador), `:377-386` (Objetivo), `:390-392` (adicionales siempre se pagan), `:630-651` (resolver en la medida de lo posible; Goetia; cambio de zona fuera del juego con objetivo en A).
- Cartas: #094 Juramento (Talismán 2): «Juega un Aliado de coste 2 o menos desde un Cementerio sin pagar su coste. Puedes Desterrarlo de tu Cementerio y pagar un Oro para buscar hasta dos cartas de distinto nombre en el Castillo oponente y Desterrarlas.» #208 Camino del Inca (Oro 0): «Sólo puedes controlar una copia de esta carta. / Mientras esté en tu Reserva, jugar cartas sin pagar su coste cuesta un Oro adicional.» Sin fe de erratas para ninguna.

## DAR literal (citas breves)
- 08:69-70: buscar en zona pública «requiere hacer objetivo a la carta que se seleccionará».
- 08:383-386: es Objetivo lo elegido entre opciones, «incluso si es la única opción».
- 08:646-648: cambiar de zona una carta fuera del juego «siempre se considera en medida de lo posible aunque haga objetivo en el paso A».
- 08:230-232: un efecto que no indica a quién afecta «afecta a cada jugador por separado».
- 06:21: «Los costes adicionales se pagan incluso si la carta se juega sin pagar su coste».

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- **ECL-007 Q1 (F1_adopciones:84):** en Mano/Castillo no hay objetivos en A; se elige en E. Se respeta (Q1, Mano).
- **ECL-011 P1 (F4_adopciones:29):** «un Cementerio» = cualquiera; «Elige el controlador en el Paso A». Se respeta (Q1 y Q4).
- **ECL-019 Q1 (F3_adopciones:96):** parte con objetivo sin objetivo legal bloquea, salvo «hasta», «puedes» propio u objetivo fuera del juego. Se respeta.
- **CP-041:** objetivo que ya no es válido en E falla solo esa parte. Se reutiliza.
- **CP-066 / CP-067 (ECL-009 D7):** se respetan.
- **Conflicto con la implementación (no con un criterio):** F3 etapa 5 (`F3_etapa_5.md:13,67`) elige en el Paso E también desde zonas públicas. Eso contradice ECL-011 P1 adoptado y la frontera 08:67-70 que ECL-007 Q1 aplica a toda selección.

## Interpretación y razonamiento
**Q1.** Elegir «un Aliado de coste 2 o menos» de un Cementerio es seleccionar entre opciones identificables (zona pública), luego es Objetivo (08:377-386), y los objetivos se eligen en A (06:10-12; 07:50-53). 08:646-651 lo confirma para cartas fuera del juego: hay objetivo en A, pero rige «en medida de lo posible». En la Mano las copias no se identifican (08:103-105) y la selección es de resolución (ECL-007 Q1). El argumento del registro («si fuera objetivo, sin Aliado jugable no podría usarse») no es motivo para retrasar la elección. Si el efecto de jugar es la única parte, el umbral del 0 % (06:3-8) ya impide jugar la fuente sin candidata, se elija en A o en E. Si hay otras partes, la excepción de fuera del juego de ECL-019 Q1 permite usarla. El resultado práctico solo cambia en **cuándo** se fija y se hace pública la carta: en A, visible en el Paso D, de modo que el rival puede responder (desterrarla del Cementerio, etc.).

**Q2.** «Puedes Desterrarlo de tu Cementerio y pagar un Oro para…» es un coste de una segunda habilidad («Puedes [coste] para [efecto]») que funciona desde el Cementerio, como autoriza 7.3 («a menos que especifique lo contrario»). «-lo» no se resuelve por género, porque Juramento y Aliado son masculinos (el registro dice lo contrario y se equivoca). Se resuelve por estructura: la frase es independiente del primer efecto, y el Aliado resuelto está en juego, no en un Cementerio. Es el propio Juramento.

**Q3.** La segunda frase no tiene sujeto: «jugar cartas sin pagar su coste cuesta…». Por 08:230-232 afecta a cada jugador, incluido el controlador. «Mientras esté en tu Reserva» solo fija dónde funciona. Contraste: la primera frase sí lleva sujeto («Sólo puedes controlar»). El recargo es un coste adicional (06:19-22; 08:390-392) y se paga también con el coste alternativo de Azazel (CP-066).

**Q4.** Sí, cualquiera, por ECL-011 P1 (que cita #094 expresamente). Es una sola carta, así que «del mismo Cementerio» no restringe nada. El Aliado del Cementerio rival entra bajo control de quien juega el Juramento y, al salir, va a las zonas de su dueño (08:129-131, 220-221).

## Respuesta
1. **Zona pública (Cementerio, Destierro, propios o rivales, «un Cementerio», «los Cementerios»):** la carta a jugar es **objetivo**, se elige en el **Paso A** de la carta o habilidad fuente y es pública en su Paso D. En el Paso E se revalida (sigue en esa zona, cumple el filtro y se puede jugar ahora). Si no, esa parte falla (CP-041) y el resto se resuelve. Con «hasta» o «puedes» propio se puede elegir 0. Sin candidata, la fuente no se puede jugar si esa es su única parte (06:3-8). Si tiene más partes, se puede usar por la excepción fuera del juego de ECL-019 Q1.
   **Zona privada (Mano):** no hay objetivo; se elige en el **Paso E** (ECL-007 Q1). Si el efecto es obligatorio y hay una carta jugable, se juega. No existe el «fallar voluntariamente» de Buscar (08:67-69 solo lo concede a Buscar). Si se elige menos por escasez, se muestra la zona (ECL-007 Q1.5c).
   **Mixto** («de tu mano o de un Cementerio», #001/#015/#028): en A se declara la rama. Con Cementerio, se fija el objetivo; con Mano, se elige en E. Confianza baja (ver preguntas).
2. **#094: «Desterrarlo» = el propio Juramento**, como coste de su activada desde tu Cementerio. Coincide con lo implementado.
3. **#208: afecta a ambos jugadores** (08:230-232). Coincide con lo implementado. Con dos #208, una en cada Reserva, cada jugada sin pagar su coste suma +2 (dos efectos independientes; lectura literal acumulativa).
4. **#094: cualquiera de los dos Cementerios**, una carta. Coincide con lo implementado y con ECL-011 P1.

**¿Debe cambiar el motor?** Sí en Q1, para los orígenes públicos. No en Q2, Q3 y Q4 (salvo comprobar el caso de dos #208).

## Confianza: Q1 público media-alta (08:67-70, 377-386 y 646-651 convergen; ECL-011 P1 ya lo adoptó) · Q1 Mano alta (adoptado) · Q1 mixto baja · Q2 alta · Q3 media-alta (acumulación de dos #208: media) · Q4 alta.

## Alternativas descartadas y riesgo si fueran las correctas
- **Elegir en E desde el Cementerio (lo actual):** deja fuera de alcance la respuesta del rival en el Paso D contra la carta elegida y contradice ECL-011 P1. Si fuera la correcta, solo cambiaría el momento de la elección. El umbral sería el mismo.
- **«Desterrarlo» = el Aliado:** imposible en el caso normal, porque el Aliado está en juego. Solo tendría sentido si el Aliado fue Anulado y volvió a tu Cementerio, y esa lectura rompe la estructura «Puedes [coste] para [efecto]».
- **#208 solo para el oponente o solo para su controlador:** el texto no tiene sujeto. 08:230-232 lo descarta.

## Contrato técnico sugerido para el motor (no normativo)
- En `efectos.jugar` con `origen` público (`cementerio`, `destierro`, `*_rival`, `cementerios`, o una lista sin `mano`): exponer una **ranura de objetivo** en `_ranuras_de_habilidad` / `_candidatas_ranura_talisman`. Candidatas: cartas de la zona que cumplen `filtro` y se pueden jugar ahora (consulta pura `jugables_por_efecto`). `minimo` 1 salvo `opcional`/«hasta» (0). La ranura queda marcada «fuera del juego» a efectos de la excepción de ECL-019 Q1.
- Paso E: jugar la carta fijada por la ruta común `_jugar_carta`, sin volver a preguntar. Si ya no es válida, CP-041 (registrar `jugar_no_realizada`, sin cobro).
- `origen: mano`: sin cambios (elección en E).
- Origen mixto: la rama se declara en A (aplazar hasta que el usuario decida).
- La consulta debe seguir siendo pura (`acciones_legales`, `puede_pagar_accion`).

## Casos de prueba sugeridos (entrada → resultado esperado)
1. #094 con un Aliado de coste 2 en el Cementerio rival → objetivo en A, visible en el Paso D; el Aliado entra bajo control del jugador de #094; al destruirse va al Cementerio rival.
2. #094 en el que el rival, en el Paso D, destierra el Aliado objetivo → en E no se juega nada, no se cobra nada al Aliado y el Juramento va al Cementerio.
3. #094 sin ningún Aliado de coste ≤2 jugable en ningún Cementerio → no se ofrece (`acciones_legales` sin él; estado, log y RNG intactos).
4. #094 con dos candidatas en Cementerios distintos → elegir una en A; sin selección explícita, la jugada se rechaza antes de pagar.
5. #094 en tu Cementerio: activar «Desterrarlo + 1 Oro» → se destierra el Juramento y se buscan hasta 2 cartas de distinto nombre en el Castillo rival.
6. #208 en tu Reserva y Azazel jugado por ti con su coste alternativo → paga 1 Oro; el mismo caso para el rival → también paga 1.
7. Una #208 en cada Reserva y una jugada sin pagar su coste → recargo 2.
8. Efecto «juega un Aliado de tu mano» → sin objetivo en A; elección en E; sin carta jugable y efecto obligatorio → se muestra la Mano.

## Preguntas que solo el usuario puede decidir (si las hay)
1. **(Estructural)** ¿Se adopta Q1 (objetivo en el Paso A para jugar desde zona pública) y se corrige F3 etapa 5? Afecta a #094 y a futuras cartas (#062, #001…).
2. Origen mixto «de tu mano o de un Cementerio»: ¿declarar la rama en A (sugerido) o elegir todo en E?
3. #208 duplicada (una por jugador): ¿recargo acumulativo +2 (sugerido) o +1?

— Especialista Claude
