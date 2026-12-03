# ECL-028 — Dudas de D.HIST (historial del turno) y de la aplicación de ECL-027
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-31. Interpretación de IA; no ruling oficial.
Consulta origen: `Documentacion/jugabilidad/F4_oleada3_hist.md` §6, dudas 1–8 (aquí H1–H8), y `Documentacion/jugabilidad/F4_ecl027.md`, «DUDAS» 1–3 (aquí S1, S2 y S3; S2 y S3 son las dos caras de la duda de Golpe Solar). Árbol leído: `C:\Users\Zek\Desktop\Pruebas_Anonimo`, rama `jugabilidad-y-especialista-claude`.

## Pregunta

Diez puntos. Ocho son de D.HIST:
- H1, #120 Raguel: «solo pueden poner un Oro en juego en su turno».
- H2: coste B1 o coste impreso en «de coste N o más» (#080, #230).
- H3: qué cuenta como «Barajaste cartas» (#161).
- H4: «no has puesto Oros en juego» (#176, #285).
- H5: «un Aliado o Bandido» (#176).
- H6: la primera jugada de #230 y su inmunidad.
- H7: «hizo daño» / «no hiciste daño» (#129, #089).
- H8: «En la Fase Final» sin posesivo (#129, #160).

Dos son de la aplicación de ECL-027:
- S1: estructura y oferta de la activada de Satanás (#009/#027).
- S2/S3: Golpe Solar (#259) como `elige: 1` y la cota de reducción del Paso A.

## Filtro previo (ya resuelto: se cita y no se reabre)

| Punto | Estado | Fuente |
|---|---|---|
| H8 «En la Fase Final» sin posesivo | **Ya decidido por el usuario.** | `F3_adopciones.md:112` (ECL-020 U-c): «“En la Fase Final” sin posesivo (#264) y “En cada Fase Final” (#248) se disparan en la Fase Final de ambos jugadores». ECL-020 ya incluía expresamente #129 y #160 en ese grupo (`ECL-020_paso_b_fase_final.md:50`). |
| H6, parte «¿una anulada cuenta?» | **Ya resuelto.** | ECL-005 Q9, adoptado (`F1_adopciones.md:70`): una carta anulada se considera jugada desde el final del Paso B y cuenta para contadores y cupos (`08:34`). |
| H6, parte «¿inmunidad al anular o fijada en el A?» | **Ya resuelto.** | ECL-005 Q13.5, adoptado (`F1_adopciones.md:74`): #230 se nombra expresamente como «inmunidad continua externa» que se evalúa viva al declarar y al resolver la anulación. |
| H4, alcance de «poner en juego» | **Ya resuelto por analogía directa.** | ECL-012 Q9(e), adoptado (`F4_adopciones.md:46`): «poner en juego» cubre toda entrada en juego, también por efecto. |
| H5, una categoría por nombre | **Precedente.** | ECL-012 Q3, adoptado (`F4_adopciones.md:39`): «Ángel» es un arquetipo por nombre. |
| S1, ranura de Cementerio sin candidatas | **Ya resuelto.** | ECL-007 Q4.4 y su corrección técnica, adoptados (`F1_adopciones.md:90-92`): una ranura de Cementerio con menos candidatas se resuelve en la medida de lo posible y no impide usar la habilidad si otra parte supera el 0 %. |
| S2, rama de origen en el Paso A | **Ya resuelto.** | CP-069 (ECL-021, decidido por el usuario): la rama Mano/Cementerio se declara en el Paso A, y «una rama sin candidata jugable en el Cementerio no se ofrece». |
| S3, momento de la reducción | **Ya resuelto.** | ECL-027 P9, adoptado (`F4_adopciones.md:177`). Aquí solo se precisa la cota del Paso A. |

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR** (`docs/dar/secciones/`):
- `01:12` (Fuerza);
- `02:13-21` (Reserva y Oro Pagado son zonas en juego);
- `03:57-61` (Oros: «sólo son puestos en juego una vez por turno»);
- `05:27-38` (Vigilia: el Oro de la mano), `05:102-110` (daño de combate como un solo total), `05:118-122` (cuenta de acciones por turno);
- `06:63-78` (jugar; B1 «interactúa con otros efectos (Anula una carta de coste X, cuando juegues una carta de coste X…)»);
- `07:3-18` (condición, coste y efecto; en la medida de lo posible), `07:37-44` (activadas y disparadas), `07:46-53` (umbral; Paso A), `07:72-75` (prevalece lo negativo), `07:83-84` (una vez por turno);
- `08:29-35` (Anular), `08:36-49` (Barajar), `08:50-57` (Botar), `08:188-198` (Daño), `08:289-295` (Hasta), `08:426-431` (Reducción de Daño), `08:449-450` («en respuesta a que tu oponente ponga un Oro en juego»), `08:467-474` (Restricción), `08:624-629` (ejemplo de Golpe Solar).

**Cartas** (`myl_vigilantes.sqlite`; en la fe de erratas no hay nada pertinente):
- #080 Armaros: «Si jugaste Aliados de coste 1 o más este turno, reduce su coste en un Oro…»
- #089 Abraham: «…Al comienzo del turno oponente, si no hiciste daño en tu turno anterior, puedes Desterrar una carta de tu mano para Robar una carta. Si Botas o Destierras del tope de tu Castillo esta carta por daño o efecto oponente…»
- #120 Raguel: «…Los jugadores solo pueden poner un Oro en juego en su turno y jugar Talismanes cuesta un Oro adicional si ya jugó Talismanes ese turno.»
- #129 Los Señalados: «Imbloqueable. No puede portar Armas. En la Fase Final, si hizo daño al Castillo oponente, gana 2 de Fuerza permanentemente.»
- #160 Mártires: «…En la Fase Final si este Aliado atacó, Destiérralo.»
- #161 Cuatro Esposas: «…En tu Vigilia, una vez por turno, puedes Barajar hasta tantas cartas de tu Cementerio como Fuerza tenga este Aliado. En tu Fase Final, si no Barajaste cartas este turno, tu oponente Bota tres cartas.»
- #176 Tesoro de Bandido (Oro): «Cuando entra en juego, busca en tu Castillo un Aliado o Bandido y ponlo en tu mano. En tu Vigilia, si no has puesto Oros en juego este turno, puedes poner un Oro del Cementerio oponente en tu Reserva. Tus Aliados Bandido ganan 1 de Fuerza.»
- #230 Trono divino (Oro): «…La primera Arma o Tótem de coste 2 o más que juegues en tu turno no puede ser Anulado.»
- #285 Infernum vox (Oro): «En tu Vigilia, si no pusiste Oros en juego este turno, ponlo de tu mano en tu Reserva…»
- #009/#027 Satanás: «Exhumar. ⏎ Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas. ⏎ Una vez en tu turno, sube un Aliado de tu Cementerio a tu mano y tu oponente Bota tantas cartas como su Fuerza. Roba dos cartas o genera un Oro para Aliados por el turno.»
- #259 Golpe Solar: «Cuando juegues esta carta, Destiérralo. Descarta hasta dos cartas y juega un Aliado de tu mano o Cementerio reduciendo su coste en tantos Oros como cartas hayas Descartado, hasta un mínimo de 0. Baraja hasta una carta oponente de coste 2 o menos.»

**Cartas de contraste:**
- #127 El Bandido Egipcio (Aliado, Raza Guerrero); #139 Rito del Bandido («por cada Bandido que controles»); #170 Daga del Bandido («si es un Bandido»).
- #265 Incensario Seráfico («si ha puesto más de un Oro en juego este turno»); #197 Marcha sobre Versalles («si tu oponente puso más de un Oro en juego este turno»); #232 Mano de Destrucción («si es tu turno y no has puesto Oros en juego este turno»).
- #016/#031 Semyazza, #134 Azrael y #257 Carcosa: frases imperativas sin marcador, en la misma línea que la habilidad anterior.
- #041 Visión de Enoc («Cuando se resuelva, Barájalo»).

**Código, solo lectura:** `myl/engine/game.py:2481-2498` (`_RAZONES_BARAJAR` y registro de `barajo`), `:5076-5091` (registro de `dano_hecho`), `:13640-13660` (cierre de #041 con razón `talisman_resuelto`).

## DAR literal (citas breves)

- «Los Oros no se juegan y no tienen coste, sólo son puestos en juego una vez por turno» (`03:58-60`).
- B1: «El resultado de este cálculo es el coste de la carta que se está jugando y que interactúa con otros efectos (Anula una carta de coste X, cuando juegues una carta de coste X, etc)» (`06:76-78`).
- «Aunque una carta sea Anulada, se considera jugada para los efectos del juego» (`08:34`).
- Barajar: «Hay efectos… que Barajan cartas en juego o en otras Zonas…» (`08:40-42`); «Puede ocurrir que un efecto haga Barajar 0 cartas, por ejemplo “pon una carta de ahí en tu mano y Baraja el resto” cuando es sólo una carta… no se debe Barajar el mazo» (`08:45-49`).
- «Los efectos de cartas que hacen referencia a “Botar” implican hacer daño al Castillo del jugador afectado» (`08:51-52`).
- «Si una carta hace referencia a “Daño” sin especificar a cuál tipo de Daño corresponde, se consideran ambos tipos de Daño, Daño Directo y Daño de Combate» (`08:197-198`). El daño enviado al Destierro «de todas formas, se considera el daño» (`08:193-196`).
- Reducción de daño: «es el jugador defensor el que decide qué puntos de daño son reducidos y de qué Aliados» (`08:428-429`).
- Restricción: «limita las acciones que puede realizar cada jugador» (`08:467-470`); «si se restringe jugar cartas de cierto coste, se considera el coste impreso» (`08:472-474`).
- Prevalece la restricción sobre la acción (`07:72-75`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- ECL-005 Q9/Q13: se respetan (H6, H2).
- ECL-012 Q9(e): se respeta (H1, H4).
- ECL-012 Q3: se respeta por analogía (H5).
- ECL-020 U-c: se respeta (H8).
- ECL-007 Q4.4: se respeta (S1).
- ECL-012 Q7 / CP-046 (opción en el Paso A): se respeta (S1).
- CP-069: se respeta, y S2 señala un pequeño desvío.
- CP-088 y ECL-027 P9: se respetan (S3).
- CP-013 (actor de la instrucción): se tiene en cuenta en H3.
- ECL-010 E.COSTE0 / CP-044 (B1 para anular): coherente con H2.
- F3 Q2 (`F3_adopciones.md:56`, «(una vez) en tu turno»): se respeta (S1).

No encuentro contradicción con ningún criterio adoptado.

## Interpretación y razonamiento

### H1 — #120 Raguel: «Los jugadores solo pueden poner un Oro en juego en su turno»

**(a) Literal.**
- Es una restricción que vale para cada jugador (`08:467-470`) y prevalece sobre la acción (`07:72-75`).
- «Poner en juego» no distingue la vía (ECL-012 Q9(e)); Reserva y Oro Pagado son zonas en juego (`02:13-21`).
- La regla básica ya dice «una vez por turno» (`03:58-60`), pero `05:29-31` exceptúa los efectos.

**(b) Interpretación.**
1. **Cantidad (un Oro).** La carta solo añade algo a la regla básica si su límite alcanza también a las entradas por efecto. Si se refiriera solo al Oro de la mano, sería redundante con `05:38`. Por tanto, cada jugador puede tener **como máximo una entrada de Oro en juego por turno, por cualquier vía**: el Oro de la mano, Daga del Bandido al Oro Pagado, #265 Incensario, #219 Directorium, #176 del Cementerio oponente, #285, #232, etc. Confianza **alta**.
2. **Momento («en su turno»).** Admite dos lecturas:
   - (i) «en su turno» ubica el único Oro permitido: solo en el turno propio y como máximo uno. Son dos límites.
   - (ii) «en su turno» solo acota el período del cupo: uno por turno propio, sin decir nada del turno rival.

   El adverbio «solo» abarca todo el predicado («solo pueden [poner un Oro en juego en su turno]»), así que lo único permitido es «un Oro, en su turno». Además, la lectura (ii) produce un resultado anómalo: el turno rival quedaría sin límite (dos o más Oros), mientras que el propio tendría límite de uno. Me inclino por (i), con **confianza media**. La diferencia tiene impacto real: con (i), Raguel impide #265 Incensario Seráfico, que se pone en el Oro Pagado durante el turno rival, y cualquier puesta de Oro por respuesta en el turno ajeno.
3. **Qué entradas cuentan.** Las del turno en curso, también las anteriores a la entrada de Raguel. Las restricciones «por turno» cuentan las acciones del turno (`05:118-122`) y el historial ya existe.
4. **Efecto que pondría un Oro de más.** Esa parte no se aplica: el Oro se queda en su zona de origen, en la medida de lo posible (`07:11-14`). Si el efecto pondría varios Oros y solo cabe uno, elige cuál quien ejecuta la puesta (CP-013 por analogía).
5. **Umbral.** Una habilidad cuya única parte es poner un Oro ya vetado resuelve un 0 % y no se ofrece (F1 Q2).
6. **Convertir no cuenta.** Convertir en juego no es entrar (CP-071), así que una conversión en Oro no cuenta.

**Respuesta.** Se mantiene la lectura de dos límites que ya se registró como duda: máximo una entrada de Oro por jugador y turno, por cualquier vía, y ninguna fuera del turno propio. **Cambio:** sí. Falta el punto único de control: un veto en la entrada de un Oro en juego (`GameState.mover` hacia Reserva u Oro Pagado desde fuera del juego), consultado también por las consultas puras y por el umbral. Mientras no exista, #120 sigue parcial.

### H2 — Coste B1 en «Aliados de coste 1 o más» (#080) y «Arma o Tótem de coste 2 o más» (#230)

**(a) Literal.** `06:76-78` dice expresamente que el coste B1 es el que «interactúa con otros efectos (… cuando juegues una carta de coste X, etc)». «Si jugaste Aliados de coste 1 o más» y «la primera Arma o Tótem de coste 2 o más que juegues» son esa misma construcción. La excepción del coste impreso (`08:472-474`) vale solo para las **restricciones** a jugar, y ninguna de las dos cláusulas es una restricción: #080 es una condición de coste y #230, una inmunidad.

**(b) Interpretación.**
- B1 incluye reducciones y aumentos de B1 (con su mínimo). Los costes adicionales y los «Oros menos» de B2 no entran.
- Una carta jugada «sin pagar su coste» conserva su B1 calculado.
- Armaros no se cuenta a sí mismo durante su propio B1: la jugada se registra al terminar el Paso B (ECL-005 Q9).
- Un Aliado de coste 0 (#129) no cuenta.

**Respuesta.** B1, como está implementado. Confianza **alta** (literal). **Cambio:** ninguno.

### H3 — «Si no Barajaste cartas este turno» (#161)

**(a) Literal.**
- «Barajar» tiene dos sentidos: revolver el Castillo (`08:37-39`) y Barajar cartas a un Castillo (`08:40-42`).
- La frase lleva complemento («cartas»), así que es el segundo sentido.
- El DAR trata «Baraja el resto» como Barajar cartas: con resto 0 es «Barajar 0 cartas» (`08:45-49`). Con resto ≥ 1, por tanto, se Barajan cartas.

**(b) Interpretación.**
1. Cuenta toda carta que tú Barajas en un Castillo, propia o rival y desde cualquier zona, por efecto o por coste: el Barajar de la propia Cuatro Esposas, el de Armaros (cartas oponentes), Rafael «Barájalo» como coste, etc. Coincide con lo implementado.
2. **No cuentan:** revolver el Castillo tras buscar o mostrar; Barajar 0 cartas (`08:45-49`); el mulligan y el reparto inicial, que no son de este turno ni efectos.
3. **Actor.** Es quien ejecuta la instrucción. Normalmente es el controlador del marco, pero si el texto ordena «tu oponente Baraja…», Barajó el rival (CP-013). El atajo «controlador del marco en curso» acierta en el catálogo actual. Conviene precisarlo si aparece una delegación.
4. **Huecos de implementación** (lectura del código, `game.py:2481-2498` y `:13640-13660`):
   - «Cuando se resuelva, Barájalo en tu Castillo» (#041, y #251/#289 cuando se conecten) se registra con la razón `talisman_resuelto`, que no está en `_RAZONES_BARAJAR`. Pero el texto dice «Barájalo»: es Barajar una carta, y debe contar para su controlador. Si la carta es anulada, no se resuelve (ECL-005 Q8), así que no se Baraja y no cuenta.
   - «Pon… en tu mano y Baraja el resto» con resto ≥ 1: las cartas miradas o mostradas que vuelven barajadas al Castillo son «cartas Barajadas» según `08:45-49`. Hoy se excluyen porque su origen es `CASTILLO`. Confianza **media** en este subcaso: las cartas no salen físicamente del Castillo, pero el DAR las cuenta.

**Respuesta.** Lo implementado coincide en lo esencial. **Revisión:** sumar al registro `barajo` (i) el «Barájalo» al resolverse un Talismán y (ii) el «Baraja el resto» con resto ≥ 1. Confianza **media-alta** en general y **media** en (ii).

### H4 — «No has puesto Oros en juego este turno» (#176, #285)

**(a) Literal.** «Poner en juego» no distingue la vía (ECL-012 Q9(e)). El catálogo usa la misma expresión para contar entradas por efecto: #265 y #197 («puso **más de un** Oro en juego este turno») solo tienen sentido si cuentan las entradas por efecto, porque con la acción básica solo cabe una (`03:58-60`). #232 usa la misma fórmula que #176.

**(b) Interpretación.**
- Cuenta toda entrada de un Oro en juego bajo tu control durante este turno, por cualquier vía, incluida la del propio #176 o #285 como Oro del turno.
- No cuentan convertir (CP-071) ni ganar el control de un Oro que ya estaba en juego (no entra en juego).
- La consecuencia de diseño es coherente: #176 sustituye el Oro del turno por uno del Cementerio rival, y #285 permite ponerlo aunque antes se haya jugado otra carta (`05:29-31`).

**Respuesta.** Como está implementado. Confianza **alta**. **Cambio:** ninguno.

### H5 — #176 «busca… un Aliado o Bandido»

**(a) Literal.** En esta edición no existe la Raza «Bandido»: #127 El Bandido Egipcio es Guerrero. El catálogo usa «Bandido» como categoría por nombre y para varios tipos de carta: #139 «por cada Bandido que controles» (cuenta cartas en juego de cualquier tipo), #170 «si es un Bandido» y #176 «Tus Aliados Bandido».

**(b) Interpretación.** Si «Bandido» calificara a «Aliado», la frase «un Aliado o Bandido» sería redundante, porque todo Aliado Bandido ya es Aliado. «O Bandido» solo añade algo si incluye las cartas Bandido de otros tipos (Rito, Daga, otro Tesoro). Es el mismo trato por nombre que el de «Ángel» (ECL-012 Q3).

**Respuesta.** Como está implementado: un Aliado cualquiera, o una carta cuyo nombre contenga «Bandido», de cualquier tipo. Confianza **media-alta**. **Cambio:** ninguno.

### H6 — #230 «La primera Arma o Tótem de coste 2 o más que juegues en tu turno no puede ser Anulado»

Las dos subpreguntas ya están resueltas (ver el filtro previo). Se aplican así:
1. **«Primera».** Es la primera jugada de este turno, hecha por el controlador del Trono en su propio turno, de un Arma o Tótem con B1 ≥ 2 (H2). Se cuenta desde el final de su Paso B (ECL-005 Q9). También cuentan las jugadas anteriores a la entrada del Trono y las anuladas: si la primera que cumplía el criterio fue anulada (por ejemplo, porque entonces no había Trono, o porque este no tenía habilidad), la siguiente **no** es «la primera». Un Arma de coste impreso 3 jugada con B1 = 1 no cumple el criterio y no consume la condición de «primera».
2. **Inmunidad.** Es continua externa y se evalúa viva al declarar y al resolver la anulación (ECL-005 Q13.5). Que una jugada sea «la primera» no cambia una vez cerrado su Paso B. Lo que puede variar es que el Trono esté en juego y con habilidad.
3. «Que juegues» se refiere al controlador del Trono, y «en tu turno», a su turno.

**Respuesta.** Como está implementado. Confianza **alta** (aplicación de criterios adoptados). **Cambio:** ninguno.

### H7 — «Hizo daño» (#129) / «no hiciste daño» (#089)

**(a) Literal.** «Daño» sin especificar abarca **ambos** tipos: el Daño Directo («siempre tiene la palabra “Botar”») y el de combate (`08:188-198`). Botar por efecto es hacer daño al Castillo del jugador afectado (`08:51-52`). El daño enviado al Destierro sigue siendo daño (`08:193-196`). En combate, el defensor decide de qué Aliados se reducen los puntos (`08:428-429`), así que el daño por Aliado tras la reducción es un concepto del DAR.

**(b) Interpretación.**
1. **Excluir el Botar por efectos contradice `08:197-198`.** Lo implementado (solo el daño de combate) debe ampliarse. Confianza **alta**.
2. **#129 «si [este Aliado] hizo daño al Castillo oponente».**
   - Cuenta su aportación al daño de combate ya aplicado.
   - Cuenta también el Daño Directo al Castillo oponente cuya fuente sea esta misma carta, si alguna vez tiene o gana una habilidad de Botar. En la práctica casi siempre será daño de combate.
   - La aportación es la que queda después de la reducción que asigna el defensor (`08:428-429`). Si el motor reduce sobre el total sin asignarla por Aliado, la atribución actual («aportación > 0 cuando el Castillo recibió alguna carta») es una aproximación. Debe ajustarse cuando exista la asignación de la reducción por Aliado.
3. **#089 «si no hiciste daño en tu turno anterior».** Hacer daño es:
   - el daño de combate de tus Aliados aplicado al Castillo rival;
   - más todo Botar ordenado por un efecto (carta o habilidad) que controlas, siempre que bote al menos una carta o la envíe al Destierro en su lugar.
4. **Subcasos dudosos:**
   - **(a) Botar tu propio Castillo por tu efecto** (Satanás «cada jugador Bota tres», #170). `08:51-52` lo llama daño «al Castillo del jugador afectado» y no exige que sea el rival. Pero el uso ordinario de «hacer daño» (y el contraste con «por daño o efecto oponente» en la tercera cláusula de Abraham) apunta al daño al rival. Recomiendo contar **solo el daño a un Castillo distinto del tuyo**, con confianza **baja**.
   - **(b) Botar como coste** (Belial, Tanin «por cada carta que Botes al jugarlo»). `08:51` y `08:189-190` hablan de «efectos», y el DAR separa coste y efecto (`07:4-8`). Además, lo pagas tú y sobre tu Castillo. No cuenta. Confianza **media**.
5. **Daño 0** (Botar 0, Castillo ya vacío, combate reducido o prevenido del todo): no es «hacer daño».

**Respuesta.** **Cambio:** registrar `dano_hecho` también para el Botar por efecto. El actor es el controlador del efecto y la fuente es la carta. Para #089 solo cuenta el daño a un Castillo ajeno; para #129, solo el que tiene a esta carta como fuente. Se mantiene el registro del combate. Confianza **alta** en el cambio principal y **baja** en el subcaso (a): **para el usuario**.

### H8 — «En la Fase Final» sin «tu» (#129, #160)

Ya decidido por el usuario (ECL-020 U-c, `F3_adopciones.md:112`): el disparo se produce en la Fase Final de ambos jugadores. Las condiciones («si hizo daño», «si este Aliado atacó») se miden sobre el turno en curso. Por eso, en la Fase Final del rival casi nunca se cumplen (en su turno, tu Aliado no ataca). **Como está.** No se reabre.

### S1 — Satanás #009/#027: estructura de la activada y oferta sin Aliado

**(a) Literal.**
- En la base, los saltos de línea separan las habilidades. «Roba dos cartas o genera un Oro…» está en la misma línea que «Una vez en tu turno, sube…».
- Una frase sin disparador y sin marca sería, si fuera independiente, una activada de uso libre (`07:37-39`, `07:83-84`; CP-055).
- Los modos se eligen en el Paso A (`07:52-53`).
- Subir del Cementerio a la mano es un efecto en la medida de lo posible (`07:13-14`).

**(b) Interpretación.**
1. **Una sola habilidad.** En todo el catálogo que no es Talismán, cada frase imperativa sin marcador continúa la habilidad anterior de su misma línea:
   - #016/#031 Semyazza: «…tu oponente muestra su mano. Baraja una carta de ahí…»;
   - #134 Azrael: ETB «… Busca un Aliado en cada Castillo…»;
   - #257 Carcosa: «… Roba una carta.» dentro de su disparada.
   
   No hay ningún caso en que una frase así sea una activada propia. Leerla aparte daría a Satanás un Robar dos gratis en cada Vigilia y Guerra, sin ninguna marca textual que lo sostenga. Confianza **media-alta**: el criterio es estructural, no hay un literal expreso.
2. **El modo** (Robar dos / Oro para Aliados) se elige en el Paso A (ECL-012 Q7, CP-046) y comparte el límite «una vez en tu turno» (Vigilia y Guerra del turno propio, F3 Q2).
3. **Sin Aliado en el Cementerio:** se ofrece. La ranura fuera del juego sin candidatas vale 0 % y no bloquea el uso (ECL-007 Q4.4), y el modo elegido supera el umbral. Se sube 0 cartas y el rival Bota 0.
4. **Precisión:** «sube **un** Aliado» no lleva «hasta». Si hay al menos un Aliado en tu Cementerio, la ranura es **obligatoria**: hay que elegir uno en el Paso A (`min(1, candidatas)`, ECL-007 Q4.4) y no se puede declarar vacía para evitar subirlo. Conviene comprobar que el motor no acepte la ranura vacía cuando hay candidatas.

**Respuesta.** Como está implementado. Falta verificar la precisión 4. **Cambio:** ninguno, salvo esa prueba si falta.

### S2 — Golpe Solar #259 como `elige: 1` con un modo por origen

**(a) Literal.** La rama «de tu mano o Cementerio» se declara en el Paso A (CP-069), y el texto no dice «Elige uno». Usar `elige: 1` es una **técnica de implementación** para declarar la rama. No es una lectura reglamentaria nueva y es correcta mientras la rama quede fijada en el A.

**(b) Interpretación.**
- CP-069 dice expresamente que «una rama sin candidata jugable en el Cementerio no se ofrece».
- En Golpe Solar las demás partes («Descarta hasta», «Baraja hasta») hacen que la carta supere siempre el umbral (`08:289-293`), así que ofrecer una rama Cementerio vacía no rompe el umbral. Aun así, es una declaración sin contenido que CP-069 excluye, y no aporta nada que no dé la rama Mano.
- Con al menos una candidata (dentro de la cota, S3), el Aliado es objetivo **obligatorio** de esa rama: «juega un Aliado» no lleva «hasta».

**Respuesta.** Cambio menor: el modo Cementerio solo se ofrece si existe al menos una candidata que cumpla la cota de S3 (CP-069). El modo Mano siempre se ofrece. Confianza **media**, impacto bajo.

### S3 — Cota del Paso A: min(2, cartas interactuables de la Mano distintas del Talismán), sin reservar el Oro del propio Talismán

**(b) Interpretación.**
- La cota del Paso A es un **filtro de existencia**, no una garantía de pago. ECL-027 P9 ya prevé que el E revalide con la reducción real y que, si no se puede pagar, la parte de jugar se resuelva sin efecto, sin sustituir el objetivo, y que Barajar se aplique igualmente.
- Reservar el Oro de Golpe Solar exigiría anticipar en el A la selección del pago del B (qué Oro paga qué, Oros con uso restringido, Oro virtual). Eso viola el orden A→B y obliga a modelar alternativas de pago.
- La sobreestimación tiene un efecto acotado: permite declarar un objetivo que luego no se puede pagar, y esa parte falla. No se obtiene ninguna ventaja reglamentaria, y el rival lo ve en el Paso D.

**Respuesta.** Como está implementado (no reservar). Confianza **media**: es el mismo nivel que ECL-027 P9 y no hay un literal específico. **Cambio:** ninguno.

## Respuesta

| Punto | Recomendación | ¿Coincide con lo implementado? |
|---|---|---|
| H1 #120 | Máximo una entrada de Oro en juego por jugador y turno, por cualquier vía, y solo en el turno propio | Lectura: sí. Falta el veto único en la entrada de Oros (#120 sigue parcial) |
| H2 | Coste B1 (`06:76-78`) | Sí |
| H3 #161 | Cartas Barajadas a un Castillo por el jugador, por efecto o por coste | Sí en lo esencial. Hay que añadir «Barájalo» al resolverse (#041…) y «Baraja el resto» con resto ≥ 1 |
| H4 #176/#285 | Toda entrada de un Oro en juego bajo tu control este turno | Sí |
| H5 #176 | Un Aliado o cualquier carta «Bandido» por nombre | Sí |
| H6 #230 | Las anuladas cuentan; inmunidad viva (ECL-005 Q9/Q13.5) | Sí |
| H7 #129/#089 | «Daño» = combate + Botar por efecto (`08:197-198`); en #089, solo a un Castillo ajeno; los costes no cuentan | **No**: falta el Botar por efecto |
| H8 | Las dos Fases Finales (ECL-020 U-c) | Sí |
| S1 Satanás | Una sola activada con dos modos en el A; se ofrece sin Aliado; la ranura es obligatoria si hay candidata | Sí (verificar la ranura obligatoria) |
| S2 Golpe Solar | La rama Cementerio se ofrece solo con candidata (CP-069); el objetivo es obligatorio | Cambio menor |
| S3 Golpe Solar | Cota sin reservar el Oro del Talismán | Sí |

## Confianza: media-alta en conjunto — por punto

- **Alta:** H1 en la cantidad y la vía; H2, H4, H6, H8; H7 en el cambio principal.
- **Media-alta:** H3, H5, S1.
- **Media:** H1 en «solo en su turno»; H3 en «Baraja el resto»; H7(b); S2; S3.
- **Baja:** H7(a), el daño a tu propio Castillo.

## Alternativas descartadas y riesgo si fueran las correctas

- **H1 (ii): sin límite en el turno rival.** Si fuera la correcta, el motor bloquearía de más las puestas de Oro en el turno ajeno (#265 Incensario, respuestas). Es reversible con una bandera.
- **H1, «un Oro» solo para la acción de la mano.** Es redundante con `05:38`. Riesgo: Raguel no haría nada.
- **H2, coste impreso.** Contradice `06:76-78`; `08:472-474` solo vale para restricciones.
- **H3, contar el revuelto del Castillo tras buscar.** Contradice el complemento «cartas» y `08:45-49`.
- **H4, solo el Oro de la mano.** Contradice el uso de #265 y #197. Riesgo: #176 se activaría junto a puestas por efecto.
- **H5, solo Aliados Bandido.** Deja «o Bandido» redundante. Riesgo bajo: buscaría menos cartas.
- **H7, solo combate (lo implementado).** Contradice `08:197-198` de forma literal. Riesgo: Abraham daría su beneficio tras un turno de solo Botar.
- **H7(a), contar el daño propio.** Si fuera la correcta, Abraham se desactivaría con Satanás o Daga. Impacto bajo.
- **S1, dos habilidades.** Daría un Robar dos gratis por turno sin base textual. Riesgo alto si se adoptara por error.
- **S3, reservar el Oro.** Más preciso, pero rompe el orden A→B. Riesgo: rechazos falsos ante Oros generados o virtuales.

## Contrato técnico sugerido para el motor (no normativo)

1. **H1.** Un veto puro `GameState.puede_entrar_oro(jugador)` aplicado en `mover` cuando un Oro va de fuera del juego a Reserva u Oro Pagado, en `_poner_oro`, en `poner_en_juego`, en el `buscar` al Oro Pagado y en el umbral de declaración. La condición, con Raguel en juego y con habilidad: `turno_de == jugador` y 0 entradas de Oro de ese jugador este turno (historial `entrada`, tipo Oro). Si la entrada se veta, la carta se queda en su origen y esa parte falla en la medida de lo posible.
2. **H3.** Añadir el cierre «Barájalo» de un Talismán resuelto (no anulado) como Barajar del controlador de la jugada, y registrar como `barajo` las cartas del resto de Mirar o Mostrar que se barajan (`barajar_resto` con resto ≥ 1). El actor debe derivarse del ejecutor de la instrucción (CP-013) cuando haya delegación.
3. **H7.** En cada Botar por efecto que mueva al menos una carta (o la desvíe al Destierro como daño), registrar `dano_hecho` con el actor = controlador del efecto, la fuente = la carta que lo origina, el Castillo dañado y la cantidad. Los Botar como coste no se registran. Las condiciones «no hiciste daño» filtran por Castillo ajeno; «si hizo daño al Castillo oponente», por fuente y Castillo rival. El combate, como está; si se implementa la asignación de la reducción por Aliado, la aportación se calcula después de ella.
4. **S2.** `_ranura_jugable_ok` con la cota de S3 también para **ofrecer** el modo Cementerio (al menos una candidata); con candidata, el mínimo de la ranura es 1.
5. **S1.** Prueba: con un Aliado en el Cementerio, la activación con la ranura vacía se rechaza antes de mover.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. Raguel en juego. P0 pone su Oro del turno y luego Daga del Bandido bota un Oro → ese Oro no va al Oro Pagado.
2. Raguel en juego, turno de P0. P1 tiene #265 en la mano y P0 pone su Oro → la opción de #265 no se ofrece a P1.
3. Raguel entra después de que P0 ya puso su Oro → P0 no puede poner otro por efecto ese turno.
4. #080 tras jugar un Aliado de coste impreso 1 reducido a 0 en B1 → Armaros no se reduce.
5. #041 resuelto en el turno de P0 (Barájalo) → en la Fase Final de P0, #161 no hace Botar.
6. Mirar 3 de #201, una a la mano y «Baraja el resto» (2) → cuenta como Barajaste. Con resto 0 → no cuenta.
7. #089: en su turno anterior, P0 no atacó pero hizo Botar 2 al rival con un efecto → en el turno rival no se ofrece el Robar.
8. #089: P0 solo usó Satanás «cada jugador Bota tres» → con la recomendación, sí cuenta como daño (al rival). Solo Belial (Botar como coste) → no cuenta.
9. #129 atacó y todo su daño fue prevenido → no gana Fuerza.
10. Satanás con un Aliado en el Cementerio y la ranura vacía → rechazo atómico. Sin Aliados → se ofrece; con el modo «Roba dos», roba 2 y el rival Bota 0.
11. Golpe Solar sin ningún Aliado en el Cementerio que cumpla la cota → solo se ofrece el modo Mano.
12. #230: primera Arma de coste 2 anulada sin Trono en juego; el Trono entra; segunda Arma de coste 2 → anulable.

## Preguntas que solo el usuario puede decidir

1. **H1 — Raguel, «en su turno»: ¿prohíbe además poner Oros en el turno rival** (lectura de dos límites, recomendada, confianza media)? ¿O solo limita a uno el Oro del turno propio y deja libre el turno rival? Tiene impacto real de diseño: Incensario Seráfico (#265) y cualquier puesta de Oro por respuesta.
2. **H7(a) — «No hiciste daño» (#089): ¿cuenta el Botar que tu propio efecto hace a tu propio Castillo** (Satanás «cada jugador Bota», Daga del Bandido)? Recomendación: no (solo el daño a un Castillo ajeno). Confianza baja.

## Indicación de CP

- **CP nuevo (H7):** «Daño» de las condiciones de historial = combate + Daño Directo por efecto; los costes no cuentan; Castillo ajeno en #089. Cambia el resultado de resoluciones efectivas.
- **CP nuevo (H1),** al implementar el veto: la restricción de Raguel sobre la entrada de Oros, por cualquier vía y solo en el turno propio, según lo que decida el usuario.
- **H3:** la revisión puede ir en el mismo CP de historial que H7 («qué cuenta como Barajar cartas»), o en uno propio, a juicio del director.
- **Revisión menor de CP-069 (S2):** aplicar su «rama sin candidata no se ofrece» a Golpe Solar, con la cota dinámica de ECL-027 P9. No requiere aviso nuevo.
- Sin cambios de CP para H2, H4, H5, H6, H8, S1 ni S3.

— Especialista Claude
