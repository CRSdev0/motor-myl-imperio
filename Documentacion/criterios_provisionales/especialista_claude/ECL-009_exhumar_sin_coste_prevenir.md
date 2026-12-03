# ECL-009 — Exhumar, jugar sin coste y prevenir
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-07. Interpretación de IA; no ruling oficial.
Consulta origen: F3 D2, D3, D7, D8, D9, D10; F1 Q14, Q15, Q16 (`Documentacion/jugabilidad/F3_plan.md`, `F1_plan.md`).

## Pregunta

- **D2.** «Puedes jugar este Aliado desde tu Cementerio pagando su coste (+ coste adicional)» (#014/#047 Belfegor, #147 Marchosias): ¿es Exhumar, con sus consecuencias, o una autorización distinta?
- **D3.** «Carta con Exhumar» (#096 Expulsar el Mal): ¿solo la keyword impresa o concedida, o también la carta jugada vía Exhumar o vía D2?
- **D7.** ¿Exhumar se combina con «jugar sin pagar su coste» o con un coste alternativo (Azazel #133)? ¿Y con reducciones?
- **D8 / F1 Q14.** ¿Prevenir solo se declara en el Paso D de una jugada o habilidad (ECL-004 Q3), o también contra disparadas y eventos que no son jugadas (#131, #268, #088)? En general, ¿cómo se responde a eventos que no son jugadas?
- **D9.** Prevención parcial: si se previene que un objetivo sea afectado, ¿se resuelve el resto del efecto (como en CP-041)? ¿La prevención gasta el efecto completo o solo el de ese objetivo?
- **D10.** «Este efecto no puede ser prevenido» (#278/#295): ¿se comprueba al intentar prevenir, como las inmunidades de ECL-005 Q13?
- **F1 Q15.** Modos «… o prevén …» de #041 y #280: cómo se eligen y cuándo son legales en el Paso D.
- **F1 Q16.** Umbral del «más de un 0 %» para jugar una respuesta de prevención (cambio 6).

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR**
- `docs/dar/secciones/00_cambios_recientes.md:20-25` (cambio 5, Afectar) y `:26-31` (cambio 6, Respuesta).
- `docs/dar/secciones/02_zonas.md:42-48` (Destierro; «juégalo sin pagar su coste» como permiso expreso).
- `docs/dar/secciones/05_fases.md:92-110` (C4, Asignación de Daño).
- `docs/dar/secciones/06_jugar_cartas.md`: `:3-8` (jugar; «más de un 0%»), `:10-12` (A), `:13-22` (B1/B2), `:26-27` (D), `:28-33` (E), `:34-36` (cartas siendo jugadas).
- `docs/dar/secciones/07_habilidades.md`: `:9-11` (costes y condiciones al 100 %), `:33-34` (no se responde a continuas), `:41-44` (disparadas), `:47-48` (umbral), `:61-62` (D), `:68-71` (7.4), `:84-88` (7.5, efectos suspendidos).
- `docs/dar/secciones/08_glosario.md`:
  - `:10-28` Afectar; `:29-35` Anular; `:73-81` Cancelar; `:106-122` Condición; `:123-134` Controlador;
  - `:145-186` Coste (alternativo `:154-159`, adicional `:160-167`, prevención sobre costes `:168-171`, reducciones `:177-186`);
  - `:188-198` Daño; `:222-229` Efecto; `:233-256` Exhumar; `:289-295` Hasta; `:327-333` Indestructible; `:339-348` Luego; `:377-386` Objetivo; `:387-392` Pagar;
  - `:412-415` Prevenir; `:416-425` Redirigir; `:432-444` Reemplazo; `:445-466` Respuesta; `:467-474` Restricción; `:630-651` Resolver en la medida de lo posible.

**Cartas** (`myl_vigilantes.sqlite`, tabla `cartas`). En la fe de erratas (`Especialista/fe_de_erratas_extracted.txt`) no figura ninguna errata para estas cartas.

Exhumar y juego desde el Cementerio:
- #014/#047 Belfegor (Aliado 1): «En tu Vigilia, puedes Botar tres cartas para jugarlo desde tu Cementerio pagando su coste. …»
- #147 Marchosias (Aliado 1): «En tu Vigilia, puedes Botar dos cartas para jugarlo desde tu Cementerio pagando su coste. …»
- #068 Baphomet (Aliado 2): «Exhumar. Puedes Descartar una carta de tu mano para reducir su coste en un Oro. …»
- #096 Expulsar el Mal (Talismán 1): «Anula una carta con Exhumar y Destierra esa carta. Si tenía coste 2 o menos, …»
- #105 Conocimiento Prohibido (Talismán 3): «Exhumar. Busca un Talismán en tu Castillo de coste 3 o menos y un Talismán en el Castillo oponente. Juega uno sin pagar su coste y Destierra el otro.»
- #190 Laboratorio Maldito (Oro): «… Una vez por turno, puedes hacer que un Aliado de tu Cementerio gane Exhumar por el turno.»
- Contexto: #121 Tanin, #241, #242, #277/#293, #135, #019/#038 El Gran Descenso, #094 Juramento, #247 Nefandos y #001/#015/#028 Miguel.

Jugar sin pagar su coste y coste alternativo:
- #133 Azazel (Aliado 1): «Puedes Botar dos cartas para jugarlo sin pagar su coste. Sólo puedes jugar un Azazel por turno. …»
- #116 Tablas del Juramento (Oro): «Cuando tu oponente juegue una carta sin pagar su coste impreso por segunda vez en el turno, … No se puede reducir costes ni jugar cartas sin pagar su coste más de una vez por turno.»
- #174 Mar de Azufre (Tótem 2): «… No se puede generar Oros, reducir el coste de cartas ni jugar cartas sin pagar su coste.»
- #208 Camino del Inca (Oro): «… jugar cartas sin pagar su coste cuesta un Oro adicional.»
- #211 Santa Diestra (Oro): «Puedes Desterrar este Oro para Anular una carta jugada sin pagar su coste.»

Prevenir:
- #041 Visión de Enoc (Talismán 1): «Única. Cuando se resuelva, Barájalo en tu Castillo. Anula un Talismán de coste 2 o menos o prevén que un Aliado sea afectado por un efecto oponente. …»
- #280 Transformación (Talismán 1): «Puedes jugarlo en respuesta a que tu oponente juegue una carta o utilice una habilidad y Destiérralo. Elige un efecto: – Prevén que una carta que controles sea afectada y Roba una carta. – Prevén un efecto que fuera a afectarte, busca un Aliado en tu Castillo y ponlo en tu mano.»
- #023/#059 Fuego Purificador (Talismán 1): «En respuesta a que un Oro que controles fuera a ser afectado por un efecto oponente, puedes jugar este Talismán sin pagar su coste y Destiérralo. Prevén que una carta que controles sea afectada por un efecto oponente.»
- #276/#291 Colapso Global (Talismán 1): «En respuesta a que tu oponente fuera a mirar tu mano o buscar cartas en un Castillo, puedes Desterrar una carta de tu mano para jugarlo sin pagar su coste. Prevén que tu oponente mire tu mano o busque cartas y tú Robas una carta.»
- #008/#035 Lucifer: «Una vez por turno, puedes Descartar una carta para prevenir que otra carta sea afectada por un efecto oponente o generar un Oro para Aliados. …» (#017 dice «una carta»).
- #022/#044 El Arca: «… Puedes Barajarlo para prevenir que una carta sea afectada por un efecto oponente. …»
- #131 Lamec (Aliado 2): «Puedes pagar un Oro y Desterrarlo de tu mano o Cementerio para prevenir que un Oro sea puesto en juego por un efecto oponente. …»
- #268 Jinete del Hambre: «Exhumar. Indestructible. Una vez por turno, puedes Desterrar una carta de tu mano para prevenir que un Jinete salga del juego o Robar una carta. Si controlas otro Jinete, además tu oponente Descarta una carta. …»
- #228 Serafín: «… Puedes Desterrarlo para prevenir que un Aliado o Tótem sea Anulado o su habilidad cancelada.»
- #088 Matusalen: «… Puedes Desterrar esta y otra carta de tu mano para prevenir el daño de hasta dos Aliados.»
- #278/#295 Duelo Espacial (Talismán 1): «Busca una carta en un Castillo o Cementerio y ponlo en tu Oro Pagado como un Oro sin habilidad. Este efecto no puede ser prevenido. …»
- Contexto: #136 Fin de Travesía («Si atacaste en tu anterior turno, este Talismán no puede ser Anulado ni prevenido»), #102, #128, #245 Custodios («… prevenir un efecto que fuera a afectar una de tus cartas») y #192 Amanecer Oscuro («Prevén el próximo daño que fueras a recibir»).

**Criterios del proyecto**
- ECL-004, ECL-005, ECL-006 y ECL-007, y sus adopciones en `Documentacion/jugabilidad/F1_adopciones.md`.
- `CP-041_objetivo_no_vigente_en_paso_e/caso.md`, `datos/costes_alternativos.json`, `Documentacion/02_decisiones.md` (D16:276-287, D22:411-425), `F3_plan.md`.
- `Especialista/RESOLUCION_REGLAS_6B.md` (D2:302-319, «Botar como coste»), `Especialista/COMPENDIO_REGLAS_IMPERIO_VIGILANTES.md:275-279`.

## DAR literal (citas breves)

- **Exhumar** (`08:234-236`): «Puedes jugar esta carta desde tu Cementerio pagando su coste. Si es un Talismán, destiérralo. No se aplican los costes Alternativos al momento de pagar el coste de una carta con Exhumar.»
- `08:237-239`: «Exhumar es una condición de juego. Puedes … reducir su coste por alguna condición de juego que se lo permita.»
- `08:241-242`: los Talismanes «se Destierran al jugarse mediante la habilidad de Exhumar».
- `08:243-244`: hay que respetar «todos los tiempos normales».
- `08:245-248`: la carta puede ser Anulada y se puede volver a intentar jugarla; los Talismanes exhumados «se Destierran incluso si son Anulados».
- `08:249-251`: los Aliados, Armas o Tótems que dicen «Puedes jugar este [Referencia] desde tu Cementerio pagando su coste», «también se consideran con habilidad Exhumar».
- `08:255-256`: «Si un efecto o habilidad hace que una carta pueda ser jugada desde el cementerio de un jugador, no significa que esa carta afectada se considere con habilidad Exhumar.»
- **Coste alternativo** (`08:154-159`): se realiza una acción «en reemplazo del pago del coste de Oro»; «al pagar el coste alternativo, no se considera que la carta fue jugada pagando su coste de oro»; los costes adicionales se pagan igualmente.
- **Coste adicional** (`08:160-165`): fija «un coste extra para la acción de jugar una carta»; los costes adicionales «afectan a los jugadores». B2 (`06:19-22`): «Los costes adicionales se pagan incluso si la carta se juega sin pagar su coste».
- **B1** (`06:15-18`): el coste calculado «es el coste de la carta que se está jugando y que interactúa con otros efectos (Anula una carta de coste X, …)».
- **Prevención sobre costes** (`08:168-171`): «si un efecto de reemplazo o una prevención se aplica al coste … esa carta no puede jugarse o esa habilidad no puede utilizarse».
- **Prevenir** (`08:413-415`): «impedir que se realice una acción de juego en particular. En general la prevención se juega en respuesta a que fuera a ocurrir la acción, pero también puede darse como una habilidad continua de prevención.»
- **Paso D** (`06:26-27`; `07:61-62`): «cada jugador podrá jugar sólo una carta o utilizar una habilidad "En respuesta", Anulación [cancelación] o prevención».
- **Respuesta** (`08:446-450`): «también se puede responder a acciones de juego como "En respuesta a que un Aliado entre en juego" o "En respuesta a que tu oponente ponga un Oro en juego"».
- `08:451-454`: la acción debe estar ocurriendo o ir a ocurrir «no más allá del paso E … con la información disponible en ese momento».
- `08:455-459`: a un evento que ya ocurrió se responde «cuando se haya terminado de resolver el efecto o carta que tenía ese evento».
- `08:460-466`: no se puede jugar si no está ocurriendo la acción; tampoco «si el estado de juego no te lo permite … aunque otra parte del efecto pueda resolverse».
- **Cambio 6** (`00:26-31`): hace falta el momento correcto según el tipo de respuesta y que «la acción pueda ser respondida (anulada, cancelada, prevenida…)»; si no, no se puede jugar «incluso si otra parte de su efecto pueda resolver más de un 0%».
- **Luego** (`08:340-343`): si lo anterior al Luego no se resuelve en su totalidad, no se hace lo posterior. `08:347-348`: «No se puede responder a acciones que ocurrirán después de un luego».
- **Daño** (`08:197-198`): «Daño» sin especificar abarca el directo y el de combate.
- **Disparadas** (`07:41-44`): «Puedes Descartar una carta para Anular un Talismán» es disparada.
- **Efectos suspendidos** (`07:84-88`): se aplican más tarde y no son una nueva habilidad ni un nuevo efecto.
- **C4** (`05:92-101`): a) disparadas «al comienzo / en la Asignación»; b) cartas jugables en ella; c) se aplican las reglas de daño de combate; d) disparadas que interactúan con el daño.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **ECL-004 Q1** (adoptado): una respuesta por jugador y ventana; empieza el rival del controlador; cada respuesta abre su propio D. Se respeta y se reutiliza para la ventana de evento propuesta en D8.
- **ECL-004 Q3** (adoptado): las categorías incluyen prevenir; la parte de respuesta debe ser aplicable; las habilidades «para prevenir» son disparadas y «solo se usan en el Paso D»; las habilidades mixtas se clasifican por modo. Se respeta. En D8 propongo una **extensión** (ventana de evento) para acciones que no tienen Paso D. No es una contradicción: ECL-004 limitó `prevenir` en F1 a «las formas ligadas al marco». Aun así, amplía un criterio adoptado, así que la elevo al director y al usuario.
- **ECL-005 Q8** (adoptado): un Talismán exhumado va al Destierro aunque sea anulado; el destino que fija el anulador prevalece. Se respeta.
- **ECL-005 Q13** (adoptado): la inmunidad se comprueba al declarar y al resolver; la impresa queda fijada desde A/B. Se aplica por analogía en D10.
- **ECL-006 Q12** (adoptado): cada disparada tiene su propio Paso D. Cubre las disparadas de D8.
- **ECL-007 Q2/Q4 y CP-041** (adoptados): fallo parcial por parte; «hasta 0» = 100 %; «sin efecto». Se respetan en D9. En Q16 añado una **precisión** para las respuestas «hasta N» (ver Preguntas, punto 4).
- **D22** (`02_decisiones.md:411-425`): «sin pagar su coste» es una autorización expresa que preserva los costes adicionales y los vetos. Se respeta.
- **D16** (`02_decisiones.md:276-287`) y **RESOLUCION_6B D2**: el «Botar N para …» es un coste que debe pagarse al 100 %. Se respeta.
- **`datos/costes_alternativos.json`**: registra a #133 como único coste alternativo, y el botar de #014/#047/#147 como coste de jugar desde el Cementerio que se suma al coste. Coincide con D2. Hay una observación sobre #276/#291 en Preguntas, punto 6.
- **F3_plan** (Exhumar sin coste alternativo, `MarcoJugada.exhumada`, `prevenciones` por parte, inmunidad del marco): coherente con este dictamen.

## Interpretación y razonamiento

### D2 — Belfegor y Marchosias

1. **El texto de la carta es autorreferente.** Dice «para jugar*lo* desde *tu* Cementerio pagando *su* coste». Es exactamente el permiso que define Exhumar (`08:234`) y que la cláusula de plantilla `08:249-251` reconoce en Aliados, Armas y Tótems. Las dos diferencias con la plantilla son añadidos que no cambian la naturaleza del permiso:
   - **«Botar N cartas para …».** Por la estructura «X para Y», es un **coste**, y en concreto un **coste adicional** de esa forma de jugar la carta (`08:160-162`). No es un coste alternativo: no sustituye al Oro, porque la carta se juega «pagando su coste». `costes_alternativos.json` y RESOLUCION_6B D2 lo clasifican igual.
   - **«En tu Vigilia».** Es una restricción de momento. Para un Aliado coincide con el tiempo normal (`08:243-244`), pero además impide usar esta vía fuera de tu Vigilia aunque otra carta permitiera jugar Aliados en otro momento.
2. **La regla `08:255-256` no se aplica aquí.** Se refiere a que «un efecto o habilidad hace que *una carta* pueda ser jugada desde el cementerio», es decir, a una autorización que llega desde fuera (Juramento, Nefandos, Miguel o Laboratorio, aunque este último sí concede la keyword expresamente). La plantilla `08:249-251` se refiere al texto de la propia caja de la carta. Belfegor y Marchosias entran en el segundo grupo.
3. **Consecuencias.** La carta tiene Exhumar en todas las zonas a efectos de «carta con Exhumar» (D3). Se juega con los tiempos normales y con el coste reducible por condiciones propias. No admite costes alternativos (no hay ninguno aplicable). Si se anula, va al Cementerio y puede volver a jugarse pagando todo otra vez, incluido el botar. El coste adicional se paga en B y exige al menos N cartas en el Castillo. Si esas N son las últimas, el jugador pierde en el Paso B, igual que con Azazel (`costes_alternativos.json`).

### D3 — «Carta con Exhumar» (#096)

1. **«Con Exhumar» es una característica, no la vía de juego.** El texto no dice «jugada con Exhumar». Por tanto cuenta toda carta que, en el momento de comprobarlo, tenga la habilidad Exhumar:
   - la impresa (keyword o las plantillas de `08:249-254`, incluidas #014/#047/#147);
   - la concedida mientras dure (#190 «por el turno», #178 Arturo para Armas, y los textos «tiene Exhumar en tu Cementerio» de la fe de erratas).
2. **Una carta con Exhumar impresa que se juega desde la Mano** también es «carta con Exhumar» y puede ser objetivo de #096.
3. **Una carta sin Exhumar jugada desde el Cementerio por una autorización externa** (#094, #019, #247, Miguel) **no** cuenta, por la regla literal `08:255-256`.
4. **La concesión se mantiene durante la jugada.** Una carta exhumada gracias a una concesión condicionada a la zona («en tu Cementerio») la conserva mientras se juega, porque sigue físicamente en el Cementerio hasta el Paso E (`06:34-36`).
5. **Caso marginal: la carta pierde su habilidad mientras se juega.** La *condición de juego* Exhumar persiste (`08:109-111`), de modo que el Talismán sigue yendo al Destierro. Pero la característica «con Exhumar» ya no está presente, así que #096 no puede elegirla y, si la había elegido, la revalidación del filtro en E (CP-041) hace fallar esa parte. Confianza baja; no hay ninguna carta en el catálogo que silencie una carta que se está jugando.

### D7 — Combinaciones con Exhumar

1. **Coste alternativo: no**, por texto literal (`08:235-236`). La frase dice «carta con Exhumar», pero por contexto se refiere a pagar el coste de la jugada vía Exhumar. El único caso posible en el catálogo es Azazel con Exhumar concedida por #190: exhumado, debe pagar su Oro y no puede usar «Botar dos». Desde la Mano no tiene Exhumar, porque la concesión se pierde al cambiar de zona (`08:101-102`), así que la ambigüedad no tiene efectos prácticos.
2. **«Sin pagar su coste»: no se combinan. Son vías distintas.**
   - Exhumar es la autorización de jugar desde el Cementerio *pagando su coste* (`08:234`).
   - Una instrucción externa que autoriza jugar desde el Cementerio *sin pagar su coste* (#019, #094, #247) aporta su propio origen y su propia exención. La carta se juega **mediante esa instrucción y no mediante Exhumar** (`08:241-242`, «mediante la habilidad de Exhumar»; `08:255-256`). Por eso no se aplican las consecuencias de Exhumar.
   - Ejemplo: un Talismán con Exhumar (#241, coste 1) jugado desde el Cementerio con El Gran Descenso **no** va al Destierro por Exhumar. Va al Cementerio, salvo que su propio texto diga otra cosa.
   - Cada jugada tiene una sola vía, que se elige en el Paso A.
3. **Reducciones: sí**, por texto literal (`08:237-239`). Entran las condiciones propias de la carta (#068 Baphomet, #121 Tanin) y las reducciones continuas aplicables, siempre con mínimo 1 salvo que el texto diga otra cosa (`08:180-186`). Siguen sujetas a los vetos:
   - #174 Mar de Azufre impide reducir; la carta puede exhumarse pagando el coste completo.
   - #116 Tablas del Juramento limita a una vez por turno.
   - Los aumentos y los costes adicionales (#139, Belfegor) se suman en B2.
4. **Azazel desde la Mano.** Su vía «Botar dos para jugarlo sin pagar su coste» es a la vez un coste alternativo y una jugada **sin pagar su coste**. Lo dicen el texto («para jugarlo sin pagar su coste») y `08:156-157` («no se considera que la carta fue jugada pagando su coste de oro»). En consecuencia:
   - #174 la prohíbe (ya consta en el JSON);
   - #208 añade un Oro adicional (B2);
   - #116 la cuenta y la limita;
   - #211 y #272/#290 pueden anularla.
5. **#105 exhumado.** Paga 3 (es Exhumar). El Talismán que juega dentro de su efecto, en cambio, se juega sin pagar su coste: cuenta para #116/#208/#211, y con #174 esa parte vale 0 %.
6. **#023/#059 por su vía gratuita** («puedes jugar este Talismán sin pagar su coste y Destiérralo») es una jugada sin pagar su coste. Si #174 la veta, sigue pudiendo jugarse pagando 1 en un D donde su prevención sea aplicable, y en ese caso no va al Destierro por esa cláusula.

### D8 / Q14 — Dónde se previene y cómo se responde a eventos que no son jugadas

1. **Casi todas las acciones ocurren dentro de un marco.** Una acción que procede de un *efecto* surge en el Paso E de una carta jugada o de una habilidad utilizada, incluidas las disparadas y los ETB, que tienen su propio D (ECL-006 Q12). Su prevención se declara en el **Paso D de ese marco** (ECL-004 Q3): «que vaya a ocurrir no más allá del paso E» (`08:451-454`). Esto cubre:
   - #131 («puesto en juego por un efecto oponente»: siempre es un marco; el Oro que se baja de la Mano por regla no es un efecto);
   - #041, #280, #023, #008, #022, #102, #128 y #245 («efecto oponente» o «efecto»);
   - #276 (mirar o buscar del oponente);
   - #228 (en el D del marco anulador o cancelador, ECL-005 Q5);
   - #268 y #088 cuando la acción procede de un efecto (destierro, destrucción, barajado o «Bota» por la habilidad de un Aliado, que es daño directo de ese Aliado según `08:197-198`).
2. **Hay acciones sin marco ni Paso D:**
   - el **daño y la destrucción de combate** (C4.c, `05:99-110`);
   - la **aplicación diferida** de un efecto suspendido (`07:84-88`: «no es una nueva habilidad ni un nuevo efecto», así que no tiene A–E propios);
   - las **acciones de regla**: bajar un Oro de la Mano, robar en la Fase Final, descartar por límite de mano, agrupar.

   El DAR admite expresamente responder a «acciones de juego» que no son jugadas («En respuesta a que tu oponente ponga un Oro en juego», `08:449-450`), y algunas cartas solo tienen sentido contra ellas: #088 («el daño de hasta dos Aliados», que en la práctica es daño de combate) y #268 frente a la destrucción en combate de otro Jinete. Si la prevención solo cupiera en un Paso D, Matusalén nunca podría prevenir daño de combate. Esa lectura deja sin función una parte del texto y la descarto.
3. **Propuesta para esas acciones: una «ventana de evento».** Se abre inmediatamente antes de que ocurra la acción y solo se ofrecen las respuestas cuyo texto coincide con ese evento (prevenir o «en respuesta a que fuera a …»). Funciona como un Paso D (ECL-004 Q1): una respuesta por jugador, empezando por el rival de quien causa la acción, y cada respuesta abre su propio D.
   - Para el combate, la ventana va entre C4.b y C4.c, y el atacante es quien causa la acción, así que empieza el defensor.
   - Para un efecto diferido, la ventana va justo antes de aplicarlo, y empieza el rival del controlador del efecto.
   - Las habilidades «para prevenir» siguen siendo disparadas por evento (`07:41-44`) y siguen sin usarse libremente en la Vigilia ni con prioridad en la Guerra. La ventana de evento es su «instante determinado» cuando no hay Paso D.
4. **Responder a un evento que ya ocurrió** (`08:455-459`): la respuesta se usa cuando termina de resolverse el efecto o la carta que contenía el evento. En el catálogo no hay ninguna respuesta de este tipo, así que no hace falta infraestructura todavía.
5. **Lo que no se puede prevenir con una respuesta:**
   - los **costes**, porque se pagan en B, antes de D, y una prevención aplicable a un coste impide jugar la carta (`08:168-171`);
   - las **continuas** (`07:33-34`);
   - las acciones **posteriores a un «Luego»** (`08:347-348`).
6. **Prevenciones que no son respuestas.** La prevención continua (`08:415`) y los escudos diferidos creados al resolver (#192, «el próximo daño que fueras a recibir») se aplican solos cuando la acción va a ocurrir. No necesitan ventana ni consumen la respuesta del jugador.

### D9 — Alcance de la prevención

1. **Prevenir impide «una acción de juego en particular»** (`08:413`). No anula la carta ni cancela la habilidad; esas son instituciones distintas, con sus propias inmunidades (`08:29-35`, `08:73-81`). En consecuencia:
   - **Se omite solo lo prevenido.** El resto del efecto fuente se resuelve en la medida de lo posible: las otras partes, los otros objetivos y los otros elementos de un paso global. Es el mismo esquema que CP-041 y que el tratamiento de Indestructible en los efectos globales (`08:331-333`).
   - **Si se previene todo**, la fuente se resuelve **sin efecto** (ECL-007 Q4): cuenta como jugada y resuelta, no como anulada, y los costes quedan pagados.
   - **Luego:** si la parte anterior al Luego queda prevenida total o parcialmente, no se resolvió «en su totalidad», así que lo posterior al Luego no se hace (`08:340-343`). Con «y», las partes son independientes.
2. **Qué cubre una prevención.**
   - «Prevén que *una carta* sea afectada por un efecto oponente» protege a esa carta frente a **todas las acciones de ese efecto** (todas sus partes dentro del marco), y **solo de ese marco**. No protege frente a efectos posteriores, salvo que el texto lo diga («el próximo daño», «este turno»).
   - Las formas «hasta dos» (#102, #088) protegen hasta dos objetos.
   - La respuesta que previene queda gastada al resolverse; si la acción ya no llega a producirse, no se traslada a otra.
3. **«Prevén un efecto que fuera a afectarte» (#280, modo 2) y «prevenir un efecto que fuera a afectar una de tus cartas» (#245).** Por defecto propongo el **alcance mínimo**: el efecto no afecta a ese jugador ni a esa carta (todas sus partes que los afecten), y el resto se resuelve.
   - Una lectura «total» (el efecto entero no ocurre) convertiría la prevención en una anulación o cancelación universal, saltándose «no puede ser Anulado/cancelado» (#135, #275, Miguel).
   - El texto, sin embargo, admite esa lectura. Confianza media-baja; se eleva al usuario.
   - A un jugador le afectan, por ejemplo, «Bota», «Descarta», que le miren la Mano o que le restrinjan o le obliguen a una acción (`08:22-28`). No le afectan las elecciones libres.
4. **Daño de combate (#088).** Prevenir «el daño de» un Aliado elimina su aportación al daño total (C4.1, `05:105-106`). No impide la destrucción por comparación de Fuerzas: el DAR distingue la destrucción del «daño que se asigna al Castillo». Confianza media; detalle para F4.

### D10 — «No puede ser prevenido»

1. Es una inmunidad del efecto frente a la categoría prevenir. Es análoga a «no puede ser Anulado/cancelado», así que se aplica el patrón adoptado en ECL-005 Q13:
   - **Al declarar**, una respuesta cuya parte de prevención solo podría actuar sobre ese efecto no es legal y no se ofrece. El cambio 6 lo dice: «la acción pueda ser … prevenida», y no basta con que otra parte resuelva más de 0 %. Es el caso de Red de Plata (`08:463-466`).
   - **Al resolver**, se revalida.
   - Ejemplo: Colapso Global frente a #278 («Busca una carta en un Castillo») no puede jugarse, ni por su vía gratuita ni pagando, aunque «tú Robas una carta» sí se resolvería.
2. **La cláusula impresa (#278) y la condicional de #136 se fijan en el Paso A** del marco protegido y no se pierden aunque la carta pierda su habilidad (`08:109-111`; ECL-005 Q13). La condición «si atacaste en tu anterior turno» se evalúa en A.
3. **Alcance.**
   - «Este efecto» es la frase anterior (buscar y poner en Oro Pagado). La habilidad que la carta gana en el Cementerio es otra habilidad y sí es prevenible.
   - Bloquea las respuestas de prevención y las prevenciones continuas o diferidas aplicables a ese efecto.
   - **No** anula inmunidades ni restricciones, que no son prevenciones (Indestructible, Indesterrable, «no puede ser afectado», «no puede poner cartas en su mano»). En el catálogo el choque no tiene efectos prácticos: #278 actúa sobre Castillo y Cementerio, donde esas inmunidades no operan (`08:14-15`).

### Q15 — Modos de #041 y #280

1. **El modo se elige en el Paso A de la respuesta** (`06:10-12`; `08:225-227`). En D solo se ofrecen los modos cuya parte de respuesta es aplicable en ese momento (ECL-004 Q3.5). El modo queda fijado; si después su prevención no llega a actuar, las partes unidas con «y» se resuelven igualmente.
2. **#041 Visión de Enoc.**
   - **Anular:** solo en el D de un `MarcoJugada` de un Talismán no inmune a la anulación, con coste calculado en B1 ≤ 2 (`06:15-18`).
   - **Prevenir:** en el D de cualquier marco (jugada o habilidad, incluidas disparadas) cuyo efecto procede del oponente del controlador de #041 y que, con la información disponible, va a afectar antes de su E a un Aliado en juego (`08:14-15`) de cualquier controlador, sin pasar del Luego y sin «no puede ser prevenido».
   - En el D de su propio marco, o en un marco propio, la prevención no es aplicable porque el efecto no es «oponente».
   - Fuera de D (Vigilia libre o Guerra con prioridad) ningún modo es aplicable, así que no puede jugarse (`08:460-462`; cambio 6).
   - «Cuando se resuelva, Barájalo» se aplica con cualquier modo.
3. **#280 Transformación.**
   - **Momento:** solo en el D de un marco del oponente, sea una jugada o una habilidad («en respuesta a que tu oponente juegue una carta o utilice una habilidad»). Incluye las respuestas del oponente, que tienen su propio D.
   - **Modo 1:** exige que el marco vaya a afectar a una carta que controlas, es decir, una carta en juego (`08:123-128`).
   - **Modo 2:** exige que vaya a afectarte a ti como jugador.
   - **Destino:** «y Destiérralo» es una condición de juego y, por tanto, el destino final (ECL-005 Q8). Como ambos modos son prevenciones, en la práctica solo se juega en D.

### Q16 — El umbral del 0 % en una respuesta de prevención

1. **El cambio 6 y `08:460-466` imponen un requisito propio de las respuestas, más estricto que el umbral general.** La *parte de prevención* debe ser aplicable en el momento de declarar. Concretamente, en el marco al que se responde debe existir al menos una acción que cumpla todo lo siguiente:
   - (a) coincide con lo que describe la prevención: verbo o evento, objeto y filtro;
   - (b) tiene el origen exigido («efecto oponente»);
   - (c) ocurrirá no más allá de su E y no después de un Luego;
   - (d) es prevenible (D10);
   - (e) afecta a un objeto protegible elegible.
2. **Qué se considera «afecta».** Con la información disponible, que el objeto sea un objetivo declarado del marco (capturado en su A, ECL-007), que esté incluido en un paso automático o global, o, para un jugador, que un paso actúe sobre él.
   - Los pasos cuyo objeto depende de información oculta o de una elección posterior en E no cuentan como certeros.
   - Las elecciones en juego se hacen en A (`08:294-295`), así que esto apenas limita.
3. **Las demás partes de la respuesta** («Roba una carta», «busca un Aliado») **no cuentan** para el umbral (cambio 6).
4. **Respuestas con «hasta N»** (#102, #088). Para que sean legales como respuesta, hay que elegir **al menos un** objeto realmente prevenible. La presunción de ECL-007 Q4 («hasta 0» = 100 %) no basta para satisfacer el requisito específico del cambio 6, porque una prevención de 0 objetos no previene nada. Es una precisión que se eleva al usuario.
5. **Los costes de la respuesta deben poder pagarse al 100 %** (`07:9-11`).
6. **Si la acción desaparece antes de su E** (por ejemplo, el marco se anula en otra respuesta o el objeto cambia de identidad), la prevención resuelve al 0 % sin rechazo retroactivo, y sus partes unidas con «y» se resuelven (CP-041).

## Respuesta

- **D2.** **Es Exhumar.**
  - #014/#047/#147 se consideran «con habilidad Exhumar» por la plantilla de `08:249-251`.
  - «Botar N cartas» es un coste adicional obligatorio de esa vía, que se paga en B. «En tu Vigilia» es una restricción de momento.
  - Se aplican todas las consecuencias de Exhumar: tiempos normales, sin coste alternativo, reducciones admitidas, se puede anular, vuelve al Cementerio y puede reintentarse pagando todo, y es objetivo válido de #096.
- **D3.** «Carta con Exhumar» = carta que **tiene** la habilidad cuando se comprueba (en A y al revalidar en E). Entran:
  - la keyword impresa;
  - las plantillas de `08:249-254` (incluye D2);
  - la concedida mientras dure (#190, #178, «tiene Exhumar en tu Cementerio»);
  - la carta con Exhumar impresa jugada desde la Mano.

  **No** entra una carta sin Exhumar jugada desde el Cementerio por una autorización externa (`08:255-256`).
- **D7.**
  - **Exhumar + coste alternativo:** no (literal).
  - **Exhumar + «sin pagar su coste»:** no; son vías distintas. Una carta jugada desde el Cementerio sin pagar su coste por una instrucción externa no se juega vía Exhumar ni sufre sus consecuencias. Un Talismán así no va al Destierro por Exhumar.
  - **Reducciones:** sí (literal), con los vetos de #174 y #116. Los costes adicionales y los aumentos siempre se pagan.
  - **Azazel por su coste alternativo** es una jugada «sin pagar su coste» a efectos de #116, #174, #208, #211 y #272.
- **D8 / Q14.**
  - **Acciones que proceden de una jugada o habilidad** (incluidas disparadas y ETB): la prevención se declara solo en el Paso D de ese marco.
  - **Acciones sin marco** (daño y destrucción de combate, aplicación diferida de efectos suspendidos, acciones de regla): propuesta de una **ventana de evento** inmediatamente antes, con las reglas del Paso D. Para el combate, va entre C4.b y C4.c y empieza el defensor.
  - **Respuestas a eventos ya ocurridos:** al terminar de resolverse el efecto que los contenía. No hay ninguna en el catálogo.
  - **Nunca se previenen** costes, continuas ni acciones posteriores a un Luego.
- **D9.**
  - **Prevención parcial:** se omite solo lo prevenido; el resto del efecto se resuelve (patrón CP-041). Si se previene todo, se resuelve sin efecto, sin anulación ni devolución de costes. Si se previene lo anterior a un Luego, se pierde lo posterior.
  - **Alcance:** la prevención protege al objeto elegido frente a todas las acciones del marco prevenido y solo frente a ese marco.
  - **Prevenciones de «un efecto que fuera a afectarte»:** por defecto, alcance mínimo (no te afecta a ti ni a tu carta; lo demás se resuelve). Lo decide el usuario.
- **D10.** Sí. Funciona como las inmunidades de ECL-005 Q13: se comprueba al declarar la respuesta (si su prevención solo podría actuar sobre ese efecto, no es legal ni se ofrece, aunque otra parte resolviera) y se revalida al resolver. La cláusula impresa y la condicional (#136) se fijan en el Paso A del marco protegido. No neutraliza inmunidades ni restricciones que no sean prevenciones.
- **Q15.** El modo se elige en el Paso A de la respuesta, y en D solo se ofrecen los modos aplicables.
  - **#041, modo anular:** D de una jugada de Talismán con coste B1 ≤ 2, no inmune.
  - **#041, modo prevenir:** D de un marco con efecto del oponente que afectará antes de E a un Aliado en juego.
  - **#280:** solo en el D de un marco del oponente. Modo 1 si afectará a una carta que controlas; modo 2 si te afectará a ti. Va al Destierro.
  - **Fuera de D**, ninguna de las dos cartas puede jugarse.
- **Q16.** El umbral de una respuesta de prevención es que su **parte de prevención** sea aplicable al declarar, según los criterios (a)–(e). Las demás partes no cuentan. Con «hasta N», hay que elegir al menos un objeto prevenible. Los costes deben poder pagarse al 100 %. Si la acción desaparece después, la prevención resuelve al 0 % sin rechazo retroactivo.

## Confianza: media — por pregunta

- **D2:** media-alta. La plantilla autorreferente coincide en sustancia, aunque no literalmente.
- **D3:** alta en lo principal (literal `08:249-256`); baja en el caso marginal de una carta silenciada mientras se juega.
- **D7:** alta en coste alternativo y reducciones (literal); media-alta en las vías distintas para «sin pagar su coste» (`08:241-242`, «mediante la habilidad»); alta en que Azazel cuenta como jugada sin pagar su coste (`08:156-157` y su propio texto).
- **D8:** alta para las acciones dentro de un marco (criterio adoptado); **baja-media** para la ventana de evento (extensión sin texto expreso sobre su ubicación); media para los eventos ya ocurridos.
- **D9:** media-alta en la omisión parcial y en Luego; media-baja en el alcance de «un efecto que fuera a afectarte».
- **D10:** media-alta (analogía directa con ECL-005 Q13 y cambio 6).
- **Q15:** media-alta.
- **Q16:** media-alta en lo general; media en el requisito de al menos un objeto con «hasta».

## Alternativas descartadas y riesgo si fueran las correctas

| Alternativa | Por qué se descarta | Riesgo si fuera la correcta |
| --- | --- | --- |
| D2: Belfegor y Marchosias no tienen Exhumar (autorización propia distinta) | `08:255-256` habla de lo que otro efecto concede; su texto es autorreferente como la plantilla | Bajo: #096 no podría anularlos. No hay más consecuencias (son Aliados y no hay coste alternativo) |
| D3: «con Exhumar» = jugada vía Exhumar | El texto describe una característica, no una vía | Medio: #096 no alcanzaría cartas con Exhumar jugadas desde la Mano y sí cartas jugadas desde el Cementerio por otra vía |
| D7: todo Talismán con Exhumar jugado desde el Cementerio se destierra, sea cual sea la vía | `08:241-242` dice «mediante la habilidad de Exhumar» y `08:255-256` | Medio: El Gran Descenso más #241 permitiría reciclar el Talismán en el Cementerio |
| D7: se pueden combinar Exhumar y «sin pagar su coste» | Exhumar se define «pagando su coste» | Bajo: solo cambiaría el destino y el conteo |
| D8: prevenir solo en el Paso D | Deja sin función #088 frente al combate y #268 frente a la destrucción en combate | Alto en jugabilidad para esas cartas |
| D8: ventana de evento con 7.4 (todas las disparadas, primero el activo) en vez de las reglas de D | El DAR trata la prevención como categoría del Paso D; las reglas de D ya están adoptadas | Medio: cambiaría quién empieza y cuántas respuestas hay |
| D9: prevenir corta el efecto entero | `08:413` («acción en particular»); se saltaría «no puede ser Anulado/cancelado» | Alto: #041, #280 y Lucifer serían anulaciones universales |
| D10: comprobar solo al resolver | El cambio 6 exige que la acción «pueda ser prevenida» al responder | Medio: la respuesta se jugaría y valdría 0 % |
| Q16: con «hasta N» basta elegir 0 (ECL-007) | El cambio 6 es específico de las respuestas | Bajo: permitiría usar #102 o #088 «en vacío» pagando sus costes |

## Contrato técnico sugerido para el motor (no normativo)

### Exhumar

1. **Accesor puro `tiene_exhumar(inst)`.** Devuelve `"exhumar" in keywords_efectivas(inst)`. La función `keywords_efectivas` deriva `exhumar`:
   - de la keyword impresa;
   - de la **plantilla autorreferente**, con un dato declarativo por carta (por ejemplo `via_cementerio: {"coste_adicional": {"accion": "botar", "n": 3}, "ventana": "vigilia_propia"}` para #014/#047; `n: 2` para #147);
   - de las concesiones de `efectos_temporales` (#190, #178).

   El silencio la retira. No se muta `CardDef` ni la completitud del catálogo.
2. **`exhumables(jugador)` (puro).** Cartas del Cementerio propio con `tiene_exhumar`, no `jugandose`, en su ventana normal por tipo, intersecada con `ventana` si la hay. El coste adicional de la plantilla debe poder pagarse al 100 %; reutiliza `_seleccionar_botar` y los invariantes de costes de AGENTS §2.
3. **`MarcoJugada.via`** ∈ {`mano`, `exhumar`, `autorizacion`}, más el `origen` autorizado:
   - `exhumada = (via == "exhumar")`.
   - Con `exhumada`, se rechaza en la prevalidación (antes de cobrar) cualquier `coste_alternativo` o `sin_coste_impreso`.
   - Las reducciones pasan por B1 con los vetos #174/#116.
   - `exhumada` queda fijada en A (condición) aunque la carta pierda su habilidad.
4. **Destino final.** Prioridad: destino del anulador (#096) > Destierro por `exhumada` en Talismán o por «y Destiérralo» > Cementerio (ECL-005 Q8).
5. **Bandera derivada `jugada_sin_pagar_coste`.** Vale `True` si `sin_coste_impreso` o si se usó un coste alternativo cuyo texto dice «sin pagar su coste» (#133; #276/#291 si se clasifican así). La consultan #116, #174, #208, #211 y #272/#290. Nunca vale `True` con `exhumada`.
6. **Filtro `con_exhumar`** para #096: se evalúa en A y se revalida en E (CP-041).

### Prevenir

1. **Descriptor de modo de respuesta:** `{"categoria": "prevenir", "evento": afectar_carta|afectar_jugador|anular|cancelar|oro_puesto_en_juego|salir_del_juego|dano|mirar_mano|buscar, "objeto": filtro, "origen": "oponente"|"cualquiera", "n": k, "hasta": bool, "alcance": "objeto"}`. `alcance: "efecto_total"` queda reservado por si el usuario elige la otra lectura de D9.
2. **`acciones_previstas(marco) -> list[AccionPrevista]`**, pura (sin log, RNG ni elecciones). Recorre el programa del marco hasta su E y se detiene en el primer `luego`. Cada entrada: `paso_idx`, `verbo/evento`, `objetos` (uid + identidad_copia, o jugador), `controlador_efecto`, `prevenible` (False si el marco tiene `no_prevenible`, capturado en A). Los objetos salen de los objetivos capturados en A, de los pasos globales evaluados sobre el estado actual o del jugador afectado. Los pasos con elección en E sobre zonas privadas no producen objetos certeros.
3. **Legalidad de un modo `prevenir`:** existe al menos una `AccionPrevista` que encaja con el descriptor y es `prevenible`; el jugador elige en A entre 1 y `n` objetos protegibles, todos presentes en alguna acción que encaja (mínimo 1 aunque sea `hasta`); los costes se pueden pagar. La función `respuestas_legales` no ofrece el modo si no se cumple. Las demás partes del modo no cuentan.
4. **Resolución de la respuesta (E).** Añade `Prevencion{fuente, objetos, evento}` a `marco_objetivo.prevenciones`. Si la acción ya no existe, no hace nada y emite `prevencion_sin_efecto`; las partes «y» se aplican.
5. **E del marco prevenido.** Antes de aplicar cada paso, se excluyen los objetos y acciones cubiertos y se emite el evento público `accion_prevenida` (`marco`, `paso_idx`, `objeto`, `fuente`). Además:
   - Si un paso queda totalmente excluido, cuenta como 0 % para `sin_efecto` (ECL-007).
   - Si el paso anterior a un `luego` no se cumplió entero, se omite lo posterior.
   - Si la identidad cambió, la prevención no se traslada a la copia nueva.
6. **Ventana de evento** (solo si se adopta). Usa `TipoEleccion.RESPUESTA` con `marco=MarcoEvento{evento, causante, objetos}`. Se abre:
   - en C4 entre b y c, con objetos = los atacantes con su daño y las destrucciones previstas;
   - antes de aplicar un efecto diferido;
   - antes de las acciones de regla que alguna carta pueda prevenir.

   Mismo orden que el Paso D. En modo `solo_si_hay_respuesta` se cierra sola si nadie tiene respuesta aplicable, sin evento público ni consumo de RNG. En modo `siempre`, conviene abrirla únicamente en C4 para no inflar las decisiones.
7. **`no_prevenible`** se captura en A del marco (#278; #136 si se cumple su condición). Lo consultan la legalidad (punto 3) y la aplicación (punto 5).
8. **Prevenciones continuas o diferidas** (#192): `efectos_temporales` con `clave="prevenir"` y consumo automático en el punto 5. No ocupan respuesta.

## Casos de prueba sugeridos (entrada → resultado esperado)

### Exhumar y jugar sin coste

1. **P0 con #014 Belfegor en el Cementerio y 3 cartas en el Castillo, en su Vigilia** → se ofrece vía `exhumar`. Paga 1 Oro y Bota 3; P0 pierde en B porque el Castillo queda vacío. Con 2 cartas en el Castillo → no se ofrece; la consulta es pura.
2. **#014 en el Cementerio durante la Guerra, con una carta que autoriza jugar Aliados en la Guerra** → la vía Exhumar no se ofrece («En tu Vigilia»).
3. **#147 exhumado y anulado** → va al Cementerio, el botar no se devuelve y puede reintentarse en el mismo turno pagando otra vez.
4. **P1 juega #096 en el D de #014 exhumado** → anulación legal; #014 va al Destierro (destino del anulador).
5. **#096 contra #068 Baphomet jugado desde la Mano** → legal (tiene Exhumar). Contra un Aliado sin Exhumar jugado desde el Cementerio con #094 → no se ofrece.
6. **Aliado sin Exhumar con Exhumar concedida por #190, exhumado** → #096 legal en su D.
7. **#241 exhumado y anulado** → Destierro. #241 jugado desde el Cementerio con #019 El Gran Descenso (sin pagar) y resuelto → Cementerio, `exhumada=False`, `jugada_sin_pagar_coste=True`.
8. **Azazel con Exhumar (#190) en el Cementerio** → la vía `exhumar` exige 1 Oro; pedir `coste_alternativo` se rechaza antes de cobrar, sin mutar.
9. **#068 exhumado descartando para reducir, con #174 en juego** → la reducción se rechaza y se puede exhumar pagando 2.
10. **Azazel con «Botar dos» y #208 en la Reserva de P0** → paga 1 Oro adicional además del botar. Con #174 → no se ofrece. P1 con #211 → puede anularlo.
11. **#105 exhumado juega un Talismán gratis con #116 del rival** → la jugada gratis cuenta; una segunda jugada gratis en el turno se rechaza.

### Prevenir

12. **P1 juega «Destruye un Aliado» sobre el Aliado A de P0; P0 tiene #041** → en D se ofrece el modo prevenir; tras resolver, A sigue en juego, el Talismán de P1 se resuelve sin efecto y va al Cementerio, y no hay anulación.
13. **Efecto global de P1 «Destruye todos los Aliados»; P0 previene sobre A con #022** → solo A sobrevive; `accion_prevenida` una vez.
14. **«Destierra el Aliado X, Luego Roba dos cartas»; se previene X** → no se roba.
15. **Talismán de P1 con «Baraja X y Roba una carta»; se previene X** → se roba.
16. **P0 juega #041 en su propia Vigilia sin ningún marco** → no se ofrece. **#280 en D de un marco propio** → no se ofrece.
17. **#280 en D de una habilidad de P1 que hace a P0 «Descartar dos cartas»** → solo se ofrece el modo 2; P0 no descarta, busca un Aliado y #280 va al Destierro.
18. **#276 en D de #278 de P1 que busca en el Castillo de P0** → no se ofrece (ni gratis ni pagando), aunque «Robas una carta» se resolvería.
19. **#131 de P0 en D de #278** → no se ofrece. **#131 en D de El Arca de P1 («busca un Oro y ponlo en tu Oro Pagado»)** → se ofrece; tras resolver, el Oro no entra y el resto se aplica.
20. **P0 baja un Oro de la Mano en la Vigilia; P1 tiene #131** → no hay ventana (no es un efecto).
21. **#136 con su condición cumplida** → ninguna prevención se ofrece contra él. Con la condición no cumplida → sí.
22. **Ventana de evento C4:** P0 ataca con A (F3) y B (F2) sin bloqueo; P1 usa #088 sobre A → daño total 2. Sin #088 en la Mano, en modo `solo_si_hay_respuesta` no hay ventana y el log y el RNG coinciden con la ejecución anterior.
23. **Jinete X de P0 bloqueado y destruido en combate; P0 tiene #268 en juego** → la ventana de C4 ofrece «prevenir que un Jinete salga del juego»; X sobrevive. Usarla y luego el modo «Robar» en el mismo turno → el segundo uso se rechaza (límite compartido).
24. **#102 «hasta dos» sin objeto prevenible en el marco** → no se ofrece; elegir 0 objetos se rechaza.
25. **P0 previene sobre A; antes del E del marco, A sale y vuelve (copia nueva)** → la prevención no se aplica a la copia nueva y la parte sobre A falla por CP-041 (`no_vigente`).
26. **Pureza:** `respuestas_legales` y `acciones_previstas` no alteran el estado, el log ni el RNG (huella antes y después).

## Preguntas que solo el usuario puede decidir

1. **Ventana de evento (D8/Q14).** ¿Se adopta como extensión de ECL-004 Q3 («solo en el Paso D»)? Si se adopta: ¿con las reglas del Paso D (propuesta) o con las de 7.4? ¿Su ubicación en C4 es entre b y c?
2. **Alcance de «Prevén un efecto que fuera a afectarte» (#280) y «prevenir un efecto que fuera a afectar una de tus cartas» (#245).** ¿Alcance mínimo (propuesta) o el efecto entero?
3. **Belfegor y Marchosias como Exhumar (D2).** Confianza media-alta; la regla de la plantilla no coincide literalmente con su texto.
4. **Respuestas «hasta N» (Q16).** ¿Se exige al menos un objeto prevenible? Es una precisión de ECL-007 Q4 limitada a las respuestas.
5. **#116 Tablas del Juramento.** ¿«Reducir costes» y «jugar sin pagar su coste» comparten un único cupo por turno o tienen cupos separados? Si el proyecto ya lo resolvió en `test_jugar_sin_coste.py`, prevalece lo implementado; no lo he verificado.
6. **Observación de clasificación (no la modifico).** #276/#291 Colapso Global («puedes Desterrar una carta de tu mano para jugarlo sin pagar su coste») encaja en la definición de coste alternativo de `08:154-159` igual que Azazel. `datos/costes_alternativos.json` afirma que #133 es el único. Conviene que el director revise esa nota antes de conectar #276/#291.

— Especialista Claude
