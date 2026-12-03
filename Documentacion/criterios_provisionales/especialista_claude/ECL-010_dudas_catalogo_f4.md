# ECL-010 — Dudas (e) del catálogo F4
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-07. Interpretación de IA; no ruling oficial.
Consulta origen: `Documentacion/jugabilidad/F4_inventario_catalogo.md`, sección 6: E.ADAN1, E.RAZAS, E.CONTROL, E.MATUSALEN, E.MARCAJUSTOS, E.ANULADO, E.REDIR, E.BUSCAR_REEMPL, E.COLAPSO, E.JUGAR2, E.COSTE0, E.ALTAR y E.ESCRITURA. Se excluye E.RUGIDO (#167), que el usuario ya decidió el 2026-10-07 (`F1_adopciones.md`).

## Pregunta

Trece dudas de lectura que bloquean la conexión de cartas reales en F4. Cada una se responde en su bloque, con la respuesta, la confianza, el contrato técnico y los casos de prueba.

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR local** (`docs/dar/secciones/`, leído completo):
- `01_elementos.md`: 8-10 (Coste de Oro), 23-25 (Raza).
- `02_zonas.md`: 8-54 (zonas y controlador).
- `03_tipos_de_carta.md`: 9-15 (Armas), 24-28 (los Oros no se juegan ni tienen coste).
- `05_fases.md`: 20-24 (comienzo del turno), 28-33 (Vigilia; «excepto por efectos de cartas»), 50-52 (quién puede atacar), 65-67 (bloqueador que sale del juego), 118-122 (fin del turno).
- `06_jugar_cartas.md`: 4-39 (pasos A–E, B1/B2, `jugandose`).
- `07_habilidades.md`: 3-18 (composición; Regla de Oro), 30-44 (continuas; activadas o disparadas), 45-65 (pasos A–E), 72-77 (prevalece lo negativo), 78-88 (duración; efectos suspendidos).
- `08_glosario.md`: 10-28 (Afectar), 29-35 (Anular), 36-49 (Barajar), 58-72 (Buscar), 73-84 (Cancelar), 99-105 (Copia), 106-122 (Condición), 123-134 (Controlador), 135-144 (Convertir), 145-186 (Coste), 218-221 (Dueño), 222-232 (Efecto), 233-256 (Exhumar), 268-279 (Fuerza, Furia), 289-295 (Hasta), 334-348 (Interactuar, Luego), 361-376 (Mostrar, Mover), 377-392 (Objetivo, Pagar), 393-409 (Portar), 412-425 (Prevenir, Redirigir), 432-474 (Reemplazo, Respuesta, Restricción), 485-494 (Resolver, Subir), 603-629 (ejemplo de costes).

**Cartas** (`myl_vigilantes.sqlite`, tabla `cartas`, solo lectura; no hay fe de erratas para ninguna en `Especialista/fe_de_erratas_extracted.txt`):
- #033 Enoc (Aliado 3): «Si no controlas más de un Aliado, reduce su coste en un Oro. Cuando entra en juego, Destruye todos los Aliados o todos los Tótem en juego. […]»
- #270 Adán (Aliado 1): «Cuando entra en juego, busca a Eva en tu Castillo y ponla en tu mano. Si no controlas más Aliados, juégala sin pagar su coste. […]»
- #271 Eva (Aliado 1): «Cuando entra en juego, busca a Adán en tu Castillo y ponlo en tu mano. Si no controlas más Aliados, juégalo sin pagar su coste. […] Tus Aliados ganan 1 de Fuerza.»
- #098 Clamor de los Justos, #099 Legión Demoniaca, #100 Legión Celestial (Talismanes 1): «Elige efectos según las Razas que controles: - [Raza]: […] - [Raza]: […] - [Raza]: […]».
- #002/#030 Ángel Gabriel: «Una vez por turno, puedes ganar el control de una carta en juego que no sea Oro. Al comienzo de tu próximo turno, esa carta pierde su habilidad y es Barajada. […]»
- #010/#055 Belcebú: «[…] Una vez por turno, Destierra tres cartas del fondo de un Castillo y gana el control de hasta una carta de coste 3 o menos. En la Fase Final, ponla en el fondo del Castillo y Roba una carta. Tus Aliados en juego aumentan su coste en un Oro.»
- #011/#049 Leviathan: «[…] Una vez por turno, puedes Destruir un Oro que controles para ganar el control de un Oro oponente y en tu Fase Final, Barájalo. […]»
- #097 Pacto Sangriento: «Tu oponente convierte Aliados que controle en Tótem sin habilidad, hasta tener la misma cantidad de Aliados que controlas. Roba dos cartas. Si se convierten tres o menos cartas de esa manera, gana su control.»
- #137 Corromper: «[…] Si tu Aliado tiene más Fuerza, gana el control del Aliado oponente por el turno y cambia su habilidad por "Furia" mientras esté en juego. […]»
- #209 Hervidero de Sangre (Oro): «Única. Cuando este Oro entra en juego desde tu mano, puedes intercambiar su control con un Oro que controle tu oponente.»
- #224 Abu Simbel (Oro): «Tus Aliados ganan 1 de Fuerza y no pueden perder su habilidad. Cuando entra en juego, cada jugador gana el control de todas las cartas de las que sea dueño. Los jugadores no pueden ganar el control de cartas de las que no sean dueño.»
- #088 Matusalen: «Cuando entra en juego, elige Barajar todos los Aliados oponentes de coste 1 o menos o Barajarlos al comienzo del siguiente turno. […]»
- #057 Marca de los Justos: «Este turno, cada vez que un Aliado fuera a ganar Fuerza en vez de eso gana el doble, hasta un máximo de 4 de Fuerza por vez. No puede modificar su Fuerza de otra forma este turno. Puedes Desterrarlo de tu Cementerio para que un Aliado gane 1 de Fuerza por el turno.»
- #037 Juicio de Vigilantes: «Si es Anulado, genera un Oro por el turno. […]»; #061 Sexto Sello: «Si es Anulado agrupa dos Oros. […]»; #277/#293 Acabar la esperanza: «Exhumar. Si es Anulado, genera un Oro y Roba una carta. […]»
- #251 La Ira de Dios: «Cuando se resuelva, Barájalo en tu Castillo. Redirige un efecto que fuera a afectar a una carta a otro objetivo válido del mismo controlador y tu oponente Destierra una carta de su mano. […]»
- #091 Lilith: «Exhumar. Sólo puedes poner en juego una Lilith por turno. […] Dos veces por turno, cuando se fuera a buscar cartas, Destierra dos cartas del fondo de un Castillo y hasta una carta de un Cementerio.»
- #276/#291 Colapso Global: «En respuesta a que tu oponente fuera a mirar tu mano o buscar cartas en un Castillo, puedes Desterrar una carta de tu mano para jugarlo sin pagar su coste. Prevén que tu oponente mire tu mano o busque cartas y tú Robas una carta.»
- #019/#038 El Gran Descenso: «No puede ser Anulado. Destierra una carta que no sea Oro. Si la carta Desterrada es de coste 2 o más, puedes jugar una carta de coste 1 de tu mano o Cementerio sin pagar su coste. De lo contrario, puedes jugar una carta de coste 2 en vez de coste 1.»
- #206 Tumba de la Esperanza: «Una vez por turno, puedes Destruir o Anular una carta de coste 0. […]»; #272/#290 Sacrificio Solar: «Única. Anula o cancela la habilidad de una carta de coste 0 o jugada sin pagar su coste este turno. […]»
- #244 Altar de Moloch (Oro): «[…] Una vez por turno, puedes pagar el coste de una carta oponente de la que seas dueño para subirla a tu mano y jugarla sin pagar su coste.»
- #301 Escritura Sagrada (Oro): «Cuando entra en juego, juega mostrando las primeras dos cartas de tu Castillo y puedes jugar cartas de coste 1 o más de ahí pagando su coste, por el turno. Si muestras Oros, puedes ponerlos en el fondo de tu Castillo. Puedes subirlo a tu mano o convertirlo en un Oro sin habilidad para prevenir recibir daño.»
- Contexto: #116 Tablas del Juramento, #174 Mar de Azufre, #208 Camino del Inca, #211 Santa Diestra, #195 Invocar Anfibios («Cancela la habilidad de una carta dentro o fuera del juego»), #187 Hacha Danesa y #238 Brujas de Belial («no pueden cambiar de controlador»), #051 Sariel («Los Aliados oponentes […] pierden 1 de Fuerza»), #125 Turiel («tenga Fuerza 0»), Aliados de coste 0 (#118, #125, #129, #151) y Talismanes de coste 0 (#056, #138, #238, #272/#290).

**Datos de la base que no son texto impreso.** De los 53 Oros, 24 tienen `coste_oro='0'` (y a veces `fuerza='0'`) y 29 tienen `NULL`. Lo trato como un artefacto de la base, igual que la `fuerza='0'` de los Tótem en ECL-008: por `03:25-26`, los Oros «no tienen coste».

## DAR literal (citas breves)

1. Los Oros «no se juegan y no tienen coste» (`03_tipos_de_carta.md:25-26`); «nunca pueden ser Anulados» (`08:35`).
2. Controlador: «el jugador dueño de esa Zona» (`08:124-125`). Al salir del juego, la carta va a la zona del dueño (`08:130-132`, `08:220-221`). Un Arma la controla «quien controle al portador» (`03:11-12`).
3. Hay efectos que «cambian de controlador Armas en juego», y para ellos se exige «un portador válido» (`08:403-405`). Un Arma sin portador válido va al Cementerio (`08:406-408`).
4. Para atacar, el Aliado debe haber permanecido en juego «desde la última Fase de Agrupación de su actual controlador» (`05:50-52`). Si un Aliado con Furia cambia de controlador en la Vigilia, puede atacar ese turno (`08:278-279`).
5. Cambiar de zona crea una copia distinta, que puede volver a usar una habilidad ya usada en el turno (`08:101-102`).
6. Los efectos sin duración indicada son indefinidos, salvo la Fuerza, que dura el turno (`07:79-81`). Un efecto suspendido es el mismo efecto aplicado más tarde, no uno nuevo (`07:84-88`, con el ejemplo «gana el control de un Aliado, en tu próxima Fase Final, Destiérralo»).
7. Las condiciones se cumplen en el Paso A y permanecen hasta el E (`08:109-111`). Reducir el coste es una condición de juego (`08:177-179`), con un mínimo de 1 si no se indica otro (`08:180-186`).
8. El coste B1 es el que «interactúa con otros efectos (Anula una carta de coste X…)» (`06:15-18`). «En cualquier Zona de juego y fuera de él, las cartas mantienen su coste impreso» (`08:149-151`). Una restricción por coste mira el coste impreso (`08:473-474`). Los Oros adicionales y los Oros menos no cambian el coste (`08:610-616`).
9. Coste alternativo: una acción «en reemplazo del pago del coste de Oro»; la carta no se considera jugada pagando su coste (`08:154-159`). El coste alternativo no se puede cancelar (`08:80-81`).
10. Una carta puede especificar varios efectos, «ya sea eligiendo uno o más efectos o de forma acumulativa según la cantidad de condiciones que se cumplan» (`08:225-229`). El efecto se elige en el Paso A (`06:12`).
11. La Raza solo la tienen los Aliados, y algunos tienen varias (`01:23-25`). La Raza es una característica que los efectos pueden modificar (`08:13-14`). Perder la habilidad afecta solo a la caja de texto (`07:15-17`).
12. Redirigir se hace en el Paso D, «como una Carta "En Respuesta"». Hay que mantener objetivos válidos y no se puede repetir el objetivo inicial (`08:417-421`). Se elige un nuevo objetivo, pero no se toma el control del efecto, y de un Talismán con varios objetivos solo se cambia uno (`08:422-425`).
13. Reemplazo: no se acumula ni deriva otros reemplazos (`08:436-441`). Las continuas no se usan en un instante y no admiten respuesta (`07:30-36`).
14. Mostrar interviene el Castillo: hay que barajar «después de resolver el efecto que te permitía mostrar» (`08:369-370`). Buscar en un Castillo obliga a barajarlo (`08:71-72`).
15. Subir: enviar a la mano de su dueño; la carta «Sale del juego» (`08:493-494`).
16. Las cartas se juegan solo en su fase, «excepto por efectos de cartas» (`05:31-33`). La carta que se juega permanece en su zona y no es interactuable (`06:34-36`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

Se respetan todos; no he encontrado contradicciones con el DAR literal.
- **ECL-004 Q1/Q3/Q4** (Paso D, categorías de respuesta, «por turno» frente a «en tu turno»).
- **ECL-005 Q5–Q10, Q13** (anular, destino, costes). Q8 deja pendiente para F4 el momento de «Si es Anulado»; aquí se responde (E.ANULADO).
- **ECL-006 Q6** (objetivo inválido; un movimiento dentro del juego invalida el objetivo), **Q11** (cancelar solo alcanza fuentes en juego, salvo #195) y **Q12** (cada disparada tiene su Paso D).
- **ECL-007 Q2** (se puede elegir una carta inmune) y **Q3** (ranuras, `distinta_de`).
- **ECL-008 P1/A1** (los efectos con duración se conservan en los movimientos dentro del juego), **D1, D4** y la nota sobre #061 («agrupa» solo desde Oro Pagado).
- **ECL-009 D7.4** (Azazel), **D8** (ventana de evento), **D9/D10** y la observación 6 sobre Colapso, que aquí se resuelve.
- **CP-017** (elegibilidad por coste impreso), **CP-039** (Mostrar omite cartas protegidas), **CP-041** (revalidación en E), **CP-042** (anular), **CP-020** (entradas por lote).
- **D3** (`02_decisiones.md:42-51`): «una vez por turno» por instancia, que se reinicia con el cambio de zona. **D7**: «tus Aliados» son los que controlas. **D8**: `razas_de`.
- **`tests/test_jugar_sin_coste.py`**: contador de jugadas gratis y doble cláusula de #116. Prevalece sobre el cupo de #116 (adopción 5 de ECL-009).

---

## E.ADAN1 — «Si no controlas más Aliados» (#270, #271) y «más de un Aliado» (#033)

**Interpretación.**
- En Adán y Eva la frase está dentro del efecto de una disparada de entrada. Cuando se resuelve, la carta ya está en juego. Si contara a sí misma, la condición no se cumpliría nunca. «Más» significa, por tanto, «además de esta carta».
- No es una condición para usar la habilidad: la búsqueda ocurre igualmente. Es una condición de la segunda parte del efecto, así que se evalúa en el Paso E, al llegar a esa frase.
- En Enoc la frase es una condición de juego para reducir el coste (`08:177-179`). Mientras se juega, Enoc no está en juego (`06:34-36`) y no se cuenta. «No más de un Aliado» significa controlar 0 o 1 Aliados. Se fija en el Paso A y no se revalida (`08:109-111`).

**Respuesta.**
- **#270/#271:** se cuentan los Aliados que controlas **distintos de la propia carta** cuando el efecto llega a «Si no controlas más Aliados», en el Paso E de la disparada. No se revalida después. Si la carta fuente ya no está en juego, se cuentan igualmente solo los demás.
- «Juégala» se refiere a la copia encontrada por esa búsqueda. Si la búsqueda falla, no se juega nada.
- Es obligatorio si la jugada es legal. Es una jugada anidada, sin pagar su coste y fuera de fase (`05:31-33`): se puede anular y cuenta para #116, #174, #208, #211 y #272. Si #174 la prohíbe, o si no se puede pagar el Oro adicional de #208, solo falla esa parte.
- **#033:** se cuentan los Aliados que controlas en el Paso A, sin contar a Enoc. Con 0 o 1, el coste baja de 3 a 2 (mínimo 1). La reducción queda fijada hasta el E.

**Confianza:** alta para «excluye a la propia carta» y para Enoc. Media para el momento de la evaluación en Adán y Eva.

**Contrato técnico.**
- Nueva condición `no_controla_otros(tipo='aliado', excluir_fuente=True, max=0)`, evaluada en el paso del programa.
- Enoc: `condicion_reduccion` `controla_como_max(aliado, 1)`, evaluada en A con la carta `jugandose` excluida por no estar en juego.
- La jugada anidada lleva la marca `sin_coste_impreso=True`.

**Casos de prueba.**
1. Adán entra con 0 Aliados más; Eva está en el Castillo → se busca, se juega gratis y su ETB no juega a Adán, porque ahora Adán está en juego.
2. Adán entra en el mismo lote que otro Aliado (CP-020) → se busca a Eva y no se juega.
3. Enoc desde la Mano con 1 Aliado propio → paga 2. Con 2 Aliados → paga 3. Si después del Paso A entra un segundo Aliado, sigue pagando 2.

---

## E.RAZAS — «Elige efectos según las Razas que controles» (#098–#100)

**Interpretación.**
- El plural «efectos» y la regla `08:225-229` («eligiendo uno o más efectos») permiten elegir varios.
- Cada efecto está disponible si controlas la Raza que lo encabeza. Por `08:124-125` y D7, controlar una Raza es controlar al menos un Aliado en juego que la tenga.
- La Raza es una característica actual del Aliado (`08:13-14`) y no forma parte de la caja de texto (`01:23-25`, `07:15-17`). Por eso la conserva un Aliado que ha perdido su habilidad, y cuenta la Raza que tenga en ese momento (impresa o, si algún efecto la diera, adquirida).
- En Vigilantes ninguna carta concede estas nueve Razas. Azi, Bandido y Titán (D8) no figuran en estas listas. Un Tótem convertido en Aliado no tiene Raza, salvo que el texto se la dé.
- Elegir el efecto es una condición del Paso A (`06:12`, `08:109-111`), así que no se revalida aunque el Aliado salga del juego después.

**Respuesta.**
- En el Paso A eliges **cualquier subconjunto no vacío** de los efectos cuya Raza controlas en ese momento.
- Basta **un** Aliado de esa Raza bajo tu control, también uno robado al rival. Un Aliado de tres Razas habilita los tres efectos.
- Los efectos elegidos se resuelven en el orden impreso, y cada uno revalida sus propios objetivos (CP-041).
- Si no controlas ninguna de las tres Razas, la carta no se puede jugar (`06:5-6`).
- Elegir efectos no tiene coste extra.

**Confianza:** alta para «uno o más» y para «basta un Aliado». Media para la no revalidación y para el criterio de Raza actual.

**Contrato técnico.**
- `modos_por_raza: [{raza, programa}]`.
- En A, `elegir_subconjunto(min=1)` entre los modos con `any(raza in razas_de(a) for a in aliados_controlados)`. Queda congelado en el marco.

**Casos de prueba.**
1. Controlas un Aliado Caballero/Guerrero/Héroe y juegas #098 → puedes elegir los tres efectos. Se resuelven Oro, +2 de Fuerza y el aumento de coste de los Talismanes.
2. Controlas Bestia y Sombra, y eliges Sombra; en el Paso D el rival destruye tu Sombra → el efecto Sombra se resuelve igualmente.
3. Solo controlas Aliados sin Raza → #099 no aparece en las acciones legales.

---

## E.CONTROL — Ganar o intercambiar el control (#002/#030, #010/#055, #011/#049, #097, #137, #209, #224)

**Interpretación.**
1. **Zona de destino.** El controlador es el dueño de la zona (`08:124-125`), así que ganar el control supone mover la carta a una zona del nuevo controlador. Elijo la **zona equivalente**, que es el cambio mínimo: Defensa → Defensa, Apoyo → Apoyo, Reserva → Reserva, Oro Pagado → Oro Pagado.
   - **Excepción: un Aliado en la Línea de Ataque** va a la Línea de Defensa del nuevo controlador y sale del combate, porque no puede atacar a su propio controlador. Si era un bloqueador, el atacante al que bloqueaba se trata como en `05:65-67`: su daño pasa completo.
2. **Armas.** Las portadas siguen al Aliado y cambian de controlador (`03:11-12`). El dueño no cambia, y al salir del juego cada una va a la zona de su dueño (`03:13-15`).
   - Para ganar el control de un Arma sola (Gabriel «una carta que no sea Oro», Belcebú) hace falta un portador válido del nuevo controlador (`08:403-405`), elegido por él. Sin portador, esa parte vale 0 %.
   - Si el nuevo controlador no puede portar Armas (#051 Sariel), el Arma va al Cementerio de su dueño (`08:406-408`).
3. **Estado.** El DAR no tiene un estado «agotado». Se conservan los modificadores de Fuerza, el silencio, las conversiones y los demás efectos con duración (ECL-008 P1/A1).
   - Por `08:101-102` y D3, la carta es una copia nueva: **se reinician sus usos «una vez por turno»** y deja de ser objetivo de marcos pendientes (ECL-006).
   - Para atacar este turno necesita Furia (`05:50-52`, `08:278-279`). Corromper se la da expresamente.
4. **Duración.** Si el texto no la indica, el control dura indefinidamente (`07:79-81`): hasta que la carta salga del juego u otro efecto cambie el control. En cada carta:
   - **Gabriel:** indefinido. Al comienzo del próximo turno de su controlador, la carta pierde su habilidad y se baraja en el Castillo de su dueño.
   - **Belcebú:** en la Fase Final de ese mismo turno («En la Fase Final», sin «tu»), al fondo del Castillo de su dueño.
   - **Leviathan:** en la Fase Final del controlador de Leviathan, se baraja en el Castillo del dueño.
   - **Corromper:** «por el turno». Al terminar, en `05:118-122`, la carta vuelve a su controlador anterior. Furia, en cambio, dura mientras la carta esté en juego.
   - **Pacto Sangriento:** indefinido, sobre los Tótem ya convertidos, en la Línea de Apoyo (ECL-008 D4). «Tres o menos» incluye 0.
   - **Hervidero:** intercambio indefinido, solo si entró desde la Mano.

   Las partes diferidas son el mismo efecto (`07:84-88`). Siguen aunque la carta fuente haya salido del juego, siguen a la copia que el propio efecto movió y fallan si esa copia ya no existe (CP-041). Antes de aplicarlas se abre la ventana de evento de ECL-009.
5. **Abu Simbel (#224).** Su ETB devuelve a cada dueño todas sus cartas en juego, a la zona equivalente, y es permanente. Mientras Abu Simbel esté en juego, en Reserva o en Oro Pagado, impide ganar el control de cartas ajenas, y prevalece lo negativo (`07:72-75`). Por tanto:
   - Gabriel, Belcebú, Leviathan, Corromper y Pacto no ganan el control de nada ajeno.
   - El intercambio de Hervidero es indivisible y no se produce.
   - Recuperar el control de cartas propias sí está permitido, incluido el retorno al terminar Corromper.
   - Una carta devuelta por el ETB es una copia nueva, de modo que los diferidos pendientes sobre ella (Belcebú, Leviathan, Gabriel) fallan.
   - #187 Hacha Danesa y #238 Brujas («no pueden cambiar de controlador») impiden el cambio, también el que causa Abu Simbel, porque prevalece lo negativo.
6. Una carta `jugandose` no está en juego y no se puede robar. Un Talismán tampoco.

**Respuesta.**
- La carta va a la zona equivalente del nuevo controlador; un atacante va a la Defensa y sale del combate.
- Conserva Fuerza, silencio y conversiones; sus usos por turno se reinician.
- Sus Armas pasan al nuevo controlador; el dueño no cambia.
- Sin duración escrita, el control es indefinido.
- Abu Simbel devuelve el control a los dueños y bloquea todo robo mientras siga en juego.

**Confianza:**
- Alta: duración indefinida, Armas, salida hacia el dueño, Furia y Abu Simbel.
- Media: zona equivalente (en especial Oro Pagado frente a Reserva) y reinicio de usos.
- Baja: atacante o bloqueador robado en mitad del combate.

**Contrato técnico.**
- Verbo `ganar_control(uid, nuevo, duracion=None|'turno', diferido=None)` → `mover(zona_equivalente(z, nuevo))`, con `arrastrar_armas` y el cambio de controlador de las Armas.
- Comprueba `prohibe_ganar_control` (Abu Simbel, #187, #238) antes de mutar.
- `intercambiar_control` es atómico y falla entero si una de las dos mitades está prohibida.
- Los diferidos se registran con la `identidad_copia` posterior al movimiento.

**Casos de prueba.**
1. Gabriel roba un Aliado del rival que porta un Arma → el Aliado y el Arma pasan a tu Defensa y control, y el dueño no cambia. El Aliado puede usar su «una vez por turno» aunque el rival ya la hubiera usado, y no puede atacar este turno. Al comienzo de tu siguiente turno pierde la habilidad y se baraja en el Castillo del rival.
2. Leviathan roba un Oro en el Oro Pagado del rival → va a tu Oro Pagado. Entra Abu Simbel → el Oro vuelve a su dueño, y en tu Fase Final no se baraja nada. Con Abu Simbel en juego, Leviathan y Hervidero no hacen nada.
3. Corromper roba un Aliado → lo controlas, tiene Furia y puede atacar. En la Fase Final vuelve al rival y conserva Furia.

---

## E.MATUSALEN — «Barajarlos al comienzo del siguiente turno» (#088)

**Interpretación.**
- La segunda opción es un efecto suspendido, es decir, el mismo efecto aplicado más tarde (`07:84-88`). El pronombre «-los» remite a «todos los Aliados oponentes de coste 1 o menos», y el ejemplo de `07:86-87` (gana el control de un Aliado y luego Destiérralo) refiere el objeto fijado cuando se resuelve el efecto.
- Por eso el conjunto se fija al resolver el ETB.
- Una copia nueva (salió y volvió a entrar, o cambió de zona o de controlador) es otra carta (`08:101-102`) y queda fuera.
- Como criterio conservador, al aplicar el efecto cada miembro debe seguir siendo un Aliado en juego, controlado por un oponente del controlador de Matusalén y de coste ≤ 1. El coste es el impreso más las modificaciones continuas en juego; ver E.COSTE0.

**Respuesta.**
- El conjunto se fija al resolver el ETB y no se recalcula.
- Los Aliados que entren después no se incluyen. Una copia que sale y vuelve a entrar tampoco.
- Se aplica en el paso 2 de la Agrupación del turno siguiente (`05:23-24`), aunque Matusalén ya no esté en juego, después de la ventana de evento (ECL-009).
- Cada carta se baraja en el Castillo de su dueño (`08:40-42`), y las que «no pueden ser Barajadas» se omiten.

**Confianza:** media. El texto admite que el conjunto se recalcule.

**Contrato técnico.**
- `efecto_diferido(evento='comienzo_turno', turno=+1, objetos=[(uid, identidad_copia)], filtro_revalida={tipo:'aliado', controlador:'oponente', coste_max:1})`.

**Casos de prueba.**
1. Opción 2 con dos Aliados rivales de coste 1. En su turno, el rival juega un tercero de coste 1 → al comienzo del turno siguiente se barajan solo los dos primeros.
2. Uno de los dos sube a la Mano y se vuelve a jugar antes → no se baraja.
3. Matusalén es destruido antes → el barajado ocurre igual.

---

## E.MARCAJUSTOS — «gana el doble (máx. 4)» y «no puede modificar su Fuerza de otra forma» (#057)

**Interpretación.**
- La primera frase es un reemplazo (`08:432-435`). «Cada vez» y «por vez» describen sucesos, es decir, ganancias que produce un efecto al resolverse.
- Las continuas no se usan en un instante (`07:30-36`). No tienen un «vez» que reemplazar.
- «Su Fuerza» se refiere a la del Aliado. «De otra forma» se refiere a cualquier modificación distinta de la ganancia duplicada.
- El alcance es «un Aliado», sin «tus»: todos los Aliados en juego (`08:14-15`), de ambos jugadores, también los que entren después, durante el turno en que se resolvió.
- Los reemplazos no se acumulan (`08:436-441`): dos Marcas no cuadruplican.

**Respuesta.**
- Durante ese turno, toda ganancia de Fuerza que produzca un efecto (Talismanes, activadas y disparadas, «por el turno» o «permanentemente») se convierte en `min(2·X, 4)`. Por ejemplo, +1 → +2, +2 → +4 y +3 → +4.
- Toda otra modificación de Fuerza por efectos queda prohibida: pérdidas («pierde X»), fijaciones («tenga Fuerza 0», #125) e igualaciones.
- Las **continuas** ya vigentes o que entren (auras como Eva, Abu Simbel o #051 Sariel) **no se duplican ni se bloquean**, y siguen aplicándose como siempre.
- El reemplazo es obligatorio: no dice «puedes».

**Confianza:** baja para la exclusión de las continuas. Media para el resto.

**Contrato técnico.**
- `efecto_turno('marca_justos')`.
- En el punto único de aplicar un modificador de Fuerza procedente de un efecto: si `delta > 0`, aplicar `min(2·delta, 4)`; en cualquier otro caso, la modificación se bloquea y queda en el log.
- `fuerza_efectiva()` sigue sumando las auras sin cambios.

**Casos de prueba.**
1. Con Marca resuelta, Corromper da +5 a un Aliado → gana +4.
2. Turiel intenta dejar un Aliado rival a Fuerza 0 → no ocurre. Sariel en juego sigue restando 1.
3. Dos Marcas en el mismo turno y luego +1 → gana +2, no +4.

---

## E.ANULADO — «Si es Anulado, …» (#037, #061, #277/#293)

**Interpretación.**
- El texto es una excepción expresa a «va… sin efecto» (`08:32-33`, «excepto casos especiales»).
- Depende de un suceso (la anulación), así que es una **disparada** (`07:37-44`).
- Su controlador es quien jugó la carta anulada (`08:133-134`).
- Elijo la opción (a) de ECL-005: se dispara cuando la anulación se aplica y se resuelve **en cuanto termina de resolverse el marco anulador**, antes de que siga el Paso D de la carta anulada. Es el mismo trato que dan el ejemplo de secuencias (`08:572-586`) y `08:455-459` a lo ocurrido dentro de una resolución.
- Por ECL-006 Q12 tiene su propio Paso D.
- Su fuente no está en juego: está en su zona de origen. Por ECL-006 Q11 solo #195 puede cancelarla, y nada puede anularla, porque no es una carta jugada.

**Respuesta.**
- Se dispara una vez por carta anulada; una segunda anulación no es legal (ECL-005 Q5).
- Se resuelve con su propio A–E justo después del anulador.
- Después, la carta anulada sigue su curso y va a su destino en su Paso E (Cementerio, o Destierro si se exhumó #277).
- Efectos, siempre para quien jugó la carta:
  - #037: un Oro virtual por el turno.
  - #061: agrupa hasta dos Oros de su Oro Pagado, en la medida de lo posible (ECL-008).
  - #277: un Oro y Roba 1.
- No se dispara si la carta se «resuelve sin efecto» ni si se previene una parte (ECL-006, ECL-009 D9).
- No devuelve costes (ECL-005 Q10).

**Confianza:** media-baja para el momento exacto. Alta para el controlador y la existencia de un Paso D propio.

**Contrato técnico.**
- Disparador `anulada` con `fuente_zona=origen`.
- Al cerrar el marco anulador, el coordinador encola la disparada y la abre como `MarcoHabilidad` con su Paso D antes de devolver el control al Paso D del `MarcoJugada` anulado.

**Casos de prueba.**
1. El rival anula #037 con Gabriel (pagando 1 Oro) → tú generas 1 Oro. El rival tiene después su turno de respuesta en el Paso D de #037, y #037 va al Cementerio.
2. #277 exhumado y anulado → Oro y Roba 1, y la carta va a Destierro.
3. Todos los objetivos de #037 fallan en su E → no se genera ningún Oro.

---

## E.REDIR — «redirigir a otro objetivo válido del mismo controlador» (#251)

**Interpretación.**
- «Del mismo controlador» compara con el único sujeto con controlador mencionado antes, «una carta», es decir, el objetivo inicial. El controlador del efecto no se ha nombrado.
- Solo tienen controlador las cartas en juego (`08:126-128`). Por tanto, el objetivo inicial y el nuevo están en juego y los controla el mismo jugador.
- Solo se redirigen **efectos dirigidos**: los que eligieron objetivo en su Paso A (`08:378-386`). No se redirigen las partes globales, las de Luego (`08:344-345`) ni las elecciones en zonas privadas del Paso E (ECL-007 Q1).
- «Válido» quiere decir que el nuevo objetivo cumple todos los requisitos de la ranura original (tipo, filtro, «no puede ser objetivo», `distinta_de`), evaluados desde el controlador del efecto original. Las cartas inmunes se pueden elegir (ECL-007 Q2).
- No puede ser el objetivo inicial (`08:420-421`).
- Elige el jugador que juega #251 (`08:422-423`), sin tomar el control del efecto.

**Respuesta.**
- Se juega en el Paso D de cualquier marco, propio o ajeno, que tenga declarado como objetivo una carta en juego. Consume la respuesta del jugador (ECL-004 Q1).
- Quien juega #251 elige una ranura (solo una, `08:424-425`) y sustituye su carta por otra distinta, en juego, del mismo controlador que la original y válida para esa ranura.
- Para declararlo debe existir al menos un objetivo alternativo (cambio 6, `00:26-31`).
- El nuevo objetivo se revalida en el E del marco redirigido (CP-041).
- «Tu oponente Destierra…» es independiente (unido por «y»).

**Confianza:** media para «mismo controlador = controlador de la carta original». Alta para lo demás, que es DAR literal.

**Contrato técnico.**
- Respuesta de categoría `redirigir`. Es legal si el marco objetivo tiene una ranura con una carta en juego y `candidatas(ranura) − {original}` filtradas por `controller == original.controller` no está vacío.
- Muta `marco.objetivos[ranura]` y captura la nueva identidad.

**Casos de prueba.**
1. El rival juega «Destruye un Aliado» sobre tu Aliado A, y tú controlas también B → redirige a B. No puedes redirigir a un Aliado del rival.
2. Un marco con dos ranuras → solo cambia una, y la otra queda intacta.
3. Un marco cuyo único objetivo está en un Cementerio, o un efecto global → #251 no se ofrece.

---

## E.BUSCAR_REEMPL — «cuando se fuera a buscar cartas» (#091; enlace con #276/#291)

**Interpretación.**
- La habilidad de Lilith no es un reemplazo: no dice «en vez de eso». Es una **disparada** sobre el suceso futuro «se fuera a buscar», y la búsqueda se produce igualmente.
- No es una prevención ni una respuesta, así que no usa el Paso D (ECL-004 Q3). Como toda búsqueda procede de un efecto que se resuelve en el E de un marco (ECL-009 D8.1), el lugar natural es el **Paso C de ese marco** (`06:23-25`, `07:58-60`). Se decide con la información disponible, igual que en `08:451-454`.
- No se dispara por búsquedas posteriores a un Luego (`08:347-348`) ni por búsquedas condicionadas que aún no se pueden determinar.
- La ventana de evento de ECL-009 solo es necesaria si una búsqueda llegara a ocurrir sin marco, por ejemplo en un efecto diferido. En ese caso, Lilith se dispara en esa ventana.
- «Se fuera» es impersonal, así que cuenta cualquier búsqueda de cualquier jugador, en cualquier zona.
- «Dos veces por turno» funciona como «una vez por turno» (D3, ECL-004 Q4): por instancia, en cualquier turno, y se reinicia si Lilith cambia de zona.
- No lleva «puedes»: es obligatoria mientras le queden usos y pueda resolverse más de un 0 %.

**Respuesta.**
- Lilith se dispara **en el Paso C** de cada marco cuyo efecto vaya a buscar cartas. Se dispara **una vez por marco**, aunque busque varias cartas o haga varias búsquedas, y como máximo dos veces por turno por cada Lilith.
- El uso se consume al declararla, aunque después la cancelen o aunque la búsqueda acabe anulada o prevenida (por ejemplo por #276 en el Paso D). No se deshace.
- Solo se usa la ventana de evento de ECL-009 para búsquedas sin marco.

**Confianza:** media-baja para el Paso C y para «una vez por marco». Alta para «no es reemplazo».

**Contrato técnico.**
- Evento `buscar_previsto` emitido en el Paso C por los marcos cuyo `programa` contiene `buscar` antes de cualquier Luego.
- `limite={'por_turno': 2}` en `habilidades_usadas`.

**Casos de prueba.**
1. El rival juega un Talismán que busca → en su Paso C se resuelve Lilith (2 del fondo de un Castillo y hasta 1 de un Cementerio). Luego tú juegas Colapso en el D y la búsqueda se previene; Lilith no se deshace.
2. Tercera búsqueda en el mismo turno → Lilith no se dispara.
3. «Destruye X, Luego busca Y» → no se dispara.

---

## E.COLAPSO — «Desterrar una carta de tu mano para jugarlo sin pagar su coste» (#276/#291)

**Interpretación.**
- Es una acción hecha «en reemplazo del pago del coste de Oro» (`08:154-157`). Por definición es un **coste alternativo** y, a la vez, una jugada **sin pagar su coste**, igual que Azazel (ECL-009 D7.4, adoptado).
- La nota de `costes_alternativos.json` («solo #133») no lo contempla. Es una clasificación de datos, no un criterio del DAR, y el director debería corregirla. Yo no la modifico.
- Esta vía solo existe cuando el oponente fuera a mirar tu Mano o a buscar en **un Castillo**.
- Colapso se puede jugar también pagando 1, pero su efecto es una prevención, así que solo es legal en un Paso D donde la prevención sea aplicable (ECL-004 Q3; ECL-009 Q16). Pagando, la prevención cubre además las búsquedas en otras zonas («busque cartas»).

**Respuesta.**
- Es un coste alternativo y, por tanto, una «jugada sin pagar su coste». Se paga en el Paso B desterrando otra carta de la Mano (la propia Colapso está `jugandose` y no sirve).
- Consecuencias:
  - #174 lo prohíbe por esta vía, aunque se puede jugar pagando 1 si es legal.
  - #116 lo cuenta y lo limita, con el cupo que fija `test_jugar_sin_coste.py`.
  - #208 añade 1 Oro adicional.
  - #211 y #272/#290 pueden anularlo.
- No puede jugarse si el efecto «no puede ser prevenido» (#278, ECL-009 D10).
- El coste alternativo no se puede cancelar (`08:80-81`).

**Confianza:** alta.

**Contrato técnico.**
- Añadir #276/#291 a `costes_alternativos` con `{accion:'desterrar', origen:'mano', n:1, condicion_ventana:'mirar_mano|buscar_castillo'}`.
- `jugada_sin_pagar_coste=True` (bandera derivada de ECL-009).

**Casos de prueba.**
1. El rival juega un Talismán que busca en tu Castillo; tienes Colapso y otra carta en la Mano → Colapso es legal por la vía gratuita.
2. Con #174 en juego → solo se ofrece pagando 1.
3. Contra una búsqueda en un Cementerio → la vía gratuita no se ofrece y la vía pagando 1 sí.

---

## E.JUGAR2 — «jugar una carta de coste 2 en vez de coste 1» (#019/#038)

**Interpretación.**
- «En vez de coste 1» sustituye el filtro de coste de la frase anterior y mantiene el resto: de tu Mano o Cementerio, sin pagar su coste y opcional.
- La rama «De lo contrario» da más que la principal, pero eso no se corrige por equilibrio.
- Ambas ramas presuponen «la carta Desterrada». Si el destierro no ocurrió (objetivo Indesterrable o inválido en E), no hay carta con la que comparar y no se aplica ninguna rama. Es la lectura conservadora.
- El coste de la carta desterrada se mira en el Destierro, así que es el impreso (`08:149-151`).
- El de la carta que se juega es un filtro de permiso, comprobado en su Paso A, y también es el impreso (`08:473-474` por analogía; CP-017). Los Oros no se juegan ni tienen coste.

**Respuesta.**
- Si la carta desterrada tiene coste impreso ≥ 2, puedes jugar una carta de coste impreso 1. Si tiene coste ≤ 1, puedes jugar una de coste impreso 2.
- En los dos casos la carta sale de tu Mano o Cementerio, es de cualquier tipo salvo Oro, y se juega sin pagar su coste, como jugada anidada fuera de fase.
- Si nada se desterró, no se juega nada.
- Desde el Cementerio no se juega vía Exhumar (ECL-009 D7.2). Cuenta para #116, #174, #208, #211 y #272.

**Confianza:** media para la lectura de «en vez de». Media-baja para «sin destierro no hay rama».

**Contrato técnico.**
- `si(coste_impreso(desterrada) >= 2, jugar(filtro coste_impreso==1, origen=[mano,cementerio], sin_coste), sino jugar(coste_impreso==2, …))`.
- Se guarda si `desterrada is None`.

**Casos de prueba.**
1. Se destierra un Aliado de coste 3 → puedes jugar un Talismán de coste 1 desde el Cementerio, que va al Cementerio y no al Destierro.
2. Se destierra un Tótem de coste 1 → puedes jugar un Aliado de coste 2 de la Mano gratis.
3. El objetivo es Indesterrable → no se ofrece ninguna jugada.

---

## E.COSTE0 — «carta de coste 0» (#206, #272/#290)

**Interpretación.**
- Los Oros no tienen coste (`03:25-26`), y el `'0'` de la base es un artefacto. Por tanto, un Oro **no** es «carta de coste 0». El texto no queda vacío: hay Aliados de coste 0 (#118, #125, #129, #151) y Talismanes de coste 0.
- El coste depende de la situación de la carta:
  - **Carta que se está jugando** (anular): su coste B1, que incluye reducciones y aumentos (`06:15-18`). Los Oros adicionales y los Oros menos no cuentan (`08:610-623`).
  - **Carta en juego** (destruir, o cancelar su habilidad): el coste impreso (`08:149-151`) más las modificaciones continuas que lo cambian expresamente en juego, como Belcebú («Tus Aliados en juego aumentan su coste»). Esas prevalecen por la Regla de Oro (`07:17-18`). Las reducciones con que se jugó la carta no persisten.

**Respuesta.**
- Un Oro no tiene coste 0.
- #206 «Destruir»: una carta en juego que no sea Oro, de coste impreso 0, sin modificaciones continuas que lo eleven.
- #206 y #272 «Anular»: una carta jugándose con coste B1 0. Por ejemplo, una de coste 1 reducida «hasta un mínimo de 0» por Miguel o Golpe Solar.
- #272 «cancela la habilidad de una carta de coste 0»: fuente en juego con el mismo criterio que el de destruir.

**Confianza:** alta para que el Oro no tiene coste 0 y para el coste B1 al anular. Media para las modificaciones continuas en juego.

**Contrato técnico.**
- `coste_referencia(carta)`:
  - si `jugandose` → `marco.coste_b1`;
  - si es Oro → `None` (nunca coincide con un filtro de coste);
  - en otro caso → `coste_impreso + mods_continuos_en_juego`.

**Casos de prueba.**
1. #206 sobre un Oro sin habilidad → no se puede elegir.
2. Un Talismán de coste 1 jugado con Miguel (−1, mínimo 0) → #272 puede anularlo. Si se juega por Bifrost «un Oro menos» → coste 1, y no puede.
3. Turiel (coste 0) en juego con un Belcebú de su controlador → coste 1, y #206 no lo destruye.

---

## E.ALTAR — «pagar el coste de una carta oponente de la que seas dueño» (#244)

**Interpretación.**
- «Carta oponente» es una carta que controla el oponente, y solo las cartas en juego tienen controlador (`08:123-128`).
- Una carta tuya fuera del juego siempre está en tus zonas (`08:220-221`). Por tanto, la carta está **en juego, bajo control del rival, y su dueño eres tú** (`08:219`). Es una carta robada.
- Los Oros quedan fuera: no tienen coste y no se juegan (`03:25-26`).
- El coste que se paga es un coste de la habilidad, no del juego de la carta, así que no admite las reducciones, que son condiciones de jugar (`08:177-179`). Es el coste de referencia en juego definido en E.COSTE0.
- Subir la lleva a tu Mano (`08:493-494`). Sus Armas van a la Mano de sus dueños (`03:13-15`). Después se juega sin pagar su coste, dentro del E y fuera de fase.

**Respuesta.**
- Es una activada de un Oro en juego, una vez por turno, en los momentos de ECL-004.
- Objetivo: una carta en cualquier zona en juego del rival, que no sea Oro, de la que tú seas dueño. Vale tanto el dueño como el controlador: dueño tú y controlador el rival.
- Pagas, en el Paso B, Oros iguales a su coste impreso más las modificaciones continuas en juego.
- En el E la subes y la juegas sin pagar su coste. Cuenta para #116, #174, #208, #211 y #272. Si #174 prohíbe jugarla, la carta se queda en tu Mano y la habilidad se resuelve igualmente.
- Bloqueado por #127 (activar habilidades de Oros). Sin cartas tuyas robadas (por ejemplo, con Abu Simbel en juego) no se puede usar.

**Confianza:** alta para la zona y para «dueño tú, controlador el rival». Media para el coste que se paga.

**Contrato técnico.**
- `activada(coste=Coste(oro=coste_referencia(obj)), objetivo={zona:en_juego, controller:rival, owner:yo, tipo!='oro'})` → `subir` → `jugar(sin_coste, origen=mano)`.

**Casos de prueba.**
1. Gabriel del rival te robó un Aliado de coste 2 → pagas 2, lo subes y lo juegas gratis, y entra bajo tu control.
2. Una carta del rival en su propia mesa → no es objetivo.
3. Con #174 en juego → pagas, la subes y no la juegas.

---

## E.ESCRITURA — «juega mostrando las primeras dos cartas… por el turno» (#301)

**Interpretación.**
- «Juega mostrando… por el turno» describe una forma de jugar durante el turno. Es un efecto con duración del ETB (`07:79-88`), no una sola revelación.
- Se lee de forma **dinámica**: en todo momento se muestran las dos primeras cartas interactuables del Castillo (CP-039), y si cambian (por jugarlas, robar, botar o barajar por buscar) se muestran las nuevas. Con un conjunto fijo, el primer barajado por una búsqueda dejaría el permiso sin función.
- El permiso añade un origen (las dos primeras cartas) para cartas de coste impreso ≥ 1, que se juegan **pagando su coste**: con reducciones, aumentos y adicionales normales, sin ser «sin pagar» y respetando los momentos de cada tipo, igual que Exhumar (`08:243-244`). Las cartas de coste 0 y los Oros quedan excluidos.
- «Si muestras Oros, puedes ponerlos en el fondo» se aplica cada vez que una carta pasa a mostrarse y es un Oro. Es opcional, y si hay dos eliges el orden.
- Barajado (`08:369-370`). Barajar justo después del ETB dejaría sin función la opción de mandar Oros al fondo. Por tanto, se baraja **cuando el efecto termina**, en la Fase Final c (`05:118-122`), salvo que otro efecto obligue antes.
- El efecto no depende de que Escritura siga en juego o con habilidad (ECL-008 D1; `07:84-88`).

**Respuesta.**
- Durante el resto del turno, las dos primeras cartas de tu Castillo son públicas y puedes jugar desde ahí cualquier carta de coste impreso ≥ 1, pagando su coste y en su momento legal.
- Cada Oro que se muestre lo puedes mandar al fondo.
- Al terminar el turno se baraja el Castillo.
- Con menos de dos cartas, se muestra lo que haya.

**Confianza:** media para la lectura dinámica y el barajado al final. Alta para «pagando su coste» y «no Oros».

**Contrato técnico.**
- `efecto_turno('castillo_abierto', jugador, n=2)`. `acciones_legales` añade el origen `castillo_tope[:2]` (las interactuables).
- Al cambiar el tope, se emite `revelar_publicamente` y se ofrece `OPCION` para mandar los Oros al fondo.
- Al expirar, `barajar_castillo`.

**Casos de prueba.**
1. Escritura entra en tu Vigilia; las dos primeras son un Aliado de coste 2 y un Oro → mandas el Oro al fondo, se muestra la siguiente, juegas el Aliado pagando 2 y se muestran las nuevas dos.
2. Una carta de coste 0 entre las mostradas → no se puede jugar.
3. Fin del turno → el Castillo se baraja una vez y el permiso desaparece.

---

## Alternativas descartadas y riesgo si fueran las correctas

- **E.ADAN1, «contar a la propia carta»:** dejaría #270/#271 sin función. Riesgo nulo.
- **E.RAZAS, «un solo efecto»:** contradice el plural y `08:225-229`. Riesgo: un Talismán más fuerte de lo debido.
- **E.CONTROL, «a la zona por tipo» (siempre Reserva o Defensa):** daría un Oro sin pagar al robar uno en el Oro Pagado. Riesgo: ventaja de recurso indebida.
- **E.CONTROL, «conservar los usos»:** contradice `08:101-102` y D3.
- **E.MATUSALEN, «recalcular»:** barajaría también los Aliados que entren después. Riesgo moderado: efecto más débil de lo previsto.
- **E.MARCAJUSTOS, «duplicar o bloquear auras»:** cambiaría la Fuerza de todo el tablero durante el turno. Riesgo alto si es la lectura correcta.
- **E.ANULADO, «en el Paso E del anulado»:** retrasa el Oro o el robo hasta el cierre. Riesgo bajo: solo cambia si el beneficio se puede usar en el Paso D.
- **E.REDIR, «mismo controlador = controlador del efecto»:** permitiría desviar la remoción rival a cartas del propio rival. Riesgo alto si fuera la correcta.
- **E.BUSCAR_REEMPL, «Paso D» o «en mitad del E»:** el Paso D consumiría la respuesta; mitad del E exige interrumpir el programa.
- **E.JUGAR2, «pagar 1 por una carta de coste 2»:** lectura posible del «en vez de». Riesgo: efecto distinto de la rama.
- **E.COSTE0, «Oro = coste 0»:** contradice `03:26`.
- **E.ESCRITURA, «dos cartas fijas y barajado tras el ETB»:** dejaría sin función «ponerlos en el fondo».

## Preguntas que solo el usuario puede decidir

1. **E.MARCAJUSTOS:** ¿las continuas (auras) quedan fuera de la duplicación y de la prohibición, como propongo, o también se ven afectadas? Confianza baja.
2. **E.ANULADO:** ¿se confirma el momento (a), es decir, justo después del marco anulador?
3. **E.BUSCAR_REEMPL:** ¿Lilith se dispara en el Paso C del marco que busca, una vez por marco?
4. **E.CONTROL:** ¿zona equivalente (Oro Pagado → Oro Pagado), y el atacante o bloqueador robado sale del combate y su daño pasa completo?
5. **E.JUGAR2:** ¿«De lo contrario» exige que algo se haya desterrado?
6. **E.COLAPSO:** autorizar la corrección de `datos/costes_alternativos.json` para incluir #276/#291 (no la hago yo).

— Especialista Claude
