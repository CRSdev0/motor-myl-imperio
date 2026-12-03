# ECL-025 — Prevenir y modos de Talismán, F3 etapa 8C (#280, #041, #023/#059, #136, #192, #228, #278/#295; pendiente de ECL-024)
Especialista: Especialista Claude (sub agente de IA; modelo Claude Opus). Fecha: 2026-10-23. Interpretación de IA; no ruling oficial.
Consulta origen: DUDAS de `Documentacion/jugabilidad/F3_etapa_8C1.md` (1-9), `F3_etapa_8C2.md` (1-8) y `F3_ecl024.md` (1, 4); fichas CP-081 a CP-087 (rama `jugabilidad-y-especialista-claude`, commits 77cddcf y 6e85fe0).

## Pregunta

1. #280 modo 2, «Prevén un efecto que fuera a afectarte»: ¿qué acciones afectan al jugador? (CP-083)
2. Modo único aplicable elegido sin preguntar (CP-081, #041/#280/#192).
3. #041 «Cuando se resuelva, Barájalo en tu Castillo»: ¿Castillo de quién? ¿aborto reglamentario y prevención que no actúa? Alcance de «un Talismán de coste 2 o menos».
4. #023/#059: «un Oro que controles fuera a ser afectado» solo con objetos ciertos en el Paso D (Q16.2).
5. #136: «Si atacaste en tu anterior turno»; jugabilidad sin cartas convertidas.
6. #192: (a) duración y alcance del escudo; (b) momento de elegir mano/Destierro; (c) «Elige dos» y «Baraja una carta de coste 2 o menos».
7. #228: objeto, origen y partes del anulador ligadas a la anulación (CP-084).
8. #278/#295: entrada convertida sin ETB (CP-087), «en tu Cementerio», «una vez por turno», prevenibilidad de la activada.
9. ECL-024 pendiente: `poner_en_castillo` y Subir elegido en E como «salir del juego»; mirar/buscar tras un «Luego».

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- DAR: `00_cambios_recientes.md:20-31`; `02_zonas.md:8-12, 37-54`; `03_tipos_de_carta.md:24-27`; `05_fases.md:48-53` (C1), `74-91` (C3 Guerra de Talismanes), `92-110` (C4); `06_jugar_cartas.md:4-39`; `07_habilidades.md:3-18, 33-36, 78-88`; `08_glosario.md:10-28` (Afectar), `29-35` (Anular), `36-46` (Barajar), `58-72` (Buscar), `73-84` (Cancelar), `93-102` (Copia), `107-120` (Condición), `123-134` (Controlador), `135-143` (Convertir), `146-151, 163-171` (Coste), `188-198` (Daño), `207-221` (Desterrar, Destruir, Dueño), `225-232`, `288-295` (Hasta), `339-348` (Luego), `349-360` (Mirar), `412-415` (Prevenir), `445-466` (Respuesta), `467-474` (Restricción), `485-494` (Resolver, Subir), `591-598` (Anexo 2, Bifrost).
- Cartas (`myl_vigilantes.sqlite`): #041 Visión de Enoc, #280 Transformación, #023/#059 Fuego Purificador, #136 Fin de Travesía, #192 Amanecer Oscuro, #228 Serafín, #278/#295 Duelo Espacial, #268 Jinete del Hambre, #276 Colapso Global, #021 Gran Diluvio, #096 Expulsar el Mal, #166 Canto de los Serafin, #174 Mar de Azufre. Fe de erratas: sin entradas para estas cartas.
- Criterios: `F1_adopciones.md` (ECL-005 Q5, Q8, Q13; ECL-007 Q1-Q4); `F3_adopciones.md` (ECL-008 D1/D4/P1; ECL-009 D8-D10, Q15, Q16; ECL-015 Q2; ECL-022; ECL-023 7B(d), 7C U1/U2; ECL-024); dictámenes ECL-005, ECL-009, ECL-023, ECL-024; fichas CP-044, CP-077, CP-079, CP-080, CP-081 a CP-087.
- Código (solo lectura, para comparar): `myl/engine/state.py:1695-1709` (desplazamiento de `ataco_turno_anterior`), `myl/engine/game.py:10799-10838` (`_combos_modos_talisman`), `13719-13745` (modo único), `datos/programas/F3_prevenir_8c2.json` (#192).

## DAR literal (citas breves)

- Jugador afectado: «se les restringe a realizar una acción, cuando se ven cartas de una de sus Zonas de Juego privadas, cuando reciben daño directo o se les obliga a realizar una acción» (`08:22-24`); elegir libremente no afecta (`08:24-26`). Los costes adicionales «afectan a los jugadores» (`08:163-165`).
- Paso A: «se elige el efecto que vas a realizar en caso de ser necesario» (`06:10-12`). Umbral «más de un 0%» (`06:5-6`).
- Barajar cartas de otras zonas: «siempre son Barajadas en los Mazos Castillos de sus respectivos dueños» (`08:39-41`).
- Resolver «no necesariamente con éxito»; «se considera resuelta sin efecto» (`08:485-491`). Anular es «evitar que un Talismán se resuelva» (`08:30`).
- Efectos sin duración: «duración indefinida» (`07:78-80`); habilidades «una vez por turno» por regla general (`07:83-84`).
- Daño directo «siempre tiene la palabra "Botar"»; «Daño» sin tipo incluye ambos; el daño al Destierro «se considera el daño» (`08:189-198`).
- Prevención aplicada a un coste: la carta «no puede jugarse» (`08:168-171`).
- Efecto sin zona: «solo a cartas en juego» (`08:14-15`).
- Copia: cada carta con el mismo nombre es «una copia de sí misma» (`08:93-95`); para disparar entradas o salidas «se consideran las características que tenía la carta en su zona de origen» (`08:99-101`); al cambiar de zona es copia distinta (`08:101-102`).
- Luego: «No se puede responder a acciones que ocurrirán después de un luego» (`08:347-348`).
- Castillo: «zona fuera del juego» (`02:12`); al salir del juego va a la zona fuera del juego del dueño (`08:129-131`); Subir «Sale del juego» (`08:494`).
- Respuesta: «la acción pueda ser respondida (anulada, cancelada, prevenida)» (`00:28-30`); Red de Plata (`08:460-466`).
- Los Oros «no se juegan y no tienen coste» (`03:26`).
- Guerra de Talismanes: el jugador defensor tiene la primera prioridad (`05:77-78, 90`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **ECL-009 D9.3 + adopción punto 2** (alcance mínimo): se respeta (P1).
- **ECL-009 Q15/Q16**, CP-081, CP-082: se respetan (P2, P4).
- **ECL-005 Q8.3** (anulada → no se aplica «Cuando se resuelva») y **ECL-023 U2** (aborto reglamentario = se resuelve): se respetan (P3).
- **ECL-005 Q13.2** (adoptado en F1): las partes del anulador ligadas a la anulación no se aplican si la anulación falla por una prevención. **El motor no lo aplica** (CP-084, «no se trata distinto»): hueco de un criterio adoptado, no duda nueva (P7).
- **ECL-023 7C(b) U1 (usuario)**: en una entrada por conversión, las disparadas de entrada leen las características de origen (`08:99-101`). **CP-087 se aparta de él** (P8). CP-087 es criterio del implementador, no adoptado; marco el conflicto.
- **ECL-009 D10.3** (adoptado): la habilidad que #278 gana en el Cementerio es prevenible (P8).
- **ECL-024 / CP-079**: «cualquier verbo que mueva una carta en juego fuera del juego»; `poner_en_castillo` es un hueco de ese criterio (P9).
- **CP-044**: un Oro no tiene coste; se respeta (P6c).
- **ECL-015 Q2**, **ECL-008 P1**: se respetan.

## Interpretación y razonamiento

### P1 — #280 modo 2: qué «afecta al jugador»

**(a) DAR.** `08:22-26` (restricción, ver cartas de zonas privadas, daño directo, obligación de actuar; no las elecciones libres), `08:163-165` (costes adicionales afectan al jugador), `08:230-232` (efectos sin destinatario afectan a cada jugador por separado), `08:44-45` y `08:480-481` (Botar o Robar a ambos: cada parte por separado), `08:347-348` (nada tras un Luego).

**(b) Interpretación.** El DAR da una lista abierta («etc.») con cuatro categorías. Encajan con certeza en el Paso D:
- **Daño directo:** todo Botar al Castillo del jugador, incluido el daño enviado al Destierro (`08:193-196`).
- **Obligación de actuar:** Descartar, Robar, Desterrar o Barajar desde su Mano, mostrar su Mano, o cualquier paso en el que el jugador sea el sujeto obligado (p. ej., «tu oponente Destierra dos cartas de su mano»). La elección libre de qué carta no afecta, pero la acción obligada sí (`08:25-26`).
- **Ver cartas de sus zonas privadas:** mirar su Mano y **también mirar o buscar en su Castillo** (el Castillo es privado, `02:12`). El implementado solo cubre la Mano.
- **Restricción:** un paso del efecto que le impide o condiciona una acción («tu oponente no puede jugar Talismanes este turno», «para jugar X tu oponente paga un Oro adicional») es un objeto cierto en el Paso D: el jugador está fijado. Que tenga duración no lo hace incierto. Prevenirla significa que la restricción no le alcanza. No se prevén las **continuas** de cartas en juego (`07:33-34`), solo las restricciones creadas por el efecto del marco.
- **No encajan:** las acciones sobre cartas del jugador que no le obligan a él (destruir su Aliado afecta a la carta; es el modo 1), las elecciones libres, el daño de combate (no es un «efecto»), y los Desterrar del tope de su Castillo hechos por el controlador del efecto (cambio aleatorio, `08:17-19`; dudoso, se deja fuera de forma conservadora).
- **«Cada jugador»:** solo se omite la parte de quien previene (`08:230-232` y `08:44-45`; alcance mínimo adoptado). Conforme.

**(c) Contrato.** Ampliar `Game._eventos_de_paso` para `afectar_jugador`: añadir `mirar`/`buscar` con zona fija en el Castillo del jugador; pasos con `a` = rival u oponente de cualquier verbo obligatorio sobre su Mano (desterrar, barajar, mostrar); verbos de restricción y de coste adicional cuyo sujeto sea el jugador (si el motor los modela como pasos). Para una restricción de «cada jugador», reducir su alcance al otro jugador. Nada de esto se evalúa tras un `luego`.

**Confianza:** alta en Botar, Descartar, Robar obligados y mirar la Mano; media en buscar/mirar el Castillo, restricciones y costes adicionales; media-baja en dejar fuera el Desterrar del tope.
**¿Cambia el motor?** Sí, como ampliación: Castillo mirado o buscado, otras acciones obligatorias sobre la Mano, y restricciones/costes adicionales creados por el efecto. El núcleo implementado es correcto.

### P2 — Modo único aplicable

**(a) DAR.** `06:10-12`: el efecto se elige en el Paso A «en caso de ser necesario».
**(b) Interpretación.** Si solo un modo (o una combinación) es legal, no hay elección real. La decisión del jugador es jugar o no la carta, y esa se conserva. Registrar el modo como evento público es correcto: el modo es información pública de la jugada (7.6, `07:89-99`). Condición: la aplicabilidad no puede depender de información oculta para el jugador que juega. Si dependiera de ella, el motor revelaría esa información. En #192, buscar en un Castillo siempre es aplicable (se busca aunque no se encuentre y se baraja igual, `08:71-72`), y el código actual no mira el contenido del Castillo (`_umbral_declaracion` solo evalúa objetivos). Conforme.
**(c) Contrato.** Sin cambios. Añadir una prueba que fije que la oferta de modos de #192 no varía con el contenido de los Castillos.
**Confianza:** alta. **¿Cambia el motor?** No.

### P3 — #041 «Barájalo en tu Castillo» y alcance

**(a) DAR.** `08:39-41` (siempre al Castillo del dueño), `08:219-221`, `08:485-491` (resolverse sin efecto es resolverse), `08:30` y ECL-005 Q8.3 (anulada no se resuelve), `06:15-18` (coste B1 interactúa con «Anula una carta de coste X»), `06:26-27` (cada jugador, de forma intercalada, puede responder en D).
**(b) Interpretación.**
- «Tu Castillo» = el de su **dueño**, por regla (`08:39-41`). Si alguien que no es el dueño la jugara por una autorización externa, igualmente iría al Castillo del dueño. Alta.
- **Aborto reglamentario** (el efecto no cambia nada, objetivo inválido, etc.) y **prevención que no llega a actuar**: la carta se resuelve sin efecto, así que «Cuando se resuelva» ocurre y se baraja. Es coherente con ECL-023 U2. Alta.
- **Error técnico → Cementerio:** no es materia reglamentaria; es una salvaguarda del motor aceptable mientras no se use como resultado de una jugada legal.
- **Derrota antes del cierre:** la partida termina; no se baraja.
- **«Un Talismán de coste 2 o menos»:** sin «oponente», así que vale cualquier controlador, también una jugada propia (el Paso D es intercalado y nada lo prohíbe). Coste B1. Alta.
- **«Un Aliado» del modo prevenir:** en juego (`08:14-15`), de cualquier controlador; el efecto debe ser **oponente del controlador de #041**. Conforme.
**(c) Contrato.** Sin cambios. Prueba de privacidad: Mano→Castillo no revela la carta (DUDA 8 de 8C-1, conforme con `08:20-21`).
**Confianza:** alta. **¿Cambia el motor?** No.

### P4 — #023/#059: «un Oro que controles fuera a ser afectado»

**(a) DAR.** `08:451-454` («con la información disponible en ese momento»), `08:347-348`, `08:10-21` (afectar un Oro: zona, habilidad, facultades como agruparse).
**(b) Interpretación.** El criterio de Q16.2 (solo objetos ciertos) es correcto como regla general. Hay un matiz: la condición dice «**un** Oro» (indefinido), no un Oro concreto. Hay certeza de que algún Oro tuyo será afectado cuando un paso obligatorio, sin «hasta» y antes de cualquier Luego, recae sobre cartas que controlas y todas sus candidatas posibles son Oros (por ejemplo, «tu oponente Destierra un Oro que controle», elegido por ti en E). En ese caso la condición se cumple aunque no se sepa cuál, y abrir la vía gratuita no exige saber cuál. La prevención de #023 sigue exigiendo una carta concreta elegida en su Paso A, que puede ser otra carta afectada con certeza. «Oro» se mide por el tipo actual (una carta convertida en Oro cuenta). Los pasos de restricción sobre Oros («tus Oros no se agrupan») también afectan.
**(c) Contrato.** En `_ventana_cumple_via_gratuita`, aceptar también los pasos cuyo conjunto de candidatas, evaluado de forma pura, es no vacío y está formado solo por Oros que controla el jugador, siendo el paso obligatorio y anterior a cualquier `luego`.
**Confianza:** media-alta en lo implementado; media en la ampliación.
**¿Cambia el motor?** Opcional: es una ampliación menor y no contradice lo implementado.

### P5 — #136 «Si atacaste en tu anterior turno»; jugable sin convertidas

**(a) DAR.** `05:48-53` (atacar = declarar atacantes; si ninguno se declara, la Batalla termina), `08:82-84` (un ataque cancelado sigue siendo ataque), `05:77-78, 90` (el defensor juega Talismanes en la Guerra de Talismanes del turno rival), `06:5-6` (umbral del 0 %), `08:14-15`.
**(b) Interpretación.**
- «Atacaste» = declaraste al menos un Aliado atacante. Conforme; media-alta.
- «Tu anterior turno» = tu turno propio más reciente distinto del actual. **Defecto detectado:** #136 puede jugarse en el turno rival (Guerra de Talismanes como defensor). El motor desplaza `ataco_este_turno → ataco_turno_anterior` solo al empezar **tu** turno (`state.py:1707-1709`). En el turno rival, `ataco_turno_anterior` guarda el turno anterior al último que jugaste, y tu último turno está en `ataco_este_turno`. La condición lee el campo equivocado.
- Sin cartas convertidas (no Oro) en juego, el efecto cambia un 0 % y la carta no se puede jugar (`06:5-6`). La inmunidad no es un cambio del estado. Conforme; alta.
**(c) Contrato.** `_ataco_turno_anterior(jugador)`: si `jugador` es el activo, leer `ataco_turno_anterior`; si no, leer `ataco_este_turno` (el turno propio más reciente, ya terminado). Alternativa equivalente: desplazar al **terminar** el turno propio.
**Confianza:** media-alta. **¿Cambia el motor?** Sí (corrección del campo leído en el turno rival).

### P6 — #192 Amanecer Oscuro

**(a) DAR.** `07:78-80` (sin duración = indefinida), `08:189-198` (daño), `08:168-171` (prevención sobre un coste impide jugar), `07:4-8` (coste ≠ efecto), `06:10-12`, `08:225-229`, `08:14-15`, `08:39-41`, `08:294-295`, `03:26`; ECL-009 D10.3.
**(b) Interpretación.**
- **(a) Duración: hasta usarse.** Tiene base literal en `07:78-80`; no es solo un criterio conservador. Cuentan como «daño que fueras a recibir» el Botar de cualquier efecto (también uno propio), el daño enviado al Destierro y el daño total de combate (`05:105-106`, un solo daño). **No** cuentan los costes de Botar: no son efecto (`07:4-8`) y, si el escudo se aplicara a un coste, el jugador no podría jugar cartas con ese coste (`08:168-171`). El escudo **no** es una respuesta. Por eso `08:347-348` no le impide actuar sobre un Botar posterior a un Luego. No actúa ni se gasta frente a un efecto «que no puede ser prevenido» (D10.3). Con daño 0 no se gasta. Tratar cada paso Botar como un daño distinto es razonable (media).
- **(b) Destino mano/Destierro en el Paso A:** `06:10-12` manda elegir el efecto en A, y «ponlo en la mano» y «ponlo en el Destierro» son efectos distintos (`08:225-227`). Además, fijarlo en A da a las respuestas del Paso D información cierta (`08:451-454`). Conforme; media. «De su dueño»: un Castillo solo contiene cartas de su dueño (`08:39-41`), así que buscar en el Castillo rival y elegir mano da la carta al rival. Conforme (literal).
- **(c) «Elige dos»:** dos modos distintos (los dos destinos de buscar son un mismo modo). Un modo con objetivo obligatorio sin candidatas no se puede elegir (`06:7-8`). Como «prevenir el próximo daño» y «buscar» siempre son aplicables, en la práctica #192 siempre se puede jugar. «Baraja una carta de coste 2 o menos»: sin zona, así que en juego (`08:14-15`); cualquier controlador; objetivo en A (`08:294-295`); va al Castillo de su dueño (`08:39-41`); los Oros no tienen coste (`03:26`, CP-044). Conforme.
- **Nota abierta (no decidida):** una carta no Oro convertida en Oro (p. ej., la puesta por #278) conserva su coste impreso (`08:149-151`), pero CP-044 dice que un Oro no tiene coste. El DAR no resuelve el choque. Lo dejo señalado; no propongo cambio.
**(c) Contrato.** Sin cambios. Pruebas: daño al Destierro consume el escudo; Botar tras un Luego lo consume; coste de Botar no.
**Confianza:** (a) alta (duración), media-alta (qué cuenta); (b) media; (c) alta. **¿Cambia el motor?** No (verificar las pruebas indicadas).

### P7 — #228 Serafín

**(a) DAR.** `08:29-35` (Anular: solo una carta que se juega), `08:73-77` (la cancelación no afecta a la fuente), `08:14-15`, `08:460-466` (Red de Plata: la parte ligada no se hace sin la anulación); ECL-005 Q5.5 y Q13.2 (adoptados).
**(b) Interpretación.**
- **Objeto «Anulado»:** la carta Aliado o Tótem que se está jugando. Por definición está fuera del juego (Mano, Cementerio…), así que `08:14-15` no puede restringirla a «en juego». De cualquier controlador. Conforme.
- **Objeto «su habilidad cancelada»:** aquí sí aplica `08:14-15`. Un Aliado o Tótem sin zona indicada es uno **en juego**. Una habilidad utilizada desde el Cementerio o la Mano por una carta de tipo Aliado no estaría cubierta (media-baja; impacto mínimo en el catálogo). El implementado admite cualquier zona.
- **Origen cualquiera:** el texto no dice «oponente», así que vale contra un anulador propio. Conforme.
- **Partes ligadas:** ECL-005 Q13.2 está adoptado y lo dice expresamente («Destierra esa carta» de #021/#096 no se aplica). No hace falta analogía: es un criterio vigente que el motor no aplica. Son ligadas las partes que solo existen por la anulación: «Destierra esa carta» (#021, #096) y «Si es un Aliado, puedes ponerlo en juego…» (#166). Son independientes y se resuelven: «y tres cartas del tope de un Castillo» (#021), «Elige entre Robar dos…» (#166). En #096, «Si tenía coste 2 o menos, puedes buscar…» depende de una característica de la carta, no de que se anulara. La trato como independiente (media-baja).
**(c) Contrato.** Al fallar «Anula» con `motivo: prevenida`, marcar el objeto como `anulacion_fallida` y hacer fallar los pasos que lo referencian como «carta anulada» (un `ref` a la anulada, o una marca `ligado_a_anulacion` en el programa). Restringir el evento `cancelar` de #228 a fuentes Aliado o Tótem en juego.
**Confianza:** alta en las partes ligadas (criterio adoptado); media-baja en la zona de la cancelación.
**¿Cambia el motor?** Sí: partes ligadas (hueco de ECL-005 Q13.2). Menor: zona de la cancelación.

### P8 — #278/#295 Duelo Espacial (CP-087)

**(a) DAR.** `08:99-101` (entradas: características de origen), `08:101-102`, `08:93-95` (copias por nombre), `07:83-84`, `08:126-128` (el Cementerio no tiene controlador), `08:219-221`, `08:129-131`, `07:15-18`, `08:135-140`; ECL-023 U1, ECL-008 D1 y P1, ECL-009 D10.3.
**(b) Interpretación.**
- **Hay entrada en juego:** el Oro Pagado está dentro del juego (`08:209-210`). La carta pasa de Castillo o Cementerio a una zona en juego.
- **Disparadas ajenas de entrada:** `08:99-101` manda usar las características de origen. El usuario lo aplicó ya a la conversión al resolver (ECL-023 U1). CP-087 dice basarse en esa analogía, pero llega al resultado contrario: con U1, un observador «cuando un Oro entre» **no** ve como Oro a un Aliado buscado, y uno «cuando un Aliado entre» **sí** lo ve. **Conflicto marcado:** CP-087 contradice el literal de `08:99-101` y el criterio U1. Media.
- **ETB propio:** la lectura literal de `08:99-101` (habilidad de origen) es que **se dispara**. Una vez disparada, D1 (adoptado) permite que termine aunque la carta ya no tenga habilidad, igual que una salida desde el Cementerio. La lectura de CP-087 (no dispara) solo se sostiene con la Regla de Oro (`07:16-18`), si «como un Oro sin habilidad» se toma como una contradicción expresa de la regla. No lo es: el texto no menciona disparos. Impacto: permite usar el ETB de un Aliado del Cementerio rival, que controlará quien jugó #278. Confianza media-baja; decide el usuario.
- **Duración y movimiento:** sigue siendo Oro sin habilidad mientras esté en juego, también si se agrupa a la Reserva (P1 adoptado). Al salir del juego es una copia nueva con sus características impresas.
- **«En tu Cementerio»:** el Cementerio no tiene controlador (`08:126-128`) y la carta solo puede estar en el de su dueño (`08:219-221`). «Tu» = **dueño**. La activada la usa el dueño en su Vigilia. Alta.
- **«Sólo puedes utilizar esta habilidad de Duelo Espacial una vez por turno»:** si fuera por copia, la frase sería redundante con `07:83-84`. Nombra la carta y, por `08:93-95`, todas las cartas con ese nombre son copias de sí misma. Por tanto el límite es **por jugador y por nombre**, compartido entre todas las copias de #278 y #295 y no reiniciado si una sale y vuelve al Cementerio. **Distinto de lo implementado** (por copia). Media.
- **¿Prevenible?** Sí: es otra habilidad (D10.3, adoptado). También es cancelable (`08:73-76`). Conforme.
**(c) Contrato.** `buscar(convertir=…)`: emitir la entrada con `caracteristicas_origen` (tipo, habilidad y coste impresos en la zona de origen) para los oyentes de entrada y para el ETB propio. Según la decisión del usuario, el ETB propio se dispara (literal) o se suprime (CP-087 actual). Contador de uso `usos_por_nombre[(jugador, "Duelo Espacial", turno)]` en lugar de por `identidad_copia`.
**Confianza:** observadores, media; ETB propio, media-baja; «tu Cementerio», alta; límite por nombre, media; prevenible, alta.
**¿Cambia el motor?** Sí: límite por nombre. Observadores y ETB propio, según la decisión del usuario (recomiendo el literal).

### P9 — Pendiente de ECL-024

**(a) DAR.** `02:12` (el Castillo está fuera del juego), `08:129-131`, `08:209-217`, `08:494`, `08:16-21`, `08:294-295`, `08:347-348`, `08:451-454`.
**(b) Interpretación.**
- **`poner_en_castillo` de una carta en juego** (tope, fondo o barajada) la lleva de una zona dentro del juego a una fuera del juego. Eso es salir del juego por la propia clasificación de zonas (`02:12`, `08:129-131`), aunque el Glosario solo lo enuncie para Destruir, Desterrar y Subir. ECL-024 ya pidió cubrir «cualquier verbo que mueva una carta en juego fuera del juego». Es un **hueco**, no una duda nueva. La carta sí se ve afectada (público → privado, no aleatorio; `08:16-21`). Por coherencia, si el motor ya dispara salidas (ECL-015) en ese movimiento, también debe poder prevenirse.
- **Subir con la carta elegida en el Paso E:** no es cierto en el Paso D (`08:451-454`; Q16.2) y no se puede prevenir con una respuesta. Las elecciones en juego se hacen normalmente en A (`08:294-295`). Si el motor modela en E una elección que el DAR hace en A, el problema es de objetivos (ECL-019), no de prevenir. Conforme con lo implementado.
- **Mirar/buscar tras un «Luego»:** no se puede responder a ellas (`08:347-348`, literal). Además, si la prevención actúa sobre lo previo al Luego, lo posterior no ocurre (D9.1). La única excepción son las prevenciones que no son respuestas (escudo de #192, continuas): esas sí actúan tras un Luego. Conforme.
**(c) Contrato.** Añadir `poner_en_castillo` (y cualquier verbo de en juego → Castillo, Mano o fuera del juego) a `_saldria_del_juego`, con objeto cierto (`uids` explícitas o `ref` del Paso A).
**Confianza:** alta (`poner_en_castillo`, Luego); media-alta (Subir en E).
**¿Cambia el motor?** Sí: `poner_en_castillo` (hueco). El resto, no.

## Respuesta

1. **#280 modo 2:** el núcleo (Botar, Descartar, Robar obligados; mirar la Mano; solo tu parte con «cada jugador») es correcto. Faltan los casos literales de `08:22-26`: mirar o buscar en tu Castillo, otras acciones obligadas sobre tu Mano y las restricciones o costes adicionales creados por el efecto. Media. Motor: ampliar.
2. **Modo único:** correcto, con la condición de que la aplicabilidad no dependa de información oculta. Alta. Motor: no.
3. **#041:** Castillo del dueño; se baraja tras un aborto reglamentario y cuando la prevención no actúa; anulada → Cementerio; error técnico → Cementerio (salvaguarda). «Un Talismán»: cualquier controlador, coste B1. Alta. Motor: no.
4. **#023/#059:** correcto como regla. Ampliación opcional: también abre la vía gratuita un paso obligatorio cuyas candidatas son todas Oros tuyos. Media-alta. Motor: opcional.
5. **#136:** «declarar al menos un atacante» es correcto; sin convertidas no es jugable. **Defecto:** en el turno rival el motor lee el turno equivocado. Media-alta. Motor: sí.
6. **#192:** (a) hasta usarse (literal `07:78-80`); cuentan el Botar de efectos, el daño al Destierro y el combate; no los costes. (b) destino en A, de su dueño. (c) correcto. Motor: no.
7. **#228:** objeto y origen correctos. **Las partes ligadas a la anulación deben fallar** (ECL-005 Q13.2, adoptado). Cancelación: solo Aliado o Tótem en juego. Motor: sí.
8. **#278/#295:** «tu Cementerio» = dueño (alta); prevenible (alta). **Límite por nombre y jugador**, no por copia (media). **CP-087 choca con `08:99-101` y con ECL-023 U1:** los observadores deben ver las características de origen y, en lectura literal, el ETB propio se dispara (media-baja). Motor: sí; el ETB, según la decisión del usuario.
9. **ECL-024:** `poner_en_castillo` de una carta en juego es salir del juego y debe poder prevenirse (hueco). Subir elegido en E: no prevenible. Tras un Luego: no se responde (literal). Motor: sí, solo `poner_en_castillo`.

## Confianza: media — por pregunta

P1 media (alta en el núcleo) · P2 alta · P3 alta · P4 media-alta · P5 media-alta · P6 alta/media · P7 alta (partes ligadas), media-baja (zona de la cancelación) · P8 media (observadores, límite), media-baja (ETB propio), alta (dueño, prevenible) · P9 alta.

## Alternativas descartadas y riesgo si fueran las correctas

| Alternativa | Por qué se descarta | Riesgo |
|---|---|---|
| P1: solo Mano y Botar/Descartar/Robar | `08:22-24` incluye el Castillo y las restricciones | Medio: #280 no protegería de una búsqueda en tu Castillo |
| P1: lectura «total» | Ya descartada al adoptar el alcance mínimo | — |
| P3: «tu Castillo» = el del controlador | `08:39-41` | Bajo (casi siempre coinciden) |
| P5: «anterior turno» = el turno inmediato anterior de la partida (el del rival) | «tu» lo liga a tus turnos | Medio |
| P6a: el escudo expira al final del turno | `07:78-80` | Bajo |
| P6b: destino elegido en E tras ver la carta | `06:10-12` | Bajo: decide el usuario si quiere |
| P7: partes ligadas independientes (CP-041) | Contradice ECL-005 Q13.2 adoptado y `08:460-466` | Alto en #021/#096/#166: Desterraría o robaría una carta que entró en juego |
| P8: límite por copia | Hace redundante la frase impresa | Medio: hasta 3 robos extra por Vigilia |
| P8: CP-087 (sin ETB, observadores ven Oro) | `08:99-101` y U1 | Medio: el resultado cambia con observadores de entrada por tipo |
| P9: `poner_en_castillo` no es salir del juego | `02:12`, `08:129-131` | Medio: #268 no protegería de «pon en el fondo del Castillo» |

## Contrato técnico sugerido para el motor (no normativo)

1. `_eventos_de_paso` (`afectar_jugador`): añadir mirar o buscar en el Castillo del jugador con zona fija, otras acciones obligatorias sobre su Mano y restricciones o costes adicionales cuyo sujeto sea el jugador; con «cada jugador», reducir al otro jugador. Pura.
2. `_ataco_turno_anterior`: si el jugador no es el activo, leer `ataco_este_turno`.
3. #228: los pasos ligados a la anulación (ref a la carta anulada o marca `ligado_a_anulacion`) fallan con `motivo: anulacion_prevenida`. `cancelar` como evento de #228, solo para fuentes en juego.
4. Duelo Espacial: contador de uso por `(jugador, nombre)` y turno. Entrada con `caracteristicas_origen` para los oyentes y, según la decisión del usuario, para el ETB propio.
5. `_saldria_del_juego`: añadir `poner_en_castillo` (y todo verbo en juego → fuera del juego) con objeto cierto.
6. Opcional: `_ventana_cumple_via_gratuita` acepta pasos obligatorios cuyas candidatas son todas Oros del jugador.
7. Avisos de CP solo en aplicaciones efectivas, nunca desde consultas; todas las funciones de previsión, puras (sin estado, log ni RNG).

## Casos de prueba sugeridos (entrada → resultado esperado)

1. P1 juega «Busca un Aliado en el Castillo de tu oponente…»; P0 tiene #280 → se ofrece el modo 2; la búsqueda en el Castillo de P0 no ocurre (ni se baraja por ella); el resto se resuelve.
2. P1 juega «Tu oponente no puede jugar Talismanes este turno»; P0 #280 modo 2 → P0 puede jugar Talismanes. Con «Ningún jugador puede…» → solo P1 queda restringido.
3. P1 juega «Destruye un Aliado de tu oponente» → el modo 2 no se ofrece (solo el modo 1).
4. #192 ofrece las mismas combinaciones con los Castillos sin ningún Aliado o Tótem que con ellos (sin fuga de información).
5. #041 jugada; su prevención queda sin efecto porque el Aliado protegido salió antes → #041 va al Castillo de su dueño y se baraja. Anulada → Cementerio.
6. #041 de P0 anula un Talismán de coste 2 que P0 jugó (B1 = 2) → legal.
7. P1 juega «Tu oponente Destierra un Oro que controle» (elige P0 en E), P0 solo tiene Oros como candidatas → (si se adopta P4) se ofrece la vía gratuita de #023.
8. P0 atacó en su turno T; en el turno T+1 de P1, Guerra de Talismanes, P0 juega #136 → inmune a anulación y prevención. Si P0 no atacó en T pero sí en T-2 → no inmune.
9. #136 sin cartas convertidas no Oro en juego → no se ofrece.
10. Escudo de #192; P0 paga un coste «Bota 2» → no se consume; luego «Bota 3» de un efecto de P1 → prevenido y consumido; daño al Destierro → consume; «Bota 1» tras un Luego → consume.
11. P0 juega un Tótem; P1 lo anula con #021 (modo «Anula una carta que no sea Aliado, Destierra esa carta y tres cartas del tope de un Castillo»); en el Paso D de #021, P0 usa #228 → el Tótem entra en juego y **no** se destierra; las tres cartas del tope sí se destierran.
12. #166 anula un Aliado de P0 y P0 usa #228 → el Aliado entra bajo el control de P0; #166 no lo pone en juego para P1; la elección de Robar dos u otra sí se resuelve.
13. Dos Duelo Espacial (#278 y #295) en el Cementerio de P0 → en su Vigilia solo puede Robar una vez entre ambas; si una sale y vuelve al Cementerio, tampoco se reinicia.
14. #278 busca un Aliado con «Cuando entra en juego, Roba una carta» del Cementerio rival → según la decisión: (literal) se dispara y roba quien jugó #278; (CP-087) no se dispara. Con la lectura de origen, un observador «cuando un Oro entre» no lo cuenta.
15. El Oro sin habilidad de #278 se agrupa a la Reserva → sigue sin habilidad; destruido → vuelve al Cementerio de su dueño con sus características impresas.
16. Efecto de P1 «Pon el Jinete X en el fondo del Castillo de su dueño» (objetivo en A); P0 tiene #268 → se ofrece «prevenir que un Jinete salga del juego»; X se queda.
17. «Destruye un Aliado, Luego mira la mano de tu oponente»; P0 tiene Colapso → no se ofrece contra el mirar posterior al Luego.
18. Pureza: la oferta de modos, `acciones_previstas`, `_ventana_cumple_via_gratuita` y la condición de #136 no alteran estado, log ni RNG.

## Preguntas que solo el usuario puede decidir (si las hay)

Ver «Decisiones para el usuario».

## Decisiones para el usuario

1. **CP-087 / #278:** ¿se adopta el literal de `08:99-101` (los observadores de entrada ven las características de origen y el ETB propio se dispara) o se mantiene CP-087 (entra como Oro, sin ETB)? Recomiendo el literal para los observadores (coherente con su decisión U1 de ECL-023). El ETB propio es la parte dudosa (media-baja).
2. **Límite de Duelo Espacial:** ¿por nombre y jugador (recomendado) o por copia (implementado)?
3. **#280 modo 2:** ¿se amplía «afectarte» a mirar o buscar en tu Castillo, otras acciones obligadas y las restricciones o costes adicionales creados por el efecto (recomendado, literal `08:22-24`)?
4. **#192 destino:** ¿se mantiene elegir mano o Destierro en el Paso A (recomendado) o se elige en E tras ver la carta?
5. **#023/#059:** ¿se amplía la vía gratuita a pasos obligatorios cuyas candidatas son todas Oros tuyos (opcional)?
6. **Nota abierta, sin propuesta:** coste de una carta no Oro convertida en Oro (CP-044 frente a `08:149-151`).

Correcciones que no requieren decisión (huecos de criterios adoptados o literal): #136 en el turno rival (P5), partes ligadas de #228 (ECL-005 Q13.2, P7), `poner_en_castillo` como salida del juego (ECL-024, P9).

— Especialista Claude (modelo Claude Opus). Interpretación de IA sin verificación oficial.
