# ECL-008 — Pérdida de habilidad, Convertir y Agrupar por efecto
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-07. Interpretación de IA; no ruling oficial.
Consulta origen: F3 D1, D4, D5, D6 y D11 (`Documentacion/jugabilidad/F3_plan.md`, sección «Dudas enviadas al Especialista Claude»).

## Pregunta

- **D1.** Si una carta pierde su habilidad, ¿se revierten los efectos que su habilidad ya aplicó (Fuerza ganada permanente, «gana X», marcadores), o solo dejan de aplicar sus habilidades continuas, activadas y disparadas futuras?
- **D4.** Convertir con cambio de zona (Aliado→Oro en Oro Pagado o Reserva; Aliado→Tótem en Apoyo): ¿crea una copia nueva?, ¿dispara ETB o «entra en juego»?, ¿aplican las restricciones de entrada?, ¿qué significa «convertidas … en el Castillo» en #136?
- **D5.** Fuerza de un Tótem convertido en Aliado sin indicación (y #143, que dice «igual a su coste»), y de un Aliado que pasa a Oro y vuelve a Aliado. Coherencia con CP-025.
- **D6.** Una habilidad «una vez por turno» ya usada: si la carta pierde la habilidad y la recupera en el mismo turno, ¿puede volver a usarla? ¿Y si se convierte y deja de estar convertida?
- **D11.** Agrupar por efecto: ¿crea copia nueva?, ¿cuenta como «agrupada» una carta que no cambia (Aliado ya en Defensa, Oro ya en Reserva)?, ¿«no puede ser agrupado» bloquea también la Agrupación natural?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

DAR local:
- `docs/dar/secciones/02_zonas.md:12-36` (zonas dentro y fuera del juego; Línea de Apoyo, Defensa, Ataque, Reserva y Oro Pagado son zonas dentro del juego).
- `docs/dar/secciones/03_tipos_de_carta.md:3-28` (Aliados en Defensa; Tótem en Apoyo; Oros «puestos en juego … en la Reserva»).
- `docs/dar/secciones/05_fases.md:14-22` (Agrupación), `:27-39` (Vigilia; Oro desde la mano), `:48-53` (atacante debe haber permanecido en juego desde la última Agrupación), `:118-119` (término del turno).
- `docs/dar/secciones/07_habilidades.md:3-18` (7.1; perder la habilidad abarca toda la caja de texto), `:30-36` (continuas), `:72-77` (7.4: el negativo prevalece), `:78-88` (7.5: duración, una vez por turno, efectos suspendidos), `:104-128` (7.7 anti-bucle; el encargo cita «7.2», pero la regla está en 7.7).
- `docs/dar/secciones/08_glosario.md:3-9` (Agrupar), `:10-21` (Afectar: «la facultad de agruparse»), `:73-81` (Cancelar), `:85-105` (Copia), `:106-122` (Condición), `:135-144` (Convertir), `:149-153` (Coste), `:208-217` (Desterrar/Destruir: «Sale del juego»), `:257-272` (Fuerza), `:371-376` (Mover), `:398-409` (Portar: Arma sin portador válido), `:493-494` (Subir).
- No existe una entrada de glosario titulada «Perder habilidad». Las reglas aplicables son 7.1:15-17 y 7.4:72-75.

Texto impreso (`myl_vigilantes.sqlite`, tabla `cartas`):
- #212 Tetramorfo (Oro): «… una carta que no sea Oro y todas sus copias pierdan su habilidad hasta la Fase Final.»
- #134 Azrael (Aliado 1/2): ETB «un Aliado oponente pierde su habilidad y no puede salir del juego hasta tu próximo turno …»; continua «Las cartas oponentes en juego reducen su coste en un Oro y pierden Imbloqueable.»
- #138 Intervención Divina (Talismán): «Una carta de coste 2 o menos pierde su habilidad por el turno.»
- #202 Xanadú (Tótem): «Los Aliados de Fuerza 0 pierden su habilidad.»
- #191 Malleus Maleficarum (Oro): ETB «nombra una carta …»; «Si está en tu Reserva, las cartas nombradas con este Oro pierden su habilidad.»
- #234 Alicia en Wonderland (Aliado): «Cuando entra en juego, nombra una carta para que pierdan su habilidad en todas las Zonas mientras este Aliado esté en juego.»
- #193 Expulsar del Edén (Talismán): «… entra en juego sin habilidad hasta el comienzo de su próximo turno.»
- #063 Trompeta del Apocalipsis (Arma): «El portador pierde su Fuerza y su habilidad. … como un Aliado sin habilidad de Fuerza 2 …»
- #181 Sibila Saint Germain: «convierte un Oro oponente en un Oro sin habilidad»; «Las cartas en juego de ese tipo pierden su habilidad hasta tu próximo turno».
- #180 Shango: «puedes convertir un Aliado en un Tótem sin habilidad.»
- #143 Puerta del Firmamento (Tótem, coste 1, sin Fuerza): «Una vez por turno, puedes convertir un Tótem en un Aliado de Fuerza igual a su coste y con la habilidad “Furia”, por el turno.»
- #097 Pacto Sangriento: «Tu oponente convierte Aliados que controle en Tótem sin habilidad …»
- #067 Behemot Colosal (Aliado 1/3): «puedes poner en juego un Aliado de cualquier Cementerio como un Aliado Bestia sin habilidad.»
- #151 Azi Demoniaco: «Una vez en tu turno, convierte este Aliado hasta tu próximo turno en un Oro con la habilidad “…” y ponlo en tu Oro Pagado.»
- #152 Azi del Abismo: «Una vez por turno, Descarta … para convertir este Aliado hasta tu próximo turno en un Oro con la habilidad “…”. Tus demás Aliados ganan 1 de Fuerza.» (No indica zona de destino.)
- #136 Fin de Travesía: «Baraja todas las cartas que no sean Oros que estén convertidas en su mismo u otro tipo en el Castillo de su dueño.»
- #124 Castiel: «En tu Fase Final, puedes Barajar una carta de tu mano para agrupar un Oro.»
- #144 Magog: «En tu Vigilia, una vez por turno, elige un Oro para que no pueda ser agrupado el próximo turno.»
- #082 Gog: «Cuando entra en juego, hasta dos Aliados ganan 2 de Fuerza permanentemente. Cuando haga daño, puedes Barajarlo para que un Oro no pueda ser agrupado el próximo turno …»
- Consultadas además como contexto: #046 Libro de Revelaciones («no puede perder su habilidad y los demás Oros no pueden ser convertidos»), #114 Los Siete Sellos («No puede ser convertido»), #108 Lanza del Juramento («un Oro oponente no puede ser agrupado … hasta tu próximo turno»), #090 Juan de Patmos («convertir … en una carta del mismo tipo, sin habilidad»), #061 Sexto Sello («Si es Anulado agrupa dos Oros»), #206, #243, #238, #087.

Fe de erratas: `Especialista/fe_de_erratas_extracted.txt:1024-1037`. La errata de Caleuche, carta que no está en este catálogo, añade «No puede ser agrupado **por efectos**». La uso solo como indicio léxico.

## DAR literal (citas breves)

- 7.1 (`07_habilidades.md:15-17`): perder la habilidad «se refieren a toda la caja de texto, incluyendo condiciones, costes y efectos».
- 7.2 (`:33-36`): las continuas «comienzan a funcionar desde que la carta entra en juego».
- 7.4 (`:72-75`): entre ganar y perder una habilidad, «el negativo es perderla».
- 7.5 (`:79-81`): los efectos sin duración son indefinidos, «a excepción de los efectos que modifiquen la Fuerza de los Aliados que son siempre por el turno».
- 7.5 (`:83-88`): las habilidades se usan «una vez por turno» por regla general. Un efecto suspendido «no es una nueva habilidad ni un nuevo efecto».
- Condición (`08_glosario.md:109-111`): las condiciones permanecen hasta el paso E «incluso si la carta pierde su habilidad en el proceso».
- Cancelar (`:76-77`): la cancelación «no afecta ni hace objetivo a la carta que es fuente … sino al efecto».
- Copia (`:99-102`): para disparar habilidades de entrada o salida se consideran las características de la zona de origen; «al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese mismo turno».
- Convertir (`:136-144`): el nuevo tipo «reemplaza a todos los otros tipos»; la carta «no pierde su habilidad, pero no podrá utilizar sus habilidades que requieran que sea de un tipo diferente»; una carta sin Fuerza convertida en Aliado sin Fuerza especificada «se considera de Fuerza 0».
- Coste (`:151-153`): las cartas mantienen su coste impreso en toda zona; «el coste de una carta» es su coste de Oro.
- Agrupar (`:4-8`): mover Aliados de Ataque a Defensa y Oros de Oro Pagado a Reserva, por efecto o en la Fase de Agrupación. Se agrupan automáticamente «a menos que algún efecto de carta o habilidad no lo permita».
- Afectar (`:12`): incluye modificar «la facultad de agruparse».
- Mover (`:375-376`): «No se puede seleccionar como objetivo de una habilidad que implique Mover a una carta que ya se encuentre en la Zona de destino.»
- «Sale del juego» se define para Desterrar, Destruir y Subir desde las líneas y zonas de Oro (`:209-217`, `:493-494`). No hay definición de «entra en juego» distinta de llegar a una zona dentro del juego desde fuera.
- Agrupación paso 1 (`05_fases.md:20-22`): «Concluyen los efectos que digan “hasta el próximo turno” … y se agrupan todas las cartas que deban y puedan agruparse.»
- Atacante (`05_fases.md:50-52`): «debe haber permanecido en juego desde la última Fase de Agrupación».
- Portar (`08_glosario.md:405-406`): «Si en algún momento un Arma … queda sin portador válido, esa Arma es enviada al Cementerio.»

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **DICTAMEN_02 D13.1–D13.5** (Tetramorfo): se respetan. D13.3 (pierde toda la caja de texto, keywords y habilidades otorgadas) coincide con 7.1 y 7.4. D13.4 (si sale y vuelve a entrar, recupera la habilidad) coincide con este dictamen.
- **DICTAMEN_02 D12.5** («una vez por turno» por instancia; se renueva al reentrar): se respeta.
- **D3** (`02_decisiones.md:42-51`, «una vez por turno» por instancia, se reinicia al cambiar de zona): se respeta para salir y entrar del juego, que es la justificación expresa de D3. **Posible conflicto de alcance:** la implementación (`state.py:719-726`, `state.py:1573-1590`, `game.py:4328`) también reinicia el contador y renueva `identidad_copia` en movimientos *dentro* del juego (Defensa→Ataque, Agrupar, pagar un Oro). En D4, D6 y D11 recomiendo que los efectos con duración aplicados a la carta no se purguen en esos movimientos internos (ver Interpretación §A). No sustituyo D3: elevo la cuestión al director (ver Preguntas).
- **CP-025** (`antecedentes_especialista_A/inventario.md:267-276`, conversión a Aliado conserva Fuerza existente): se respeta. Cita «#052», pero la carta es #067 Behemot Colosal, como ya advierte F3_plan.
- **D4 de decisiones** (activar ≠ disparar): no está en juego aquí, pero «perder la habilidad» es más amplio que ambas prohibiciones (7.1).
- **CP-041 / ECL-007** (objetivo no vigente en el paso E): relevante para Agrupar por efecto con objetivo que ya no está en Oro Pagado.

## Interpretación y razonamiento

### §A. Premisa transversal: moverse dentro del juego no es entrar ni salir del juego

El DAR define «Sale del juego» solo para pasar de una zona dentro del juego a una fuera (Desterrar, Destruir, Subir). La regla de Copia aparece en el párrafo de entrada y salida del juego (`08_glosario.md:99-102`) y su ejemplo implica volver a usar una habilidad tras una reentrada. Si cada movimiento interno (atacar, agrupar, pagar un Oro, recolocar una conversión) creara una copia que purga los efectos aplicados a la carta, ocurriría lo siguiente:
- un Aliado silenciado por Tetramorfo recuperaría la habilidad al declararse atacante;
- Magog, Gog y Lanza no podrían impedir agrupar un Oro elegido en la Reserva, porque basta pagarlo para «renovarlo»;
- la conversión de Azi Demoniaco se purgaría en el mismo movimiento que ordena el texto.

Esas lecturas vaciarían textos impresos, y 7.5 dice que los efectos con duración se mantienen durante su periodo. Por tanto:

- **Interpretación A1:** los efectos con duración aplicados a una carta (pérdida de habilidad, conversión, «no puede ser agrupado», modificadores de Fuerza vigentes) **persisten** mientras la carta se mueve entre zonas dentro del juego y se **purgan** cuando sale del juego (D13.4).
- **Interpretación A2:** mover una carta entre zonas dentro del juego **no** es «entrar en juego» ni «salir del juego». No dispara habilidades de entrada o salida ni reinicia la condición de atacante de 05_fases:50-52.
- Si reiniciar «una vez por turno» en movimientos internos es correcto o no es el alcance de D3; no lo resuelvo yo (ver Preguntas, P1). Para D6 doy la respuesta según A1 y marco la dependencia.

### §B. D1: perder la habilidad no revierte lo ya resuelto

- 7.1 define qué se pierde: la caja de texto (condiciones, costes, efectos). Lo que se pierde es la *capacidad* de esa caja de producir cambios. Un efecto ya resuelto es un cambio en el estado de juego que ya no depende de la caja (Efecto, `08_glosario.md:222-224`). Cancelar ataca «al efecto», no a la carta (`:76-77`), lo que confirma que el DAR separa el efecto de su fuente.
- 7.5 (`:84-88`): un efecto suspendido («hasta tu próximo turno», «en tu próxima Fase Final, Destiérralo») es el mismo efecto ya originado, «no es una nueva habilidad». Por tanto no se interrumpe si la fuente pierde la habilidad.
- Las continuas (7.2) funcionan «mientras» la carta tenga habilidad: al perderla dejan de aplicar de inmediato, y vuelven si la recupera sin haber salido del juego.
- Las habilidades otorgadas a la carta silenciada (por ejemplo, «gana Furia» de otra fuente) quedan suprimidas mientras dure la pérdida, por 7.4 y D13.3. No se borran: si la pérdida termina antes que la concesión, reaparecen.
- La Fuerza no es caja de texto: perder la habilidad no altera la Fuerza impresa ni los modificadores ya aplicados (contraste: #063 dice expresamente «pierde su Fuerza **y** su habilidad»).
- Una habilidad ya declarada (paso A) cuya fuente pierde la habilidad antes del paso E sigue resolviéndose, por analogía directa con Condición (`:109-111`). La pérdida impide usos *futuros*. Confianza media en este punto.
- Matiz importante para el motor: hay que clasificar bien cada texto.
  - **Alicia #234** silencia mediante un **efecto de ETB con duración** («mientras este Aliado esté en juego»), no mediante una continua. Si Alicia pierde después su habilidad, el nombre sigue silenciado hasta que Alicia salga del juego.
  - **Malleus #191** silencia mediante una **continua** condicionada a «Si está en tu Reserva»: si Malleus pierde la habilidad o se paga (pasa a Oro Pagado), el silencio cesa. El nombre elegido en el ETB sigue registrado y vuelve a aplicar si se cumple de nuevo la condición sin haber salido del juego.
  - **Azrael #134** (ETB): el Aliado objetivo sigue sin habilidad y sin poder salir «hasta tu próximo turno» aunque Azrael sea silenciado después. La continua de Azrael («reducen su coste … pierden Imbloqueable») sí cesa.

### §C. D4: Convertir con cambio de zona

- **¿Entra en juego?** No. Origen y destino (Línea de Defensa→Oro Pagado o Reserva; Defensa→Apoyo) son zonas dentro del juego (`02_zonas.md`). La carta nunca sale del juego (A2): no dispara ETB, no dispara «cuando sale del juego» y no es «poner un Oro en juego» a efectos de la regla de Vigilia (`05_fases.md:28-30`, `:38`). Esa regla trata el Oro que se pone desde la mano.
- **¿Restricciones de entrada?** No aplican las que se refieren a entrar, jugar o poner en juego (por ejemplo, «no has puesto Oros en juego este turno», o anular al entrar). Sí aplican de inmediato las restricciones de *estado* que miran el tipo actual: «solo puedes controlar una copia», «los demás Oros no pueden ser convertidos» (#046), «No puede ser convertido» (#114), #238. Estas últimas impiden la conversión antes de que ocurra; con ellas el efecto se resuelve sin cambio sobre esa carta.
- **¿Copia nueva?** Según A1, a efectos de reglas no. Los efectos con duración aplicados a la carta la acompañan, incluida la propia conversión. La renovación técnica de `identidad_copia` que hoy hace `mover()` depende de P1.
- **¿Dónde queda la carta?** Si el texto indica zona («ponlo en tu Oro Pagado», #151), esa. Si no la indica (#152 a Oro, #180 y #097 a Tótem, #143 a Aliado), la carta se reubica en la zona dentro del juego de su controlador que corresponde al nuevo tipo: Aliado→Línea de Defensa, Tótem→Línea de Apoyo, Oro→Reserva. Se apoya en «permitiéndole comportarse como el nuevo tipo» (`:137-138`), en 3.1/3.4/3.5 y en Mover (`:372-374`). Para el Oro sin zona indicada, la Reserva es la zona donde los Oros «son puestos en juego» (`03_tipos_de_carta.md:26-27`). Confianza media.
- **Al expirar la conversión**, la carta vuelve a su tipo impreso y se reubica igual en la zona de ese tipo (Azi: Oro Pagado o Reserva→Línea de Defensa). Tampoco eso es entrar en juego. La conversión «hasta tu próximo turno» concluye en el paso 1 de la Agrupación, *antes* de agrupar (`05_fases.md:20-22`). Como Azi permaneció en juego, puede ser declarado atacante ese turno (`05_fases.md:50-52`). Sin texto expreso, esto es interpretación: confianza media-baja.
- **Arma portada:** si un Aliado portador deja de ser Aliado, el Arma queda sin portador válido y va al Cementerio de su dueño (`08_glosario.md:405-406`).
- **Atacante o bloqueador que deja de ser Aliado** durante la Batalla: sale del combate al dejar de estar en la Línea. Interpretación de baja confianza, solo como caso límite.
- **Habilidades propias tras convertir:** la carta conserva su caja de texto (`:141-142`) salvo «sin habilidad», pero no puede usar las que exigen el tipo anterior. Azi Demoniaco como Oro no puede usar «convierte este Aliado». Si el texto concede una habilidad («un Oro con la habilidad “…”»), la añade. No hay regla que diga que la concesión reemplaza la caja original: Convertir dice que no la pierde, y Copia (reemplazo total) es otra mecánica.
- **#136 «convertidas … en el Castillo de su dueño»:** «en el Castillo de su dueño» es el **destino** de Barajar, no la ubicación de las cartas buscadas. Barajar cartas que no están en el Castillo las envía «siempre … en los Mazos Castillos de sus respectivos dueños» (`08_glosario.md:40-42`). Sin zona especificada, el alcance es «solo a cartas en juego» (`:14-15`). En el Castillo nadie puede estar convertido: es una zona privada donde las copias son indistinguibles (`:103-105`) y donde no persiste la conversión. Por tanto #136 baraja en el Castillo de su dueño toda carta **en juego** que **no sea Oro** (tipo actual) y que esté bajo un efecto de conversión, sea a otro tipo (#180, #143, #097) o «en una carta del mismo tipo» (#090). Un Aliado convertido en Oro (Azi) es Oro según su tipo actual (`:139-140`) y queda excluido. Un Oro convertido en «Oro sin habilidad» también. Una carta puesta en juego «como un Aliado Bestia sin habilidad» (#067) sí cuenta como convertida (Marchosias #147 usa expresamente «convierte» para una operación análoga). Confianza media.

### §D. D5: Fuerza tras convertir

- **Tótem→Aliado sin Fuerza indicada:** Fuerza 0 por el texto literal (`:143-144`). La columna `fuerza = '0'` de algunos Tótem en la base (#202, #206) no es Fuerza impresa: la Fuerza solo se imprime en Aliados (`:258-259`). Para un Tótem sin Fuerza y uno con «0» en la base el resultado es el mismo.
- **#143, «de Fuerza igual a su coste»:** el texto fija la Fuerza base (Regla de Oro). «Su coste» es el coste de Oro del Tótem convertido (`:151-153`), con las modificaciones de coste vigentes en ese momento (por ejemplo, la continua de Azrael). Propongo **fijarla al resolver** y no recalcularla: Convertir asigna una característica en un instante, y el texto no dice «mientras». Encima se suman los modificadores de Fuerza ordinarios. Expira «por el turno» junto con la conversión. Confianza media-baja en lo de fijar al resolver.
- **Aliado→Oro→Aliado (Azi):** como Oro carece de Fuerza relevante (Xanadú no lo ve como «Aliado de Fuerza 0»). Al expirar la conversión recupera su tipo y su Fuerza impresa (CP-025: no se sobrescribe con 0 lo que ya tenía Fuerza). Los modificadores de Fuerza «por el turno» (7.5) caducan en su plazo normal. Los modificadores **permanentes** (Gog #082) aplicados antes de convertir: según A1 no se purgan porque la carta no salió del juego; quedan latentes mientras no es Aliado y se reaplican al volver. Confianza baja: el DAR no trata la Fuerza de un no-Aliado.
- **Coherencia con CP-025:** Behemot #067 pone en juego, por ejemplo, un Aliado impreso de Fuerza 3 «como un Aliado Bestia sin habilidad». Es Aliado y tiene Fuerza impresa, así que conserva 3. Una carta sin Fuerza puesta como Aliado sin valor expreso tiene 0. Una Fuerza expresa (#063 «Fuerza 2», #143, #147) prevalece sobre ambas reglas. Las tres reglas son compatibles con CP-025.
- **Aliado→Tótem→Aliado:** como Tótem no tiene Fuerza aplicable. Si se reconvierte en Aliado sin indicación, aplica CP-025: conserva la Fuerza impresa porque la carta sí la tiene.

### §E. D6: «una vez por turno» tras perder y recuperar, o convertir y desconvertir

- El uso se cuenta por copia (D3, D12.5; Copia `:101-102`). Lo único que el DAR reconoce para volver a usar una habilidad ya usada es **cambiar de zona** (convertirse en «copia distinta»).
- **Perder y recuperar la habilidad sin moverse** no cambia la copia, así que el uso sigue consumido: **no puede volver a usarla** ese turno. Ejemplos: Malleus sale de la Reserva al pagarse; Alicia sale del juego; Xanadú sale o el Aliado deja de tener Fuerza 0. Confianza alta: no hay texto que dé otra vía de reinicio, y permitirlo convertiría la pérdida temporal en un beneficio.
- **Convertir y dejar de estar convertida sin cambiar de zona:** mismo resultado, no reutiliza. Por ejemplo, Puerta convierte en Aliado un Tótem que no se mueve porque ya estaba donde corresponde; el caso típico con reubicación es el siguiente.
- **Convertir con reubicación dentro del juego (Apoyo→Defensa, Defensa→Oro Pagado):** según A1, no es salir ni entrar del juego, así que no debería reutilizar. Pero la implementación vigente de D3 reinicia el contador en todo `mover()`. Esto depende de P1. Mientras el usuario no decida, el motor debe aplicar una sola regla coherente para todos los movimientos internos (atacar, agrupar y convertir).
- Si la carta sale del juego y vuelve: copia nueva, puede volver a usarla (D3, D12.5) y recupera la habilidad (D13.4).
- Expulsar del Edén #193 («entra … sin habilidad»): lo menciono solo por coherencia. El texto expreso prevalece sobre la regla de características de origen de Copia (`:99-101`), así que no captura ETB. Encaja con el plan de F3; no se preguntó.

### §F. D11: Agrupar por efecto

- **¿Copia nueva?** Agrupar es Mover entre zonas dentro del juego (`:4-6`). Según A1, no es entrar ni salir: no dispara ETB ni efectos de salida y mantiene los efectos con duración (silencio, «no puede ser agrupado», conversión). Lo que pase con el contador de «una vez por turno» depende de P1, igual que en la Agrupación natural, que hoy ya renueva la identidad (`state.py:1573-1590`).
- **¿Una carta que no cambia cuenta como agrupada?** No. Agrupar *es* el movimiento Ataque→Defensa u Oro Pagado→Reserva. Además, Mover prohíbe elegir como objetivo una carta que ya está en la zona de destino (`:375-376`).
  - #124, #206 y #243 («agrupar un Oro») solo pueden elegir un Oro que esté en Oro Pagado. Sin ninguno, el efecto no se resuelve en más de un 0 % (7.3, `07_habilidades.md:47-48`). En #124 y #206 eso impide usar la habilidad y pagar su coste.
  - #061 («agrupa dos Oros», sin objetivo previo porque ocurre al ser Anulado) agrupa los que pueda hasta dos (7.1:9-11). Un Oro en Reserva no cuenta.
  - Un Aliado ya en Defensa no se «agrupa» en la Agrupación natural: no genera evento de agrupación ni cuenta para efectos que miren cartas agrupadas.
- **¿«No puede ser agrupado» bloquea la Agrupación natural?** Sí. Fase de Agrupación y Glosario: se agrupa automáticamente «a menos que algún efecto … no lo permita» (`05_fases.md:17-18`; `08_glosario.md:7-8`). Afectar incluye «la facultad de agruparse». La errata de Caleuche añade expresamente «**por efectos**» cuando solo se quiere bloquear la agrupación por efecto, lo que indica que la forma sin calificar bloquea ambas. Por 7.4, la restricción prevalece sobre un efecto que ordene agrupar.
- **Ventanas:**
  - **#144 Magog** (en tu Vigilia: «el próximo turno»): bloquea toda agrupación de ese Oro, natural o por efecto, durante el turno siguiente completo. Ese turno es del rival, así que bloquea su Agrupación. No bloquea agrupar ese Oro por efecto en lo que queda del turno actual. Expira en el término de ese turno (`05_fases.md:118-119`).
  - **#082 Gog:** igual.
  - **#108 Lanza** («hasta tu próximo turno»): bloquea desde la resolución, incluida la Agrupación del rival. Concluye en el paso 1 de mi próxima Agrupación, *antes* de agrupar. Desde ese momento el Oro rival vuelve a poder agruparse, por efectos o en la siguiente Agrupación del rival.
  - El Oro elegido puede estar en Reserva al elegirlo. Si después se paga, la restricción lo acompaña (A1). Si sale del juego, la restricción se purga.

## Respuesta

**D1.** Perder la habilidad **no revierte** nada ya resuelto:
- Se mantienen la Fuerza ganada (incluida la «permanente»), las habilidades concedidas por efectos resueltos a *otras* cartas, las restricciones o pérdidas con duración impuestas por sus ETB o activadas (Azrael, Magog), los efectos suspendidos (7.5), los nombres elegidos y los marcadores.
- Mientras dure la pérdida, se suprimen sus continuas (Azi del Abismo +1, Xanadú, Malleus), sus activadas y disparadas futuras, sus keywords y las habilidades que otra fuente le haya concedido. La Fuerza no se altera.
- Si la carta recupera la habilidad sin salir del juego, sus continuas vuelven a aplicar con el estado registrado (por ejemplo, el nombre de Malleus).
- Una habilidad ya declarada cuya fuente pierde la habilidad antes del paso E termina de resolverse.
- Alicia #234 es un efecto de ETB con duración, no una continua.

**D4.**
- Convertir dentro del juego, con o sin cambio de zona, **no** es entrar ni salir del juego: no dispara ETB ni efectos de salida y no cuenta como poner un Oro.
- Las restricciones de entrada o de juego no aplican; las de estado (no convertible, límite de copias controladas) sí.
- Los efectos con duración sobre la carta, incluida la propia conversión, la acompañan. La renovación del contador de «una vez por turno» depende de P1.
- Si el texto no dice zona, la carta va a la zona de su nuevo tipo bajo su controlador; al expirar, vuelve a la de su tipo impreso.
- Un Arma cuyo portador deja de ser Aliado va al Cementerio.
- #136 baraja en el Castillo de cada dueño todas las cartas **en juego** que no son Oro según su tipo actual y que están convertidas, a otro tipo o al mismo tipo «sin habilidad».

**D5.**
- Tótem→Aliado sin indicación: Fuerza 0.
- #143: Fuerza base = coste de Oro del Tótem al resolver, más los modificadores ordinarios, por el turno.
- Aliado→Oro→Aliado: recupera su Fuerza impresa. Los modificadores por el turno caducan normalmente; los permanentes quedan latentes y se reaplican (baja confianza).
- Behemot: Fuerza impresa (CP-025). Una Fuerza expresa prevalece siempre. Todo es coherente con CP-025.

**D6.**
- Perder y recuperar la habilidad en el mismo turno, sin salir del juego: **no** puede volver a usarla.
- Convertir y desconvertir sin cambio de zona: **no**.
- Con reubicación dentro del juego: según este dictamen tampoco, pero está sujeto a P1 (la implementación actual de D3 sí reinicia).
- Si sale y vuelve a entrar: sí.

**D11.**
- Agrupar por efecto no crea una copia a efectos de entrada o salida y conserva los efectos con duración. El contador de usos depende de P1.
- Una carta que no se mueve (Aliado en Defensa, Oro en Reserva) **no** cuenta como agrupada y no puede ser objetivo de «agrupar».
- «No puede ser agrupado» **bloquea también la Agrupación natural** durante su ventana.

## Confianza: media — por pregunta

- D1: **alta** en la no reversión de efectos resueltos y en el cese de continuas; **media** en que la habilidad en curso termine (por analogía con Condición).
- D4: **alta** en «no entra en juego / no ETB»; **media** en la reubicación por tipo y en la lectura de #136; **media-baja** en la expiración de Azi a Línea de Defensa.
- D5: **alta** en Fuerza 0 sin indicación y en la coherencia con CP-025; **media-baja** en fijar #143 al resolver; **baja** en los permanentes latentes.
- D6: **alta** en «perder y recuperar no reinicia»; **media**, dependiente de P1, con reubicación.
- D11: **alta** en el bloqueo de la Agrupación natural y en «no cuenta si no cambia»; **media** en las ventanas temporales.

## Alternativas descartadas y riesgo si fueran las correctas

1. **Perder la habilidad revierte lo aplicado** (por ejemplo, Gog silenciado quita los +2 permanentes que dio). Descartada: 7.1 habla de la caja de texto, no del estado ya cambiado, y 7.5 separa el efecto de su fuente. Riesgo si fuera correcta: habría que rastrear y deshacer cada efecto por fuente, y Tetramorfo se volvería mucho más fuerte.
2. **Todo cambio de zona, también dentro del juego, crea una copia que purga los efectos.** Descartada (§A). Vacía Magog, Gog y Lanza sobre Oros de la Reserva, hace que atacar elimine el silencio de Tetramorfo y purga la propia conversión de Azi. Riesgo si fuera correcta: habría que purgar los `efectos_temporales` en Agrupar y al atacar, contra el uso evidente de esas cartas.
3. **Convertir con reubicación es «entrar en juego» y dispara ETB.** Descartada: no hay paso por zona fuera del juego. Riesgo: ETB duplicados (por ejemplo, Tetramorfo convertido robaría otra vez).
4. **La carta convertida se queda en su zona original** (Aliado en Apoyo). Descartada: no podría comportarse como el nuevo tipo (no podría atacar ni bloquear). Riesgo bajo; el cambio en el motor sería localizado.
5. **#136 se refiere a cartas convertidas dentro del Castillo.** Descartada: no existe estado observable de conversión en una zona privada (`08_glosario.md:103-105`), y el sintagma es el destino de Barajar. Riesgo: #136 no haría nada.
6. **«No puede ser agrupado» solo bloquea la agrupación por efectos.** Descartada por el texto de la Fase de Agrupación y por el contraste con la errata «por efectos». Riesgo: Magog y Gog serían casi inútiles.
7. **Recuperar la habilidad reinicia «una vez por turno».** Descartada: el único reinicio previsto es el cambio de zona.

## Contrato técnico sugerido para el motor (no normativo)

1. **Pérdida de habilidad (`perder_habilidad`)**
   - `silenciada(inst)` es un estado *derivado*: efectos de instancia con duración, o continuas activas que la apuntan, filtradas por el anti-bucle de 7.7. Excepción: `no_puede_perder_habilidad` (#046 en Reserva). Entre «pierde la habilidad» y «no puede perder la habilidad», leo como negativo la restricción «no puede», de modo que #046 conserva su habilidad. Es una interpretación de 7.4 de confianza media: regístrese como decisión de prioridad.
   - Silenciar **no** toca `fuerza_mod`, contadores, marcadores, restricciones impuestas a otras cartas ni efectos suspendidos registrados.
   - `keywords_efectivas`, `auras_de`, `restricciones_activas`, `puede_activar`, `puede_disparar` y las concesiones recibidas consultan `silenciada()`.
   - Las habilidades ya comprometidas (marco en curso, pasos A–E) no se abortan por un silencio sobrevenido.
2. **Clasificación de textos**
   - Alicia #234: efecto de ETB con duración `mientras_fuente_en_juego` (no se purga si Alicia es silenciada).
   - Malleus #191: continua condicionada a `zona == RESERVA_ORO` y no silenciada. El nombre se guarda en la instancia desde el ETB.
   - Azrael #134: ETB con duración `hasta_proximo_turno_del_controlador` + continua.
3. **Duración frente a movimiento**
   - `efectos_temporales` y `conversion` se purgan **solo** al pasar a una zona fuera del juego (o al revés).
   - Moverse entre `ZONAS_MESA` (Defensa, Ataque, Apoyo, Reserva, Oro Pagado) los conserva.
   - Se recomienda separar en `mover()` la renovación de `identidad_copia` y de `habilidades_usadas` según `origen.en_juego and destino.en_juego`, pero eso cambia D3 y requiere decisión (P1). Hasta entonces, no introducir purgas nuevas en movimientos internos.
4. **Conversión**
   - `CardInst.conversion = {tipo, fuerza_base|None, modo_habilidad: conserva|sin|concede(texto), raza?, expiracion, origen_efecto}`.
   - `tipo_efectivo` y `fuerza_base_efectiva` se derivan; `CardDef` nunca se muta.
   - Al aplicar: si cambia la familia de zona, `reubicar_interno(inst, zona_del_tipo)` sin eventos de entrada o salida y sin tocar `turno_entrada_juego`. Se envían al Cementerio las Armas cuyo portador dejó de ser Aliado.
   - Al expirar: reubicación inversa, también sin eventos de entrada o salida.
   - Se respetan `no_puede_ser_convertido` (#114, #238 y la continua de #046) como filtro de objetivo y en el paso E.
   - #136 filtra `inst en ZONAS_MESA and inst.conversion is not None and tipo_efectivo != ORO`.
5. **Fuerza tras convertir**
   - `fuerza_base` = expresa ▸ impresa (si es Aliado impreso, CP-025) ▸ 0.
   - #143: `fuerza_base = coste_efectivo(tote)` capturado al resolver.
   - Los modificadores permanentes se conservan en la instancia mientras no salga del juego. `fuerza()` devuelve `None` o no aplica si el tipo efectivo no es Aliado.
6. **Una vez por turno**
   - Se marca por `(identidad_copia, clave_habilidad, turno)`.
   - Recuperar la habilidad o deshacer la conversión no borra la marca.
   - El reinicio solo procede donde lo establezca P1.
7. **Agrupar**
   - `agrupar_carta(inst, por_efecto: bool)` exige `inst.zona in (LINEA_ATAQUE, ORO_PAGADO)`. Si no, rechaza la selección en la validación previa (Mover).
   - `puede_agruparse(inst, por_efecto)` consulta las restricciones `no_agrupable{alcance: natural+efecto | solo_efecto, ventana}`.
   - El bucle de la Fase de Agrupación expira primero las duraciones «hasta el próximo turno» y después agrupa respetando `puede_agruparse`.
   - El evento `agrupar` solo lista las cartas efectivamente movidas.
   - Magog y Gog: ventana = turno ordinal siguiente completo. Lanza: desde la resolución hasta el comienzo del próximo turno del controlador del efecto.
8. La consulta de legalidad de «agrupar un Oro» o «convertir» es pura (sin RNG, log ni mutación), en línea con AGENTS.md §2.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. Gog entra y da +2 permanente a sí mismo; después Tetramorfo lo silencia → Fuerza 6, sin Furia; el +2 se mantiene.
2. Azi del Abismo en juego (+1 a los demás) es silenciado por #138 → los demás Aliados vuelven a su Fuerza; en la Fase Final termina el silencio y el +1 vuelve.
3. Azrael silencia con su ETB al Aliado X; luego Azrael es silenciado → X sigue sin habilidad y sin poder salir hasta el próximo turno del controlador de Azrael; la reducción de coste y la pérdida de Imbloqueable del rival cesan.
4. Malleus nombra «Shango»; Malleus se paga (va a Oro Pagado) → Shango recupera la habilidad; en la Agrupación siguiente Malleus vuelve a la Reserva → Shango la pierde otra vez (mismo nombre registrado).
5. Alicia nombra una carta; luego Alicia es silenciada → el nombre sigue silenciado; Alicia es destruida → el silencio termina.
6. Tetramorfo silencia a un Aliado A; A es declarado atacante → A sigue silenciado (no hay copia nueva por moverse dentro del juego).
7. Una habilidad de A (una vez por turno) se usa; Xanadú silencia a A (Fuerza 0); A gana Fuerza y recupera la habilidad → no puede volver a usarla ese turno.
8. Azi Demoniaco se convierte en Oro y va a Oro Pagado → sin ETB ni «sale del juego»; no cuenta como Oro puesto ese turno; su Arma va al Cementerio; no puede usar «convierte este Aliado»; tiene la habilidad concedida.
9. Comienza el turno siguiente del controlador de Azi → la conversión concluye antes de agrupar; Azi queda en Línea de Defensa con su Fuerza impresa y puede atacar.
10. Shango convierte un Aliado rival en Tótem sin habilidad → pasa a la Línea de Apoyo del rival; sin ETB; el contador de usos según P1.
11. Puerta convierte Stonehenge (coste 2) → Aliado de Fuerza 2 con Furia en Línea de Defensa; puede atacar; al terminar el turno vuelve a Tótem en Apoyo.
12. Behemot pone del Cementerio un Aliado impreso 1/3 → Aliado Bestia sin habilidad de Fuerza 3, sin ETB.
13. Tótem sin Fuerza convertido en Aliado por un efecto sin Fuerza indicada → Fuerza 0.
14. Fin de Travesía con: un Tótem-Aliado de Puerta, un Aliado-Tótem de Shango, un Oro de Juan de Patmos, Azi-Oro y un Aliado de Juan de Patmos convertido en «Aliado sin habilidad» → se barajan el Tótem-Aliado, el Aliado-Tótem y el Aliado de Patmos; el Oro y Azi-Oro no.
15. Fin de Travesía sin cartas convertidas en juego → no puede jugarse (efecto 0 %); el Castillo no se baraja.
16. Magog elige en mi Vigilia un Oro rival que está en el Oro Pagado del rival → en la Agrupación del rival (turno siguiente) ese Oro no se mueve; los demás sí; el log `agrupar` no lo incluye; al terminar ese turno la restricción expira.
16b. Magog elige un Oro **propio** en mi Reserva; en mi turno lo pago (pasa a Oro Pagado) → la restricción lo acompaña; en el turno siguiente (del rival) un efecto que intente agrupar ese Oro no puede elegirlo; en mi siguiente Agrupación ya no rige y se agrupa.
17. Lanza (#108) bloquea un Oro rival en su Oro Pagado → en la Agrupación del rival ese Oro no se agrupa; al comienzo de mi próximo turno el efecto concluye en el paso 1, y en la siguiente Agrupación del rival se agrupa normalmente.
18. Castiel en la Fase Final sin Oros en Oro Pagado → la habilidad no es utilizable; la consulta es pura; no se paga ningún coste.
19. Castiel con un Oro en Oro Pagado bloqueado por Magog («el próximo turno») en el mismo turno de la elección → se puede agrupar; si la ventana ya está vigente → no es objetivo legal.
20. Sexto Sello anulado con un solo Oro en Oro Pagado → agrupa uno; un Oro de Reserva no cuenta.
21. Selección de «agrupar» con un UID de un Oro en Reserva → rechazo en la validación previa sin mutación.

## Preguntas que solo el usuario puede decidir (si las hay)

- **P1 (alcance de D3).** ¿Los movimientos dentro del juego (Defensa→Ataque, Agrupar natural o por efecto, pagar un Oro, reubicación por conversión) deben crear «copia distinta», reiniciando «una vez por turno» y renovando `identidad_copia`, como hace hoy `mover()`? ¿O solo la salida y entrada del juego, que es la justificación expresa de D3? Este dictamen recomienda, como mínimo, que **los efectos con duración** no se purguen en movimientos internos (A1). Para el contador de usos no sustituyo D3; señalo que la lectura «solo salir y entrar» es más coherente con D6 y D11.
- **P2.** Reubicación por tipo cuando el texto no indica zona (Tótem→Aliado a Defensa, Aliado→Oro sin destino a Reserva) y vuelta a la zona del tipo impreso al expirar. Es interpretación sin texto expreso; confirmar.
- **P3.** Fuerza de #143: ¿fija al resolver o dinámica con el coste? ¿Y conservar los modificadores permanentes durante una conversión temporal a no-Aliado?
