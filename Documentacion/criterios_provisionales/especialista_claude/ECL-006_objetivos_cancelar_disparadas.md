# ECL-006 — Objetivos inválidos en el Paso E, alcance de «cancelar» y Paso D de las habilidades disparadas
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no ruling oficial.
Consulta origen: F1/Q6, F1/Q11, F1/Q12 (`Documentacion/jugabilidad/F1_plan.md:61-79`)

## Pregunta

- **Q6.** Un objetivo declarado en el Paso A deja de ser válido antes del Paso E: cambió de zona, volvió como copia nueva, dejó de cumplir el filtro o ganó inmunidad. ¿Falla solo la parte del efecto que lo usa y el resto se resuelve? Si fallan todos los objetivos, ¿la carta «se resuelve sin efecto» y va igualmente al Cementerio? En el Paso E, ¿se revalida el filtro o solo la presencia y la identidad?
- **Q11.** ¿Se puede «cancelar» el efecto de un Talismán, o a un Talismán solo se le puede anular? ¿Qué es cancelable exactamente: activadas, disparadas, continuas? ¿Qué significa «habilidad de una carta fuera del juego» en #195? Si se cancela, ¿el coste queda pagado y el uso, consumido?
- **Q12.** ¿Las habilidades disparadas (ETB, «cuando ataca», etc.) tienen su propio Paso D tras pagar su coste? ¿Cómo encaja eso con la declaración colectiva APNAP de simultáneas (CP-001, DAR 7.4)? ¿Hay una ventana por habilidad, en el orden de resolución, o una sola para el bloque?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- `docs/dar/secciones/06_jugar_cartas.md:4-38` (Jugar una carta, pasos A–E, cartas jugándose).
- `docs/dar/secciones/07_habilidades.md:3-18` (7.1), `:19-44` (7.2), `:45-65` (7.3), `:66-77` (7.4), `:78-88` (7.5).
- `docs/dar/secciones/03_tipos_de_carta.md:16-19` (3.3 Talismanes).
- `docs/dar/secciones/02_zonas.md` (zonas dentro y fuera del juego; Mano, Castillo, Cementerio y Destierro, fuera del juego).
- `docs/dar/secciones/08_glosario.md`:
  - Afectar: `:10-28`.
  - Anular: `:29-35`.
  - Cancelar: `:73-84`.
  - Copia: `:85-105`.
  - Condición: `:106-122`.
  - Controlador: `:133-134`.
  - Coste: `:145-170`.
  - Efecto: `:222-232`.
  - Hasta: `:289-295`.
  - Indesterrable / Indestructible: `:319-333`.
  - Luego: `:339-345`.
  - Objetivo: `:377-386`.
  - Redirigir: `:416-425`.
  - Respuesta: `:445-466`.
  - Resolver: `:485-491`.
  - Anexo 2 «Secuencia de habilidades disparadas»: `:572-586`.
  - Anexo 2 «Secuencia de cartas jugadas»: `:587-602`.
  - Anexo 2 «Resolver en la medida de lo posible»: `:630-651`.
- `docs/dar/secciones/00_cambios_recientes.md:6-10, 26-30`.
- `Especialista/fe_de_erratas_extracted.txt:503-517`: solo confirma la fórmula «No se puede cancelar su habilidad». No hay erratas sobre #193, #195 ni #273.
- Criterios: `Documentacion/criterios_provisionales/README.md:35-60` (CP-001); `CP-001_opcionalidad_habilidades_simultaneas/caso.md`; `antecedentes_especialista_A/inventario.md:230-238` (CP-022) y `:278-281` (CP-026); `especialista_claude/ECL-003_mostrar_seleccion_copia_nueva.md`; `Documentacion/02_decisiones.md:706, 714`.
- Antecedente no vinculante: `Especialista/RESOLUCION_REGLAS_6B.md:39-50` (§1.3) y `:335-354` (D4).
- Código, solo lectura, para coherencia del contrato:
  - `myl/engine/state.py:159-188`: `identidad_copia` se renueva en cada transición real de zona, incluidas Agrupar y el pago de Oro; reordenar dentro de una zona la conserva.
  - `myl/engine/game.py:5256-5310` (`_evaluar_tarea_disparador_legal`), `:5312` (`_aplicar_pago_coste_disparador`) y `:6322-6400` (`_disparar`).
- Cartas (`myl_vigilantes.sqlite`, en lectura):
  - **#195 Invocar Anfibios** (Talismán, 1): «Para jugar esta carta muestra tu mano a tus oponentes. Cancela la habilidad de una carta dentro o fuera del juego.»
  - **#193 Expulsar del Edén** (Talismán, 1): «Baraja una carta oponente de coste 2 o menos. El próximo Aliado o Tótem que entre en juego bajo el control de tu oponente, entra en juego sin habilidad hasta el comienzo de su próximo turno.»
  - **#273 Pecado Original** (Talismán, 2): «Baraja hasta dos cartas que no sean Oro. Busca dos cartas en tu Castillo y ponlas en tu mano. Si está en tu Cementerio, cuando un Aliado entra en juego bajo el control de tu oponente, Destierra una carta del tope de su Castillo. Puedes utilizar esta habilidad de Pecado Original hasta tres veces por turno.»
  - Otras con «cancela/cancelar»:
    - Cancelan una habilidad: #003/#034 Rafael («Puedes Barajarlo para cancelar una habilidad»), #141 Armadura Celestial («…cancelar la habilidad de una carta que afecte a un Aliado»), #154 Abadón, #207 Huitzilin («…para cancelar una habilidad. Esa habilidad no puede volver a utilizarse este turno»), #235 Lanza Argenta y #272/#290 Sacrificio Solar («Anula o cancela la habilidad de una carta de coste 0 o jugada sin pagar su coste este turno»).
    - Protegen de la cancelación: #001/#015/#028 Miguel («Esta habilidad no puede ser cancelada»), #058 El Dragón Emerge, #167 Rugido de Titán, #221 Was, #228 Serafín y #287 Espada Divina.
    - Cancelan un ataque (otro sentido del verbo): #217 Flor de Lis, #241 Ardor Celestial, #162 Antipas y #274 Jugando con el Demonio.
    - Habilidades de cartas fuera del juego: #026/#066 Trono del Dragón («habilidades de cartas fuera del juego»), #262 Terminal P-12 («utilizar hasta dos habilidades de cartas fuera del juego»), #275 Aniquilar Titanes («Cuando se resuelva, conviértelo…»).

## DAR literal (citas breves)

**Objetivos y resolución (Q6)**

1. Los objetivos se eligen en A: «se seleccionan los objetivos en caso de ser necesarios» (`06:10-11`; `07:50-51`).
2. E actúa sobre el estado actual. Para habilidades: «intenta resolverse y aplicarse sobre el estado de juego actual» (`07:63-64`). Para cartas: «intenta resolverse y aplicarse sobre el estado de juego» (`06:29-30`). Un Talismán «resuelve su efecto y es puesto en el Cementerio de su dueño a menos que indique lo contrario» (`06:32-33`).
3. Resolver es un intento: «no necesariamente con éxito … esta carta se considera resuelta sin efecto en el estado de juego» (`08:486-491`).
4. Hay un ejemplo oficial de objetivo perdido. Minamoto «se sube a la mano, Gran Khopesh se resuelve sin efecto y Jaculus anula el Talismán» (`08:585-586`).
5. Resolución parcial: «los efectos podrían cumplirse parcialmente si el estado de juego no permite resolver completo» (`07:9-11`). Requisito: «se hayan cumplido todas las condiciones, los objetivos, y pagado los costes» (`08:632-633`).
6. Copia: «al cambiar de zona se considera una copia distinta» (`08:101-102`). En zona privada, las copias «no se diferencian ni se puede rastrear» (`08:103-105`).
7. Las condiciones se cumplen en A y «permanecen hasta resolver en el paso E» (`08:109-111`).
8. Redirigir: «debes mantener objetivos válidos» (`08:420`).
9. Luego: si lo anterior «no se puede resolver en su totalidad tampoco se podrá realizar lo que dice después del luego» (`08:341-343`).
10. Inmunidades por palabra clave: Indesterrable «impide que una carta en juego sea Desterrada» (`08:320-321`); Indestructible, lo análogo (`08:328-330`).

**Cancelar (Q11)**

11. Cancelar: «Las habilidades Disparadas o Activadas, pueden ser canceladas … no se resolverá y quedará sin efecto. Todos los costos pagados … no se recuperarán y la habilidad se considera utilizada. La cancelación no afecta ni hace objetivo a la carta que es fuente … sino al efecto» (`08:74-77`).
12. Si la habilidad se puede usar varias veces por turno, cancelarla una vez no impide volver a activarla. «El coste alternativo y otras condiciones de juego … no se trata de una habilidad que pueda ser cancelada» (`08:78-81`).
13. Continuas: «A las habilidades continuas no se les puede responder (cancelación prevención, etc.)» (`07:33-34`).
14. El Talismán se empareja con anular y la habilidad con cancelar:
    - «lo que ocurrirá si esa habilidad no es cancelada o Talismán no es Anulado» (`07:7-8`);
    - «no fue anulada ni cancelada respectivamente» (`08:487-488`);
    - «En general los Talismanes no se consideran habilidades sino efectos de un instante» (`03:18-19`).
15. Habilidades fuera del juego: la carta debe estar en juego para usar su habilidad «a menos que especifique lo contrario» (`07:46-47`).
16. Afectar: «Si un efecto no especifica que Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego» (`08:14-15`).
17. Elementos que pueden ser objetivo: «Cartas, jugadores, Zonas de juego, habilidades, etc.» (`08:379-380`).

**Disparadas y Paso D (Q12)**

18. 7.3 se aplica a «la habilidad de una carta» (`07:46`) sin distinguir activadas de disparadas. Incluye D: «Comenzando por el oponente … jugar sólo una carta o utilizar una habilidad “En respuesta”, cancelación o prevención» (`07:61-62`). Las habilidades «se consideran siendo utilizadas desde el paso A hasta el E» (`07:65`).
19. 7.4 simultáneas: el jugador activo «debe declarar todas las habilidades disparadas que utilizará … y utilizarlas en el orden que quiera. Luego su oponente…» (`07:68-71`).
20. Anexo 2: una disparada se intercala dentro del Paso C de otra habilidad, y un tercer jugador usa su habilidad «antes de que Gran Khophesh se resuelva» (`08:579-586`).

**Lo que el DAR no dice**

- No dice expresamente si en E se revalida el filtro del objetivo (coste, tipo, controlador) o solo su presencia.
- No define una ventana de respuesta común a un bloque de 7.4.
- No define el alcance de «cancela una habilidad» sin mención de zona.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **CP-001** (declaración colectiva, uso por turno y recursos compartidos). **Se respeta íntegramente.**
  - «Declarada no equivale a utilizada»: cada tarea inicia su propio A–E.
  - El uso se consume al iniciar A, y CP-001 dice expresamente: «No se autoriza devolver el uso por una cancelación o un fallo posterior». Q11 y Q12 se apoyan en esto.
- **CP-022** (un ETB capturado sobrevive a la salida de su fuente; «requisitos expresos de presencia se revalidan para pasos dependientes»). **Se respeta.** Q6 aplica la misma lógica a los *objetivos*: la tarea sobrevive y los pasos que dependen de un objetivo concreto se revalidan.
- **CP-026** (orden directo: primero el bloque del activo, después el del oponente; sin LIFO). **Se respeta.** Las ventanas por habilidad de Q12 no reordenan el bloque.
- **ECL-003** (adoptado provisionalmente: no se persigue una copia nueva ni se sustituye y el resto continúa). **Se respeta y se extiende de forma coherente** de Mostrar a los objetivos del Paso A.
- **Contrato de identidad de copia** (`02_decisiones.md:696`, `state.py:159-188`): las referencias obsoletas se rechazan sin sustitución. **Se respeta.**
- **F1_plan**: `cancelar` marca el `MarcoHabilidad`, con el coste pagado y el uso consumido; en la etapa 3, «un objetivo inválido solo hace fallar su parte»; en la 6b, Paso D en disparadas tras `pagar_coste_disparador`. **Coincide** con este dictamen.
- **RESOLUCION_REGLAS_6B §1.3 y D4** (antecedente no vinculante): coincide en la falla parcial del objetivo, en que el ETB tiene su propio ciclo A–E y en que la cancelación deja la fuente en juego. Tiene un matiz: §1.3 cita una frase atribuida al Anexo 2 que no localicé en el DAR local. No uso esa frase. Las citas de este dictamen son las del DAR local.
- **No se detecta contradicción** con ningún criterio adoptado.

## Interpretación y razonamiento

### Q6 — Objetivos que dejan de ser válidos

1. **El Paso E opera sobre el estado actual, no sobre una foto del Paso A.** Así lo dice 7.3 E (cita 2). Lo que se fija en A es *qué* elementos se eligieron (cita 1) y las *condiciones* de la jugada (cita 7). No se fija la validez futura del objetivo.
2. **La permanencia de condiciones no blinda los objetivos.** «Que existan los objetivos necesarios» es una condición para *intentar* jugar (`06:7-8`). Que permanezca hasta E significa que la jugada no se vuelve ilegal retroactivamente: no se deshace ni se rebobina. No significa que el objetivo siga siendo afectable. El ejemplo oficial de Minamoto (cita 4) lo confirma: el objetivo escapó y la habilidad no se ilegalizó, sino que «se resuelve sin efecto».
3. **Falla solo la parte que usa ese objetivo.** Hay resolución parcial (cita 5) y en el ejemplo de Minamoto la secuencia continúa. Las demás partes del texto que no dependen de él (otros objetivos, efectos sin objetivo como «Busca dos cartas…» o «El próximo Aliado o Tótem…») se aplican. Hay una excepción literal, «Luego» (cita 9): si la parte anterior a «Luego» falla por un objetivo perdido, lo posterior tampoco se realiza.
4. **Identidad.** Por la cita 6, un objetivo que cambia de zona es otra copia. Si vuelve, aunque sea a la misma zona, no es el objetivo elegido. No hay que reencontrarlo ni sustituirlo (coherente con ECL-003). La regla literal no distingue zonas dentro y fuera del juego. El motor ya renueva la identidad en Defensa↔Ataque (Agrupar), Reserva→Oro Pagado y cambio de lado. Ver Preguntas, punto 1.
5. **Filtro: sí se revalida en E.** El DAR no lo dice expresamente; esta es la inferencia:
   - El efecto describe la acción y su ámbito: «Baraja una carta *oponente de coste 2 o menos*». Aplicarlo en E sobre el estado actual (cita 2) a una carta que ya es del controlador o ya tiene coste 4 es ejecutar una acción que el texto no autoriza.
   - Redirigir exige «mantener objetivos válidos» (cita 8). Supone que la validez es una propiedad vigente, no solo un hecho histórico del Paso A.
   - La alternativa, «solo presencia», haría que un cambio de control o de características posterior no protegiera. Eso contradice cómo opera el resto del glosario: Indesterrable, por ejemplo, se evalúa al resolver (cita 10).
   - Confianza media: el texto no es explícito.
6. **Inmunidad ganada.** Si el objetivo sigue siendo la misma copia y cumple el filtro pero ganó una protección que impide esa acción (Indesterrable frente a desterrar, «no puede ser afectado por efectos oponentes», etc.), la acción no puede afectarlo y esa parte falla. Es un fallo del verbo, no del objetivo. Para Q6 el resultado es idéntico. *Cuándo* se comprueban las inmunidades a anular o cancelar es Q13 y no se decide aquí.
7. **Si fallan todos los objetivos.** Cuando la carta no fue anulada, «se considera resuelta sin efecto» (cita 3). Un Talismán resuelto va al Cementerio de su dueño «a menos que indique lo contrario» (cita 2).
   - No es una anulación: cuenta como jugada y como resuelta.
   - Las instrucciones de destino propias («Cuando se resuelva, conviértelo…», #275) se aplican, porque la carta *se resolvió*. Esto queda subordinado a lo que se decida en Q8.
   - El umbral del «más de un 0%» (`08:634-635`) es requisito para *intentar* jugar, en A. El DAR no lo aplica de nuevo en E. Q16 está fuera de F1.
8. **Objetivos fuera del juego.** Mover cartas fuera del juego es «en medida de lo posible aunque haga objetivo en el paso A» (`08:646-651`; `00:7-10`). Esto permite elegir menos objetivos en A si no hay más. No autoriza sustituir en E un objetivo que dejó de existir. Por ejemplo, si una carta del Cementerio elegida como objetivo se baraja y vuelve al Cementerio, es otra copia y esa parte falla.
9. **Jugadores como objetivo.** No cambian de zona. Solo pueden «invalidarse» por una protección del jugador (#274 «no seas afectado por efectos oponentes»), con el tratamiento del punto 6.

### Q11 — Qué se puede cancelar

1. **Solo habilidades activadas o disparadas** (cita 11). Las continuas no admiten respuesta (cita 13). Las de construcción no se utilizan en un instante y quedan fuera por la misma lógica. Las condiciones y los costes alternativos no son habilidades cancelables (cita 12).
2. **El efecto de un Talismán que se está jugando no se cancela: se anula.** El DAR empareja de forma sistemática Talismán con anular y habilidad con cancelar (cita 14), y declara que los Talismanes «en general» no son habilidades. Cancelar «no afecta … a la carta que es fuente», mientras que anular sí trata a la carta jugada. Por tanto:
   - #195 no puede usarse contra un Talismán en su Paso D. Para eso existe Anular.
   - El «en general» deja espacio a la Regla de Oro (`07:16-18`) si una carta lo dijera expresamente. Ninguna carta del catálogo lo dice.
   - Las instrucciones del propio Talismán que forman parte de su resolución («Cuando lo juegues, Destiérralo», que es condición según `08:118-119`; «Cuando se resuelva, conviértelo…», #275) siguen la suerte de la carta, no son habilidades separadas cancelables. Confianza media en lo que toca a #275; ver Q8.
3. **Los Talismanes sí tienen habilidades cancelables: las que se usan desde fuera del juego.** #273 Pecado Original, segundo párrafo: «Si está en tu Cementerio, cuando un Aliado entra… Puedes utilizar *esta habilidad*…». Es una disparada cuya fuente está en el Cementerio. Lo mismo ocurre con «Puedes pagar un Oro y Barajar esta carta desde tu mano para…» (#272/#290), que se usa desde la Mano. El DAR prevé estas habilidades (cita 15) y el catálogo las nombra como categoría («habilidades de cartas fuera del juego», #026/#066 y #262).
4. **Qué significa «dentro o fuera del juego» en #195.** La fuente de la habilidad cancelada puede estar en una zona dentro del juego (Líneas, Reserva, Oro Pagado) o fuera de él (Mano, Castillo, Cementerio, Destierro; ver `02_zonas.md`). Incluye:
   - la habilidad de Pecado Original desde el Cementerio;
   - una habilidad usada desde la Mano (Sacrificio Solar, Lamec);
   - una disparada cuya fuente ya salió del juego antes de resolverse (un ETB capturado según CP-022 cuya fuente fue destruida, o «Cuando esta Arma salga del juego…» de #141).
   - **No** incluye el efecto de resolución de un Talismán jugado desde la Mano, aunque la Mano esté fuera del juego (punto 2).
5. **Cancelar sin mención de zona** (Rafael, Huitzilin, Lanza Argenta, Abadón): por Afectar (cita 16), el alcance por defecto son las cartas en juego. Cancelar dice no afectar a la carta fuente sino al efecto, así que la cita 16 no encaja de lleno. Aun así, que #195, Trono y Terminal tengan que *especificar* «fuera del juego» sugiere que el defecto no las incluye. Confianza baja; ver Preguntas, punto 3.
6. **Es una respuesta con objetivo.** «Cancela la habilidad de una carta» elige una habilidad concreta: las habilidades son elementos que pueden ser objetivo (cita 17). Solo puede jugarse mientras esa habilidad se está utilizando (entre su A y su E), en su Paso D (cita 18) o en una secuencia anidada. El estado tiene que permitir la cancelación (`08:451-454, 460-466`; `00:26-30`). No se puede jugar contra una habilidad que no puede ser cancelada, aunque otra parte de la carta sí se resolviera (ejemplo de Red de Plata). El requisito de #195 de mostrar la mano es una condición de juego que se cumple en A.
7. **El objetivo de #195 también se revalida en su Paso E (Q6).** Si la habilidad elegida dejó de estar en curso o ya no se puede cancelar, la cancelación falla y #195 se resuelve sin efecto y va al Cementerio. Hay un caso: El Dragón Emerge (#058) otorga «sus habilidades no pueden ser canceladas» **antes** de que la habilidad objetivo empiece. Si se tratara como condición (cita 7), protegería aunque la fuente pierda su habilidad. El *cuándo* se comprueba esa protección es Q13.
8. **Consecuencias de cancelar (literal, cita 11):**
   - La habilidad no se resuelve.
   - Los costes, incluidos los adicionales, no se devuelven.
   - La habilidad «se considera utilizada»: consume su uso por turno.
   - La fuente no se ve afectada: un Aliado cuyo ETB se cancela sigue en juego (D4 coincide).
   - Si la habilidad admite más usos en el turno, puede volver a usarse (cita 12). Huitzilin (#207) lo impide expresamente para su caso, y eso confirma la regla general.

### Q12 — Paso D de las disparadas y su relación con APNAP

1. **Cada disparada utilizada tiene su propio Paso D.** 7.3 rige toda «habilidad de una carta» y su lista A–E incluye D (cita 18). El DAR clasifica las disparadas como habilidades (7.2) sin excluirlas. El Anexo 2 (cita 20) muestra que puede intervenirse durante una disparada (Gran Khopesh) antes de que se resuelva. D4 llega a lo mismo. Una disparada sin coste tiene el Paso B vacío, pero conserva C y D.
2. **Una ventana por habilidad, dentro de su propio A–E y en el orden de resolución, no una para el bloque.**
   - 7.4 solo regula *qué* habilidades se declaran y *en qué orden* se utilizan. Cada utilización es un proceso 7.3 completo (cita 19, «utilizarlas en el orden que quiera»).
   - CP-001 ya separa la declaración del bloque del Paso A individual. Una ventana común del bloque no tiene sitio en ningún paso del DAR.
   - Además, obligaría a responder antes de que se elijan los objetivos (A) y se paguen los costes (B) de las tareas posteriores. Una cancelación es una respuesta a una habilidad concreta «que se está utilizando» (`08:451-454`), y las tareas posteriores aún no se están utilizando.
   - La secuencia queda así: bloque del activo (declaración CP-001) → tarea 1: A, B, C, **D**, E → tarea 2: revalidación CP-001, A, B, C, **D**, E → … → bloque del oponente con la misma estructura.
3. **Quién empieza en cada ventana.** «Comenzando por el oponente» del controlador de esa habilidad. La mecánica de alternancia es Q1 (otro dictamen) y aquí no se decide.
4. **Disparadas por el propio uso** («cuando utilices una habilidad…») van en el Paso C de la tarea en curso, anidadas (`07:58-60`; Anexo 2). Las disparadas por *efectos* del Paso E de la tarea 1 siguen el contrato vigente del motor (CP-001/CP-020/CP-037 y `test_26`). Este dictamen no lo modifica.
5. **Continuas: sin ventana** (cita 13).
6. **Habilidades no cancelables** (Miguel, Was, Espada Divina con dos Armas): también tienen Paso D, porque puede haber respuestas de otro tipo (prevención, «en respuesta a…»). Lo único que no cabe es la cancelación. En el modo `solo_si_hay_respuesta`, la ventana se cierra sola si no hay ninguna respuesta legal.

## Respuesta

### Q6

- **Sí: falla solo la parte que usa ese objetivo** y el resto del efecto se resuelve en la medida de lo posible. Hay una excepción: si la parte fallida va antes de «Luego», lo posterior tampoco se realiza.
  - Con varios objetivos en una ranura («hasta dos», #273), se evalúa cada uno por separado.
  - #193: si la carta elegida ya no es válida, no se baraja nada, pero «El próximo Aliado o Tótem…» se aplica igualmente.
  - #273: si fallan los dos objetivos, «Busca dos cartas…» se resuelve igualmente.
- **Si fallan todos los objetivos y no queda ninguna parte aplicable:** la carta «se resuelve sin efecto». Un Talismán va al Cementerio de su dueño, o al destino que indique su texto. Cuenta como jugada y como resuelta, no como anulada. Una habilidad en ese caso se considera utilizada.
- **Qué se revalida en E, en este orden, para cada objetivo:**
  1. **Identidad**: misma copia en la misma zona. Cualquier cambio de zona, aunque vuelva, la invalida (literal).
  2. **Filtro de la ranura**: tipo, coste, controlador relativo («oponente»), «que no sea Oro», etc. Interpretación, confianza media.
  3. **Interactuabilidad**: no estar `jugandose`, salvo autorización.
  4. **Inmunidad o protección** frente a la acción concreta: Indesterrable, Indestructible, «no puede ser afectado…».

  Si falla cualquiera de los cuatro, esa parte no se aplica. Nunca se sustituye, ni se re-elige, ni se usa azar.

### Q11

- **Cancelables:** solo las habilidades **activadas y disparadas**, sea cual sea la zona de su fuente cuando el texto que cancela la cubre. **No cancelables:** continuas, de construcción, condiciones, costes alternativos y el **efecto de resolución de un Talismán** (a un Talismán se le *anula*, en su Paso D de jugada).
- **«Habilidad de una carta fuera del juego» (#195):** una habilidad activada o disparada cuya fuente está en Mano, Castillo, Cementerio o Destierro mientras se utiliza. Por ejemplo, la habilidad de Pecado Original desde el Cementerio, la de Sacrificio Solar desde la Mano o un ETB cuya fuente ya salió del juego.
- **Si se cancela:**
  - el coste queda pagado, sin devolución;
  - el uso queda consumido (CP-001 coincide);
  - la fuente no se toca;
  - si la habilidad admite más usos ese turno, puede volver a usarse, salvo texto como el de Huitzilin.
- **#195 es una respuesta con objetivo** (la habilidad). Solo se juega mientras esa habilidad está en curso y es cancelable. Si en su Paso E el objetivo ya no es cancelable o ya no está en curso, #195 se resuelve sin efecto y va al Cementerio.

### Q12

- **Sí:** cada disparada que se utiliza recorre su propio A–E, con **Paso D tras su Paso B (pago) y su Paso C**.
- **Una ventana por habilidad**, dentro de su propio proceso y en el orden de resolución elegido en la declaración colectiva (CP-001/CP-026). **No hay una ventana común para el bloque.** La declaración APNAP del bloque no abre ninguna ventana. Las tareas descartadas por CP-001 antes de su Paso A no tienen ventana.

## Confianza: media-alta — por qué

- **Alta**:
  - el objetivo perdido por cambio de zona o copia nueva solo hace fallar su parte;
  - «resuelta sin efecto» y Cementerio;
  - qué es cancelable (activadas y disparadas, no continuas);
  - coste pagado y uso consumido;
  - cada disparada tiene su Paso D.

  Todo esto tiene base literal directa (citas 2–6, 11–13, 18) y el ejemplo oficial de Minamoto.
- **Media-alta**:
  - el efecto de un Talismán no es cancelable (emparejamiento sistemático, «en general», cita 14);
  - una ventana por habilidad y no por bloque.
- **Media**:
  - revalidar el filtro en E, que es inferencia;
  - los movimientos dentro del juego (Defensa↔Ataque, Reserva→Oro Pagado) como pérdida de objetivo: literal, pero con consecuencias de juego fuertes;
  - #275 «Cuando se resuelva» ante un Talismán sin efecto (depende de Q8).
- **Baja**: el alcance de «cancela una habilidad» sin mención de zona.

## Alternativas descartadas y riesgo si fueran las correctas

- **Q6-a: todo el efecto falla si cualquier objetivo es inválido** (*fizzle* total). No tiene base en el DAR: contradice la resolución parcial (cita 5) y el ejemplo de Minamoto. Riesgo si fuera correcta: el motor aplicaría de más las partes restantes.
- **Q6-b: la carta se ilegaliza y vuelve a la Mano** (rebobinado). Contradice que las condiciones permanecen (cita 7) y que se resuelve sin efecto (cita 3). Riesgo: alto.
- **Q6-c: en E solo se revalidan presencia e identidad, no el filtro.** Es defendible por la permanencia de condiciones (cita 7). Si fuera la correcta, #193 barajaría una carta que pasó a costar 3 o que cambió de controlador. Riesgo moderado: afecta a pocos casos (cambio de control o de coste por copia o conversión entre A y E). Se recoge en Preguntas.
- **Q6-d: perseguir la copia nueva o sustituir el objetivo.** Contradice la cita 6, ECL-003 y el contrato de identidad. Riesgo: alto.
- **Q11-a: #195 cancela un Talismán jugado desde la Mano («fuera del juego»).** Convierte a #195 en un Anular universal sin restricción de coste y vacía de sentido la distinción del DAR (cita 14). Riesgo: alto para el equilibrio reglamentario (no se ajusta por equilibrio, pero aquí el texto apunta en contra).
- **Q11-b: cancelar devuelve el uso o el coste.** Contradice la cita 11 literal. Descartada.
- **Q12-a: una sola ventana para todo el bloque tras la declaración.** No tiene paso en el DAR, se adelanta a los pagos y objetivos de las tareas posteriores y choca con CP-001 («declarada no equivale a utilizada»). Riesgo si fuera la correcta: el motor ofrecería más ventanas de las debidas. Con `solo_si_hay_respuesta`, el efecto observable sería limitado.
- **Q12-b: las disparadas no tienen Paso D** (solo las activadas). No hay base textual. 7.3 no distingue y el Anexo 2 lo contradice. Si fuera la correcta, ninguna disparada (ETB incluidos) podría cancelarse, y las cartas de cancelación del catálogo quedarían casi vacías.

## Contrato técnico sugerido para el motor (no normativo)

**Objetivos (F1 etapa 3, Q6)**

1. **Captura en A.** Cada ranura de `objetivos_declaracion` guarda por elemento `{ref, uid, identidad_copia, zona, dueño, controlador_en_A}` y el `filtro` de la ranura. Los jugadores objetivo se guardan como índice.
2. **`objetivo_vigente(game, marco, ref) -> (bool, motivo)`**: consulta pura, sin log ni RNG. Comprueba, en este orden:
   - (a) la carta está en `zona` y `identidad_copia(carta) == capturada`;
   - (b) el filtro se reevalúa sobre el estado actual, con «oponente» relativo al controlador del efecto (`08:133-134`);
   - (c) `puede_interactuar()` es verdadero (no `jugandose`, salvo autorización).

   Las inmunidades frente al verbo concreto (Indesterrable, etc.) las comprueba el verbo, como hoy.
3. **En E**, cada verbo que recibe `{"ref": …}` llama a `objetivo_vigente` por elemento. Si no es vigente, omite ese elemento y registra `objetivo_no_vigente` con un motivo público genérico, sin revelar la zona actual si es privada (como ECL-003), y continúa. El conector `luego` usa su regla vigente: si la parte previa no se completó, salta lo posterior.
4. **Resultado sin efecto.** Si ningún paso produjo cambios, el marco se cierra con `resuelto=True, sin_efecto=True`. `destino_final` se aplica igual (Cementerio por defecto). No se marca `anulado`, y `jugadas_este_turno` ya se contó en A.
5. **Prohibido:** re-elegir, sustituir, abrir una elección nueva o usar `game.rng` para reemplazar un objetivo.

**Cancelar (F1 etapa 6, Q11)**

6. `MarcoHabilidad` lleva `tipo ∈ {activada, disparada}`, `fuente_uid`, `fuente_identidad`, `fuente_zona_al_iniciar`, `no_cancelable` (capturado en A cuando provenga de una condición, cita 7) y `cancelada=False`. `MarcoJugada` nunca es candidato a `cancelar`.
7. **Verbo `cancelar`**, con ranura de objetivo de clase `habilidad`. Candidatos: `MarcoHabilidad` en `game.en_curso`, distintos del propio, con `no_cancelable` falso. Además, si `zonas_fuente == "en_juego"` (por defecto, sujeto a la Pregunta 3), la fuente debe estar en una zona dentro del juego. #195 declara `zonas_fuente: "cualquiera"`. Si no hay candidatos, la carta no se ofrece en `acciones_legales` (consulta pura).
8. **Al resolver `cancelar`:** se revalida el objetivo (punto 2, adaptado a marcos: sigue en `en_curso` y no ganó `no_cancelable`) y se pone `marco.cancelada=True`. En el Paso E de ese marco: no se ejecuta el programa, no se devuelven costes, no se toca la cuota CP-001 (ya comprometida al iniciar A), no se toca la fuente y se emite `habilidad_cancelada`. Parámetro opcional `bloquear_reuso_turno` para Huitzilin; por defecto, falso.
9. **Ninguna ruta de cancelar** toca `jugandose` ni `_cerrar_marco` de un `MarcoJugada`.

**Paso D de disparadas (F1 etapa 6b, Q12)**

10. **Recorrido por tarea**, después de corregir B5, de modo que `_disparar` se detenga ante una elección pendiente y continúe por `programa_restante`:
    - revalidación CP-001 (`_evaluar_tarea_disparador_legal`);
    - A: objetivos y modo, y marca de uso;
    - B: `pagar_coste_disparador`;
    - C: disparadas por el uso;
    - D: `push MarcoHabilidad` y `EleccionPendiente(TipoEleccion.RESPUESTA)`, con la continuación (E de esta tarea + tareas restantes del bloque + bloque del oponente) en `programa_restante`;
    - E y `_cerrar_marco`.
11. **La declaración colectiva** (`_preparar_declaracion_bloque`) no abre ninguna ventana RESPUESTA.
12. **Modo `solo_si_hay_respuesta`:** si nadie tiene respuesta legal, la ventana se cierra sin elección. Para cumplir el criterio de la Etapa 4 (log y RNG idénticos), no se emite ningún evento público por ventanas que se cierran solas, o solo se emite en la traza interna.
13. **Las continuas no crean marco ni ventana.**

## Casos de prueba sugeridos (entrada → resultado esperado)

**Q6**

1. **#193, objetivo destruido.** P0 juega #193 sobre el Tótem rival T (coste 2). En D, P1 hace que T vaya al Cementerio → en E: T no se baraja ni se busca en el Cementerio; el efecto «próximo Aliado o Tótem» queda activo; #193 en el Cementerio de P0; `sin_efecto` falso (hubo un efecto aplicado).
2. **#193, copia nueva.** T sale y vuelve a la Línea de Apoyo de P1 (misma UID, otra identidad) → T no se baraja; evento `objetivo_no_vigente`; el resto se aplica.
3. **#193, filtro.** Entre A y E, T pasa a coste 3 por copia o conversión, o P0 gana su control → no se baraja (filtro revalidado); el resto se aplica.
4. **#273, uno de dos.** Objetivos X e Y (no Oro). X sale del juego → Y se baraja; «Busca dos cartas» se resuelve; el Castillo se baraja según su regla.
5. **#273, ambos fallan** → solo se resuelve Buscar; #273 en el Cementerio.
6. **Todos fallan sin otra parte.** Fixture de Talismán con un único efecto con objetivo; el objetivo se va → `resuelto=True, sin_efecto=True`; Cementerio; `jugadas_este_turno` +1; no hay evento de anulación.
7. **Inmunidad.** Fixture «Destierra una carta»; el objetivo gana Indesterrable en D → no se destierra; el Talismán va al Cementerio.
8. **Luego.** Fixture «Destruye X, Luego Roba una carta»; X perdido → no se roba.
9. **Pureza.** `objetivo_vigente` y `acciones_legales` no alteran log, RNG ni estado (comparar instantáneas).
10. **Ambos jugadores y órdenes.** Repetir 1–3 con P1 como jugador y con el objetivo controlado por el propio jugador cuando el filtro lo admita.

**Q11**

11. **#195 frente a ETB.** P1 juega un Aliado con ETB de coste Descartar 1; en el Paso D del ETB, P0 juega #195 → el ETB no se resuelve; la carta descartada sigue en el Cementerio; uso consumido (un segundo evento del mismo turno no lo reabre si es «una vez»); el Aliado sigue en Defensa; #195 en el Cementerio.
12. **#195 frente a la habilidad de Cementerio de #273.** La disparada de Pecado Original desde el Cementerio se cancela → no se destierra el tope; cuenta como 1 de los 3 usos; un segundo Aliado rival puede volver a dispararla.
13. **#195 frente a un Talismán en su Paso D** → #195 no se ofrece (no hay candidato `MarcoHabilidad`).
14. **#195 frente a una habilidad no cancelable** (fixture Miguel) → #195 no se ofrece.
15. **Protección sobrevenida.** El objetivo de #195 gana `no_cancelable` en una contrarrespuesta → #195 se resuelve sin efecto y va al Cementerio; la habilidad objetivo se resuelve.
16. **#195 frente a una continua** → nunca hay candidato.
17. **Fuente fuera del juego.** ETB capturado (CP-022) cuya fuente fue destruida antes de su Paso D → #195 puede cancelarlo; un cancelador genérico «en_juego» no (según la Pregunta 3).

**Q12**

18. **Dos ETB del activo** (bloque CP-001, orden T1, T2) → secuencia de eventos: A1, B1, D1, E1, A2, B2, D2, E2; ninguna ventana antes de A1.
19. **Bloque de ambos jugadores** → todas las ventanas del activo preceden a las del oponente (CP-026).
20. **Tarea descartada.** T2 pierde su recurso tras T1 → no hay ventana D2 ni uso consumido (CP-001).
21. **Regresión de la Etapa 4.** Partidas sembradas en modo `solo_si_hay_respuesta` sin respuestas posibles → log público y RNG idénticos antes y después de introducir ventanas en disparadas.
22. **B5.** Una ventana D abierta en T1 detiene `_disparar`; T2 no avanza hasta cerrar D1 y E1.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **Movimientos dentro del juego.** Según el DAR literal y el motor, Defensa↔Ataque, Reserva→Oro Pagado o un cambio de control (otra zona del otro jugador) hacen de la carta otra copia, y el objetivo se pierde. Por ejemplo, un Oro elegido como objetivo que su controlador paga en respuesta. ¿Se adopta así? Propuesta: sí, por coherencia con `08:101-102` y con `identidad_copia`.
2. **Revalidar el filtro en E** (propuesta) frente a revalidar solo presencia e identidad (alternativa Q6-c).
3. **Alcance de «cancela una habilidad» sin mención de zona** (Rafael, Huitzilin, Lanza Argenta, Abadón): ¿solo fuentes en juego (propuesta conservadora por `08:14-15` y por contraste con #195) o cualquier zona? Afecta sobre todo a los ETB cuya fuente ya salió y a las habilidades desde la Mano o el Cementerio. Confianza baja.
4. **#275 «Cuando se resuelva, conviértelo…» con un Talismán resuelto sin efecto:** propuesta, se aplica. Coordinar con la respuesta a Q8.

— Especialista Claude
