# ECL-029 — Dudas de D.TRIGMOV: jugar desde el Destierro, disparadas fuera del juego, Arakiel, escudos, «por un Aliado», Lucifer en el Cementerio
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-11-01. Interpretación de IA; no ruling oficial.
Consulta origen: DUDAS 1–7 de `Documentacion/jugabilidad/F4_oleada3_trigmov.md` (§6), más la revisión de las parciales #071, #112 y #114 (§3).

Árbol leído: `C:\Users\Zek\Desktop\Pruebas_Anonimo`, rama `jugabilidad-y-especialista-claude`.

## Pregunta
1. #004/#054 Uriel, «Puedes jugarlo de tu Destierro pagando su coste»: ¿es correcto modelarlo como activada de Vigilia que juega la propia carta, ofrecida aunque no haya Oro?
2. «Cuando sea Desterrado / Destruido / puesto en tu Cementerio» (#004, #296, #235, #112): ¿solo cuando la carta sale del juego?
3. #126 Arakiel, «Cuando sea Barajado desde tu mano, […] o Descartar una carta para jugarlo sin pagar su coste»: ¿se puede conectar?
4. ¿Botar como coste es «por daño»?
5. #089/#233: alcance de «dejas de Botar o Desterrar» y naturaleza del Destierro de la propia carta (disparada con Paso D o Escudo de Daño).
6. «Por un Aliado» y «efecto oponente»: ¿se miden por la fuente del efecto o del coste?
7. #300 Lucifer, el Caído: la rama «o en el Cementerio».
8. Revisión de las parciales #071, #112 y #114: ¿hay alguna duda de reglas real?

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- DAR: `02_zonas.md:43-49` (Destierro); `06_jugar_cartas.md:15-38` (pasos B1, B2, C, D, E y carta que se juega); `07_habilidades.md:3-18` (7.1 y Regla de Oro), `:37-44` (activada frente a disparada), `:45-65` (7.3); `08_glosario.md:10-21` (Afectar), `:34-35` (Anular), `:36-48` (Barajar), `:50-57` (Botar), `:74-81` (Cancelar; el coste alternativo «no se trata de una habilidad que pueda ser cancelada»), `:98-105` (características de origen; copias en zona privada), `:154-171` (coste alternativo y adicional), `:176-179` (reducir o encarecer = condición), `:188-198` (Daño), `:199-201` (Descartar), `:207-217` (Desterrar, Destruir), `:233-256` (Exhumar), `:340-343` (Luego), `:389-392` (Pagar), `:432-444` (Reemplazo).
- Cartas (`myl_vigilantes.sqlite`):
  - #004/#054 Uriel (Aliado 1): «Puedes jugarlo de tu Destierro pagando su coste. Sólo puedes poner en juego un Uriel por turno. Una vez por turno, Baraja y/o Destierra hasta tres cartas de los Cementerios, Roba una carta y Destierra una carta de tu mano. Cuando sea Desterrado por un Aliado, Baraja un Aliado de coste 2 o más de tu Destierro.»
  - #296 La Serpiente del Edén: «[…] Cuando sea Destruido, tu oponente Bota tres cartas.»
  - #235 Lanza Argenta (Arma): «[…] Cuando sea puesta en tu Cementerio, Baraja esta carta y hasta otras dos cartas de un Cementerio en el Castillo de su dueño.»
  - #112 Diadema Angelical (Oro): «Cuando entra en juego, Roba una carta. Puedes Barajarlo de tu mano y pagar un Oro para jugar un Aliado o Tótem reduciendo su coste en un Oro hasta un mínimo de 1 y no puede ser Anulado. Cuando sea puesto en tu Cementerio o Destierro, un Aliado pierde 3 de Fuerza por el turno.»
  - #126 Arakiel: «Una vez por turno, puedes hacer que un Aliado pierda 2 de Fuerza permanentemente. Cuando sea Barajado desde tu mano, puedes Barajar hasta tres cartas de los Cementerios, o Descartar una carta para jugarlo sin pagar su coste.»
  - #089 Abraham: «No puede perder su habilidad en ninguna Zona. […] Si Botas o Destierras del tope de tu Castillo esta carta por daño o efecto oponente, dejas de Botar o Desterrar cartas y Destiérralo.»
  - #233 Miguel Grau: «[…] Si Botas esta carta desde tu Castillo por daño, dejas de Botar cartas y Destierra este Aliado.» Misma familia: #194 Fantasma del Puente, #281 Diadema Celestial.
  - #041 Visión de Enoc: «[…] Cuando Botes esta carta por daño, puedes Barajar hasta cinco cartas de los Cementerios.»
  - #156 Yomiel: «[…] Cuando sea Barajado desde tu mano por un Aliado, puedes buscar un Talismán de coste 1 o más en tu Castillo, jugarlo pagando su coste y Barajar una carta de tu mano.»
  - #009/#027 Satanás: «Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas.»
  - #300 Lucifer, el Caído: «Exhumar. Indesterrable. […] Cuando un Oro o una carta de un Cementerio entre en juego bajo tu control, dos veces por turno, una carta en juego o en el Cementerio pierde su habilidad hasta tu próximo turno.»
  - #071 Camael, #114 Los Siete Sellos; con «cuesta un Oro adicional»: #037, #084, #087, #098, #120, #139, #170, #183, #196, #208, #228, #255, #261, #286.
- Proyecto: `F4_oleada3_trigmov.md` (§2, §3, §6, §7); `datos/programas/oleada3_trigmov.json` (#004, #089, #126, #300…); `myl/engine/state.py:77-88` (`es_escudo_dano`), `:2008-2030`, `:2103-2120`; `myl/engine/game.py:2885-2940` (`causante` en `desterrar_varias`); `myl/engine/actions.py:119-122` (`via_exhumar`); `myl/engine/movimientos.py:15-31`.
- Criterios: `02_decisiones.md` D16; ECL-005 Q13.4; ECL-011 P1–P2; ECL-012 Q1, Q6, Q7, Q9; ECL-013 Q5; ECL-014 Q2, Q5; ECL-015 Q2; ECL-016 Q1; ECL-017 Q1–Q2; ECL-018 R1–R3, P1; ECL-019 complemento (b); ECL-021 Q1; ECL-025 (#192); ECL-026 P3, P6; ECL-028 H7.

## DAR literal (citas breves)
- «Las cartas no pueden salir del Destierro a otras zonas a menos que un efecto lo especifique, ya sea nombrando específicamente al Destierro o una frase que lo englobe» (`02:45-47`).
- «Para utilizar la habilidad de una carta, esta debe estar en juego a menos que especifique lo contrario» (`07:46-47`); umbral de más del 0 % (`07:47-48`).
- «Los costes deben poder pagarse exitosamente para intentar jugar una carta o utilizar una habilidad» (`08:168-169`).
- Exhumar «corresponde a una habilidad continua que permite a las cartas jugarse desde el cementerio» (`08:240-242`); hay que respetar «todos los tiempos normales» (`08:243-244`).
- «El coste alternativo y otras condiciones de juego son sólo una forma de jugar una carta y no se trata de una habilidad que pueda ser cancelada» (`08:80-81`).
- «Una carta en una zona privada se considera cualquier copia de la misma, no se diferencian ni se puede rastrear o identificar» (`08:102-105`).
- «Si una habilidad contradice explícitamente una regla, la habilidad tiene prioridad» (`07:17-18`).
- «Si un efecto no especifica que Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego» (`08:14-15`).
- Descartar: «Poner una carta de la mano en el Cementerio de su dueño» (`08:200`). Destruir: desde zonas en juego (`08:214-216`). Desterrar: «desde cualquier zona de juego» (`08:208`).
- Anulada, la carta «es puesta en el Cementerio de su dueño» (`06:28-29`).
- «Los efectos de cartas que hacen referencia a “Botar” implican hacer daño» (`08:51-52`); Daño Directo es el de «el efecto de una carta» (`08:189-190`).
- B1 aumenta o reduce el coste; B2 suma «los costes adicionales» (`06:15-22`). «Cuando una carta Reduce su coste o hace que cueste más o menos Oros, es una Condición de Juego» (`08:177-179`). El coste adicional «fija un coste extra para la acción de jugar una carta, utilizar una habilidad u otra acción de juego, pudiendo ser este coste una cantidad adicional de Oros» (`08:160-163`). «Los costes adicionales siempre deben ser pagados» (`08:391-392`).
- «Luego»: si lo anterior no se resuelve en su totalidad, tampoco lo posterior (`08:340-343`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- **D16** (Escudos de Daño solo por daño, no por coste; #089, #194, #233, #281) y **ECL-016 Q1** (los escudos «no son disparadas: modifican el propio Botar mientras ocurre, como reemplazo», `ECL-016:32`): se respetan y resuelven la DUDA 4 y la parte de daño de la DUDA 5.
- **ECL-028 H7(b)**: Botar como coste no es hacer daño. **ECL-025** (#192): el escudo cuenta Botar por efecto, daño al Destierro y combate, no costes. Se respetan.
- **ECL-018 R1–R3, P1** (`F3_adopciones.md`, CP-059): resuelven la DUDA 6. Se respetan.
- **ECL-015 Q2**: la disparada de salida la controla el controlador previo. Se respeta.
- **ECL-026 P6** (decisión 8): #235 solo si cae en el Cementerio del controlador previo. No se reabre.
- **ECL-014 Q5** (`ECL-014:95`, caso 12): ya da por supuesto que #300 «puede silenciar en el Cementerio, lo que impide exhumar». **ECL-013 Q5**: Malleus #191 solo en juego porque su texto no nombra zona. Resuelven la DUDA 7.
- **ECL-005 Q13.4**: «no puede ser Anulado» de #112 es condición de la jugada que ordena. **ECL-026 P3**: `reduccion_coste` en `jugar` (B1). **ECL-012 Q6** y **ECL-021 Q1**: zona única elegida y objetivo en el Paso A si es pública. Cubren #071 y #112.
- **ECL-011 P2** (límite por defecto de las disparadas), **ECL-012 Q7** (modos en el Paso A), **ECL-017 Q1** (disparada nacida en un efecto se declara al terminarlo), **ECL-019 complemento (b)** (umbral del 0 % en disparadas).
- Ningún punto contradice un criterio adoptado.

## Interpretación y razonamiento

### D1 — #004 Uriel, «jugarlo de tu Destierro pagando su coste»
**(a) Literal.** El Destierro solo se abandona si un efecto lo nombra (`02:45-47`); Uriel lo nombra. El DAR describe la fórmula gemela del Cementerio («Puedes jugar este [Referencia] desde tu Cementerio pagando su coste») como Exhumar, una **habilidad continua** que permite jugar la carta, con los tiempos normales de su tipo (`08:240-251`). Una forma de jugar una carta «no se trata de una habilidad que pueda ser cancelada» (`08:80-81`). Los costes deben poder pagarse para intentar jugar (`08:168-169`).

**(b) Interpretación.** La cláusula de Uriel es la misma plantilla que Exhumar con otra zona de origen. No es Exhumar (que es del Cementerio, `08:233-234`), pero tiene su misma naturaleza: un permiso continuo que amplía las zonas desde las que se juega la carta. Modelarlo como activada cambia el resultado en cuatro puntos:
1. Una activada **puede cancelarse** (`08:74-77`); un permiso de jugar no (`08:80-81`).
2. Una activada abre su **propio Paso C y D** antes de la jugada y dispara «cuando utilices una habilidad»; la jugada ya tiene los suyos.
3. Una activada consume el **límite por defecto** de una vez por turno (ECL-011 P2); un permiso no lo tiene (la única restricción es «un Uriel por turno», ECL-012 Q9, que ya cubre toda entrada).
4. Ofrecerla **sin Oro** contradice `08:168-169` y el umbral del 0 % (`07:47-48`): no se puede declarar algo cuyo coste no se puede pagar.

Además, «pagando su coste» se lee como en Exhumar: se admiten reducciones B1 (`08:237-239`) y se excluyen los costes alternativos y el «sin pagar su coste» (`08:234-236`, por analogía; confianza media en esta exclusión, sin carta que hoy la ponga a prueba). Si se anula, va al Cementerio (`06:28-29`). Los tiempos son los normales de un Aliado (Vigilia propia, `08:243-244`).

**(c) Respuesta.** **Cambio.** Uriel debe ser una **acción de jugar con origen Destierro** (como `via_exhumar`, pero sin la regla del Talismán desterrado), no una activada. La consulta debe comportarse como jugar desde la Mano: no se ofrece si no se puede pagar. Es un cambio estructural pequeño que el director debe avisar al usuario (AGENTS.md §1.2).
**Confianza:** alta en «no ofrecer sin Oro»; media-alta en el modelo de permiso.

### D2 — Disparadas «Cuando sea X» fuera del juego (#004, #296, #235, #112)
**(a) Literal.** La habilidad de una carta funciona en juego «a menos que especifique lo contrario» (`07:46-47`); sin zona, el alcance es «solo a cartas en juego» (`08:14-15`). Las disparadas de salida usan las características que la carta tenía en su zona de origen (`08:99-101`).

**(b) Interpretación.** Hay que distinguir dos clases de verbos:
- **El verbo solo existe fuera del juego.** Entonces el propio verbo «especifica lo contrario». Descartar solo ocurre desde la Mano (`08:200`), así que Satanás #009 («Cuando sea Descartado por un Aliado», adoptado en ECL-018) funciona desde la Mano. Botar solo ocurre desde el Castillo (`08:55`), así que #041 funciona desde el Castillo. Lo mismo vale para «desde tu mano» explícito (#126, #156).
- **El verbo existe dentro y fuera del juego.** Desterrar (`08:208`) y «puesta en tu Cementerio» (Descartar, Botar, Anular, Destruir) pueden partir de cualquier zona. Sin indicación, rige el defecto: la carta tenía que estar **en juego** en su zona de origen (`07:46-47` con `08:99-101`). Por eso #004 (Desterrado), #235 y #112 se disparan solo al salir del juego.
- **#296 «Destruido»:** solo existe en juego (`08:214-216`). La duda no se plantea.

**Casos con impacto real**, si fuera correcta la lectura amplia:
- **Uriel desde la Mano o el Cementerio.** La activada de otro Uriel («Destierra hasta tres cartas de los Cementerios» y «Destierra una carta de tu mano») destierra a un Uriel con un Aliado como fuente. Con la lectura amplia, eso Barajaría un Aliado de coste 2+ en cada uso.
- **#235 Anulada.** Un Arma anulada «es puesta en el Cementerio de su dueño» (`06:28-29`), con las mismas palabras de la carta. Con la lectura amplia, Lanza Argenta se reciclaría al ser anulada o descartada.
- **#112** (un Oro, que no puede anularse, `08:35`): solo descartada o botada.

**(c) Respuesta.** **Coincide con lo implementado.** Las disparadas de #004, #235 y #112 se disparan solo al salir del juego. Formulación general para registrar: un disparador sin zona se lee desde el juego, salvo que su verbo solo pueda ocurrir fuera del juego (Descartar → Mano; Botar → Castillo) o que el texto nombre la zona.
**Confianza:** media. **Para el usuario**, por el impacto de diseño en Uriel y Lanza Argenta.

### D3 — #126 Arakiel, «Descartar una carta para jugarlo sin pagar su coste»
**(a) Literal.** Tras Barajarse, Arakiel está en el Castillo, una zona privada donde «se considera cualquier copia de la misma» y no se puede «rastrear o identificar» (`08:102-105`). La habilidad de la carta prevalece si contradice una regla (`07:17-18`). Intervenir el Castillo obliga a barajarlo (`08:37-39`). «Descartar una carta para [efecto]» es la estructura coste → efecto (ECL-021 Q2, #094).

**(b) Interpretación.** El texto ordena expresamente jugar «lo». Dejar la cláusula sin efecto hace que una rama impresa no pueda usarse nunca. Es la lectura menos probable cuando existe otra que funciona. `08:102-105` no impide el efecto, solo lo precisa: «jugarlo» es jugar **una copia de Arakiel que esté en ese Castillo**, y siempre la hay porque acaba de entrar. El jugador la localiza, la muestra para probar la legalidad (`07:6`, 7.6), la juega sin pagar su coste y baraja el Castillo. Es el mismo patrón buscar → jugar que el motor ya usa en #156 y #071, con el filtro por nombre en vez de por uid.
- El modo («Barajar hasta tres» o «Descartar para jugarlo») se elige en el Paso A (ECL-012 Q7). El Descartar es el coste de ese modo y se paga en el Paso B; no se devuelve si la jugada se anula.
- La jugada es «sin pagar su coste» (cuenta para #208 y para «jugada sin pagar su coste»). Tiene sus Pasos A–E, es anulable y la ordena el efecto, en el momento de la disparada (como #156).
- Si en el Paso E no queda ningún Arakiel en el Castillo (otro efecto intermedio lo sacó), esa parte se resuelve al 0 % y el coste queda pagado.

**(c) Respuesta.** **Cambio.** Conectar la rama como `buscar` en el Castillo propio con filtro de nombre «Arakiel», destino jugar, `sin_coste`, autorizado desde el origen y barajado posterior. El modo se elige en el Paso A y el Descartar se paga como coste del modo.
**Confianza:** media-baja (la lectura descansa en la Regla de Oro y en `08:102-105`, sin ejemplo en el DAR). **Para el usuario.**

### D4 — Botar como coste no es «por daño»
Ya resuelto: **D16** (los escudos no actúan ante un coste de Botar), **ECL-028 H7(b)** (el coste no es hacer daño), **ECL-025** (#192 no cuenta costes) y el texto literal (`08:51-52` y `08:189-190` hablan de «efectos»; `07:4-8` separa coste y efecto). Un coste de Botar sigue siendo «Botar» para un filtro neutro (`causa: botada`), pero no «por daño».
**Respuesta:** **coincide con lo implementado.** No se reabre. **Confianza:** alta.

### D5 — #089 Abraham y #233 Miguel Grau: interrupción y Destierro
**(a) Literal y criterios.** Los escudos «no son disparadas: modifican el propio Botar mientras ocurre, como reemplazo dentro de C4.c» (ECL-016 Q1, D16). Reemplazo: `08:432-444`. La propia DUDA 5 del registro dice «disparada con Paso D», pero el §7 del registro y el JSON muestran que el estado final ya es otro: #233 y la parte de daño de #089 van por `es_escudo_dano`, en línea y sin Paso D. La disparada `movida` con `interrumpe` queda solo para «Destierras del tope por efecto oponente».

**(b) Interpretación.**
1. **Alcance.** «Dejas de Botar o Desterrar cartas» detiene solo **esa** acción de Botar o Desterrar en curso, incluido el resto del daño de combate (que se asigna una vez, `08:427`). No detiene las demás partes del efecto: «Destierra tres del tope y Roba una carta» sigue con el Robar. **Excepción:** si lo siguiente va tras un «Luego», no se aplica, porque lo anterior no se resolvió en su totalidad (`08:340-343`). Coincide con lo implementado.
2. **Naturaleza.** La tercera cláusula de Abraham es **una sola habilidad** con dos ramas (daño / efecto oponente). Tiene que actuar mientras ocurre el movimiento: una disparada se declararía al terminar el efecto (ECL-017 Q1) y ya no podría detener nada. Su naturaleza, por tanto, es la del Escudo (D16, ECL-016 Q1): reemplazo en línea, sin declaración, sin Paso D y sin límite por turno. En la rama «Desterrar», la carta ya está en el Destierro, así que «Destiérralo» no añade nada. La disparada actual (`desterrar carta: fuente, zonas: cementerio`) no hace nada, pero puede abrir un Paso D ficticio, dejar rastro en el log y consumir el límite por defecto. Su única función real (detener) ya la hace el callback en línea.
3. **«por daño o efecto oponente».** El adjetivo en singular concuerda con el sustantivo más próximo («efecto»). La familia de escudos (#194, #233, #281) dice «por daño» sin restricción. Por eso «daño» se lee de cualquier origen (también tu propio Satanás o la Daga del Bandido #170) y solo el **efecto** no dañino ha de ser oponente. Coincide con `es_escudo_dano`.
4. **Daño enviado al Destierro** (`08:193-196`). Abraham lo cubre de forma literal («Destierras… por daño»). En #233/#194/#281 («Botas») el daño desviado al Destierro no es, en rigor, Botar, y los reemplazos no se acumulan (`08:436-441`). Sin carta conectada que desvíe daño al Destierro sobre un Castillo con escudo, se recomienda mantener lo implementado: el escudo corta también ese daño. Es un caso límite y se anota.

**(c) Respuesta.** **Coincide** en alcance y en la rama de daño. **Cambio menor:** la rama «Desterrar del tope por efecto oponente» de #089 debe actuar como el escudo, solo con la interrupción en línea. Hay que retirar la disparada `movida` que destierra la fuente, o garantizar que no abre Paso D ni consume límite. Se corrige la redacción de la DUDA 5 en el registro.
**Confianza:** media-alta en la naturaleza (D16/ECL-016); media en la lectura de «oponente»; baja en el subcaso 4, sin impacto actual.

### D6 — «Por un Aliado» y «efecto oponente»
Ya resuelto por **ECL-018** (adoptado, CP-059):
- **R1:** «por un Aliado» (#004, #156) cubre el coste y el efecto de una habilidad de una carta de tipo Aliado (tipo en ese momento), y el coste impreso al jugarla. P1: un coste adicional impuesto por otra carta tiene como fuente al Aliado.
- **R2:** «por efecto oponente» (#089) cubre **solo el efecto** (Paso E), nunca un coste.
- **R3:** las acciones de regla no tienen fuente.

«Oponente» se mide por el **controlador del efecto**, es decir, quien utilizó la habilidad o jugó el Talismán (`08:133-134`), fijado al usarla (como ECL-015 Q2 para la salida). El motor usa `fuente.jugador_de_juego` (`game.py:2885`). Coincide en los casos normales. Solo difiere si la fuente cambia de controlador entre el uso y la resolución, o si es una carta fuera del juego (un Talismán que se resuelve): en esos casos conviene tomar el controlador del marco.
**Respuesta:** **coincide**, con la precisión de usar el controlador del efecto y con una prueba defensiva de que un coste no dispara #089. **Confianza:** alta (aplicación de criterios adoptados).

### D7 — #300 Lucifer, «una carta en juego o en el Cementerio»
**(a) Literal.** El texto nombra la zona, así que el defecto de `08:14-15` no aplica. Perder la habilidad alcanza toda la caja de texto (`07:15-17`). #089 («No puede perder su habilidad en ninguna Zona») confirma que el silencio fuera del juego existe en el catálogo.

**(b) Interpretación.** La rama del Cementerio es texto literal; no hay duda reglamentaria, solo un hueco técnico (D.CONTCEM). ECL-014 (adoptado) ya da por supuesto este silencio (`ECL-014:95`, caso 12). ECL-013 Q5 (Malleus solo en juego) no se opone: Malleus no nombra zona.
- **«el Cementerio»**, sin posesivo: cualquier Cementerio, propio o rival (como «un Cementerio» en ECL-011 P1 y ECL-021 Q4).
- **Objetivo.** Es una zona pública, así que es objetivo y se elige en el Paso A (`08:67-69`, ECL-013 U1, ECL-021 Q1).
- **Duración.** Dura hasta tu próximo turno mientras la carta siga en ese Cementerio. Si sale, es una copia nueva (`08:102-104`) y el silencio termina.
- **Efectos:**
  - no puede exhumarse (CP-054);
  - pierde las activadas desde el Cementerio (#194) y las disparadas desde el Cementerio (#265);
  - pierde las continuas «si está en tu Cementerio» (#062, #140, #169).
- #089 en el Cementerio es inmune.

**(c) Respuesta.** **Cambio** (completar): añadir los Cementerios de ambos jugadores a las zonas del objetivo de `entrada:lucifer_silencia`, con silencio fuera del juego. #300 sigue parcial hasta que exista.
**Confianza:** alta en que la rama existe; media en «cualquier Cementerio».

### P8 — Parciales #071, #112, #114
- **#071 Camael.** Sin duda reglamentaria nueva. Una sola búsqueda en la zona elegida (ECL-012 Q6, ECL-011 P5): en el Castillo se elige en el Paso E y puede fallar; en el Cementerio es objetivo del Paso A (ECL-021 Q1). La reducción es B1 con mínimo 0 y no es «sin pagar su coste» (ECL-026 P3). Jugar desde el Cementerio no es Exhumar (CP-067). La jugada es anulable. El Arma necesita portador válido (`08:400-405`). La jugada del Arma del ETB **sí** dispara la `jugada` de la propia Camael, que ya está en juego. Residuo solo técnico.
- **#112 Diadema Angelical.** Sin duda nueva:
  - la activada funciona desde la Mano porque la nombra (`07:46-47`);
  - sus costes (Barajarla y pagar un Oro) se pagan en el Paso B;
  - el Aliado o Tótem se elige de la Mano en el Paso E (ECL-021 Q1, ECL-007 Q1);
  - la reducción es B1 con mínimo 1;
  - «no puede ser Anulado» es condición de la jugada que ordena (ECL-005 Q13.4).

  Residuo solo técnico.
- **#114 Los Siete Sellos.** Hay una duda real de alcance:
  - **Qué se exime:** solo los **costes adicionales** (B2, `06:19-22`; `08:160-163`), es decir, todo coste extra que otra carta fija para la acción. Incluye «cuesta un Oro adicional» (#120, #139, #170, #208, #228, #261, #084, #098) y los recargos por afectar (#037, #183, #196, #255, #286) que surjan **mientras** juegas un Sello o utilizas su habilidad, desde el Paso A hasta el E (también los que se pagan en el E, `08:165-167`).
  - **Qué no se exime:**
    - el coste impreso de la carta;
    - los costes propios de la habilidad del Sello (p. ej. el «pagar un Oro y Descartarlo» de #106);
    - los aumentos B1, que son condición de juego y no coste adicional (`08:177-179`).
  - **Quién:** solo el controlador de #114 («no pagas») y solo para cartas Sello (arquetipo `sello`). La Regla de Oro (`07:17-18`) vence a `08:391-392`.

  **Cambio** (completar con un mecanismo de exención en B2). Confianza media.

## Respuesta

| # | Punto | Recomendación | Cambio | Confianza | Usuario |
|---|---|---|---|---|---|
| 1 | #004 Uriel jugar desde el Destierro | Permiso de jugar con origen Destierro (análogo a Exhumar): no cancelable, sin Paso D propio ni límite, **no se ofrece sin poder pagar**, tiempos de Aliado, B1 sí, costes alternativos no | **Sí** (estructural pequeño; avisar) | Alta (sin Oro) / media-alta (modelo) | No |
| 2 | Disparadas sin zona (#004, #235, #112, #296) | Solo desde el juego, salvo que el verbo solo exista fuera (Descartar, Botar) o el texto nombre la zona | No (coincide) | Media | **Sí** (Uriel desde Mano/Cementerio; Lanza anulada) |
| 3 | #126 Arakiel «jugarlo» | Jugar una copia de Arakiel del Castillo propio (`08:102-105` + Regla de Oro): buscar por nombre → jugar sin coste → barajar; modo en el Paso A, Descartar como coste | **Sí** (conectar) | Media-baja | **Sí** |
| 4 | Botar como coste ≠ «por daño» | Ya resuelto (D16, ECL-028 H7b, ECL-025) | No | Alta | No |
| 5 | #089/#233 interrupción | Alcance: solo ese Botar/Desterrar (y «Luego» posterior no se aplica). Toda la cláusula es Escudo en línea; la rama Desterrar por efecto oponente no debe ser disparada con Paso D. «Oponente» califica solo a «efecto» | Menor (#089, rama Desterrar) | Media-alta / media | No |
| 6 | «Por un Aliado» / «efecto oponente» | Ya resuelto (ECL-018 R1–R3, P1); «oponente» = controlador del efecto (`08:133-134`) | No (precisión y prueba defensiva) | Alta | No |
| 7 | #300 rama Cementerio | Texto literal: cualquier Cementerio, objetivo en el Paso A, dura mientras siga allí | **Sí** (completar) | Alta / media | No |
| 8a | #071 | Sin duda nueva (ECL-012 Q6, ECL-021 Q1, ECL-026 P3, CP-067) | Técnico | Alta | No |
| 8b | #112 | Sin duda nueva (ECL-005 Q13.4, ECL-021 Q1) | Técnico | Alta | No |
| 8c | #114 | Exime solo costes adicionales B2 de otras cartas mientras juegas o usas un Sello; no el coste impreso, ni los costes propios, ni B1 | **Sí** (completar) | Media | No |

CP: D1 → **CP nuevo** (permiso de jugar desde una zona nombrada); D2 → **CP nuevo** (zona por defecto de las disparadas «Cuando sea X»), si el usuario confirma; D3 → **CP nuevo** si se adopta; D5 → revisión de D16 o CP nuevo de una línea; D7 y 8c → se canonizan al implementarse si fijan una elección (cualquier Cementerio; alcance B2).

## Confianza: media en conjunto
Alta en D4, D6, D7 (existencia) y en «no ofrecer sin Oro» (D1); media en D2, D5(3) y 8c; media-baja en D3; baja en el subcaso D5(4).

## Alternativas descartadas y riesgo si fueran las correctas
- **D1, activada:** se podría cancelar la jugada de Uriel y abriría un Paso D adicional. Si fuera la correcta, el riesgo es bajo, pero ofrecerla sin Oro sigue siendo incorrecto en cualquier lectura.
- **D2, lectura amplia (cualquier zona):** Uriel se reciclaría con su propia activada; Lanza Argenta al ser anulada o descartada; Diadema al descartarse. Si fuera la correcta, faltan disparos en partidas con esas cartas.
- **D3, no conectar:** deja muerta una rama impresa. Si fuera la correcta, conectarla da a Arakiel una ventaja no prevista: una jugada gratuita por un Descarte.
- **D5, disparada con Paso D:** no puede detener nada a tiempo (ECL-017 Q1). Si fuera la correcta, solo cambia una ventana de respuesta sin efecto real.
- **D5(3), «(daño o efecto) oponente»:** el escudo de Abraham no actuaría ante tu propio Botar (Satanás, Daga). Si fuera la correcta, el impacto es bajo.
- **D7, solo el Cementerio de Lucifer:** reduce opciones. Si fuera la correcta, el riesgo es bajo.
- **8c, eximir también B1 o los costes propios:** contradice `08:177-179` y la palabra «adicionales».

## Contrato técnico sugerido para el motor (no normativo)
1. **Uriel:** retirar `activada:uriel_jugarlo_del_destierro`. Generalizar `via_exhumar` a un campo de origen (`via_zona: "destierro"`) declarado por la carta (`jugable_desde: ["destierro"]`), con la misma consulta y el mismo pago que una jugada desde la Mano. Mantener `poner_en_juego_por_turno`.
2. **Arakiel:** segunda opción de la disparada `movida`. Coste `descartar n=1 zona=mano`; programa `buscar origen=castillo_propio, filtro=nombre("Arakiel"), destino=jugar, sin_coste=true, autorizar_jugar_desde_origen=true` (el barajado posterior lo hace `buscar`); modos con `modos_declaracion`.
3. **#089:** quitar la disparada `movida:abraham_botado_o_desterrado_del_tope`. Implementar la rama «Desterrar del tope por efecto oponente» solo como interrupción en línea dentro de `desterrar_varias` (el callback actual), con el log `escudo_dano` o `desterrar_interrumpido` y sin Paso D. Medir «oponente» por el controlador del efecto (marco), no por `fuente.jugador_de_juego`.
4. **#300:** añadir `cementerio` (de cualquier jugador) a `zonas` del objetivo; silencio fuera del juego con duración «hasta tu próximo turno» que se purga al cambiar de zona.
5. **#114:** en el plan de pago B2, si el jugador controla #114 con habilidad y la acción es jugar o usar la habilidad de una carta Sello, omitir los costes adicionales de otras cartas (también los diferidos al Paso E). La consulta y el pago deben compartir la exención (AGENTS.md §2.1).
6. Registrar D2 y D5 como regla general en la documentación de `movimientos.py`.

## Casos de prueba sugeridos (entrada → resultado esperado)
1. Uriel en el Destierro, 0 Oros → no hay acción de jugarlo. Con 1 Oro en la Vigilia propia → acción de jugar con origen Destierro; el rival no puede «cancelar» esa jugada (sí anularla), y si la anula Uriel va al Cementerio.
2. Uriel en el Destierro durante la Guerra de Talismanes → no se ofrece.
3. Dos Uriel, uno en juego y otro en la Mano; el primero usa su activada y destierra al segundo desde la Mano → no se dispara «Desterrado por un Aliado» (default D2).
4. Lanza Argenta anulada → va al Cementerio, sin disparo. Lanza destruida en juego → dispara (con ECL-026 P6).
5. Arakiel Barajado desde la Mano; se elige el modo 2 en el Paso A, se Descarta en el Paso B → en el Paso E se juega un Arakiel del Castillo sin pagar su coste; el Castillo se baraja; con #208 en juego, cuesta 1 Oro adicional.
6. Arakiel con el modo 2 cuando otro efecto sacó todos los Arakiel del Castillo antes del Paso E → resuelve al 0 % y el Descarte queda pagado.
7. Belial / Azazel (Botar como coste) con Abraham o Miguel Grau en el tope → el coste se cobra completo y la carta va al Cementerio (D16).
8. Rival: «Destierra tres cartas del tope del Castillo oponente y Roba una carta», con Abraham en la posición 2 → se destierran 2 (Abraham incluido), se Roba; ninguna disparada ni Paso D de Abraham.
9. Ídem con «…, Luego Roba una carta» → no se Roba.
10. Tu propio Satanás «cada jugador Bota tres» con Abraham en tu tope → escudo: se detiene tu Botar y Abraham va al Destierro.
11. Lucifer: entra un Oro bajo tu control → se puede elegir un Aliado con Exhumar del Cementerio rival; ese Aliado no puede exhumarse hasta tu próximo turno; si sale del Cementerio y vuelve, ya no está silenciado.
12. Lucifer elige #089 en un Cementerio → no pierde la habilidad.
13. #114 en juego; #120 Raguel recarga los Talismanes; juegas un Sello por segunda vez en el turno → no pagas el Oro adicional. Juegas un Talismán no Sello → lo pagas. #106 en modo «pagar un Oro y Descartarlo» → ese Oro sí se paga.
14. Camael entra, busca un Arma de coste 1 en el Cementerio y la juega por 0 → se dispara su `jugada` (el rival Descarta y Baraja).
15. Pureza: `acciones_legales` con Uriel en el Destierro y #114 en juego → sin cambios en estado, log ni RNG.

## Preguntas que solo el usuario puede decidir (si las hay)
1. **D2 (para el usuario).** ¿Las disparadas «Cuando sea Desterrado / puesto en tu Cementerio» sin zona se leen solo desde el juego (recomendado; #004 no se dispara si Uriel es desterrado desde la Mano o el Cementerio, y #235 no se dispara al ser anulada o descartada) o desde cualquier zona?
2. **D3 (para el usuario).** ¿Se conecta la rama de #126 Arakiel como «jugar una copia de Arakiel de tu Castillo» (recomendado) o queda sin conectar?
