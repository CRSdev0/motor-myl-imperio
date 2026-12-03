# ECL-014 — Agrupar y Exhumar: dudas de F3 etapas 3–4 y revisión de CP-051 a CP-054
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-09. Interpretación de IA; no ruling oficial.
Consulta origen: `Documentacion/jugabilidad/F3_etapa_3_4.md`, «Dudas» 1–5, y revisión de CP-051, CP-052, CP-053 y CP-054.

## Pregunta

1. «Agrupar un Oro» (#124 Castiel, #206 Tumba de la Esperanza): ¿puede ser un Oro del oponente?
2. Activadas sin «En tu Vigilia» (segunda activada de #144 Magog y de #190 Laboratorio Maldito): ¿cuándo pueden usarse? Se pide una regla general para todo el catálogo.
3. #124 Castiel, salida («puedes Barajar…»): ¿equivale a modelarla como «hasta una carta»?
4. ¿Es correcto que Exhumar no se ofrezca en el Paso D ni para Talismanes con objetivos de declaración?
5. Revisión de CP-051 a CP-054 frente a ECL-008, ECL-009, ECL-013 y el DAR.

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- `docs/dar/secciones/05_fases.md:14-22` (Agrupación), `:27-39` (Vigilia; B.4), `:74-91` (Guerra), `:111-122` (Fase Final; término del turno).
- `docs/dar/secciones/06_jugar_cartas.md:10-13` (Paso A), `:26-27` (Paso D), `:34-36` (la carta permanece en su zona).
- `docs/dar/secciones/07_habilidades.md:7-11` y `:15-17` (7.1), `:20-24` y `:37-44` (7.2), `:46-49` y `:61-62` (7.3), `:67-75` (7.4), `:78-84` (7.5).
- `docs/dar/secciones/08_glosario.md:3-9` (Agrupar), `:10-21` (Afectar), `:99-105` (Copia), `:106-122` (Condición), `:123-134` (Controlador), `:218-221` (Dueño), `:233-256` (Exhumar), `:289-295` (Hasta), `:371-376` (Mover), `:445-466` (Respuesta).
- Textos (`myl_vigilantes.sqlite`): #124 Castiel («Cuando entra o sale del juego, puedes Barajar una carta oponente de coste 3 o menos. En tu Fase Final, puedes Barajar una carta de tu mano para agrupar un Oro.»); #206 Tumba de la Esperanza («En tu Fase Final, puedes Desterrar una carta de tu mano para agrupar un Oro.»); #243 Gehena («En tu Fase Final, agrupa un Oro y Roba una carta.»); #061 Sexto Sello («Si es Anulado agrupa dos Oros.»); #144 Magog; #190 Laboratorio Maldito; #108 Lanza del Juramento («un Oro oponente no puede ser agrupado»); #096 Expulsar el Mal; #300 Lucifer, el Caído; Talismanes con Exhumar #105, #135, #241, #242, #277/#293.
- Criterios: ECL-004 Q3–Q4 y `F1_adopciones.md:27-55`; ECL-005:200-210 (Q10); ECL-008 D11 (`:120-145`); ECL-009 D3/D7; ECL-010 E.ANULADO (`:244-275`) y `F4_adopciones.md`; ECL-013 y `F3_adopciones.md`; fichas CP-051 a CP-054; `F3_etapa_3_4.md`.
- Código (solo lectura, para contrastar): `myl/engine/game.py:4928-4994` (`MOMENTOS_ACTIVACION`, `_momentos_de`, `_ventana_activacion`), `:12138-12190` (`_ventana_exhumar`, `_validar_via_exhumar`); `datos/programas/F3_agrupar_exhumar.json`. Ningún fragmento de `datos/programas/` declara `momentos`: 28 activadas conectadas, de las que 9 dicen «En tu Vigilia» (#016, #076, #142, #143, #144, #182, #188, #190, #204).

## DAR literal (citas breves)

- Agrupar: mover «las cartas de Oro en la Zona de Oro Pagado a la Reserva de Oro por efecto de habilidades que permitan Agrupar cartas» (`08:4-6`). No menciona al propietario.
- Mover: las cartas «sólo pueden moverse en las Zonas dentro del Juego del controlador de la carta» (`08:372-374`). No se puede elegir como objetivo una carta que ya está en la zona de destino (`08:375-376`).
- Controlador: una carta en el Oro Pagado del oponente la controla el oponente (`08:125-126`).
- Afectar: cambiar la zona de una carta la afecta (`08:16`); la facultad de agruparse es afectable (`08:12`).
- 7.2: las activadas se pueden utilizar «en cualquier momento a voluntad de su controlador» (`07:22-23`), y la prueba para reconocerlas es si puedes usarla «en el momento en el que tú quieras dentro de la Vigilia o Guerra de Talismanes» (`07:37-40`).
- Vigilia: «El jugador activo puede jugar cartas o utilizar habilidades» (`05:39`). Guerra: «Pueden jugarse cartas y utilizarse habilidades que puedan ser usadas en esta fase», con prioridad alterna (`05:77-79`, `:89-91`).
- 7.3: para usar una habilidad deben cumplirse sus condiciones, «la fase correcta, etc.» (`07:46-49`).
- Hasta: el controlador puede elegir 0, y entonces el efecto «se considera cumplido en un 100%» (`08:290-293`).
- 7.4: el jugador activo declara las disparadas que usará y luego lo hace el oponente (`07:67-71`).
- Exhumar: «se deben respetar todos los tiempos normales para jugar una carta de ese tipo» (`08:243-244`); «Exhumar es una condición de juego» (`08:237`); una carta que otro efecto deja jugar desde el Cementerio no se considera con Exhumar (`08:255-256`).
- Paso A: «se seleccionan los objetivos en caso de ser necesarios» (`06:10-11`). Paso D: cada jugador puede jugar «sólo una carta o utilizar una habilidad "En respuesta", Anulación o prevención» (`06:26-27`).
- Condición: las condiciones se cumplen en el Paso A y permanecen hasta el E «incluso si la carta pierde su habilidad en el proceso» (`08:109-110`).
- Perder la habilidad afecta a «toda la caja de texto» (`07:15-17`).
- Agrupación, paso 1: «Concluyen los efectos que digan "hasta el próximo turno"» (`05:20-22`). Término del turno: `05:118-122`.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **ECL-004 Q4 (adoptado, `F1_adopciones.md:47`)**: «En la Guerra, ambos jugadores pueden … activar habilidades». Su contrato técnico (`ECL-004:169`) fija `momentos` = `{"vigilia_propia", "guerra"}` **por defecto**. **El motor no lo respeta**: `_momentos_de` devuelve solo `{"vigilia_propia"}` cuando falta la clave (`game.py:4936-4937`), y el comentario de `game.py:4929` atribuye ese valor a ECL-004 Q4. Ver Q2.
- **ECL-008 D11 (`:137`)**: «#124, #206 y #243 solo pueden elegir un Oro que esté en Oro Pagado». No limita el propietario.
- **ECL-005 Q10 (`:209`)**: «#061 agrupa dos Oros, cualesquiera».
- **ECL-010 E.ANULADO (adoptado, `F4_adopciones.md:3`)**: «#061: agrupa hasta dos Oros **de su Oro Pagado**». Contradice a ECL-005:209 y es la fuente de la limitación «propio» de CP-051. **Hay un conflicto entre dos dictámenes adoptados.**
- **CP-053 punto 4 / contrato**: en Magog, «un Oro» es cualquier Oro en juego, «propio o rival». Es incoherente con CP-051 punto 2, que lee el mismo sintagma como «Oro propio».
- ECL-009 D3/D7, ECL-013 Q2/Q5 y CP-048: se respetan (Q5).

## Interpretación y razonamiento

### Q1 — «Agrupar un Oro»

1. La letra no restringe. «Un Oro» no lleva calificador. Donde el catálogo quiere limitar, lo dice: #108 dice «un Oro **oponente**» y #190 dice «un Aliado de **tu** Cementerio».
2. Ninguna regla general lo limita a los propios. Mover (`08:372-374`) solo exige que el movimiento ocurra dentro de las zonas del **controlador de la carta**. Agrupar un Oro rival lo lleva del Oro Pagado rival a la Reserva rival, ambas zonas de su controlador, así que es legal. Afectar (`08:14-15`) limita el alcance a las cartas en juego, no a las propias.
3. El proyecto ya leyó «un Oro» sin calificar como «cualquiera» en Magog (CP-053) y en ECL-005:209. Leerlo «propio» en Castiel crea una incoherencia interna sin apoyo textual.
4. Que agrupar un Oro rival rara vez le convenga a quien lo hace no es razón para prohibirlo: no se ajustan reglas por equilibrio. Hay usos reales: #243 es obligatoria, y hay Oros con habilidad que depende de la Reserva.
5. Como cambiar la zona de una carta la afecta (`08:16`), agrupar un Oro rival es afectar una carta oponente. Se aplican sus inmunidades del tipo «no puede ser afectada por efectos oponentes» y la prevención correspondiente.
6. #243 Gehena es obligatoria: si el único Oro agrupable es del rival, hay que agrupar ese, porque los efectos se resuelven en la medida de lo posible (`07:9-11`). Si hay varios, elige el controlador del efecto.

### Q2 — Momentos por defecto de una activada

1. 7.2 define la activada por su libertad de uso «dentro de la Vigilia o Guerra de Talismanes» (`07:37-40`). La Vigilia es del jugador activo (`05:39`). La Guerra admite a los dos jugadores con prioridad (`05:77-79`, `:89-91`).
2. ECL-004 Q4, adoptado, ya extrajo de ahí la regla y la plasmó en el contrato: por defecto Vigilia propia y Guerra, sin Vigilia rival. El motor se quedó en la mitad: solo Vigilia propia. **La implementación contradice un criterio adoptado; no hay duda nueva que resolver.**
3. «En tu Vigilia» es una condición de fase (`07:48-49`) que **excluye** la Guerra (también la propia, porque la Guerra es un paso de la Batalla Mitológica, no de la Vigilia: `05:5-12`).
4. «Una vez en tu turno» / «En tu turno»: Vigilia propia y Guerra del turno propio (como atacante), nunca en la Guerra rival (ECL-004 Q4.3).
5. El límite de usos por turno no cambia: 7.5 da una vez por turno por defecto (`07:83-84`) y el contador es por instancia (D3).
6. Ninguna activada libre se usa en la Agrupación, al comienzo de una fase, en los pasos C1, C2 o C4, en la Fase Final, en la Vigilia rival ni en el Paso D, salvo que su modo sea de respuesta (ECL-004 Q3). Las habilidades «En tu Fase Final, puedes…» (#124, #206) son disparadas (`07:41-44`).

### Q3 — Castiel en `salida`: «puedes» frente a «hasta una carta»

1. El resultado sobre el tablero coincide: o no se baraja nada, o se baraja una carta oponente de coste 3 o menos.
2. El procedimiento no coincide.
   - **«Puedes» (disparada opcional).** Si el jugador no la usa, no se declara (7.4, `07:67-71`): no hay Paso A–E, ni Paso D, ni evento de «habilidad utilizada», ni ventana de cancelación. Si la usa, tiene que elegir exactamente una carta. Sin candidatas, no puede usarse (7.3, «más de un 0 %», `07:47-48`).
   - **«Hasta una»** (`08:290-293`). La habilidad sí se usa aunque se elija 0: se declara, se considera cumplida al 100 %, puede cancelarse, abre su Paso D y cuenta como habilidad utilizada para las disparadas «cuando utilices una habilidad» y para las restricciones de uso.
3. Por tanto **no es equivalente** en general. Es tolerable de forma provisional solo porque el despachador de `salida` del motor no declara, no ordena por APNAP ni abre Paso D para ninguna salida (`F3_etapa_3_4.md`, duda 3). Con 0 elegidas, la salida de Castiel no deja rastro observable. Ese hueco general del despachador es el problema de fondo.
4. Para disparar la salida cuentan las características que tenía la carta en su zona de origen (`08:99-101`). Su controlador es quien controlaba a Castiel antes de salir (`08:133-134`, por analogía con el dueño en `08:220-221`).

### Q4 — Exhumar en el Paso D y con objetivos de declaración

1. **Paso D.** Exhumar no crea ni quita tiempos: usa «los tiempos normales para jugar una carta de ese tipo» (`08:243-244`). Desde la Mano, en el Paso D solo se puede jugar una carta de respuesta: anulación, prevención o «en respuesta» (`06:26-27`; ECL-004 Q3). Por tanto, un Talismán con Exhumar que sea respuesta válida **sí** podría exhumarse en el Paso D. El motor acierta hoy solo porque ningún Talismán con Exhumar del catálogo es de respuesta: #105, #135, #241, #242 y #277/#293 no anulan, no previenen ni dicen «en respuesta». El «Cancela el ataque» de #241 se juega en la Guerra, no en el D. Es correcto en la práctica y un defecto latente como regla.
2. **Objetivos de declaración.** No hay base para excluirlos. Los objetivos se eligen en el Paso A sea cual sea la zona de origen (`06:10-11`), y Exhumar solo cambia esa zona (`08:234`). La limitación del motor es técnica: `_validar_resolucion_talisman` solo aceptaba la Mano. **Es incorrecta como regla** y tendrá efecto real en F4: #135 («Baraja una carta oponente…»), #241 («Destierra una carta de coste 2 o menos»), #242 («Una carta en juego pierde su habilidad», «Destruye una carta…») y #277/#293 («Convierte un Oro o carta…») tienen objetivos y Exhumar. Si se conectan con `objetivos_declaracion` sin cambiar el motor, dejarán de ofrecerse por Exhumar en silencio.
3. Los tiempos que el motor sí aplica (`_ventana_exhumar`) son correctos: Aliados, Armas y Tótems en la Vigilia propia; Talismanes en la Vigilia propia o en la Guerra con prioridad, para ambos jugadores (ECL-004 Q4.1).

### Q5 — Revisión de CP-051 a CP-054

- **CP-051.**
  - Puntos 1, 3 y 4: correctos (`08:4-6`, `08:375-376`, `07:9-11`; ECL-008 D11).
  - **Punto 2 («Oro propio»): contradice la letra** (Q1), ECL-008:137 y ECL-005:209, y es incoherente con CP-053. Se apoya en ECL-010 E.ANULADO («de su Oro Pagado»), que no razona esa limitación. **Conflicto para elevar.**
  - Si se abre a ambos Oros, la regla «con tantas candidatas como `n` o menos se agrupan todas sin elegir» sigue valiendo para #061 y #243. En #124 y #206, con un Oro propio y uno rival, el jugador tiene que elegir.
- **CP-052.** Conforme a la letra: «se agrupan todas las cartas que deban y puedan agruparse» (`05:21-22`) y «a menos que algún efecto … no lo permita» (`05:17-18`, `08:7-8`). La prevalencia de la restricción es la de 7.4 (`07:72-75`). Ni ECL-008 ni ECL-013 lo contradicen. Sin objeciones.
- **CP-053.** La decisión es razonable y coincide con ECL-008 D11.
  - **La cita de la ficha es inexacta.** Dice que los efectos «hasta el próximo turno» concluyen «al comienzo de la Agrupación del beneficiario». `05:20-22` dice que concluyen en el paso 1 de la Agrupación, es decir, al comienzo del turno siguiente, sea de quien sea. «Del beneficiario» no está en el DAR. Esa es la regla de «hasta **tu** próximo turno» (#108, `07:82-83` solo lo pone como ejemplo de duración). La decisión no cambia, pero hay que corregir la cita.
  - El fin al terminar el turno N+1 en el paso c de la Fase Final (`05:118-122`, U2) es coherente.
  - Es coherente con ECL-008 P1: la restricción acompaña al Oro dentro del juego y se purga al salir.
- **CP-054.** Conforme a `08:233-256` y ECL-009 D3. Es coherente con ECL-013: el silencio quita Exhumar porque la pérdida afecta a toda la caja (`07:15-17`), y #300 puede silenciar en el Cementerio, lo que impide exhumar. `MarcoJugada.exhumada` fija la vía aunque la carta pierda la habilidad durante la jugada, que es lo que dicen `08:109-110` y `08:237` («Exhumar es una condición de juego»). Dos observaciones menores:
  - La cita «las habilidades concedidas se pierden al cambiar de zona (`08:101-102`)» **no es literal**. `08:101-102` dice que la carta pasa a ser «una copia distinta». Que lo concedido se pierda es inferencia (ECL-008 P1). Hay que reformular la cita.
  - Caso límite: #190 concede Exhumar a un Aliado del Cementerio, se exhuma y se anula. La carta nunca dejó el Cementerio (`06:34-35`). Lo conservador es que conserve la Exhumar concedida por el turno y pueda reintentarse (`08:245-247`). Confianza baja. Si `mover()` renueva aquí la copia, se pierde el reintento.

## Respuesta

1. **Sí: «agrupar un Oro» admite un Oro del oponente** que esté en su Oro Pagado. Lo mismo vale para #243 (obligatoria) y #061. El controlador del efecto elige. El motor debe cambiar (`efectos._candidatas_agrupar` y la condición `oro_agrupable`), pero choca con ECL-010 E.ANULADO (adoptado): **conflicto para elevar**.
2. **Regla general de momentos:**
   - Activada sin calificador temporal: en la Vigilia propia (B.4, sin marco abierto) y en la Guerra de Talismanes de **cualquier** turno cuando el jugador tiene la prioridad.
   - «En tu Vigilia»: solo la Vigilia propia.
   - «En tu turno» / «Una vez en tu turno»: Vigilia propia y Guerra del turno propio.
   - Nunca en la Vigilia rival fuera del D, ni en la Agrupación, los pasos C1, C2 y C4, la Fase Final o el Paso D (salvo un modo de respuesta).

   Es lo que ya adoptó ECL-004 Q4. **El motor debe cambiar**: el valor por defecto de `_momentos_de` pasa a `{"vigilia_propia", "guerra"}`, y las 9 activadas «En tu Vigilia» declaran `momentos: ["vigilia_propia"]`. La segunda de #144 y la de #190 pasan a usarse también en la Guerra.
3. **No es equivalente en general**: «puedes» no declara nada si no se usa; «hasta» declara y cuenta como uso. Es aceptable provisionalmente porque el despachador de `salida` no declara ninguna salida. Conviene que la salida adopte la declaración opcional común, y entonces Castiel debe usar `opcional`.
4. **Paso D: correcto en la práctica, no como regla.** Exhumar debe ofrecerse donde se ofrecería la carta desde la Mano, incluido el D si es respuesta válida. Hoy no afecta a ninguna carta. **Objetivos de declaración: incorrecto.** Hay que levantar la limitación a la Mano antes de conectar #135, #241, #242 y #277/#293 con objetivos.
5. CP-052 y CP-054: sin contradicciones (CP-054 con una cita que corregir). CP-053: decisión correcta y cita de `05:20-22` inexacta. **CP-051 punto 2 contradice el DAR y CP-053** (conflicto de la Q1).

## Confianza: media-alta — por pregunta

- Q1: media-alta. La letra es clara y no hay restricción general; la duda viene solo de un dictamen previo sin razonar.
- Q2: alta en la Guerra para ambos jugadores (literal y ya adoptado); media-alta en excluir la Vigilia rival (ECL-004).
- Q3: alta en que no es equivalente; media en la tolerancia provisional.
- Q4: alta en los objetivos de declaración; media en el Paso D, porque es hipotético hoy.
- Q5: alta en CP-052; media en el resto.

## Alternativas descartadas y riesgo si fueran las correctas

- **Q1: «un Oro» = propio** (lectura de ECL-010 y del motor actual). Se descarta porque no tiene apoyo textual y obliga a leer «un Oro» de dos maneras en la misma etapa. Riesgo bajo: rara vez conviene agrupar un Oro rival, salvo en #243, que es obligatoria.
- **Q2: solo la Vigilia propia** (motor actual). Contradice `07:37-40` y ECL-004. Riesgo medio: el defensor pierde interacción real en la Guerra (Magog destruiría un Aliado de coste 3 o menos en plena Guerra).
- **Q2: también la Vigilia rival** (ECL-004 Q4-alt). Descartada por `05:39`, como en ECL-004.
- **Q4: el Paso D no admite Exhumar por ser «otro tiempo».** Descartada: la regla remite a los tiempos de la carta, no a la zona.

## Contrato técnico sugerido para el motor (no normativo)

1. **Agrupar.**
   - `_candidatas_agrupar` recorre el Oro Pagado de ambos jugadores (filtro `controlador`: `cualquiera` por defecto; `propio` solo si el texto dice «tu Oro»).
   - `oro_agrupable` consulta ambos lados y sigue siendo pura.
   - Al resolver se revalida cada elegida y se respetan las inmunidades frente a efectos oponentes.
   - CP-051 punto 2 debe reescribirse cuando el usuario decida.
2. **Momentos.**
   - Por defecto, `_momentos_de(None) = {"vigilia_propia", "guerra"}`.
   - `momentos: ["vigilia_propia"]` en las activadas con «En tu Vigilia» (#016, #076, #142, #143, #144 primera, #182, #188, #190 primera, #204) y en cualquier carta nueva con ese texto.
   - `limite: "en_tu_turno"` filtra la Guerra rival.
   - Hay que regenerar las huellas de `tests/paso_d_referencia.json`, porque los bots tendrán más opciones en la Guerra.
   - Es un cambio estructural: hay que avisar al usuario (AGENTS.md §1.2).
3. **Salida.** Declaración opcional común (como la del ETB) con orden APNAP y Paso D. Castiel debe usar `opcional: true` sin `hasta`.
4. **Exhumar.**
   - `exhumables` se cruza con las mismas ventanas que la Mano, incluida la `RESPUESTA` para las cartas de respuesta.
   - `_validar_resolucion_talisman` acepta el Cementerio como origen cuando la vía es Exhumar.
   - Prueba guardiana: todo Talismán con Exhumar y `objetivos_declaracion` debe ser exhumable en su ventana normal.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. P1 con #124 en su Fase Final, sin Oro propio en el Oro Pagado y con un Oro de P2 en el Oro Pagado de P2 → se ofrece la habilidad; al resolver, el Oro de P2 pasa a la Reserva de P2.
2. Lo mismo con un Oro propio y uno rival en el Oro Pagado → elección explícita por UID; sin selección, rechazo previo sin mutación.
3. #243, con solo Oros rivales en el Oro Pagado → agrupa uno rival (obligatoria).
4. Oro rival inmune a efectos oponentes → no es candidato.
5. P2 defensor con #144 en la Guerra del turno de P1, con prioridad → se le ofrece «Destruir un Aliado de coste 3 o menos»; la primera activada de Magog («En tu Vigilia») no se ofrece ni en esa Guerra ni en la propia.
6. P1 con #190 en su propia Guerra → se ofrece la segunda activada y no la primera.
7. Vigilia de P1: P2 con #144 → `acciones_legales(P2) == []` fuera del D.
8. Castiel sale del juego sin cartas oponentes de coste 3 o menos → ningún evento de habilidad utilizada (hoy) y, con la declaración común, la habilidad no se ofrece.
9. Talismán de fixture con Exhumar y `objetivos_declaracion` en el Cementerio, en la Vigilia propia → se ofrece; los objetivos se eligen en el Paso A; al terminar va al Destierro.
10. Talismán de fixture con Exhumar y modo de anular en el Cementerio, en el D de una carta rival → se ofrece como respuesta.
11. Aliado con Exhumar concedida por #190, exhumado y anulado → vuelve a ser exhumable ese turno (confianza baja; confirmar el comportamiento de `mover()`).
12. #300 silencia un Aliado con Exhumar en el Cementerio → no es exhumable.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **Q1 / conflicto ECL-005:209 frente a ECL-010 E.ANULADO.** ¿«Agrupar un Oro» o «agrupa dos Oros» incluye Oros del oponente? El Especialista dice que sí; el motor y CP-051 dicen solo los propios.
2. **Q2.** Autorizar el cambio estructural del valor por defecto de `momentos` (afecta a 19 activadas conectadas y a las huellas de las partidas). El criterio ya está adoptado (ECL-004 Q4); falta autorizar su aplicación.
3. **Q3.** Prioridad de la declaración opcional común para las disparadas de `salida`.

— Especialista Claude
