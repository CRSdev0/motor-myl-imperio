# ECL-012 — Dudas de la oleada 1 de F4 (zonas por defecto, Sariel, «Ángel», «sólo controlas», turno 1, Remiel, costes por opción, E.COSTE0)
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-07. Interpretación de IA; no ruling oficial.
Consulta origen: dudas de `Documentacion/jugabilidad/F4_oleada1_costes.md` («Criterios y dudas»), `F4_oleada1_continuas.md` («Dudas abiertas» 1–5) y `F4_oleada1_turno.md` («Dudas y pendientes» 1–5); preguntas Q1–Q9 del director.

## Pregunta

1. **Barajar/Destruir/Desterrar «una carta» sin zona** (#016/#031 Semyazza, #188 Hacha de Seth y el resto): ¿de qué zonas sale la carta? En #257 Carcosa, «una carta que no sea Oro»: ¿incluye cartas en juego de los dos jugadores y la propia Carcosa?
2. **#051 Sariel**, «no pueden utilizar su habilidad»: ¿solo las activadas, o también las disparadas y las continuas?
3. **«Ángel»** (#171 y otras): ¿qué cartas son «Ángel» si no es una Raza registrada?
4. **«Sólo controlas X»** con cero Aliados: ¿se cumple?
5. **«Al comienzo del turno» en el turno 1**, cuya Agrupación se salta: ¿se dispara?
6. **Remiel** (el encargo dice #081, pero Remiel es **#072**; #081 es Ezequiel): en «busca en tu Castillo o Cementerio un Aliado y un Arma», ¿hay dos búsquedas, cada una con su origen, o una sola?
7. **Costes ligados a una opción de `elegir_entre` en activadas:** ¿cuándo se elige la opción? ¿Se puede ofrecer una opción cuyo coste no se puede pagar?
8. **E.COSTE0** (adoptado): ¿merece una ficha CP si solo se aplica en consultas de filtro?
9. Otras dudas abiertas de los tres registros que bloquean conectar cartas.

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR local** (`docs/dar/secciones/`):
- `01_elementos.md`: 4-7 (nombre), 23-25 (Raza), 26-28 (texto épico).
- `02_zonas.md`: 3-53 (zonas dentro y fuera del juego).
- `03_tipos_de_carta.md`: 9-15 (Armas que siguen al portador), 24-28 (Oros).
- `04_comenzar_partida.md`: 18-24, 34-36 (primer turno sin Agrupación; «comienzo de la partida»).
- `05_fases.md`: 14-26 (Agrupación y «comienzo del turno»), 34-36 (Vigilia).
- `06_jugar_cartas.md`: 3-12 (Paso A: se elige el efecto), 34-37 (cartas que se están jugando).
- `07_habilidades.md`: 3-18 (composición; costes que deben poder cumplirse; Regla de Oro), 19-44 (tipos), 45-65 (pasos A–E), 66-77 (simultáneas; prevalece lo negativo), 78-88 (límite).
- `08_glosario.md`: 3-9 (se salta la Agrupación del primer turno), 10-28 (Afectar), 36-49 (Barajar), 58-72 (Buscar), 106-122 (Condición), 123-134 (Controlador), 145-186 (Coste), 207-217 (Desterrar, Destruir), 218-232 (Dueño, Efecto), 268-272 (Fuerza), 334-338 (Interactuar), 377-386 (Objetivo), 467-474 (Restricción), 630-651 (en la medida de lo posible; ejemplo de Goetia).

**Cartas** (`myl_vigilantes.sqlite`, solo lectura; ninguna tiene fe de erratas en `Especialista/fe_de_erratas_extracted.txt`):
- #016 Semyazza: «En tu Vigilia, una vez por turno, puedes Barajar una carta que no sea Oro o buscar un Aliado en tu Castillo y ponerlo en tu mano. […]». #031 dice lo mismo sin «En tu Vigilia».
- #188 Hacha de Seth: «En tu Vigilia, una vez por turno, puedes Barajar una carta de coste 2 o menos. […]»
- #257 Carcosa: «Cuando entra en juego y al comienzo del turno oponente, Destierra una carta que no sea Oro o mira la mano de tu oponente y Destierra un Talismán de ahí. Roba una carta. Al comienzo de tu turno y cuando salga del juego, tu oponente Bota cuatro cartas.»
- #051 Sariel: «[…] Los Aliados oponentes no pueden portar Armas, pierden 1 de Fuerza y si tienen Fuerza 1 o menos no pueden utilizar su habilidad.»
- #171 Alas de Angel (Arma): «El Portador gana Imbloqueable y, si es un Ángel, gana Indestructible e Indesterrable. […] Si controlas Aliados Ángel, tu oponente sólo puede declarar ataque con un Aliado por turno.»
- #180 Shango (Eterno), #184 Saltigue (Sacerdote), #185 Morgana (Sombra): «si sólo controlas Eternos / Sacerdotes / Sombras».
- #072 Remiel: «[…] Una vez por turno, cuando una carta sea Descartada, busca en tu Castillo o Cementerio un Aliado y un Arma y ponlas en tu mano.» Para comparar: #178 Arturo de Bretaña, «buscar en tu Castillo **y/o** Cementerio hasta dos Armas»; #120 Raguel y #150, «en tu Castillo o Cementerio».
- #258 Ciudad de los Césares: «Una vez por turno, puedes Barajar una carta de tu mano para Anular o Desterrar una carta de coste 1 o menos, o pagar un Oro para Anular una carta de coste 2 o más.» #002/#030 Ángel Gabriel: «[…] puedes Barajar una carta que no sea Oro o Robar hasta dos cartas o puedes pagar un Oro para Anular una carta.»
- #013/#093 Asmodeus, #215 Yelmo Jepresh y #237 Belial (texto en Q9).

**Barridos en la base:**
- Nombres que contienen «Ángel/Angel»: #002/#030 Ángel Gabriel, #006/#050 Ángel Jofiel, #123 Ángel Raziel, #249 Ángel Samyaza y #299 Ángel Miguel, el Protector (todos Aliados), además de #171 Alas de Angel (Arma), #112 Diadema Angelical (Oro) y #286 Angelus (Oro).
- Razas existentes: Bestia, Caballero, Dragón, Eterno, Faerie, Guerrero, Héroe, Sacerdote y Sombra. **No hay Raza «Ángel».**
- La palabra «Ángel» solo aparece en la habilidad de **#171**. En el texto épico aparecen ángeles y arcángeles: #048, #072, #092, #120, #134, #155 y otras.
- Unas 50 cartas usan Barajar/Destruir/Desterrar sin zona (lista en Q1).

**Criterios del proyecto:**
- `F1_adopciones.md` (Q3 modos mixtos, Q11 cancelar sin zona, ECL-007 Q1/Q2), `F3_adopciones.md` (ECL-008 D1) y `F4_adopciones.md` (E.COSTE0, E.RAZAS, ECL-011 P1–P5).
- `Especialista/DICTAMEN_02_continuas_activadas.md`:228-265 (D13.1/D13.2/D13.5, que aplican `08:14-15`).
- `antecedentes_especialista_A/inventario.md` (CP-013) y `consultas_historicas.md`:498-520 (arquetipos por nombre).
- `myl/engine/arquetipos.py`:1-50 (contrato del motor: lista explícita por número).
- `docs/dar/dictamen_03_razas_nombres.md`:9-44, que cita *DAR Furia Extendido* 4.9 («concordancias de nombre»). Ese documento no está entre las secciones locales y aquí se usa solo como antecedente.

## DAR literal (citas breves)

- **Alcance por defecto:** «Si un efecto no especifica que Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego» (`08:14-15`). Cambiar de zona una carta la afecta (`08:16`).
- **Barajar:** «Hay efectos […] que Barajan cartas en juego o en otras Zonas […] siempre son Barajadas en los Mazos Castillos de sus respectivos dueños» (`08:40-42`).
- **Desterrar:** «desde cualquier zona de juego» (`08:208`). **Destruir:** solo desde las zonas en juego (`08:214-216`).
- **Ejemplo de Goetia:** «no hay cartas en juego que no sean Oros, no podrás hacerlo» (`08:642-645`).
- **Objetivo:** cuando se puede elegir qué elementos afectar (`08:377-386`). **Buscar en zona pública:** requiere hacer objetivo (`08:69-70`).
- **Armas:** el Arma va a la misma zona de destino que su portador, la del dueño del Arma (`03:13-15`).
- **Cartas que se están jugando:** «no se puede interactuar [con] ellas mientras se juegan» (`06:34-36`).
- **«Utilizar»** se dice de activadas y disparadas (`07:20-23`). Las continuas «no se utilizan en un instante particular sino que comienzan a funcionar desde que la carta entra en juego» (`07:33-36`). Los pasos «para utilizar una habilidad» son A–E (`07:45-65`).
- **Perder la habilidad** se refiere a toda la caja de texto (`07:15-16`). Es un efecto distinto de «no poder utilizarla».
- **Fuerza en juego** = base + modificadores (`08:268-272`).
- **Raza:** «Sólo las cartas de Aliado tienen una Raza asignada» (`01:24-25`). El texto épico «no tiene influencia en el juego» (`01:26-28`). El nombre «identifica las copias» (`01:5-7`).
- **Comienzo del turno:** en la Agrupación, paso 1: «Este momento se considera como comienzo del turno»; paso 2: «Se disparan […] las habilidades que indiquen “Al comienzo del turno”» (`05:20-24`). El primer turno se juega «saltándose la Fase de Agrupación de ese turno» y eso «se entiende como el comienzo de la partida» (`04:34-36`). También: «En el primer turno del juego, se salta la Fase de Agrupación» (`08:8-9`).
- **Buscar:** cuando no se indica zona, en el Castillo del controlador. Va a la mano del controlador. El Castillo buscado se baraja (`08:58-72`).
- **Elegir el efecto en el Paso A:** «se selecciona el efecto que se quiere utilizar en caso de que la habilidad te permita elegir» (`07:50-53`; también `06:12`). Los costes se pagan en el Paso B (`07:55-56`).
- **Varios efectos:** «se paga un coste por jugar la carta y los costes asociados a cada efecto si los hubiera, todo en el paso B» (`08:225-229`).
- **Costes:** «deben poder cumplirse en su totalidad para utilizar una habilidad» (`07:9-10`) y «deben poder pagarse exitosamente para intentar […] utilizar una habilidad» (`08:168-171`).
- **Habilidades «para Anular»:** «Puedes Descartar una carta para Anular un Talismán» es una disparada (`07:41-44`).
- **Restricción:** «limita las acciones que puede realizar cada jugador» (`08:467-470`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **F1 Q11 / CP-043** («si el texto no menciona zona, cancelar solo alcanza fuentes en juego»): mismo principio que Q1. **Se respeta y se generaliza.**
- **DICTAMEN_02 D13.1/D13.5** (Tetramorfo; aplican `08:14-15` a «una carta […] que no sea Oro»): **se respeta.**
- **ECL-007 Q1/Q2** (zonas públicas en el Paso A; las cartas inmunes se pueden elegir): **se respeta.**
- **E.COSTE0** (un Oro no tiene coste; en juego, coste impreso + modificadores continuos): **se respeta** en los filtros de coste de Q1.
- **E.RAZAS** (cuenta la Raza actual): **se respeta** en Q4.
- **ECL-011:**
  - P1 («un Cementerio» frente a «los Cementerios»; lectura estricta de la preposición): **se respeta** y se usa como analogía en Q6.
  - P3 (contador por habilidad y por copia; los modos comparten contador): **se respeta** en Q7. Ver la observación sobre Belial en Q9.
  - P5 (#150, «Castillo o Cementerio» como ramas): **se respeta**; Q6 sigue la misma lectura.
- **F1 Q3** (habilidades mixtas: se clasifican por modo; el modo de respuesta solo vale en el Paso D): **se respeta** en Q7.
- **ECL-008 D1** (una habilidad ya declarada termina de resolverse): **se respeta** en Q2.
- **CP-013** (ordena el actor de la instrucción; el rival, por delegación): resuelve Asmodeus (Q9). **Se respeta.**
- **Arquetipos por nombre** (`arquetipos.py`, lista explícita por número): **se respeta** en Q3.
- **Ningún conflicto con criterios adoptados.**
  - Hay una **divergencia con código ya integrado:** #072 Remiel (Q6) está marcada como completa y su lectura no coincide con la de este dictamen.
  - Hay una **tensión posible** entre ECL-011 P3 y el texto de Belial (Q9-f); se informa sin sustituir P3.

## Interpretación y razonamiento

### Q1 — Barajar, Destruir o Desterrar «una carta» sin zona

**Interpretación.**
- `08:14-15` es una regla general de alcance, y cambiar de zona una carta es afectarla (`08:16`). Por tanto, sin zona, la carta sale **solo de las zonas en juego**: Líneas de Defensa, Ataque y Apoyo, Reserva y Oro Pagado.
- El ejemplo de Goetia (`08:642-645`) confirma esa lectura para «cartas que no sean Oros». El proyecto ya la aplicó a cancelar (CP-043) y a Tetramorfo (D13).
- Desterrar puede hacerse «desde cualquier zona» (`08:208`), pero eso define el verbo, no el alcance de una carta concreta. Destruir solo existe en juego (`08:214-216`).
- **Jugadores.** «Una carta» sin «oponente», «que controles» ni «tuya» abarca las cartas en juego de **los dos jugadores**. «Carta oponente» = controlada por el rival (`08:123-128`; misma lectura que E.ALTAR). «Que controles» = tuya en juego.
- **La propia fuente.** El texto dice «una carta», no «otra carta» ni «tus demás». Por tanto **la fuente es elegible**: Carcosa puede desterrarse a sí misma, y Hacha de Seth (coste 2) o Semyazza pueden barajarse a sí mismas. Elegirse a sí misma es legal aunque sea poco útil. En Carcosa, desterrarse dispara su «cuando salga del juego».
- **Filtros.**
  - «Que no sea Oro» atiende al tipo actual.
  - «De coste N o menos» usa E.COSTE0: un Oro nunca coincide, y en juego cuenta el coste impreso más los modificadores continuos.
- **Objetivo.** Elegir una carta en una zona pública es hacer objetivo (`08:377-386`); se elige en el Paso A (ECL-007 Q1). Una carta Indesterrable se puede elegir y esa parte falla (ECL-007 Q2), siempre que la habilidad supere el umbral de más del 0 %.
- **Cartas que se están jugando.** No son elegibles (`06:34-36`). Además, no están «en juego», sino en su zona de origen.
- **Destino.** Barajar envía la carta al Castillo de su **dueño** (`08:40-42`). Las Armas portadas acompañan al Aliado al Castillo de **sus** dueños (`03:13-15`).
- **Carcosa.** La regla general cubre su lectura implementada: cualquier carta en juego de los dos jugadores, incluida la propia Carcosa. La disyunción con «mira la mano…» es una elección obligatoria entre dos efectos.
- **Cartas afectadas por la regla** (barrido; todas con alcance «en juego»):
  - #002/#030, #003/#034, #005/#078, #011/#049, #016/#031, #019/#038, #020/#039, #029, #032, #067, #071, #101, #103, #106, #124, #135, #139 («un Aliado de coste 2 o menos»), #144, #166;
  - #187, #188, #192, #193, #196, #197, #199, #214, #233 (cl. 2), #237, #240, #241, #242, #246, #249, #253;
  - #254/#292, #257, #258, #259, #263, #267, #269, #272/#290, #273, #275, #298.
- **Lo que sí indica zona sigue su texto:** «de ahí», «de tu mano», «de un Cementerio»/«de los Cementerios» (ECL-011 P1), «del fondo de un Castillo».

### Q2 — Sariel, «no pueden utilizar su habilidad»

**Interpretación.**
- El DAR usa «utilizar» para las activadas y las disparadas (`07:20-23`, `07:45-65`). De las continuas dice expresamente que «no se utilizan en un instante particular» (`07:33-36`).
- «No pueden utilizar su habilidad» es una **restricción de uso**, no una pérdida de habilidad. Perder la habilidad es otro efecto (`07:15-16`).
- Por tanto, **alcanza activadas y disparadas** y **no alcanza continuas ni palabras clave**. Indestructible, Imbloqueable y Furia operan de forma permanente; no se «utilizan».
- **Momento.**
  - La condición «Fuerza 1 o menos» se mide con la Fuerza en juego (`08:268-272`), que ya incluye el −1 de Sariel.
  - Se comprueba al declarar el uso (Paso A; `08:109-111`). Para una disparada, eso ocurre cuando se declararía (7.4).
  - Un uso ya declarado termina de resolverse aunque la Fuerza baje después (analogía con ECL-008 D1 y `08:109-111`).
- **Consecuencias.**
  - Un Aliado oponente de Fuerza impresa 2 entra con Fuerza 1, porque las continuas aplican desde la entrada (`07:33-36`). Por tanto, **no puede usar su ETB**.
  - Su disparada de salida se evalúa con las características de la zona de origen (`08:99-101`). Si en juego tenía Fuerza ≤ 1, tampoco se usa.
- **Alcance.** «Aliados oponentes» = en juego y controlados por el rival (`08:14-15`). Las cartas en mano o en Cementerio no quedan afectadas.

### Q3 — «Ángel»

**Interpretación.**
- No es una Raza: solo hay nueve (`01:24-25`; barrido).
- El texto épico no cuenta (`01:26-28`), así que Zadquiel, Remiel, Samael y otros «ángeles» del texto épico **no** son «Ángel».
- La única base de juego que queda es el **nombre** (`01:5-7`). Eso coincide con el contrato del proyecto para Azi, Titán, Bandido y Sello: arquetipo por concordancia de nombre, con lista explícita (`arquetipos.py`).
- Las dos cláusulas de #171 hablan de Aliados: «el Portador… si es un Ángel» y «Aliados Ángel». Por tanto, el conjunto relevante son los **Aliados cuyo nombre contiene la palabra «Ángel»**: **#002, #030, #006, #050, #123, #249 y #299**.
- Quedan fuera:
  - #171, que es un Arma;
  - #112 Diadema Angelical y #286 Angelus, que son Oros y no contienen la palabra «Ángel» como palabra completa. Son irrelevantes para las dos cláusulas en cualquier caso.
- Se descarta «Ángel = Eterno»: todos los «Ángel» son Eternos, pero el texto no nombra la Raza y eso añadiría Eternos con otro nombre.

### Q4 — «Sólo controlas X» con cero Aliados

**Interpretación.**
- Las Razas solo existen en Aliados (`01:24-25`), así que la condición se refiere a los Aliados que controlas.
- Con cero Aliados, el enunciado es vacuamente verdadero en lógica. En lenguaje de juego, «sólo controlas Sombras» presupone controlar alguna.
- El DAR no lo resuelve. El default conservador es **no se cumple** (`08:121-122`: si una condición no se puede cumplir, no se usa).
- **Impacto real mínimo.** Las tres cartas (#180, #184, #185) son Aliados de la Raza nombrada; si están en juego bajo tu control, cuentan para sí mismas. El caso con cero Aliados solo aparece si la fuente ya salió del juego antes de usar su ETB (CP-022), si se convirtió en otro tipo o si cambió de controlador.
- Un Aliado multirraza cuenta si tiene la Raza nombrada (E.RAZAS: Raza actual).

### Q5 — «Al comienzo del turno» en el turno 1

**Interpretación.**
- El DAR define el «comienzo del turno» como el paso 1 de la Fase de Agrupación, y las disparadas «Al comienzo del turno» como su paso 2 (`05:20-24`).
- El primer turno se salta esa fase (`04:34-36`, `08:8-9`). Lo que el DAR fija para ese instante es el «comienzo de la partida» (`04:35-36`), que el motor ya modela como `comienzo_juego` (#213 Salmón del Saber).
- Por tanto, **«Al comienzo del turno» no se dispara en el turno 1 del jugador inicial**. Por la misma razón, «al comienzo de tu Agrupación» (#056) tampoco existe en ese turno. «Al comienzo de la Vigilia» sí existe (`05:34-36`).
- **Impacto práctico casi nulo.** En el turno 1 solo hay en juego el Oro inicial, y ningún Oro Inicial del catálogo (#114, #213, #262) tiene ese disparador. El primer turno del segundo jugador sí tiene Agrupación, así que el «comienzo del turno oponente» de Carcosa funciona.

### Q6 — Remiel (#072), «busca en tu Castillo o Cementerio un Aliado y un Arma»

**Interpretación.**
- El complemento de lugar «en tu Castillo o Cementerio» rige el verbo único «busca». Los objetos son «un Aliado y un Arma».
- La edición usa **«y/o»** cuando permite combinar zonas (#178 Arturo: «en tu Castillo y/o Cementerio»; #184: «Barajar y/o Desterrar»). Con la misma lectura estricta de la preposición que adoptó ECL-011 P1 y con la de #150 en P5 (ramas), «o» indica **una sola búsqueda en una sola zona elegida** que busca las dos cartas.
- **Castillo.** Zona privada: no hace objetivo, se puede fallar voluntariamente y luego se baraja (`08:67-72`).
- **Cementerio.** Zona pública: las cartas se eligen como objetivo en el Paso A (ECL-007 Q1).
  - Se resuelve en la medida de lo posible (`08:646-651`): con solo un Aliado en el Cementerio, se sube el Aliado.
  - La rama Cementerio no se puede elegir si no hay ni Aliado ni Arma (umbral del 0 %, ECL-011 P5b).
- La habilidad es obligatoria («busca», sin «puedes»). La rama Castillo siempre se puede elegir.

### Q7 — Costes ligados a una opción

**Interpretación.**
- **Literal.** La opción se elige en el **Paso A** (`07:50-53`). Su coste se paga en el **Paso B** junto con los comunes (`08:225-229`). Los costes deben poder pagarse en su totalidad para usar la habilidad (`07:9-10`, `08:168-171`).
- **Consecuencia.** Una opción cuyo coste no se puede pagar **no se puede elegir**: no se ofrece.
- Lo mismo vale para una opción que no supera el 0 % (`07:46-49`), como en ECL-011 P5b.
- **Coste común y coste de opción.** En «X para A o B» el coste X es común. En «X para A, o Y para B» (#258), cada opción lleva el suyo.
- **Modos mixtos.** Si una opción es «para Anular», ese modo es de respuesta y solo vale en el Paso D (F1 Q3; `07:41-44`): #258 modos Anular y #002/#030 «pagar un Oro para Anular».
- Todas las opciones de una misma habilidad comparten el contador por turno (ECL-011 P3.2).

### Q8 — ¿Ficha CP para E.COSTE0?

**Respuesta técnica y documental.**
- **Sí conviene una ficha.** E.COSTE0 cambia resultados efectivos: un Oro no puede destruirse con «coste 0», y un Aliado encarecido por Belcebú/Asmodeus queda fuera de «coste 2 o menos».
- **Que se consulte en filtros no impide documentarlo.** El repositorio ya tiene CP sin instrumentar o con política «no emitir» (CP-004, CP-017).
- **Recomendación: ficha CP-044 con política de emisión restringida.**
  - Un evento `solo_auditoria`, solo en la resolución efectiva (Paso E o pago efectivo), cuando E.COSTE0 **cambió el resultado**: un Oro descartado por un filtro de coste, o una carta cuya elegibilidad difiere entre el coste impreso de la base y el coste de referencia.
  - Nunca se emite desde `acciones_legales`, filtros ni consultas.
- **Alternativa:** si eso produce ruido o es difícil de aislar, se hace la ficha y la fila de la matriz con «No emitir: se aplica en consultas puras», como CP-017.
- La elección es del director.

### Q9 — Otras dudas que bloquean conectar cartas

- **(a) #013/#093 Asmodeus, ETB.**
  - «Sus cartas» = cartas en juego controladas por el rival (`08:14-15`), sin Oros (E.COSTE0).
  - Cada una va al fondo del Castillo de su dueño (`08:220-221`, `08:40-42`).
  - El orden lo elige **el rival** (CP-013, mandato por delegación). No queda nada por decidir.
- **(b) Asmodeus, activada «Destierra hasta dos cartas del fondo de un Castillo».**
  - El controlador elige cualquiera de los dos Castillos en el Paso A, por analogía con ECL-011 P1 («un Cementerio»).
  - El número va de 0 a 2 («hasta», `08:290-293`).
  - Solo en el turno del controlador (ECL-011 P4). Las cartas protegidas se omiten (CP-009, por analogía).
- **(c) #215 Yelmo Jepresh.** «Del mismo tipo» se refiere al tipo de la carta Descartada como coste (lectura literal). Es una dependencia técnica (pasar la referencia del coste), no interpretativa.
- **(d) #258 y #002/#030.** Se aplican Q7 y F1 Q3: los modos Anular solo valen en el Paso D, con el coste de su opción, y el coste B1 de la carta jugada (E.COSTE0). El modo Desterrar de #258 es activado y su alcance es «en juego» (Q1).
- **(e) Límites de copia en rutas de efecto** (registro de turno, duda 1).
  - «Sólo puedes poner en juego un X por turno» (#003, #004, #091) cubre **toda** entrada en juego, también por efecto: «poner en juego» no distingue la vía.
  - «Jugar» solo limita las jugadas. Deben filtrarse también `poner_en_juego` y `poner_en_oro_pagado`.
  - Confianza alta.
- **(f) #237 Belial.**
  - Activada desde el Cementerio (`07:46`, «a menos que especifique»). «Botar dos cartas» es un coste sobre el propio Castillo (CP-009 para las protegidas). «Subirlo» es `08:492-494`.
  - **Observación:** «Sólo puedes utilizar esta habilidad de Belial una vez por turno» se puede leer como una restricción al jugador (`08:467-470`), común a todas sus copias.
  - ECL-011 P3 (adoptado) la cuenta por copia física, como #273. **Se aplica P3.** Con P3, un Belial que vuelve al Cementerio como copia nueva podría usarla otra vez el mismo turno. Si el director considera relevante esa diferencia, debe elevarla (confianza baja en cualquiera de las dos lecturas).
- **(g) Una palabra clave quitada y concedida a la vez.** Se confirma: prevalece quitarla (`07:72-75`, literal).
- **(h) #233 Miguel Grau, cláusula 1** («de los Cementerios»). Ya la resuelve ECL-011 P1 (permite mezclar). Bloqueada solo por la implementación de `barajar(de="cualquiera")` con «hasta tres».

## Respuesta

1. **Sin zona = solo cartas en juego** (`08:14-15`), de **ambos jugadores** salvo que diga «oponente» o «que controles».
   - La **fuente es elegible** si no dice «otra».
   - Las cartas que se están jugando no son elegibles.
   - Barajar va al Castillo del dueño, y las Armas portadas, al de su dueño.
   - Filtros de coste según E.COSTE0.
   - Carcosa: confirmada la lectura implementada.
2. **Sariel bloquea activadas y disparadas.** No bloquea continuas ni palabras clave. Fuerza en juego al declarar; un uso ya declarado termina. Falta añadir la restricción `disparar`.
3. **«Ángel» = Aliado cuyo nombre contiene la palabra «Ángel»:** #002, #030, #006, #050, #123, #249, #299. Ni Raza, ni texto épico.
4. **Con cero Aliados, NO se cumple** (default conservador; impacto casi nulo).
5. **No se dispara en el turno 1** del jugador inicial. Sí «comienzo del juego» y «comienzo de la Vigilia».
6. **Una sola búsqueda en una sola zona elegida** (Castillo **o** Cementerio) para las dos cartas. Resolución en la medida de lo posible. El Castillo se baraja si se buscó en él.
   - **Diverge de la implementación de #072** (dos búsquedas con origen propio): hay que revisarla.
7. **La opción se elige en el Paso A** y su coste se paga en el B. Una **opción impagable, o que no supera el 0 %, no se ofrece.** Los modos «para Anular» solo valen en el Paso D. El contador es compartido.
8. **Sí conviene ficha CP-044**, con emisión solo cuando E.COSTE0 cambia el resultado de una resolución efectiva (o «no emitir» como CP-017). Decide el director.
9. **Otras:**
   - Asmodeus: el ETB lo ordena el rival (CP-013); la activada, cualquier Castillo, de 0 a 2.
   - Yelmo: el tipo de la Descartada.
   - Límites «poner en juego» por cualquier vía.
   - Belial: P3 con la observación de (f).
   - Keyword quitada y concedida: prevalece quitarla.

## Confianza: media-alta en conjunto

| Pregunta | Confianza | Motivo |
|---|---|---|
| Q1 | **Alta** (zona) / **media-alta** (incluir la fuente y los dos jugadores) | Texto literal de `08:14-15` con ejemplo de Goetia. Lo demás, por la ausencia de «otra», «oponente» o «tuya». |
| Q2 | **Media-alta** | Vocabulario del DAR («utilizar» frente a continuas). No hay definición expresa de la frase. |
| Q3 | **Media** | No hay regla local de concordancia de nombre; sigue el contrato del proyecto. |
| Q4 | **Media** | Default conservador sin texto. |
| Q5 | **Media** | Inferencia estructural de `05:20-24` + `04:34-36`. |
| Q6 | **Media** | Contraste léxico «o» / «y/o» en la edición. |
| Q7 | **Alta** | Literal: `07:50-56`, `08:225-229`, `07:9-10`. |
| Q8 | No aplica | Técnica. |
| Q9 | Alta en (a), (c), (e), (g); media en (b); baja en (f) | — |

## Alternativas descartadas y riesgo si fueran las correctas

- **Q1, «cualquier zona» (mano, Cementerio, Castillo).** Contradice `08:14-15` y el ejemplo de Goetia. Riesgo alto si fuera la correcta: abriría barajados del Cementerio o de la mano rival a unas 50 cartas.
- **Q1, «excluir la fuente».** Sin apoyo textual. Riesgo bajo: autoelegirse rara vez es útil.
- **Q2, «solo activadas»** (lo implementado). Dejaría operar ETB y disparadas de Aliados débiles; efecto más débil. **Q2, «también continuas»** se confunde con perder la habilidad (`07:15-16`). Riesgo medio.
- **Q3, «Ángel = Eterno».** Ampliaría el conjunto a Eternos sin «Ángel» en el nombre. **Q3, texto épico** contradice `01:26-28`.
- **Q4, «se cumple vacuamente».** Permitiría usar Shango, Saltigue o Morgana sin Aliados en casos marginales. Riesgo bajo.
- **Q5, «sí se dispara».** Riesgo bajo: casi ninguna carta puede estar en juego al comienzo del turno 1.
- **Q6, «dos búsquedas con origen propio» o «búsqueda en la unión».** Haría el «o» equivalente a «y/o». Riesgo moderado: Remiel sería más fuerte (Aliado del Cementerio + Arma del Castillo).
- **Q7, «elegir la opción en el Paso E» u «ofrecer opciones impagables».** Contradice `07:50-53` y `07:9-10`.
- **Q9-f, «límite por nombre/jugador» para Belial.** Ver la observación. Riesgo bajo-moderado: un uso extra por turno en bucles de reentrada.

## Contrato técnico sugerido para el motor (no normativo)

- **Q1.**
  - En `destruir`/`desterrar`/`barajar`, si la declaración no trae `zona` (o `de`), el valor por defecto es `en_juego` con `a: "ambos"`.
  - Candidatas: cartas interactuables (`not jugandose`) en Defensa, Ataque, Apoyo, Reserva y Oro Pagado de los dos jugadores, incluidas las Armas portadas.
  - Se incluye la fuente salvo `excluye_fuente: true` (texto «otra»/«demás»).
  - Filtros: `no_oro` (tipo actual), `coste_max/min` con `coste_referencia` (E.COSTE0; un Oro → `None`), `controlador: oponente|propio`.
  - El objetivo se fija en el Paso A y se revalida en el E (CP-041).
  - Barajar: cada carta al Castillo de `owner`; las Armas portadas, al Castillo de su `owner`. Se barajan solo los Castillos que reciben cartas.
- **Q2.** Segunda restricción de Sariel: `prohibe: "disparar"` con el mismo filtro (`aliados_oponentes`, `fuerza_max: 1`), consultada en `puede_disparar_habilidades` al preparar o declarar la tarea. Las continuas y las palabras clave no consultan esta restricción. Un marco ya abierto no se revalida.
- **Q3.** `ARQUETIPOS["angel"] = frozenset({2, 6, 30, 50, 123, 249, 299})`, con nota del motivo de cada exclusión (#171 Arma; #112/#286 Oros sin la palabra). Filtro `arquetipo: "angel"` sobre Aliados.
- **Q4.** `solo_controlas_aliados` → `False` si el conjunto de Aliados controlados está vacío (ya implementado).
- **Q5.** Se mantiene: el turno 1 no emite `comienzo_turno`; sí `comienzo_juego` y `comienzo_vigilia`.
- **Q6.** Remiel:
  - `buscar` con `origen_unico: elegir ["castillo", "cementerio"]` y `objetos: [Aliado, Arma]`.
  - Rama Cementerio: objetivos en el Paso A, cada uno opcional en la medida de lo posible. No se ofrece si no hay ni Aliado ni Arma.
  - Rama Castillo: elección en el Paso E, se puede fallar y se baraja siempre.
  - Hay que reescribir los tests de #072 que asumen dos orígenes.
- **Q7.**
  - Activada con `opciones: [{id, coste_declarado?, programa, momento: "libre"|"respuesta"}]` y `coste_comun?`.
  - `acciones_legales` enumera `(habilidad, opcion, seleccion_coste)` solo si `validar_pago_accion` (pura) acepta `coste_comun + coste_opcion` y la opción supera el 0 %.
  - El pago es atómico en el B. El contador se comparte entre opciones. Las opciones `respuesta` solo se enumeran en `respuestas_legales`.
- **Q8.** Ficha `CP-044_coste_referencia_e_coste0/caso.md`. La emisión, si se adopta, va en el punto donde el efecto aplica el resultado del filtro, con `solo_auditoria=True`, una vez por resolución y solo si hay divergencia.
- **Q9.**
  - `limites.poner_en_juego_por_turno` se valida en `GameState.mover` y en sus rutas de efecto (por consulta pura antes de mover).
  - Asmodeus usa `poner_en_castillo` con `posicion: fondo` y `ordena: rival` (CP-013).

## Casos de prueba sugeridos (entrada → resultado esperado)

1. Semyazza: Castillo, mano y Cementerio rivales con cartas no-Oro, y un Aliado rival en juego → solo se ofrece el Aliado en juego y la propia Semyazza (y otras cartas propias en juego que no sean Oro). Un Oro en Reserva no se ofrece.
2. Hacha de Seth con un Aliado rival de coste 2, una Hacha (coste 2) portada por un Aliado propio de coste 3, y un Oro → se ofrecen el Aliado rival y el Hacha. El Aliado de coste 3 y el Oro, no.
3. Barajar un Aliado rival que porta un Arma mía → el Aliado va al Castillo del rival; el Arma, al mío. Se barajan los dos Castillos.
4. Carcosa ETB sin otras cartas no-Oro en juego → puede elegir desterrarse a sí misma. Eso dispara «cuando salga del juego» y el rival Bota 4.
5. Una carta que se está jugando (`jugandose`) en la mano rival no es candidata para #257 ni #016.
6. Sariel en juego y un Aliado rival de Fuerza impresa 2 con ETB que entra → Fuerza 1 y el ETB no se declara. Un Aliado rival de Fuerza 3 → ETB normal.
7. Aliado rival de Fuerza 2 con Indestructible bajo Sariel → sigue siendo Indestructible.
8. Aliado rival que declara una activada con Fuerza 2 y, en el Paso D, baja a 1 → la activada se resuelve.
9. #171 portada por #123 Ángel Raziel → Indestructible e Indesterrable. Portada por #072 Remiel → solo Imbloqueable.
10. Controlar #249 → el rival solo puede declarar un atacante. Controlar solo Eternos sin «Ángel» → sin restricción.
11. Morgana cuyo ETB se usa cuando Morgana ya salió del juego y no controlas Aliados → la condición falla.
12. Turno 1 del jugador inicial con una fuente fixture «Al comienzo de tu turno» → no se dispara. En su turno 3 → sí.
13. Remiel con el Cementerio con solo un Aliado y el Castillo con un Arma → rama Cementerio: sube el Aliado; no puede tomar el Arma del Castillo.
14. Remiel con el Cementerio sin Aliado ni Arma → solo se ofrece la rama Castillo; se baraja aunque falle.
15. #258 sin cartas en mano y con 1 Oro → solo se ofrece «pagar un Oro para Anular coste ≥ 2», y solo en el Paso D. Sin Oro ni mano → nada.
16. Opción impagable seleccionada a mano en `aplicar` → rechazo previo sin mutar estado, log ni RNG.
17. E.COSTE0: #206 sobre un Oro con `coste_oro='0'` en la base → no se ofrece; consultarlo no emite evento. Si se adopta la emisión, solo emite la resolución en la que el filtro excluyó o admitió una carta de forma distinta al coste impreso de la base.
18. Lilith ya puesta en juego este turno + efecto «pon en juego» otra Lilith → rechazo.
19. Asmodeus ETB con tres cartas rivales de coste ≤ 2 → elige el orden el rival. Una de ellas es mía, controlada por el rival → va al fondo de mi Castillo.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **Q6 (Remiel #072, ya marcada como completa):** ¿se adopta «una sola zona para las dos cartas»? Si se adopta, hay que reabrir la carta y sus tests.
2. **Q9-f (Belial):** ¿se mantiene ECL-011 P3 (por copia) para «Sólo puedes utilizar esta habilidad de Belial una vez por turno», o se lee como límite por jugador entre copias? Confianza baja en ambas lecturas.
3. **Q8:** ¿CP-044 con emisión restringida o con «no emitir»? Es una decisión documental del director.
