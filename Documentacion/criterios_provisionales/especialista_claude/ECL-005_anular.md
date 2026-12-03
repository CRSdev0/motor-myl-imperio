# ECL-005 — Anular: momento, destino, «se considera jugada», costes e inmunidades
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no ruling oficial.
Consulta origen: F1 (`Documentacion/jugabilidad/F1_plan.md`) Q5, Q7, Q8, Q9, Q10, Q13

## Pregunta

- **Q5.** ¿Una habilidad disparada «cuando juegues…», que se resuelve en el Paso C, puede anular la carta? Si la carta queda anulada en C, ¿se abre igualmente el Paso D?
- **Q7.** Se anula un Talismán jugado desde el Castillo, que permanece físicamente ahí. Si es la última carta, ¿la derrota se produce al moverlo al Cementerio, igual que en su cierre normal (D25.5/CP-008)?
- **Q8.** ¿Cuál es el destino de una carta anulada cuyo texto dice «Cuando lo juegues, Destiérralo» o «Cuando se resuelva, Barájalo» (#041)? En general, ¿la anulada va siempre al Cementerio de su dueño?
- **Q9.** ¿Una carta anulada «se considera jugada»? ¿Cumple el «juega X» de Buscar→jugar y la condición de un «Luego»? ¿Cuenta para los cupos de jugadas y los contadores, como «por cada otro Sello que hayas jugado este turno» (#169)?
- **Q10.** ¿Se recupera algo del coste pagado (Oro, costes adicionales) cuando la carta es anulada?
- **Q13.** Las inmunidades («No puede ser Anulado», «sus habilidades no pueden ser canceladas»), ¿se comprueban al declarar la respuesta (la carta no puede elegirse como objetivo) o al resolverla? ¿Qué pasa si la inmunidad se gana o se pierde entre ambos momentos?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR**
- `docs/dar/secciones/06_jugar_cartas.md`:
  - :3-9: definición de jugar como *intentar* poner en juego o resolver.
  - :10-14: Paso A.
  - :13-22: Paso B, con el coste B1 que interactúa con «Anula una carta de coste X».
  - :23-25: Paso C.
  - :26-27: Paso D.
  - :28-33: Paso E.
  - :34-36: la carta permanece en su zona de origen.
  - :37-39: «siendo jugadas» de A a E; ejemplo «Juega un Aliado y Roba».
- `docs/dar/secciones/07_habilidades.md`:
  - :5-9: definición de efecto: «lo que ocurrirá si … Talismán no es Anulado».
  - :16-18: Regla de Oro.
  - :37-44: el ejemplo de 7.2, «Puedes Descartar una carta para Anular un Talismán», es una disparada.
  - :45-65: pasos de 7.3.
  - :72-77: prioridad del efecto en negativo.
- `docs/dar/secciones/08_glosario.md`:
  - :29-35: Anular.
  - :73-81: Cancelar.
  - :99-102: Copia.
  - :106-122: Condición.
  - :145-171: Coste, coste alternativo y coste adicional.
  - :218-221: Dueño.
  - :222-224: Efecto.
  - :233-256: Exhumar.
  - :339-348: Luego.
  - :377-386: Objetivo.
  - :412-415: Prevenir.
  - :445-466: Respuesta.
  - :467-474: Restricción.
  - :485-491: Resolver.
  - :570-602: Anexo 2, con Jaculus y Bifrost/Seiryu.
- `docs/dar/secciones/00_cambios_recientes.md:26-31`: condiciones para responder.
- `docs/dar/secciones/02_zonas.md:11`: derrota con el Castillo vacío.

**Criterios del proyecto**
- `Documentacion/02_decisiones.md`:
  - :351-376: D20.
  - :511-556: D25, con el criterio del especialista, puntos 1-7.
- `Documentacion/criterios_provisionales/antecedentes_especialista_A/inventario.md`:
  - :62-71: CP-008.
  - CP-009.
  - :302-311: CP-028.
- `Documentacion/criterios_provisionales/CP-001_opcionalidad_habilidades_simultaneas/caso.md`.
- `Documentacion/criterios_provisionales/antecedentes_especialista_A/consultas_historicas.md`:
  - A-D02-D14.4 (:391-398).
  - A-D03-D17.2 (:479-486).
- `Documentacion/04_reglas.md:52-54`.
- `Documentacion/jugabilidad/F1_plan.md`, completo.

**Código** (solo lectura, para coherencia): `myl/engine/game.py:7975-8040` (`_finalizar_talisman_jugado`) y `myl/engine/cards.py:240-245` (`anulada`, `jugandose`).

**Cartas** (`myl_vigilantes.sqlite`, en lectura; texto literal abreviado)

Anulan:
- #041 Visión de Enoc (Talismán 1): «Única. Cuando se resuelva, Barájalo en tu Castillo. Anula un Talismán de coste 2 o menos o prevén que un Aliado sea afectado por un efecto oponente…».
- #199 Voces de Hielo (Talismán 1): «…Destruye una carta de coste 2 o menos o Anula un Tótem de coste 2 o menos. Baraja hasta tres cartas de tu Cementerio…».
- #272 y #290 Sacrificio Solar (Talismán 0): «Única. Anula o cancela la habilidad de una carta de coste 0 o jugada sin pagar su coste este turno…».
- #021/#040 Gran Diluvio: «Anula una carta que no sea Aliado, Destierra esa carta y tres cartas del tope de un Castillo».
- #096 Expulsar el Mal: «Anula una carta con Exhumar y Destierra esa carta…».
- #166 Canto de los Serafin: «Anula una carta oponente. Si es un Aliado, puedes ponerlo en juego como un Aliado sin habilidad bajo tu control…».
- Habilidades «Puedes [coste] para Anular»: #002/#030 Ángel Gabriel, #141 Armadura Celestial, #206 Tumba de la Esperanza, #211 Santa Diestra, #238 Brujas de Belial, #250 La Última Bestia, #256/#294 Cañón Helios y #258 Ciudad de los Césares.

Inmunidades y prevención de la anulación:
- #275 Aniquilar Titanes (Talismán 1): «No puede ser Anulado. … Cuando se resuelva, conviértelo en un Oro sin habilidad y ponlo en tu Oro Pagado».
- «No puede ser Anulado/a»: #019/#038 El Gran Descenso, #042 Septimo Sello, #101 Juicio de Metatrón, #135 Despertar de Behemot y #162 Antipas.
- Inmunidad condicional: #136 Fin de Travesía («Si atacaste en tu anterior turno, este Talismán no puede ser Anulado ni prevenido»).
- Inmunidad otorgada a la jugada:
  - #058 El Dragón Emerge: «…juégalo… Ese Aliado no puede ser Anulado y sus habilidades no pueden ser canceladas este turno».
  - #095 Orden Restaurado.
  - #112 Diadema Angelical.
  - #113 Corona de la Bestia («Cuando lo uses para pagar el coste de un Aliado…, ese Aliado no puede ser Anulado»).
- Inmunidad continua externa:
  - #230 Trono divino: «La primera Arma o Tótem de coste 2 o más que juegues en tu turno no puede ser Anulado».
  - #249 Ángel Samyaza: «Si tienes seis o más cartas en mano, tus cartas no pueden ser Anuladas».
- Prevención de la anulación: #167 Rugido de Titán y #228 Serafín.
- Coste adicional para anular: #286 Angelus.
- Inmunidad a la cancelación: #001/#015/#028 Miguel, #221 Was y #287 Espada Divina (condicional).

Destino propio:
- «Cuando lo juegues/juegues este Talismán, Destiérralo»: #020/#039, #192, #254/#292, #259 y #302. Con permiso de momento: #138 y #260.
- «…juégalo sin pagar su coste y Destiérralo»: #023/#059 Fuego Purificador y #280 Transformación.
- «Cuando se resuelva, Barájalo…»: #041 y #251.
- «Cuando se resuelva, conviértelo…»: #275 y #289.
- Exhumar: #135, #241, #242 y #277.

«Si es Anulado»: #037 Juicio de Vigilantes («genera un Oro por el turno»), #061 Sexto Sello («agrupa dos Oros») y #277/#293 Acabar la esperanza («genera un Oro y Roba una carta»).

Contadores de jugadas:
- #169 Primer Sello: «…una por cada otro Sello que hayas jugado este turno…». Igual en #042 y #061.
- #080 Armaros («Si jugaste Aliados…») y #155 Yehadiel («…como Talismanes y Aliados hayas jugado este turno»).
- #109 Cetro Demoniaco y #298/#299 («…jugaste … en tu turno anterior»).
- #116 Tablas del Juramento: «Cuando tu oponente juegue una carta sin pagar su coste impreso por segunda vez… No se puede … jugar cartas sin pagar su coste más de una vez por turno».

Disparadas de Paso C por jugar: #006/#050 Ángel Jofiel («cuando juegues un Tótem…») y #071 Camael («cuando juegues un Arma…»). Ninguna carta del catálogo tiene una disparada «cuando se juegue X» cuyo efecto sea anular esa jugada.

## DAR literal (citas breves)

- **06:28-29**: «si la carta fue Anulada es puesta en el Cementerio de su dueño a menos que se especifique lo contrario».
- **06:34-36**: las cartas «permanecen en la zona desde la que se juegan hasta resolverse».
- **06:37-39**: «siendo jugadas desde el paso A hasta el paso E». En el ejemplo «Juega un Aliado y Roba una carta», el robo ocurre tras el paso E «independiente de si fue anulado o no».
- **06:3-5**: jugar es «la acción de intentar poner una carta en juego o resolver su efecto, pagando sus costes asociados».
- **06:16-18**: el coste B1 «es el coste de la carta que se está jugando y que interactúa con otros efectos (Anula una carta de coste X…)».
- **06:26-27 (Paso D)**: cada jugador podrá «jugar sólo una carta o utilizar una habilidad "En respuesta", Anulación o prevención».
- **08:30-34 (Anular)**:
  - Es «evitar que un Talismán se resuelva o que un Aliado, Arma o Tótem entre en juego».
  - «Sólo se puede Anular una carta en el momento que es jugada y luego de que se hayan pagado todos sus costes».
  - «Esa carta va directamente al Cementerio de su dueño sin efecto (excepto casos especiales…)».
  - «Aunque una carta sea Anulada, se considera jugada para los efectos del juego».
- **08:74-76 (Cancelar)**: «Todos los costos pagados … no se recuperarán y la habilidad se considera utilizada».
- **08:109-114 (Condición)**:
  - «Las condiciones se cumplen en el paso A y permanecen hasta resolver en el paso E incluso si la carta pierde su habilidad…». Ejemplos: «reduce su coste en un Oro» o «sus habilidades no pueden ser canceladas».
  - Las condiciones que cambian de zona una carta que se está jugando se resuelven «como un reemplazo a su Zona de destino fuera del juego una vez termina de jugarse en el paso E».
- **08:118-120**: «Cuando lo juegues, Destiérralo» aparece como ejemplo de *condición*.
- **08:237, 245-248 (Exhumar)**:
  - «Exhumar es una condición de juego».
  - La carta exhumada «puede ser Anulada normalmente…; se podrá volver a intentar jugarla de nuevo si … puede pagar sus costes».
  - «Los Talismanes jugados con Exhumar, se Destierran incluso si son Anulados».
- **08:340-343 (Luego)**: «se debe resolver lo que está antes del luego para hacer lo segundo; si no se puede resolver en su totalidad tampoco…».
- **08:451-454, 460-466 (Respuesta)**:
  - «el estado de juego debe ser el correcto». No se puede cancelar con Red de Plata una habilidad que no puede ser cancelada, aunque otra parte del efecto pueda resolverse.
  - 00:27-31 lo reitera: debe poder ser respondida «(anulada, cancelada, prevenida…)».
- **08:486-488 (Resolver)**: «Cuando una carta … no fue anulada…, esta se resuelve en el paso E».
- **07:7-8**: efecto es «lo que ocurrirá si … Talismán no es Anulado».
- **02:11**: «Si en algún momento del juego, no tienes cartas en el Mazo Castillos, pierdes el juego».
- **08:597-598 (Anexo 2)**: «Seiryu no podrá ser Anulado al momento de jugarse puesto que Bifrost aún tenía habilidad».

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **D25 (puntos 1, 5 y 6) / CP-008.** La carta `jugandose` permanece en su origen y cuenta para el Castillo vacío. La derrota se produce en el cierre físico (`cierre_jugada=True`). **Se respeta y se extiende** al cierre de una jugada anulada (Q7).
- **D20 / CP-028.** «Luego» exige que la primera parte termine de forma observable, y los formatos de resultado sin criterio quedan indeterminados. **Se respeta.** Este dictamen propone un formato explícito, «jugada completada, anulada», para que D20 lo pueda reconocer. No toca el fallo voluntario de Buscar (CP-028 sigue pendiente).
- **CP-001.** Bloque de disparadas del Paso C: declarar un subconjunto y ordenarlo, primero el jugador activo y luego el oponente. **Se respeta.** Una hipotética disparada anuladora del Paso C seguiría ese bloque.
- **F1_plan.md.** Decisiones del director: «anular marca el marco; en el Paso E la carta va al Cementerio sin programa ni ETB»; «cuenta como jugada y su coste no se devuelve»; los campos `destino_si_anulado` e `inmunidades`. **Coinciden** con este dictamen. Se precisan matices sobre el destino (Q8) y las inmunidades (Q13).
- **A-D02-D14.4 (antecedente de Especialista A, no validado).** Una carta con «No puede ser Anulado» no puede seleccionarse con Visión de Enoc. **Coincide** con este dictamen.
- **A-D03-D17.2 (antecedente de Especialista A, no validado).** Sostiene que #167 Rugido de Titán «se auto-protege» de la anulación. **Hay una posible tensión** con 07:7-8 y 08:222-224, porque el efecto de un Talismán solo existe si no es anulado y la prevención de Rugido se aplica en su propio Paso E, después del Paso D. No lo sustituyo; ver «Preguntas que solo el usuario puede decidir».
- `Especialista/COMPENDIO_REGLAS_IMPERIO_VIGILANTES.md:155-164, 232` (antecedente) dice que no se devuelven costes y que la anulada se considera jugada. Coincide.

## Interpretación y razonamiento

### Q5 — Anular en el Paso C y existencia del Paso D

1. **Cuándo se permite anular.** El Glosario fija dos requisitos: la carta «es jugada», es decir, está entre A y E (06:37), y los costes ya están pagados (08:31-32). El Paso C cumple ambos. **Nada en el DAR literal reserva la anulación al Paso D.** El Paso D la menciona como una de las cosas que *se pueden* hacer allí (06:26-27), no como la única ventana.
2. **Dónde se usan las habilidades anuladoras.** 7.2 clasifica «Puedes Descartar una carta para Anular un Talismán» como disparada (07:41-44). Lo hace para distinguirla de las activadas, porque no puede usarse a voluntad. No dice en qué paso se usa. El Paso D, en cambio, nombra expresamente «utilizar una habilidad … Anulación». Por eso interpreto que las habilidades opcionales «Puedes [coste] para Anular…» del catálogo (Gabriel, Cañón Helios, Santa Diestra, etc.) se usan como respuesta en el Paso D, igual que las cartas anuladoras. Esto coincide con F1_plan. El Paso C queda para las disparadas cuyo evento es la propia jugada («cuando juegues un Tótem», #006; «cuando juegues un Arma», #071; #116).
3. **Una disparada del Paso C cuyo efecto anule la jugada** (texto hipotético del tipo «Cuando tu oponente juegue un Talismán, Anúlalo») podría anularla según la letra del Glosario. **No hay ninguna carta así en el catálogo actual.** El motor solo necesita no prohibir que el marco quede anulado antes del Paso D.
4. **El Paso D se abre aunque la carta esté anulada.** Los pasos A–E son secuenciales e incondicionales (06:10-33), y la carta sigue «siendo jugada» hasta E. Pero una **segunda anulación de la misma carta no es una respuesta legal**: la jugada ya no puede ser anulada y el estado de juego no es el correcto (08:460-466; 00:27-31). Anularla de nuevo produciría un 0 %. Siguen siendo legales otras respuestas cuyo evento es «que tu oponente juegue una carta», como #280 Transformación, que elige una prevención. Esas respuestas no dependen de que la carta llegue a resolverse.
5. **La anulación no se puede deshacer después de resuelta.** Una prevención de la anulación (#228 Serafín, #167) debe jugarse *en respuesta a la anulación*, en el Paso D de la habilidad o carta anuladora (08:412-415: prevenir es impedir que ocurra). Una vez resuelta la anulación, el Paso D de la carta anulada ya no sirve para revertirla.

### Q7 — Talismán anulado jugado desde el Castillo

1. **Dónde está la carta.** 06:34-36 dice que la carta permanece en su origen. La anulación solo marca la jugada y el movimiento ocurre en el Paso E (06:28). El «va directamente al Cementerio» de 08:32 significa *sin resolver ni producir efecto*; no significa un movimiento inmediato en el Paso D. El Paso E fija dónde ocurre.
2. **Cuándo se produce la derrota.** D25.5/CP-008 ya establecen que la carta protegida cuenta físicamente y que la derrota llega con su traslado de cierre. La causa de la derrota (02:11) es el Castillo vacío, no el motivo del traslado. Por tanto, la derrota se produce **al moverla en el Paso E a su destino de anulación**: el Cementerio, o el Destierro si hay una excepción de Q8. Ocurre igual que en el cierre normal.
3. **Ejemplos y alcance.** Lo mismo vale para un Aliado o una Arma jugados desde el Castillo mediante Buscar→jugar, por ejemplo una Arma buscada por el ETB de #071 Camael. Pierde el jugador al que pertenece ese Castillo.
4. **Lo que se corta tras la derrota.** Se cortan las continuaciones exteriores, como el «y Roba» del programa que jugó la carta, siguiendo el criterio actual de `_finalizar_talisman_jugado` (`abortada_derrota`).

### Q8 — Destino de la carta anulada

1. **Regla por defecto.** La carta va al Cementerio de su **dueño** (06:28; 08:32-33; 08:219-221), aunque se haya jugado desde una zona rival (por ejemplo, #008/#017 Lucifer juega desde el Destierro oponente). No vuelve a su zona de origen.
2. **«Cuando lo juegues, Destiérralo» y variantes con «…y Destiérralo» en el permiso de juego.** El Glosario usa ese texto como ejemplo de **condición** (08:118-120). Las condiciones se cumplen en A, permanecen hasta E aunque la carta pierda su habilidad (08:109-111) y, si cambian de zona la carta jugada, actúan como **reemplazo del destino** «una vez termina de jugarse en el paso E» (08:112-114). La carta anulada también termina de jugarse en E. Este es el caso exacto que el Glosario resuelve para Exhumar, que también es condición (08:237): «se Destierran incluso si son Anulados» (08:247-248). Es el «a menos que se especifique lo contrario» de 06:28. **Destino: Destierro.**
3. **«Cuando se resuelva, Barájalo/conviértelo…»** (#041, #251, #275, #289). Anular es «evitar que un Talismán se resuelva» (08:30). Una carta anulada **no se resuelve** (08:486-488) y va «sin efecto» (08:32-33). El disparador nunca ocurre. **Destino: Cementerio.** Visión de Enoc anulada va al Cementerio, no al Castillo; Los Olvidados anulado no se convierte en Tótem.
4. **Excepciones que impone el anulador.** La Regla de Oro (07:16-18) y el «excepto casos especiales» de 08:33 cubren estos textos:
   - #021 Gran Diluvio y #096 Expulsar el Mal llevan la carta al **Destierro**.
   - #166 Canto de los Serafin pone el Aliado anulado **en juego bajo el control del anulador**, sin habilidad.
   - Estas instrucciones actúan sobre una carta que se está jugando con autorización expresa (06:34-36), y su cambio de zona se aplica en el cierre del Paso E (08:112-114).
5. **Exhumar en Aliados, Armas y Tótems.** Van al **Cementerio**: 08:245-247 dice que pueden volver a intentar jugarse, lo que presupone que vuelven allí.
6. **Varias excepciones a la vez.** Ocurre muy pocas veces. Para el contrato técnico propongo esta prioridad: la instrucción expresa del anulador, luego la condición de juego de la carta (Exhumar o «Destiérralo»), luego el Cementerio. Los reemplazos genéricos no se encadenan (08:436).

### Q9 — «Se considera jugada»

1. **Base literal.** 08:34 dice que la carta anulada «se considera jugada para los efectos del juego». Además, jugar se define como un *intento* (06:3-5), y el ejemplo de 06:37-39 confirma que la parte posterior con «y» se ejecuta «independiente de si fue anulado».
2. **Buscar→jugar («busca X y juégalo»).** La orden «juégalo» se cumple cuando la jugada atraviesa A–E, aunque la carta sea anulada. **Atención:** si la jugada no llega a existir (no supera A/B porque no puede pagarse, o la búsqueda falla), no hay jugada que contar. Ese supuesto sigue regido por D20 y CP-028.
3. **«Luego».** Lo que va antes del Luego es *jugar*, y jugar está cumplido. Que el efecto de la carta jugada no se resuelva no impide la segunda parte. Para el DAR, la anulada «se considera jugada para los efectos del juego», y «Luego» es uno de esos efectos. Confianza algo menor que para «y», porque el Glosario de Luego habla de «resolver en su totalidad». Sin embargo, la carta exterior no ordena «resuelve X», sino «juega X».
4. **Contadores y cupos.** La carta anulada **cuenta** para:
   - «por cada otro Sello que hayas jugado este turno» (#169, #042, #061);
   - «Si jugaste Aliados…» (#080) y «como Talismanes y Aliados hayas jugado» (#155);
   - «jugaste … en tu turno anterior» (#109, #298, #299);
   - «jugada sin pagar su coste este turno» (#272);
   - el «por segunda vez» de #116 y su restricción «más de una vez por turno»;
   - restricciones del tipo «un Talismán por turno» (08:469-470).
   La palabra «**otro**» de #169/#042/#061 indica además que la carta que se está jugando ya cuenta para sí misma durante su propia resolución. Por eso el contador debe aumentar **al completarse el Paso B**, no en E.
5. **Lo que no cuenta.** Una jugada rechazada en A o B no ha ocurrido (08:168-171: sin pago no puede *intentarse*) y no cuenta. Una anulada nunca «entra en juego», así que no dispara «cuando entra en juego» ni cuenta para efectos de «entrar».
6. **Disparadas del Paso C.** Las disparadas por la jugada que ya se resolvieron en el Paso C (#006, #071, #116) no se deshacen si la carta se anula después en el Paso D.

### Q10 — Costes

1. **No hay base para devolver nada.** El Glosario Anular exige que los costes estén pagados *antes* de poder anular (08:31-32) y no prevé ninguna restitución. La regla análoga de Cancelar dice expresamente que los costes «no se recuperarán» (08:74-76). Exhumar confirma que, para volver a jugar la carta, hay que pagar de nuevo (08:246-247).
2. **Qué se pierde:**
   - Los Oros movidos al Oro Pagado se quedan allí y se agrupan de forma normal.
   - El Oro virtual gastado se consume.
   - Los costes adicionales (cartas descartadas, desterradas, etc.) no vuelven.
   - Las reducciones, los «Oros menos» y los permisos de jugada de uso limitado («Una vez en tu turno, juega…» de Miguel) quedan consumidos.
3. **La respuesta anuladora también pierde lo suyo.** Si la anulación falla al resolverse (Q13), sus costes, incluido el Oro adicional de #286 Angelus, tampoco se devuelven y su uso por turno queda consumido, por analogía con 08:74-76.
4. **Excepciones de texto, que no son devoluciones:**
   - #037 genera un Oro por el turno.
   - #061 agrupa dos Oros, cualesquiera.
   - #277 genera un Oro y roba una carta.
   Son efectos nuevos que el texto de la carta vincula expresamente al hecho de ser anulada (Regla de Oro), no una reversión del Paso B.

### Q13 — Inmunidades

1. **Al declarar la respuesta.** 08:451-454 y 08:460-466 (con 00:27-31) exigen que, al declarar, la acción «pueda ser respondida». Una carta inmune **no puede elegirse como objetivo de una anulación**. Si la respuesta solo tiene sentido como anulación de esa carta, **no puede jugarse**, aunque otra parte de su efecto pudiera resolverse (caso Red de Plata).
   - Si la carta anuladora es modal, como #041 («Anula … o prevén…») o #199 («Destruye … o Anula…»), solo se puede elegir el modo que sea legal.
   - El filtro de coste usa el coste B1 de la jugada (06:16-18).
2. **Al resolver la respuesta, se revalida.** La anulación es el efecto de una carta o habilidad que tiene sus propios pasos A–E. Su efecto se aplica en su E, «en medida de lo posible» (07:9-12). La inmunidad puede aparecer entre medias:
   - una prevención de la anulación (#228, #167) jugada en el Paso D de la anuladora;
   - la mano del controlador llega a 6 con #249 en juego.
   En ese caso, la parte «Anula» **no se aplica**. Las partes independientes se resuelven. Las partes ligadas a la anulación, como el «Destierra esa carta» de #021 o #096, no se aplican tampoco, aplicando por analogía 08:460-462. No se devuelven costes.
3. **Inmunidad que la propia carta lleva impresa.** Se incluye la condicional de #136 y, para habilidades, la de #287. Es una **condición de juego o de uso**: se fija en el Paso A de esa jugada o habilidad y **permanece hasta E aunque la carta pierda su habilidad**. El Glosario pone literalmente como ejemplo «sus habilidades no pueden ser canceladas» (08:109-111). Extiendo ese mismo trato a «No puede ser Anulado». Así, que la carta «pierda» su inmunidad durante la jugada no tiene efecto sobre esa jugada.
4. **Inmunidad que otorga la instrucción que ordena o paga la jugada** (#058, #095, #112, #113). Se trata como condición de esa jugada, fijada desde su Paso A, o desde su Paso B en #113, que actúa «cuando lo uses para pagar». Si la frase se aplicara después de «juégalo», sería inútil, porque la jugada del Aliado termina antes.
5. **Inmunidad continua externa** (#230, #249). Se evalúa **viva**: primero al declarar la anulación y otra vez al resolverla.
   - Si se **gana** entre ambos momentos, la anulación falla al resolver.
   - Si se **pierde** antes de que se declare la anulación, la carta es anulable. El Anexo 2 (08:597-598) apunta en esa dirección: la protección se mide «al momento de jugarse» según si la fuente «aún tenía habilidad».
   - Si se **pierde** entre la declaración y la resolución, la respuesta no podía haberse declarado, salvo que la inmunidad haya aparecido y desaparecido en medio. En ese caso, la revalidación final no la ve y la anulación se aplica.
6. **Inmunidad frente a una restricción.** Cuando una inmunidad («no pueden ser Anuladas») choca con una acción («Anula»), prevalece la restricción. 07:72-77 se refiere a continuas, pero aquí se usa solo como apoyo, no como base.

## Respuesta

- **Q5.**
  - **(a) Disparada del Paso C.** Sí, en principio. El DAR permite anular en cualquier momento posterior al Paso B mientras la carta se está jugando, y no reserva la anulación al Paso D. Ninguna carta actual lo hace. Las habilidades «Puedes [coste] para Anular» del catálogo se usan como respuesta en el Paso D.
  - **(b) El Paso D se abre igualmente.** Ninguna otra anulación de esa misma carta es legal. Las demás respuestas legales siguen disponibles. La anulación no puede revertirse en ese Paso D: su prevención debía jugarse en respuesta a la propia anulación.
- **Q7.** Sí. El Talismán anulado sigue en el Castillo, protegido, hasta el Paso E. La derrota ocurre exactamente al trasladarlo en el Paso E a su destino de anulación, si eso deja el Castillo con cero cartas. Es el mismo momento que en el cierre normal (D25.5/CP-008). Pierde el jugador al que pertenece ese Castillo, y se cortan las continuaciones posteriores. Vale igual para Aliados y Armas jugados desde el Castillo.
- **Q8.** Por defecto, al Cementerio de su **dueño**, sin efecto. Hay excepciones:
  - «Cuando lo juegues, Destiérralo» y «juégalo … y Destiérralo» van al **Destierro**, porque son condición de juego y actúan como reemplazo del destino.
  - Los Talismanes con Exhumar van al **Destierro**.
  - El texto del anulador puede fijar otro destino: Destierro con #021 y #096; en juego bajo el control del anulador con #166.
  - «Cuando se resuelva, Barájalo/conviértelo» (#041, #251, #289) **no** se aplica, porque la carta no se resuelve. Van al **Cementerio**.
  - Aliados, Armas y Tótems con Exhumar van al **Cementerio**.
- **Q9.** Sí, se considera jugada.
  - Cumple el «juega X» de Buscar→jugar.
  - Habilita la parte posterior de «y» y la de «Luego». La primera parte es *jugar*, no *resolver*.
  - Cuenta para todos los contadores y cupos de jugadas: #169, #042, #061, #080, #155, #109, #272, #116, «un Talismán por turno».
  - Empieza a contar al completarse el Paso B, incluso para sí misma mientras se resuelve.
  - No cuenta como «entrar en juego».
  - Una jugada rechazada en A o B no cuenta.
- **Q10.** No se recupera nada: ni Oro, ni Oro virtual, ni costes adicionales, ni usos por turno. Lo mismo vale para los costes de la respuesta anuladora si esta falla. Solo los textos que lo prevén (#037, #061, #277) generan beneficios nuevos al ser anulada la carta, y no son una devolución.
- **Q13.** Se comprueban **en ambos momentos**.
  - **Al declarar:** una carta inmune no puede ser objetivo, y si no queda una forma legal de responder, la respuesta no puede jugarse.
  - **Al resolver:** se revalida. Si la inmunidad se ganó entre medias (prevención de la anulación, continua externa que se activa), la anulación no se aplica, las partes ligadas a ella fallan, los costes se pierden y el uso queda consumido.
  - **La inmunidad impresa en la carta o la otorgada por la instrucción que la juega o paga** se fija en el Paso A (o en el B) de esa jugada y no se pierde aunque la carta pierda su habilidad (08:109-111).
  - **La inmunidad continua de otra fuente** (#230, #249) se evalúa en el estado de juego de cada momento.

## Confianza: media — por pregunta

- **Q5: media.** La parte (a) es media-baja, porque hay tensión entre 7.2 y el Paso D y no hay ninguna carta real. La parte (b) es media.
- **Q7: alta.** Se basa en 06:28, 06:34-36 y 02:11, junto con D25.5.
- **Q8: alta** para el Cementerio por defecto, Exhumar y «Cuando se resuelva»; **media-alta** para «Cuando lo juegues, Destiérralo», que es una analogía literal y directa con 08:109-120 y 08:247-248.
- **Q9: alta** para los contadores y para «y»; **media-alta** para «Luego».
- **Q10: alta.**
- **Q13: media.** La doble comprobación tiene base literal. Que la autoinmunidad quede fija desde A es una extensión del ejemplo de cancelación de 08:111. El trato de las continuas externas es una inferencia apoyada en el Anexo 2.

## Alternativas descartadas y riesgo si fueran las correctas

- **Q5: «solo se anula en el Paso D».** Si fuera la correcta, una disparada anuladora del Paso C sería ilegal. Hoy no existe ninguna carta así, así que el riesgo es nulo para F1.
- **Q5: «una carta anulada no tiene Paso D».** Se perderían respuestas legales a «que tu oponente juegue una carta» (#280). En modo `solo_si_hay_respuesta` el resultado casi nunca cambia.
- **Q7: «la derrota se produce en el instante de la anulación».** Contradice 06:28 (el movimiento se hace en E) y D25. Si fuera la correcta, la derrota llegaría antes de que se resolviera el resto del Paso D, que en general está vacío.
- **Q8: «Cuando lo juegues, Destiérralo» es un efecto y no se aplica si se anula.** En ese caso la carta iría al Cementerio y podría reutilizarse (por ejemplo, #199 se sube de nuevo desde allí). El texto del Glosario la llama condición, así que lo descarto.
- **Q8: «Cuando se resuelva, Barájalo» se aplica igualmente.** Contradice 08:30 y 08:486-488.
- **Q9: Luego no se cumple si la carta es anulada.** Haría que «Luego» fuera más estricto que «y», sin base en el texto. Si fuera lo correcto, el riesgo es que el motor ejecute de más la segunda parte. Puede revertirse cambiando una sola función de completitud.
- **Q9: el contador sube en E o solo con éxito.** Contradice 08:34 y el «otro» de #169.
- **Q10: devolver los Oros a la Reserva.** No tiene ninguna base.
- **Q13: comprobar solo al declarar.** Si fuera lo correcto, la prevención de la anulación (#228, #167) no tendría efecto, porque la anulación ya estaría declarada. Eso contradice que existan esas cartas.
- **Q13: comprobar solo al resolver.** Contradice 08:460-466 y 00:27-31, que impiden declarar una respuesta contra una carta inmune.
- **Q13: la autoinmunidad se evalúa en vivo.** Si fuera lo correcto, un efecto que quitara la habilidad entre A y D haría anulable una carta con «No puede ser Anulado». Lo descarto por 08:109-111.

## Contrato técnico sugerido para el motor (no normativo)

Es coherente con F1_plan.md: `MarcoJugada`, `_cerrar_marco()` único, `destino_si_anulado` e `inmunidades`.

1. **Campos de `MarcoJugada`:**
   - `anulada: bool`.
   - `anulada_por: {fuente_uid, controlador, paso: "C"|"D"}`.
   - `inmunidades_fijadas: frozenset`, capturado en el Paso A, o en el B para fuentes de pago como #113. Recoge: (i) el texto impreso de la carta, incluida la condicional evaluada en A; (ii) la instrucción que ordena la jugada (`jugar(..., inmune_anular=True)` para #058 y #095).
   - `coste_b1: int`.
   - `sin_pagar_coste: bool`.
   - `contada: bool`.
2. **Contador de jugadas.** `jugadas_este_turno[jugador]` aumenta, con su tipo y nombre, al completarse el Paso B (evento `jugada_contada`). No se revierte nunca, aunque la carta sea anulada. Un pago rechazado no deja rastro, como exige F1, etapa 1.
3. **Consulta pura `puede_anular(marco, fuente, filtro)`.** Debe cumplirse todo lo siguiente:
   - el marco está abierto y el Paso B está completo;
   - `not marco.anulada`;
   - el filtro se cumple con `coste_b1`, el tipo y `sin_pagar_coste`;
   - la carta no tiene `inmunidades_fijadas` que la protejan;
   - ninguna continua externa activa la protege (#230, #249).
   La consulta no escribe en el log ni consume RNG (B4). Las respuestas cuyo único modo es anular no se ofrecen si no hay ningún marco anulable.
4. **Aplicar una anulación (en la E de la respuesta).** Antes de marcar `marco.anulada = True` y emitir `carta_anulada`, se revalida con `puede_anular`. Si la revalidación falla, se emite `anulacion_fallida{motivo}`, no se marca nada y las partes ligadas a la anulación (`{"ref": anulada}`) se omiten. Los costes de la respuesta y su uso ya están consumidos y no se tocan.
5. **Anulación en el Paso C.** Se permite. El marco continúa y abre el Paso D. Con el marco anulado, `puede_anular` devuelve falso, y en modo `solo_si_hay_respuesta` la ventana se cierra sola si no hay otra respuesta legal.
6. **Paso E con el marco anulado.** No se ejecuta el programa, no hay ETB ni disparadores «Cuando se resuelva» y no hay entrada en juego. El destino se elige en este orden:
   - el destino fijado por la instrucción del anulador (`destierro` o `en_juego_controlador_anulador`);
   - si no, el `destino_condicion_juego` de la carta o de la jugada (`destierro` por Exhumar en Talismán o por «Cuando lo juegues, Destiérralo»);
   - si no, `cementerio` del `owner`.

   El movimiento se hace con `mover(..., cierre_jugada=True, razon="anulada")` y después se comprueba `ganador`, con el mismo corte `abortada_derrota` que `_finalizar_talisman_jugado`.
7. **Destinos en `resolucion_talisman`.** Conviene distinguir `destino_condicion_juego`, que se aplica siempre, de `destino_tras_resolver`, que solo se aplica si se resuelve («Barájalo», «conviértelo en Oro/Tótem»). `destino_si_anulado` se deriva de ellos: `destino_condicion_juego` o `cementerio`. Así se evita que #041 o #289 hereden su destino al ser anulados.
8. **Resultado para Buscar, «y» y Luego.** El cierre anulado devuelve `{"jugada_completada": True, "anulada": True, "efecto_resuelto": False}` y el evento `carta_jugada` con `anulada=True, resolucion_completa=False`. La función de completitud de D20 debe tratar `jugada_completada=True` como una primera parte cumplida cuando el verbo sea *jugar*. Cualquier otro formato sigue siendo indeterminado.
9. **Costes.** Nunca se deshace el Paso B. El Oro Pagado se queda en su zona, el Oro virtual se consume, y los costes adicionales y los usos por turno siguen consumidos.
10. **«Si es Anulado» (#037, #061, #277).** Se modela como una disparada propia de la carta, sobre el evento `carta_anulada`. Su momento exacto debe decidirlo el usuario (ver más abajo). Queda fuera de F1 mientras esas cartas no estén catalogadas.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. **T1.** A juega #169 desde la Mano y B la anula con #041 → #169 va al Cementerio de A, no se ejecuta su programa, `jugadas_este_turno[A]` aumenta en 1, el Oro de A sigue en Oro Pagado y no hay evento `talisman_resuelto`.
2. **T2.** A juega un Sello anulado; después juega #169 → «otro Sello jugado» cuenta 1 y el rival bota 2.
3. **T3.** Un Talismán jugado desde el Castillo de A, que es su única carta, es anulado → en el Paso D no hay derrota. En el Paso E se mueve al Cementerio, A pierde y el programa exterior («y Roba») no se ejecuta.
4. **T4.** El mismo caso con un Castillo de 3 cartas → la carta va al Cementerio, el Castillo queda con 2 cartas y no hay derrota.
5. **T5.** Se anula #041 → la carta va al Cementerio y **no** se baraja en el Castillo.
6. **T6 (fixture).** Se anula un Talismán con «Cuando lo juegues, Destiérralo» (#192) → la carta va al Destierro.
7. **T7.** Se anula un Talismán jugado con Exhumar (#241) → la carta va al Destierro. Se anula un Aliado con Exhumar → va al Cementerio y puede volver a jugarse pagando de nuevo.
8. **T8 (fixture).** #021 anula un Talismán de B → la carta va al Destierro de B. #166 anula un Aliado de B → el Aliado entra en juego bajo el control de A, sin habilidad y sin pasar por el Cementerio.
9. **T9.** Buscar→jugar con un Aliado anulado → Buscar queda `completado=True`, el Castillo se baraja y la parte posterior «Luego» se ejecuta.
10. **T10.** El Aliado anulado → no hay ETB ni evento de entrada.
11. **T11.** #275 (No puede ser Anulado) → `puede_anular` es falso para #041 y B no tiene esa respuesta disponible. `acciones_legales` es pura, sin cambios en el log ni en el RNG.
12. **T12.** #101 pierde su habilidad entre el Paso A y el D (fixture) → sigue sin poder ser anulado.
13. **T13.** B declara una anulación sobre un Aliado de A. En el Paso D de esa anulación, A usa #228 Serafín → la anulación falla con `anulacion_fallida`, el Aliado entra y el coste de B no se devuelve.
14. **T14.** #249 en juego, con 5 cartas en la mano de A al declarar la anulación y 6 al resolverla (fixture) → la anulación falla.
15. **T15.** #249 con 6 cartas que bajan a 5 antes de declarar → la carta es anulable.
16. **T16.** Una disparada anuladora del Paso C (fixture hipotético) → el marco queda anulado y el Paso D se abre. #041 no se ofrece contra esa carta. En modo `solo_si_hay_respuesta` sin otra respuesta, la ventana se cierra sola. En modo `siempre`, se pregunta y solo hay `NO_RESPONDER`.
17. **T17.** #199 frente a un Tótem inmune → solo se ofrece el modo «Destruye» si es legal como respuesta (depende de ECL-004/Q3). El modo «Anula» no se ofrece.
18. **T18.** Un pago rechazado en el Paso B de un Talismán → no hay `jugada_contada`, el contador no cambia y no se mueve ningún Oro.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **#167 Rugido de Titán frente al antecedente A-D03-D17.2.**
   - El antecedente sostiene que la carta se protege a sí misma de la anulación.
   - Mi lectura es que su prevención es un efecto del Paso E (07:7-8; 08:222-224). Por tanto, no protege la jugada de Rugido frente a una anulación del Paso D, aunque sí protegería a otra carta Titán cuando se juegue como respuesta.
   - No lo sustituyo. Hay que elevarlo al usuario.
2. **Momento de «Si es Anulado» (#037, #061, #277).** Hay dos opciones: (a) que se dispare cuando la anulación se aplica, en el Paso D; (b) que se dispare en el Paso E, al cerrar la jugada anulada. Ninguna está literalmente en el DAR. Me inclino por (a), con confianza baja.
3. **Disparadas anuladoras del Paso C.** ¿Se quiere soporte genérico ya, o basta con no prohibirlas hasta que exista una carta real? Es una decisión técnica sin efecto en el catálogo actual.
