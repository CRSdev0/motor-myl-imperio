# ECL-030 — Dudas acumuladas de la aplicación de ECL-028, ECL-029 y D.KWTEMP
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-11-02. Interpretación de IA; no ruling oficial.
Consulta origen: DUDAS 1–4 de `Documentacion/jugabilidad/F4_ecl028.md`; DUDAS 1 y 3 de `F4_ecl029.md`; DUDAS 1–6 de `F4_oleada3_kwtemp.md` (§6).

## Pregunta

**Bloque A (F4_ecl028).**
- **A1.** ¿Es correcto emitir el aviso CP-091 al registrar el hecho (Botar ajeno, «Barájalo», resto) y solo si alguna carta de la partida lee ese evento, en lugar de al leerlo?
- **A2.** ¿A quién se aplica el veto de Raguel (#120)? Hoy se aplica a quien pasaría a controlar el Oro.
- **A3.** Si un lote pone varios Oros y solo cabe uno, ¿entra el primero según el orden ya elegido por quien ejecuta la puesta, sin abrir una elección nueva?
- **A4.** ¿Cuenta como «Barajaste» el «Barájalo» de un Talismán que aborta por regla (`talisman_resuelto_abortado`)?

**Bloque B (F4_ecl029).**
- **B1.** ¿Es correcto emitir el aviso CP-097 de Arakiel (#126) al elegir el modo 2 en el Paso A, aunque en el Paso E ya no quede ninguna copia?
- **B2.** En Camael (#071), el Cementerio se eligió como origen de Buscar en el Paso E, igual que en Raguel, y no como objetivo del Paso A. ¿Es correcto?

**Bloque C (F4_oleada3_kwtemp).**
- **C1.** #095 Orden Restaurado: ¿«este turno» alcanza también a «gane Indestructible»?
- **C2.** #014/#047 Belfegor: «Botar tres cartas para jugarlo desde tu Cementerio» frente a ECL-009 D2.
- **C3.** #113 Corona de la Bestia: «Cuando lo uses para pagar el coste de un Aliado…». ¿Cuándo se fija la inmunidad a Anular? ¿Contradice ECL-005 Q13.4?
- **C4.** #024/#060 Estirpe Maldita: ¿qué decisiones de reglas exigen sus dos cláusulas pendientes?
- **C5.** `debe_atacar` con varios obligados y un tope de atacantes.
- **C6.** «Un Aliado» sin calificador: ¿se refiere al de cualquier jugador?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- DAR: `06_jugar_cartas.md:3-39` (pasos A–E; B1/B2 `:14-22`; siendo jugada `:34-39`); `07_habilidades.md:7-14` (en la medida de lo posible; fuera del juego), `:72-77` (prevalece el negativo / la restricción), `:78-88` (7.5 duración); `05_fases.md:41-53` (la Batalla es opcional; Paso de Ataque), `:118-122` (fin de «este turno»); `03_tipos_de_carta.md:3-8`; `08_glosario.md:10-27` (Afectar), `:30-35` (Anular), `:36-50` (Barajar), `:58-72` (Buscar, en especial `:67-70`), `:99-112` (Interactuar, Condición), `:123-140` (Controlador, Convertir), `:145-186` (Coste; `:160-167` adicional, `:168-171` pagarse por completo, `:172-176` «cuando utilices este Oro para pagar…» = continua), `:233-256` (Exhumar), `:273-279` (Furia), `:280-285` (Generar), `:327-333` (Indestructible), `:377-386` (Objetivo), `:467-474` (Restricción), `:630-651` (en la medida de lo posible).
- Cartas (`myl_vigilantes.sqlite`, tabla `cartas`):
  - #095 Orden Restaurado (Talismán 1): «Busca en tu Castillo un Aliado de coste 1 y juégalo sin pagar su coste. Ese Aliado no puede ser Anulado y entra en juego con Furia. Puedes Desterrarla de tu Cementerio para que una carta no pueda ser afectada por efectos oponentes este turno y gane Indestructible.»
  - #014/#047 Belfegor (Aliado 1): «En tu Vigilia, puedes Botar tres cartas para jugarlo desde tu Cementerio pagando su coste. En tu Vigilia, una vez por turno, busca una carta en tu Castillo, ponla en tu Cementerio y un Aliado gana Furia por el turno. Tus demás Aliados ganan 1 de Fuerza.»
  - #113 Corona de la Bestia (Oro): «Una vez por turno, puedes Robar una carta y Barajar una carta de tu mano. Cuando lo uses para pagar el coste de un Aliado de coste 2 o menos, si atacaste con dos o más Aliados en tu turno anterior, ese Aliado no puede ser Anulado y entra en juego con Furia.»
  - #024/#060 Estirpe Maldita (Talismán 2): «Por cada Aliado de distinto coste que controles, pon una carta del tope de un Castillo en juego como un Aliado de Fuerza 2 sin habilidad. Roba dos cartas y tus Aliados ganan 1 de Fuerza permanentemente. Puedes Desterrarlo de tu Cementerio para que un Aliado de coste 2 o menos gane Furia.»
  - #071 Camael: «Cuando entra en juego, busca un Arma en tu Castillo o Cementerio y juégala reduciendo su coste en un Oro, hasta un mínimo de 0. …»
  - #120 Raguel: «Cuando entra en juego, puedes buscar en tu Castillo o Cementerio un Aliado y ponerlo en tu mano. Los jugadores solo pueden poner un Oro en juego en su turno …»
  - #126 Arakiel, #041 Visión de Enoc («Cuando se resuelva, Barájalo en tu Castillo…»), #161 Cuatro Esposas.
  - #238 Brujas de Belial: «Un Aliado de coste 2 o menos gana Indestructible, debe atacar este turno y no puede ser convertido ni cambiar de controlador, hasta tu próximo turno.» #077 Moloch: «Sólo se puede atacar con hasta tres Aliados…».
  - Contraste de redacción: #132 Jared («…pierda su habilidad y no pueda salir del juego, hasta tu próximo turno»), #214 Carro de Sol («…gane Furia, Indestructible o Imbloqueable por el turno»), #073 Dagon («por cada Oro Azi de distinto nombre que controles»), #084 Nimrod y #166 Canto de los Serafín («como un Aliado…»).
  - Cartas que ponen un Oro en juego (#170, #176, #232, #265, #278/#295, #279, #022, #029, #219, #285): en todas, quien pone el Oro es quien pasa a controlarlo.
- Proyecto: `F4_adopciones.md` (ECL-010 a ECL-029), `F3_adopciones.md:28-40` (ECL-009, D2), `F3_adopciones.md:115-123` (ECL-021, Q1 y rama del usuario), `F1_adopciones.md:74-77` (ECL-005 Q13), `ECL-005:213-250`, `ECL-009:105-140, 228-245`, `ECL-011:76-134`, `ECL-012:160-169`, `ECL-021:35-45`, `ECL-023:42,51`, `ECL-027:239-248`, `ECL-028:96-146, 275-310`, `ECL-029:145-146`; fichas CP-045, CP-068, CP-091, CP-092 y CP-097.

## DAR literal (citas breves)

- 7.5 (`07:79-81`): los efectos sin duración «tienen duración indefinida», salvo la modificación de Fuerza, que es siempre por el turno.
- Buscar (`08:69-70`): «Si se elige buscar en una Zona pública, esa acción requiere hacer objetivo a la carta que se seleccionará.»
- Paso A (`06:10-12`): en él se seleccionan los objetivos.
- Anular (`08:30-32`): solo se puede Anular una carta «luego de que se hayan pagado todos sus costes».
- Condición (`08:108-111`): las condiciones se cumplen en el Paso A y permanecen hasta el E aunque la carta pierda su habilidad.
- Coste (`08:172-176`): las habilidades que modifican el pago («cuando utilices este Oro para pagar el coste de un Arma…») «corresponden a habilidades continuas».
- Exhumar (`08:249-251`): un Aliado que dice «Puedes jugar este [X] desde tu Cementerio pagando su coste» se considera con Exhumar.
- Afectar (`08:15-16`): si un efecto no especifica zonas, su alcance es solo para cartas en juego. El texto no limita por controlador.
- Restricción (`08:467-470`): una restricción limita lo que puede hacer **cada jugador**.
- Batalla (`05:41-42`): es opcional y «solo existe si el jugador activo decide realizar un Ataque».
- Convertir (`08:138-140`): el nuevo tipo reemplaza a los anteriores.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

| Criterio | Contenido | Relación |
|---|---|---|
| ECL-023 U2 (usuario), CP-077 | Un aborto reglamentario es una resolución en la medida de lo posible; el error técnico, no | Se respeta (A4) |
| ECL-028 H1(4), CP-092.3 | En un lote con un solo hueco, elige quién entra quien ejecuta la puesta | Se precisa (A3) |
| ECL-021 Q1 + rama (usuario), CP-068, CP-069 | La carta que un efecto **juega** desde una zona pública es objetivo del Paso A; la rama se declara en el Paso A | **La implementación de #071 se desvía** (B2) |
| ECL-029 P8a | Camael: la rama Cementerio es objetivo del Paso A | **Desvío** (B2) |
| ECL-012 Q6, CP-045 | Búsqueda con dos orígenes: una sola zona; en el Cementerio, las cartas son objetivos | Observación O1 sobre el momento |
| ECL-009 D2 (adoptado) | Belfegor tiene Exhumar; «Botar tres» es un coste adicional que se paga en B | Se aplica sin cambios (C2) |
| ECL-005 Q13.4, F1_adopciones Q13 | La inmunidad que da la instrucción que **juega o paga** se fija en el Paso A **o en el B** (#113 citado expresamente) | Ya resuelve C3 |
| ECL-012 Q1 | «Una carta» sin zona = en juego, de cualquier jugador | Se extiende a «un Aliado» (C6) |
| ECL-011 P1, ECL-012 Q9, ECL-027 P11 | «Un Cementerio» / «un Castillo» = uno solo, el de cualquier jugador, elegido en el Paso A | Se aplica a C4 |
| CP-044 | Coste de una carta en juego = impreso + modificadores continuos; un Oro no tiene coste | Se aplica a C4 |
| CP-049, CP-072, CP-087, ECL-023 U1 | Entrada convertida: sin habilidad antes del ETB, Fuerza expresa, la conversión al entrar es entrada | Se aplica a C4 |
| ECL-010 E.MATUSALEN | El conjunto afectado se fija al resolver | Se aplica a C4 |
| CP-091, ECL-029 D4 | El Botar pagado como coste no es daño ni «por daño» | Se aplica a C2 |

No hay contradicciones con el DAR literal en lo adoptado. Lo único que no cuadra es la implementación de #071 (B2), que se aparta de un criterio que decidió el usuario.

## Interpretación y razonamiento

### A1 — Momento del aviso CP-091

No es una cuestión de reglas. El aviso es solo de auditoría y la regla del proyecto es emitirlo «cuando cambia el resultado y nunca desde consultas». El cambio de resultado se produce cuando una condición lee el historial, pero esas lecturas son puras y no pueden emitir. Registrar el aviso al anotar el hecho, y solo si alguna carta de la partida lee ese evento (`historial_leido`), es la mejor aproximación posible: no deja rastro en partidas sin lectores y no altera las huellas. **Correcto.** Confianza alta (técnica).

### A2 — A quién se aplica el veto de Raguel

**(a) Literal.** «Los jugadores solo pueden poner un Oro en juego en su turno.» Es una restricción por jugador (`08:467-470`). El sujeto de «poner» es quien pone el Oro, y «en su turno» se refiere al turno de ese mismo jugador.

**(b) Interpretación.**
- El destinatario literal es **quien ejecuta la puesta** (CP-013: quien cumple la instrucción).
- En todo el catálogo, quien pone el Oro es también quien pasa a controlarlo (#170, #176, #232, #265, #278/#295, #279, #022, #029, #219, #285). La Legión de Honor (#216) y Serafurgia (#263) mueven o convierten dentro del juego, así que no son entradas (CP-071).
- Por tanto, el criterio implementado («quien pasaría a controlar») da hoy el mismo resultado.

**Respuesta.** Se mantiene lo implementado. Si en el futuro una carta hace que un jugador ponga un Oro bajo el control de otro, el veto y el cupo deben medirse por **quien pone** el Oro. Conviene dejarlo escrito en la ficha CP-092. Confianza media. No hay consecuencias de juego actuales.

### A3 — Lote con varios Oros y un solo hueco

ECL-028 H1(4) y CP-092.3 dicen que elige quien ejecuta la puesta. Tomar «el primero del orden ya elegido» equivale a eso **solo si** ese orden lo eligió libremente el ejecutor. Si el orden viene impuesto (el orden físico del Castillo, de lo mostrado o de una lista del programa), no es una elección.

**Respuesta.**
- Si el orden lo eligió libremente el ejecutor, se acepta.
- Si no, hay que ofrecerle la elección de cuál entra. Basta con una elección de 1 entre los candidatos, sin reordenar nada más.
- Los Oros que no entran se quedan en su origen (CP-092.3). Si el origen es un conjunto mirado o mostrado con «Baraja el resto», siguen el destino del resto.

Confianza media. Impacto bajo: depende de que exista en el catálogo conectado un lote real con varios Oros.

### A4 — «Barájalo» de un Talismán que aborta por regla

ECL-023 U2 (usuario) dice que un aborto reglamentario es una resolución en la medida de lo posible (`07:9-12`). El Talismán «se resuelve», así que su cierre «Barájalo» se aplica y la carta se Baraja físicamente en el Castillo. Eso es Barajar una carta (`08:40-42`; ECL-028 H3). Un error técnico queda fuera de las reglas. La anulación no cuenta: el Talismán no se resuelve (ECL-005 Q8). **Correcto**; coincide con CP-091.5. Confianza alta.

### B1 — Momento del aviso CP-097

El criterio («jugarlo» = una copia de Arakiel del Castillo, con el Descarte como coste del modo) se aplica en el Paso A. Es lo que hace que el modo 2 exista y que su coste se pague en B. El resultado ya ha cambiado al elegir el modo, aunque en E no quede ninguna copia (el Descarte quedó pagado). **Correcto.** Confianza alta (técnica).

### B2 — Camael: la rama Cementerio en el Paso E

**(a) Literal.**
- `08:69-70`: buscar en una zona pública requiere hacer objetivo a la carta.
- `06:10-12`: los objetivos se eligen en el Paso A.
- `08:377-386`: es objetivo incluso si es la única opción.

**(b) Criterios adoptados.**
- **CP-068 (usuario):** la carta que un efecto **juega** desde una zona pública es objetivo del Paso A, es pública en el Paso D y se revalida en E.
- **ECL-021, rama (usuario):** la rama se declara en el Paso A, junto con su objetivo si es el Cementerio.
- **ECL-029 P8a (adoptado):** dice expresamente para #071 que el Cementerio es objetivo del Paso A.

Camael **juega** el Arma (no la pone en la mano), así que CP-068 se le aplica directamente. Raguel no sirve como precedente: pone la carta en la mano y no la juega.

**Consecuencia de juego.** Con el Paso A, el rival ve el Arma elegida en el Paso D de la disparada y puede responder, por ejemplo Desterrándola del Cementerio. Con el Paso E no puede hacerlo.

**Respuesta.**
- Corregir #071: la disparada declara la rama en su Paso A.
  - **Castillo:** zona privada, se elige en E, se puede fallar y se baraja.
  - **Cementerio:** ranura de objetivo `jugable` con la reducción de un Oro (mínimo 0) y revalidación en E (CP-041).
- La rama Cementerio solo se ofrece si hay una candidata jugable (CP-069; ECL-028 S2). La habilidad es obligatoria («busca»), y la rama Castillo siempre puede elegirse.
- No hace falta CP nuevo: se aplica CP-068 (con su aviso).
- Confianza alta.
- No es una decisión para el usuario, porque ya la tomó él (CP-068).

**Observación O1 (para el director, no se reabre nada).** `08:69-70` vale también para buscar y poner en la mano. Elegir el Cementerio en E en Raguel #120 y Remiel #072 se aparta de ECL-012 Q6 («en el Cementerio … objetivos»), como O1 de ECL-027 y P11. El impacto es bajo, porque el rival solo pierde la ventana del Paso D sobre la carta elegida. Se puede corregir cuando se toque `buscar`.

### C1 — #095: ¿«este turno» alcanza a «gane Indestructible»?

**(a) Literal.**
- 7.5: un efecto sin duración es indefinido. La excepción de la Fuerza no se aplica a Indestructible.
- El texto dice «para que una carta no pueda ser afectada por efectos oponentes este turno y gane Indestructible». «Este turno» va pegado al primer predicado, antes de la «y», y no hay coma ni duración al final.

**(b) Interpretación.**
- La edición marca las duraciones con cuidado:
  - cuando una duración rige varios predicados, va al final y tras una coma (#132 «…, hasta tu próximo turno»; #238 «…, hasta tu próximo turno»);
  - cuando rige solo uno, va junto a él (#238 «debe atacar este turno»).
- #238 es el mejor contraste: en la misma frase, «este turno» rige solo «debe atacar», y el resto lleva otra duración.
- Con ese patrón y el 7.5 literal, la lectura más fiel es que Indestructible es **indefinido**: dura mientras la carta siga en juego y se purga al salir, como cualquier efecto de instancia (premisa A1).
- La lectura distributiva («ambos por el turno») es gramaticalmente posible en español y es la que aplicó el implementador por prudencia.
- No se puede decidir por equilibrio de juego.

**Respuesta recomendada:** Indestructible indefinido. La inmunidad a efectos oponentes dura hasta el paso c de la Fase Final (`05:118-120`). «Una carta» se refiere a una carta en juego de cualquier jugador (`08:15-16`; ECL-012 Q1), e Indestructible protege a cualquier tipo de carta en juego (`08:327-330`).

Confianza media. Hay ambigüedad real de alcance y una consecuencia de juego notable (Indestructible permanente por un coste de Destierro del Cementerio). **Para el usuario.**

### C2 — Belfegor: «Botar tres cartas para jugarlo desde tu Cementerio»

No hay duda de reglas nueva. ECL-009 D2 está adoptado (`F3_adopciones.md:34`) y lo resuelve: es **Exhumar** (plantilla `08:249-251`) con un **coste adicional** de Botar tres cartas, que se paga en el Paso B junto con su Oro. «En tu Vigilia» es una restricción de momento. Modelarlo como activada sería contrario a D2: abriría un Paso D propio y se podría cancelar.

Consecuencias, todas ya fijadas:
- **Exhumar.** Sin costes alternativos (`08:235-236`), con reducciones permitidas (`08:237-239`) y anulable. Si se anula, va al Cementerio y puede reintentarse pagándolo todo otra vez (`08:245-247`). Es «carta con Exhumar» para #096 (CP-054).
- **Botar como coste.** Hay que poder pagarlo entero (`08:168-171`) con al menos tres cartas elegibles del Castillo propio (AGENTS §2.4). Toda la validación ocurre antes de cobrar el Oro. Si son las tres últimas, el jugador pierde en B (ECL-009, caso 1).
- **No es daño.** El Botar del coste no es daño ni «por daño» (CP-091.3; ECL-029 D4). No dispara «Cuando Botes esta carta por daño».

El residuo es solo técnico: un coste adicional declarado en la vía Exhumar de `_jugar_carta`. Es el `D.COSTEDECL` que señala el propio informe. Confianza media-alta, la de D2.

### C3 — #113 Corona de la Bestia

**(a) Literal.**
- Anular solo es posible después de pagar todos los costes (`08:30-32`).
- «Cuando utilices este Oro para pagar…» es la redacción del ejemplo de habilidad **continua** de `08:172-176`.

**(b) No hay contradicción con ECL-005 Q13.4.** Ese dictamen, y su adopción en F1 (Q13), dicen literalmente que la inmunidad «que concede la instrucción que la juega **o la paga** queda fijada desde el Paso A **o el Paso B**», y nombran a #113. La premisa de la duda («Q13.4 la fija en el Paso A») es una lectura incompleta. Como la anulación no puede llegar antes de que termine el pago, fijar la inmunidad en el Paso B la protege a tiempo.

**(c) Naturaleza.** No es una disparada con Paso C/D propio. Si lo fuera, el rival podría Anular el Aliado (ya pagado) antes de que se resolviera la disparada (ECL-005 Q5(a)), y la inmunidad perdería su sentido. Es una **condición del pago**, continua por `08:172-176`, que se evalúa y se fija en el Paso B de la jugada del Aliado. No consume el límite por turno de las habilidades (ECL-011 P2: no se aplica a continuas).

**(d) Detalles.**
1. **«Lo uses para pagar».** La Corona es uno de los Oros que pasan de la Reserva al Oro Pagado en el Paso B de esa jugada (`03:27-28`). Cuenta también si paga un recargo B2 de esa misma jugada, porque el pago del Paso B es uno solo (`06:19-22`). Confianza media en el caso del recargo.
   - Si un Oro generado cubre el coste, la Corona no puede usarse (`08:282-284`) y la cláusula no se aplica.
   - El jugador elige qué Oros paga (selección explícita del pago).
2. **«De coste 2 o menos».** Es el coste B1 de la jugada (`06:16-18`; ECL-028 H2).
3. **«Si atacaste con dos o más Aliados en tu turno anterior».** Se comprueba en el Paso B, con la condición de historial que ya existe.
4. **Efectos.**
   - «No puede ser Anulado» queda fijado desde B hasta E aunque la Corona pierda su habilidad o salga del juego después (`08:108-111`; ECL-005 Q13.3-4).
   - «Entra en juego con Furia» usa el registro por UID que ya existe y es permanente (7.5; criterio de §2 de kwtemp). Si la jugada se Anula por una vía que ignore la inmunidad, o no llega a entrar, el registro se descarta.
5. Vale para cualquier jugada de un Aliado: desde la Mano, Exhumar, etc.

**Respuesta.** Es implementable sin decisión del usuario: hacen falta un hecho «Oro usado para pagar la jugada X» registrado en el Paso B y la fijación de la inmunidad y de la Furia en ese momento. Confianza alta en el momento y media en el detalle del recargo.

### C4 — #024/#060 Estirpe Maldita (cláusulas 1 y 3)

1. **«Por cada Aliado de distinto coste que controles».**
   - Es el número de **valores de coste distintos** entre tus Aliados en juego. Costes 1, 1 y 2 dan 2. Es la misma construcción que #073 Dagon («por cada Oro Azi de distinto nombre»).
   - El coste es el de una carta en juego (CP-044: impreso más modificadores continuos).
   - Un Aliado sin coste (un Oro convertido en Aliado; E.COSTE0) no aporta ningún valor.
   - Se cuenta una sola vez en el Paso E, al llegar a la frase y antes de poner ninguna carta. Las cartas que se ponen no realimentan la cuenta.
   - Confianza media-alta (media en lo del Aliado sin coste).
2. **«Una carta del tope de un Castillo».**
   - «Un Castillo» es uno solo, el de cualquier jugador, elegido en el Paso A (ECL-011 P1, ECL-012 Q9, ECL-027 P11). Todas las cartas salen de ese mismo Castillo, por la lectura estricta de P1.
   - Las cartas del tope no son objetivos: el movimiento es aleatorio (`08:17-19`).
   - Con menos cartas de las necesarias, se resuelve en la medida de lo posible (`07:11-14`). Si el Castillo queda vacío, se aplica la derrota de su dueño según la regla vigente.
   - Confianza media.
3. **«En juego como un Aliado de Fuerza 2 sin habilidad».**
   - Es una entrada convertida. El tipo Aliado reemplaza a todos los demás (`08:138-140`), la Fuerza es la expresa (CP-072) y la carta entra sin habilidad antes del ETB (CP-049), así que su propia entrada no dispara nada suyo.
   - Entra en la Línea de Defensa (`03:5-6`), bajo el control de quien juega Estirpe. Su dueño sigue siendo el del Castillo, y al salir va a la zona de ese dueño (`08:129-132`).
   - Conserva su coste impreso (`08:151-152`). La conversión es indefinida mientras siga en juego (7.5).
   - Es una entrada en juego de un Aliado (ECL-023 U1, CP-087 por analogía):
     - dispara «cuando un Aliado entre en juego» de otras cartas;
     - cuenta para los límites del tipo «Aliados por turno» (#062);
     - registra `turno_entrada_juego`, así que no puede atacar ese turno sin Furia;
     - no es la entrada de un Oro aunque la carta impresa sea un Oro, así que el veto de Raguel no se aplica.
4. **«Tus Aliados ganan 1 de Fuerza permanentemente».**
   - «Permanentemente» es la excepción expresa a la Fuerza por el turno de 7.5.
   - El conjunto se fija al resolver esa parte (E.MATUSALEN) y **incluye** los Aliados recién puestos, porque las partes se resuelven en el orden del texto. No alcanza a los Aliados que entren después: no es una continua.
   - CP-089 (Marca de los Justos) se aplica si procede.
5. **Umbral.** «Roba dos cartas» basta para superar el 0 % aunque la cuenta sea 0.

No hay nada que deba decidir el usuario. Se podría discutir si cada repetición del «por cada» puede elegir un Castillo distinto, pero el efecto práctico es pequeño (los topes son ocultos) y P1 ya fijó la lectura estricta.

### C5 — `debe_atacar` con varios obligados y un tope

**(a) Literal.**
- La Batalla es opcional (`05:41-42`).
- Una restricción prevalece sobre una acción (`07:72-75`).
- En la medida de lo posible (`07:9-12`).

**(b) Interpretación.**
1. Un Aliado que «debe atacar» y **puede** atacar ahora obliga a su controlador, en su turno, a entrar en la Batalla y a declararlo atacante. La obligación de la carta desplaza la opción general de `05:41-42`.
2. Si no puede atacar (sin Furia y sin un turno en juego, «No puede atacar», restricciones), la obligación se cumple en la medida de lo posible, es decir, no obliga.
3. Si atacar exigiera pagar un coste, no se le obliga a pagarlo. Hoy no hay ninguna carta así.
4. **Tope** (#077 Moloch, «hasta tres»): prevalece la restricción. Si hay más obligados que plazas, el jugador **elige** qué obligados llenan el tope. Si hay menos, todos los obligados deben estar entre los atacantes y las plazas restantes son libres.
5. La obligación solo existe al declarar. Una cancelación posterior del ataque no la incumple.
6. «Este turno» en #238: si el Aliado no es del jugador activo, la obligación caduca sin efecto.

**Respuesta.** Coincide con lo implementado, con un matiz: el jugador elige entre los obligados cuando superan el tope. Confianza media-alta. Ninguna carta conectada lo usa todavía (#238 es de D.CONTROL).

### C6 — «Un Aliado» sin calificador

**(a) Literal.** `08:15-16`: sin zona, el alcance es «cartas en juego». El DAR no restringe por controlador. Cuando el texto quiere hacerlo, lo dice («que controles», «oponente»).

**(b)** Es la misma lectura de ECL-012 Q1 para «una carta», aplicada a «un Aliado»: Belfegor, Carro de Sol, Estirpe y Jafet (#159, «hasta dos Aliados») alcanzan a un Aliado en juego de cualquier jugador. Jared dice «que controles» y se limita a los propios. Conceder Furia a un Aliado rival es legal aunque rara vez sea útil. La inmunidad del objetivo (`inmune_oponentes`, Indestructible…) se respeta igualmente.

**Respuesta.** Correcto. Confianza alta.

## Respuesta

| Punto | Respuesta | ¿Coincide con lo implementado? | Confianza | ¿Usuario? |
|---|---|---|---|---|
| A1 aviso CP-091 | Al registrar el hecho, con la condición `historial_leido` | Sí | alta (técnica) | no |
| A2 veto de Raguel | Literalmente, quien **pone** el Oro; hoy coincide con el futuro controlador | Sí (precisar CP-092) | media | no |
| A3 lote con un hueco | Elige el ejecutor; vale el orden previo solo si lo eligió libremente | Parcial | media | no |
| A4 «Barájalo» abortado | Cuenta (ECL-023 U2) | Sí | alta | no |
| B1 aviso CP-097 | Al elegir el modo 2 en el Paso A | Sí | alta (técnica) | no |
| B2 Camael | Rama en el Paso A; Cementerio = objetivo del Paso A (CP-068, ECL-029 P8a) | **No: corregir** | alta | no (ya decidido, CP-068) |
| C1 #095 | Indestructible indefinido (7.5 y redacción) | No (hoy, por el turno) | media | **sí** |
| C2 Belfegor | Exhumar con coste adicional de Botar 3 en el Paso B (ECL-009 D2) | Falta implementar | media-alta | no |
| C3 #113 | Condición del pago fijada en el Paso B (ECL-005 Q13.4 ya lo dice); no es disparada | Falta implementar | alta / media | no |
| C4 Estirpe | Valores de coste distintos en el Paso E; un Castillo en el Paso A; entrada convertida; +1 permanente a los Aliados en juego en ese momento | Falta implementar | media / media-alta | no |
| C5 `debe_atacar` | Obliga a atacar si puede; con tope, el jugador elige entre los obligados | Sí (matiz de elección) | media-alta | no |
| C6 «un Aliado» | Cualquier jugador, en juego | Sí | alta | no |

**Cartas que quedarían completas.**
- **#095**, en cuanto se decida C1. Con (a) basta cambiar a `duracion: permanente`. Con (b) queda completa tal como está.
- **#014/#047**, al implementar el coste adicional en la vía Exhumar.
- **#113**, al implementar el hecho de pago y la fijación en el Paso B.
- **#024/#060**, al implementar las cláusulas 1 y 3 (constructor `por_cada` y entrada convertida; `modificar_fuerza` masivo).
- **#071** no debería contarse como completa conforme a CP-068 hasta corregir la rama Cementerio. Decide el director.
- #120, #161 y #126 siguen completas.

## Confianza: media-alta en conjunto

Alta en A1, A4, B1, B2, C6 y el momento de C3. Media-alta en C2, C4(1) y C5. Media en A2, A3, C1, C3 (recargo) y C4(2).

## Alternativas descartadas y riesgo si fueran las correctas

- **C1, ambos por el turno.** Si fuera la correcta y se adopta (a), Indestructible duraría de más (riesgo de juego visible, pero reversible con una línea).
- **B2, Paso E.** Contradice `08:69-70` y CP-068. El riesgo de mantenerlo es que el rival pierda una respuesta legal.
- **C3 como disparada con Paso D.** La inmunidad llegaría tarde (ECL-005 Q5(a)).
- **C4, un Castillo por repetición.** Si fuera la correcta, se podrían repartir las cartas entre dos Castillos. El efecto práctico es menor.
- **C5, obligar a todos los obligados por encima del tope.** Contradice que la restricción prevalece (`07:72-75`).
- **A3, que entre siempre el primero en orden físico.** Le quitaría la elección al ejecutor (ECL-028 H1(4)).

## Contrato técnico sugerido para el motor (no normativo)

1. **B2.** La disparada ETB de #071 pasa a `modos_declaracion` (o rama), con dos modos:
   - Castillo: `buscar` con `destino: jugar` y `reduccion_coste`.
   - Cementerio: ranura `{"clase": "carta", "zonas": ["cementerio"], "jugable": {...}}` con la reducción, y paso `jugar` con `{"ref": …}` y `reduccion_coste`.

   El modo Cementerio solo se ofrece con candidata (`_modo_con_candidata_fuera_del_juego`). Se emite el aviso CP-068 al aplicarse.
2. **C1.** El segundo paso de la activada de #095, `duracion: permanente`, si el usuario elige (a).
3. **C2.** `coste_adicional_via` en la vía Exhumar de `_jugar_carta`, con un coste `botar: 3` validado junto al Oro antes de cobrar nada (`puede_pagar_accion`/`pagar_accion`). La validación se comparte con la consulta pura que ofrece la vía.
4. **C3.** En el pago del Paso B, registrar `oro_usado_para_pagar(uid_oro, uid_jugada)`. Una continua de #113 lee ese hecho y, si se cumplen el coste B1 ≤ 2 y la condición de historial, fija en el marco la inmunidad `no_anulable` (como `jugar.no_anulable`) y registra la Furia de entrada por UID. Sin Paso D propio ni consumo de límite.
5. **C4.** `por_cada: {cuenta: costes_distintos_aliados_propios}` evaluado en E. `poner_en_juego` desde el `tope` de un Castillo-objetivo del Paso A, con `como: {tipo: Aliado, fuerza: 2, sin_habilidad: true}`, reutilizando la entrada convertida de CP-087/CP-049. Después, `modificar_fuerza` masivo `{de: propio, duracion: permanente}` con el conjunto fijado al aplicar.
6. **C5.** En `atacantes_obligados` con tope, aceptar cualquier subconjunto de obligados de tamaño `min(tope, |obligados|)`.
7. **A3.** Si el orden del lote no lo eligió el ejecutor, una elección de 1 entre los Oros candidatos cuando solo queda un hueco.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. Camael entra; el Cementerio propio tiene un Arma de coste 1. P0 elige la rama Cementerio en el Paso A; en el Paso D, P1 Destierra esa Arma → en E esa parte falla (CP-041) y no se busca en el Castillo.
2. Camael sin Arma jugable en el Cementerio → solo se ofrece la rama Castillo.
3. #095 desde el Cementerio sobre un Aliado propio; pasa la Fase Final → con (a), sigue siendo Indestructible y ya puede ser afectado por efectos oponentes.
4. Belfegor en el Cementerio, Vigilia, Castillo con 2 cartas → la vía no se ofrece, la consulta es pura y no se cobra nada. Con 3 → paga 1 Oro y Bota 3, y P0 pierde en B. Anulado → vuelve al Cementerio y se puede reintentar.
5. Belfegor exhumado con el Botar de coste → #041 en el Castillo no dispara «Botes esta carta por daño».
6. #113 paga un Aliado de coste 2 tras atacar con 2 Aliados el turno anterior → el rival no puede Anularlo en el Paso D y el Aliado entra con Furia. Sin la condición de ataque → anulable y sin Furia.
7. #113 con un Oro generado que cubre el coste → la Corona no se usa y no hay efecto.
8. #113 paga y luego, en el Paso D, la Corona pierde su habilidad → el Aliado sigue siendo no anulable.
9. Estirpe con Aliados propios de costes 1, 1 y 2 → pone 2 cartas del Castillo elegido en el Paso A como Aliados de Fuerza 2 sin habilidad; roba 2; todos tus Aliados (también los 2 nuevos) +1 permanente.
10. Estirpe: el tope es un Oro → entra como Aliado y no consume el cupo de Raguel.
11. Moloch en juego y 4 obligados que pueden atacar → declarar 3 obligados cualesquiera es legal; declarar 2 obligados y 1 no obligado es ilegal.
12. Belfegor «un Aliado gana Furia» sobre un Aliado rival → legal.
13. Talismán con «Barájalo» que aborta por regla en el turno de P0 → #161 no hace Botar en la Fase Final de P0.

## Preguntas que solo el usuario puede decidir

1. **C1 — #095 Orden Restaurado: ¿«este turno» rige también «gane Indestructible»?**
   - **(a) Recomendada:** no. Indestructible es indefinido mientras la carta siga en juego (7.5 literal; la edición pone junto a cada predicado la duración que le corresponde, como en #238). La inmunidad a efectos oponentes dura solo el turno.
   - **(b)** Sí. Ambos efectos duran el turno (lectura distributiva; es la aplicada hoy).

## Indicación de CP (siguiente libre: CP-098)

- **CP-098 (C1):** duración de #095 según lo que decida el usuario. Cambia el resultado frente a la lectura actual, así que lleva aviso de auditoría.
- **CP-099 (C3):** «Cuando lo uses para pagar…» es una condición del pago, fijada en el Paso B, no una disparada; inmunidad a Anular y Furia de entrada (#113).
- **CP-100 (C4):** Estirpe. Cuenta de valores de coste distintos en E, un solo Castillo elegido en el Paso A, entrada como Aliado convertido y +1 permanente al conjunto fijado.
- **CP-101 (C2):** canonizar ECL-009 D2, que está adoptado pero sin CP. Es la plantilla de Belfegor/Marchosias: Exhumar con coste adicional de Botar en B.
- **Sin CP nuevo:** A1, A4, B1 (técnicos o ya canonizados); B2 (se aplica CP-068); C5 (hasta conectar #238); C6 (extensión literal de ECL-012 Q1).
- **Revisiones menores:** CP-092 (A2: «quien pone»; A3: elección del ejecutor si el orden no es suyo).

— Especialista Claude
