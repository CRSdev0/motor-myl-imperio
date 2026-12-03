# ECL-013 — Silenciar: momento del objetivo, anti-bucle, «entra sin habilidad» y revisión de CP-047 a CP-050
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-08. Interpretación de IA; no ruling oficial.
Consulta origen: dudas 1–4 de `Documentacion/jugabilidad/F3_etapa_1_2.md` (rama `worktree-agent-ade844f0e194930ed`) y revisión de las fichas CP-047, CP-048, CP-049 y CP-050.

## Pregunta

1. **Momento de elegir el objetivo del silencio.** D13.1 pide elegirlo en el Paso A, pero las activadas del motor no tienen Paso A de objetivos y #212 Tetramorfo elige al resolver, igual que Semyazza. ¿Es correcto elegir al resolver en las activadas? ¿Cambia algo para los Talismanes (#138)?
2. **Anti-bucle (DAR 7.7).** El motor ordena por `identidad_copia`, que se renueva en cualquier movimiento dentro del juego. ¿Qué cuenta como «la última carta que entre en juego»?
3. **#193 «entra sin habilidad».** ¿Sin caducidad? ¿Se aplica solo a la próxima entrada o a todas?
4. **CP-048.** ¿«No puede perder su habilidad» prevalece sobre «pierde su habilidad»?
5. Revisión del resto de CP-047 a CP-050 frente a ECL-008 y al DAR.

## Fuentes consultadas (archivo:líneas; texto de carta con número)

DAR local:
- `docs/dar/secciones/07_habilidades.md:3-18` (7.1), `:30-36` (7.2), `:45-65` (7.3, pasos A–E), `:66-77` (7.4), `:78-88` (7.5), `:104-128` (7.7).
- `docs/dar/secciones/06_jugar_cartas.md:9-12` (Paso A de jugar una carta).
- `docs/dar/secciones/05_fases.md:18-21` (Agrupación, paso 1), `:111-124` (Fase Final, pasos a–f).
- `docs/dar/secciones/02_zonas.md:12-21` (zonas dentro y fuera del juego).
- `docs/dar/secciones/08_glosario.md:10-21` (Afectar y alcance por defecto), `:85-105` (Copia), `:106-114` (Condición), `:290-295` (las cartas elegidas se eligen en el Paso A), `:377-386` (Objetivo; «Nombrar una carta no hace objetivo»), `:467-469` (Restricción).

Texto impreso (`myl_vigilantes.sqlite`, tabla `cartas`):
- #212 Tetramorfo (Oro): «Una vez en tu turno, puedes Desterrar una carta de tu Cementerio para que una carta que no sea Oro y todas sus copias pierdan su habilidad hasta la Fase Final.»
- #138 Intervención Divina (Talismán): «Elige un efecto: - Una carta de coste 2 o menos pierde su habilidad por el turno. […]»
- #193 Expulsar del Edén (Talismán): «Baraja una carta oponente de coste 2 o menos. El próximo Aliado o Tótem que entre en juego bajo el control de tu oponente, entra en juego sin habilidad hasta el comienzo de su próximo turno.»
- #260 Supremacía Kaiju (contraste): «El próximo Oro que ponga en juego tu oponente entra sin habilidad por el turno.»
- #134 Azrael, #191 Malleus Maleficarum, #234 Alicia en Wonderland y #202 Xanadú (textos citados en ECL-008:24-30).
- #046 Libro de Revelaciones (citado en ECL-008:43).

Implementación revisada (rama `worktree-agent-ade844f0e194930ed`, en solo lectura):
- `myl/engine/continuas.py:1141-1450` (silencio derivado, `_orden_entrada` por `identidad_copia`, `_paso_continuo`, `protegida`, `silenciada`).
- `myl/engine/efectos.py:11661-11840` (`_silenciar_cartas`, `perder_habilidad`, `entrada_sin_habilidad`).
- `myl/engine/state.py:292-337` (`registrar_entrada_sin_habilidad`, `_aplicar_entradas_sin_habilidad`), `:259-272` (expiración), `:850-877` (`mover`).
- `myl/engine/game.py:2219-2232` (`_fase_final`), `:1470-1494` (pasos de la Fase Final).
- `datos/programas/F3_silenciar.json` (#212, #202 y #234 en `extensiones`; #134, #191, #193 y #063 en `cartas`).

Comprobaciones ejecutadas en solo lectura sobre la rama (scripts en el directorio temporal; no se escribió nada en el repositorio):
- Ejemplo de DAR 7.7 (`tests/test_silenciar.py:_bucle`). Antes: A silenciada, O no silenciada y C no silenciada (correcto). **Tras mover A de Defensa a Ataque: A no silenciada, O silenciada** (el resultado se invierte).
- #191 Malleus en la Reserva nombra un Aliado. **La copia de ese Aliado en la Mano del rival da `silenciada == True`.**

## DAR literal (citas breves)

- 7.3 A (`07:50-51`): al utilizar una habilidad se debe declarar su uso y «seleccionar los objetivos en caso de ser necesarios».
- Glosario (`08:294-295`): «En general las cartas elegidas […] se eligen en el paso A donde se hacen objetivo».
- Objetivo (`08:381-382`): los elementos que puedes elegir son «Objetivos de esa carta o habilidad»; «Nombrar una carta no hace objetivo».
- 7.3 (`07:65`): las habilidades «se consideran siendo utilizadas desde el paso A hasta el E».
- Condición (`08:109-111`): las condiciones se cumplen en el Paso A y permanecen hasta el E «incluso si la carta pierde su habilidad en el proceso».
- 7.4 (`07:68-70`): las disparadas se declaran «sólo si el estado de juego es el correcto para su posterior utilización».
- 7.4 (`07:72-75`): cuando hay continuas que se contradicen, prioridad para el negativo: entre ganar y perder una habilidad, perderla; entre «realizar una acción y una restricción sobre esa acción el negativo es la restricción».
- 7.5 (`07:79-81`): «Los efectos que no indiquen duración […] tienen duración indefinida».
- 7.7 (`07:107-113`): «la última carta que entre en juego y participe de esa interacción» no provoca cambio con la habilidad que genera el bucle «mientras las otras cartas del loop estén en juego». Cuando otra de ellas «salga[n] del juego», la habilidad ignorada vuelve a funcionar.
- Copia (`08:99-102`): «Cuando una carta entra o sale del juego» se miran las características de origen. «Al cambiar de zona se considera una copia distinta» a efectos de volver a usar una habilidad.
- Afectar (`08:14-15`): si un efecto no especifica zonas, «su alcance aplica solo a cartas en juego».
- Fase Final (`05:118-119`): el paso c «se considera el término del turno» y en él concluyen los efectos «hasta la Fase Final» y «Este turno». Va **antes** de d (robar) y de e–f (límite de mano y descarte).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **ECL-008 (adoptado, F3_adopciones):** se respeta y es el marco de todo el dictamen. En particular:
  - premisa A1: los efectos con duración sobreviven a los movimientos dentro del juego;
  - A2 (`ECL-008:88`): moverse dentro del juego no es entrar ni salir del juego (adoptado implícitamente en D4);
  - D1: una habilidad ya declarada termina de resolverse.
- **ECL-006 Q6 y F1_adopciones Q6:** el objetivo se fija en el Paso A y se revalida en el E. Un movimiento dentro del juego invalida el objetivo porque renueva `identidad_copia` (P1: «ECL-006 no cambia»). Se respeta.
- **ECL-006 §18 (`ECL-006:83`):** 7.3 se aplica a toda habilidad, activada o disparada. Se respeta.
- **ECL-007 Q1 y Q2:** los objetivos en zonas públicas se eligen en el Paso A; las cartas inmunes se pueden elegir; el umbral de más del 0 % se comprueba antes del pago. Se respeta.
- **ECL-012 Q1, contrato (`ECL-012:106` y `:271`):** en #016/#031 Semyazza, «el objetivo se fija en el Paso A y se revalida en el E». **El motor no lo cumple en las activadas** (ver la pregunta 1). No es un criterio nuevo: es una brecha de implementación frente a un criterio ya adoptado.
- **ECL-012 Q2 y F4_adopciones Q2 (Sariel):** la restricción se consulta «al preparar o declarar la tarea» y un marco ya abierto no se revalida. Es relevante para CP-047.4.
- **D3 (`02_decisiones.md`):** sin cambios. Este dictamen no toca el contador de «una vez por turno».
- **DICTAMEN_02 D13.1–D13.5:** antecedente. D13.1 (objetivo en el Paso A) coincide con el DAR literal.

## Interpretación y razonamiento

### 1. Momento de elegir el objetivo

- «Una carta que no sea Oro» (#212) y «Una carta de coste 2 o menos» (#138) son objetivos: el jugador elige qué carta afectar (`08:381-382`). El DAR los sitúa en el Paso A, tanto al jugar una carta (`06:10-11`) como al usar una habilidad (`07:50-51`), y lo repite con carácter general (`08:294-295`). No distingue entre activadas, disparadas y Talismanes (ECL-006 §18).
- No es una diferencia neutra. Elegir al resolver tiene tres consecuencias observables:
  - En el Paso D el rival no sabe a qué carta va el silencio, y no puede responder protegiéndola, moviéndola o cancelando sabiendo lo que hay en juego.
  - Si el objetivo cambia de zona o deja de cumplir el filtro entre A y E, con el Paso A esa parte falla (F1 Q6). Al resolver, en cambio, el que activa simplemente elige otra carta. Esto le da una ventaja que el DAR no concede.
  - El umbral de más del 0 % se comprueba con la configuración concreta antes del pago (ECL-007 Q2). Al resolver solo se puede comprobar en abstracto («hay alguna candidata»).
- Las únicas excepciones que reconocen el DAR o los criterios son tres: zonas privadas (ECL-007 Q1), lo que va tras «Luego» (`08:344-346`) y las elecciones que la propia carta sitúa en la resolución tras hacer pública una zona (ECL-007; Semyazza, «muestra su mano. Baraja una carta de ahí»). Tetramorfo no encaja en ninguna. Tampoco la parte de Semyazza «Barajar una carta que no sea Oro», que ECL-012 ya fijó en el Paso A.
- **Talismanes (#138):** el motor ya tiene `objetivos_declaracion` en el Paso A. Es lo correcto y no cambia nada. Además, el modo se elige en el Paso A (`06:12`, en coherencia con CP-046). Se revalida en el E (CP-041 / F1 Q6): la carta sigue en juego, conserva la identidad y sigue teniendo coste 2 o menos con E.COSTE0 (un Oro nunca coincide).
- **Disparadas (#134 Azrael):** el problema es el mismo. «Un Aliado oponente» es un objetivo de su ETB y, según ECL-006, cada disparada recorre su propio A–E con Paso D. Hoy también se elige al resolver.

### 2. Qué es «la última carta que entre en juego» (DAR 7.7)

- «Entrar en juego» es pasar de una zona fuera del juego a una dentro (`02_zonas`; Copia `08:99-100`, «entra o sale del juego»). ECL-008 A2, adoptado en D4 («no es entrar ni salir del juego»), ya descartó que los movimientos internos lo sean. La «copia distinta» de `08:101-102` sirve para el reinicio de usos, no para definir la entrada en juego.
- 7.7 dice expresamente qué deshace la decisión: que otra carta del bucle **salga del juego** (`07:111-113`). Si cuenta cualquier movimiento, basta con declarar atacante a una carta del bucle, pagar o agrupar el Oro, o recolocarla por conversión para invertir quién queda ignorado sin que nadie salga del juego. La comprobación ejecutada lo confirma: al mover el Aliado de coste 1 a la Línea de Ataque, el Oro pasa a estar silenciado y el Aliado de coste 1 recupera la habilidad. Esto contradice 7.7 y A2.
- Solo cuenta la **entrada en juego**. Hace falta un ordinal de entrada propio que se asigne al entrar en juego desde fuera y que no cambie con `mover` interno, `agrupar`, el pago de Oro ni la conversión. `identidad_copia` no sirve porque sigue la regla de Copia (P1 la mantiene así para D3 y ECL-006).
- **Entradas simultáneas** (dos cartas puestas en juego por el mismo efecto): el DAR no lo resuelve. Propongo como default técnico el orden en que el motor las coloca, a falta de algo mejor. Confianza baja; caso raro.

### 3. #193 «entra en juego sin habilidad»

- **Duración de la espera:** el texto no la fija, así que por 7.5 (`07:79-81`) es indefinida. Que el motor no la haga caducar es correcto. Contraste: #260 sí dice «por el turno» para el silencio, pero tampoco pone plazo a la espera de «el próximo Oro».
- **Alcance:** «El próximo Aliado o Tótem» es singular. Solo afecta a la primera carta de esos tipos que entre en juego bajo el control del oponente, por cualquier vía (jugada, puesta en juego desde el Cementerio, etc.). Después el efecto se agota. Es correcto.
- **Duración del silencio:** «hasta el comienzo de su próximo turno» concluye en el paso 1 de la Agrupación de ese jugador (`05:20-21`). «Su» designa al controlador de la carta que entra, que es el oponente de quien jugó #193. Es correcto.
- **Matices que el motor no cubre** (interpretación):
  - (a) **Dos #193 pendientes:** cada uno espera a «el próximo» Aliado o Tótem, y los dos designan a la **misma** carta. La primera entrada debe consumir ambos. Hoy el motor consume uno por entrada, y la segunda carta que entra también queda silenciada. Confianza media.
  - (b) **Tipo:** debe contar el tipo con el que la carta entra en juego, no el impreso. Una carta puesta «como un Aliado» (#063, #067) es un Aliado que entra. Hoy se mira el tipo impreso (`state.py:319`). Afecta poco mientras #063 siga parcial. Confianza media.
  - (c) **Inmunidad:** si la carta que entra no puede ser afectada, el silencio falla para ella, pero el efecto se agota igual porque esa carta *era* «la próxima». Hoy `_aplicar_entradas_sin_habilidad` no consulta `puede_ser_afectado`. Confianza media.
  - (d) **Convertir** algo en Aliado o Tótem no es entrar en juego (ECL-008 D4) y no consume el efecto. El motor ya lo hace bien.

### 4. CP-048: «no puede perder su habilidad»

- El literal de 7.4 (`07:72-75`) trata de continuas que se contradicen. Aporta dos ejemplos de negativo: perder frente a ganar, y la restricción frente a la acción. «Pierde su habilidad» frente a «no puede perder su habilidad» no es ganar frente a perder: es una **acción** (quitar la habilidad) frente a una **restricción sobre esa acción** (`08:467-469`). El segundo ejemplo de 7.4 resuelve directamente a favor de la restricción. Para las continuas (Xanadú, Malleus) lo confirmo con confianza **media-alta**: es aplicar un ejemplo literal del DAR, no una inferencia.
- Frente a efectos de instancia con duración (Tetramorfo, #138, Azrael, Sibila #181, Alicia), 7.4 no aplica de forma literal porque no son continuas. Llego al mismo resultado por el sentido propio de «no puede»: si cediera ante cualquier efecto, el texto de #046 no haría nada (Regla de Oro, `07:16-18`). Confianza media.
- La regla de CP-048 de no dejar un efecto latente es coherente para los efectos **instantáneos**: el silencio se aplica al resolver y en ese momento no fue posible. No vale para los efectos **por nombre o continuos** (Alicia, Malleus, Xanadú), que se evalúan de forma continua: si #046 deja la Reserva, pierde la protección y le alcanzan. El motor ya los recalcula. Conviene que la ficha CP-048 lo diga expresamente.

### 5. Revisión de CP-047 a CP-050

- **CP-047.4: «una habilidad ya capturada […] termina de resolverse».** Va más allá de ECL-008 D1, que solo protegía la habilidad **declarada** (abierta en el Paso A, `ECL-008:98` y `:153`). Una disparada capturada cuyo Paso A aún no ha empezado (por ejemplo, la segunda de un bloque APNAP) no está «siendo utilizada» (`07:65`). Por 7.1 su fuente ya no tiene esa caja de texto, y por 7.4 solo se declaran disparadas si el estado de juego permite usarlas (`07:69-70`). El criterio adoptado para Sariel aplica la misma lógica: se consulta al preparar o declarar la tarea y no se revalida un marco ya abierto. Recomiendo comprobar el silencio en el Paso A de cada tarea. **Discrepancia con ECL-008; confianza media.**
- **CP-047.3: expiración «hasta la Fase Final» y «por el turno».** El motor la hace en `_fase_final()`, tras robar (d) y tras el límite de mano (e–f). El DAR la sitúa en el paso c, antes de ambos (`05:118-119`). Una carta silenciada por Tetramorfo o #138 con una disparada de robo o de descarte seguiría silenciada en d–f. El mismo punto se usa para el Oro virtual, así que el ajuste es transversal. **Contradicción con el DAR de impacto bajo; confianza alta en el literal.**
- **CP-047.2 y .5:** coherentes con D13.2, con `08:14-15` y con ECL-007 Q2.
- **CP-049.1–3:** coherentes con 7.5, con la Regla de Oro y con ECL-008 §E. «Observadores de su entrada que dependan de su caja» debe entenderse solo como las habilidades de la propia carta. Las disparadas de **otras** cartas («cuando un Aliado entre en juego») siguen disparándose. Faltan los matices 3(a)–(c).
- **CP-050.1 (Alicia):** correcto. Alcance en todas las Zonas por texto expreso; efecto de ETB con duración. Puede nombrarse a sí misma, porque el texto no dice «otra» (misma lectura que ECL-012 sobre la fuente). Consecuencia que conviene probar: un Talismán de la Mano con ese nombre no tiene efecto y no puede jugarse, por el umbral de más del 0 %; un Aliado de la Mano con ese nombre se juega y entra sin habilidad.
- **CP-050.2 (Malleus): contradicción con el DAR.** «Las cartas nombradas con este Oro pierden su habilidad» no especifica zonas, así que alcanza solo a las cartas **en juego** (`08:14-15`). El contraste que la propia CP-050 usa con «en todas las Zonas» de Alicia lo confirma. El motor (`continuas.py:1247-1250`) suma el nombre de Malleus al conjunto de **nombres**, que también silencia fuera del juego (`silenciada`, `continuas.py:1447-1449`). Comprobado: la copia en la Mano queda silenciada. **Hay que corregir el motor; confianza alta.**
- **CP-050.3:** correcto (`08:382`, nombrar no hace objetivo; la exclusión de Malleus es literal).
- **Duda 5 del registro (límite de copias por definición):** fuera de lo preguntado. «Solo puedes controlar una copia» es habilidad de la caja y, por 7.1, una carta silenciada no la tendría. Queda como pendiente; no lo dictamino.

## Respuesta

1. **Objetivo:** en activadas y disparadas, igual que en los Talismanes, se elige **en el Paso A** y se revalida en el E. Elegir al resolver en #212 (y en Azrael #134) contradice `07:50-51`, `08:294-295` y el contrato ya adoptado en ECL-012 Q1. **El motor debe cambiar**: un Paso A de objetivos para activadas y disparadas, reutilizando la maquinaria de `objetivos_declaracion`. Para #138 no cambia nada: Paso A con `ref`, ya correcto.
2. **Anti-bucle:** «última en entrar en juego» es la **última entrada en juego desde fuera del juego**, no cualquier movimiento. Hoy, declarar atacante o agrupar invierte el resultado. **El motor debe cambiar**: un ordinal de entrada propio en lugar de `identidad_copia`.
3. **#193:** que no caduque es correcto (7.5). Se aplica solo a la **próxima** entrada que cumpla, una sola carta. **Ajustes:** dos #193 pendientes se consumen con la misma carta; cuenta el tipo con el que la carta entra; si es inmune, el efecto se agota sin silenciarla.
4. **CP-048: confirmado.** Para las continuas, por el ejemplo literal «restricción frente a acción» de 7.4 (media-alta). Para los efectos de instancia, por el sentido de «no puede» (media). Matiz: sin efecto latente solo en los efectos instantáneos; los efectos por nombre o continuos se reevalúan.
5. **Contradicciones:**
   - (a) Malleus silencia fuera del juego: hay que corregirlo (alta).
   - (b) Expiración en la Fase Final tras d–f en vez de en c (alta en el literal, impacto bajo).
   - (c) CP-047.4 extiende la protección de lo «declarado» a lo «capturado»: discrepa de ECL-008 D1 (media).
   - El resto de CP-047, CP-049 y CP-050 es coherente.

## Confianza: media-alta en conjunto — por pregunta

- P1 alta (literal del DAR y criterio ECL-012 ya adoptado).
- P2 alta en «solo cuenta la entrada en juego» y baja en el desempate de entradas simultáneas.
- P3 alta en que no caduca y en que afecta a una sola carta; media en los matices (a)–(c).
- P4 media-alta para continuas y media para efectos de instancia.
- P5: alta en Malleus y en el paso c; media en CP-047.4.

## Alternativas descartadas y riesgo si fueran las correctas

- **Elegir al resolver en las activadas.** No tiene base textual. Riesgo si fuera la correcta: el cambio propuesto haría que más silencios fallasen (objetivo que se mueve) y daría información al rival en el Paso D. El efecto es reversible.
- **Cualquier movimiento renueva el orden del bucle.** Contradice 7.7:111-113 y A2. Riesgo: ninguno textual.
- **#193 caduca al final del turno.** Sin texto que lo diga; 7.5 lo descarta. Riesgo: #193 sería más débil.
- **#193 afecta a todas las entradas hasta su próximo turno.** «El próximo» es singular.
- **«Pierde» prevalece sobre «no puede perder».** Leería «perder» como el negativo e ignoraría el ejemplo de la restricción. Riesgo: #046 dejaría de hacer nada.
- **Malleus en todas las zonas.** Contradice `08:14-15` y vacía el contraste con Alicia.

## Contrato técnico sugerido para el motor (no normativo)

1. **Objetivos de activadas y disparadas en el Paso A.**
   - Añadir `objetivos_declaracion` a `activadas[]` y a las disparadas con objetivo, con las mismas ranuras que en los Talismanes (`carta`, `zonas`, `de`, `filtro`, `n`, `minimo`, `distinta_de`).
   - Se eligen tras la declaración y antes del pago (B). `acciones_legales()` solo ofrece la activación si existe una configuración legal (consulta pura).
   - En el E se revalidan (CP-041) y el programa los referencia con `{"ref": ...}`.
   - #212 pasa a `perder_habilidad(carta={"ref": "o1"}, copias=True, duracion="fin_de_turno")`; Azrael igual en su ETB.
   - Hasta entonces, conviene no presentar #212 y #134 como completas sin anotar la desviación (decisión del usuario).
2. **Orden de entrada para 7.7.**
   - `CardInst.orden_entrada_juego: int`, asignado desde un contador de `GameState` solo cuando `destino.en_juego and not origen.en_juego`.
   - No se toca en `mover` interno, `agrupar`, pagos ni reubicación por conversión, y se purga al salir del juego.
   - `_orden_entrada` usa `(orden_entrada_juego, uid)`.
3. **#193.**
   - `_aplicar_entradas_sin_habilidad` consume **todas** las entradas pendientes que cubren a la carta, con un solo silencio y un aviso CP-049 por entrada.
   - Compara con `tipo_efectivo` al entrar.
   - Consulta `puede_ser_afectado` y `protegida`: si falla, consume el efecto sin silenciar y registra `perder_habilidad_omitida`.
4. **Malleus.** Para `ambito == "nombrada"` sin `todas_las_zonas`, añadir a `uids` las cartas **en juego** con ese nombre (no a `nombres`). `EFECTO_SILENCIO_NOMBRE` (Alicia) sigue en `nombres`.
5. **Fase Final.** Mover `expirar_efectos_fin_turno()` (y, si el director lo aprueba, `limpiar_oro_virtual()`) al paso c (`TP.FIN_DE_TURNO`), antes del robo y del descarte por límite.
6. **CP-047.4.** Consultar `silenciada(fuente)` al preparar el Paso A de cada tarea disparada, no solo al capturarla. Una tarea con marco ya abierto no se revalida.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. Tetramorfo activado con dos Aliados rivales válidos → se elige el objetivo antes de desterrar el coste. En el Paso D el rival ve el objetivo. Si este se baraja en el Paso D, el silencio falla y el coste queda pagado.
2. Tetramorfo sin cartas en juego que no sean Oro e interactuables → no se ofrece; no se paga coste; la consulta es pura.
3. Ejemplo de 7.7 y A declarado atacante (Defensa→Ataque) → el resultado no cambia (A silenciada, O no silenciada, C no silenciada). Lo mismo si O se paga y vuelve a la Reserva por la Agrupación.
4. Ejemplo de 7.7 y A sale del juego → C empieza a silenciar a O (ya cubierto).
5. Dos #193 resueltos y después entran dos Aliados del rival → solo el primero queda sin habilidad.
6. #193 pendiente y un Talismán propio que pone «como un Aliado» una carta no Aliado bajo el control del rival → esa carta entra sin habilidad.
7. #193 pendiente y entra un Aliado rival que no puede ser afectado → conserva su habilidad y el efecto se agota (el siguiente Aliado entra normal).
8. Malleus en la Reserva nombra X; X en la Mano o en el Cementerio → no silenciada; X en juego → silenciada.
9. Alicia nombra un Talismán; el rival lo tiene en la Mano → no puede jugarlo (efecto 0 %).
10. Aliado silenciado por #138 con una disparada «cuando descartes» y descarte por límite de mano en la Fase Final → la disparada se dispara (el silencio terminó en el paso c).
11. Bloque APNAP: la primera disparada silencia a la fuente de la segunda antes de su Paso A → la segunda no se usa. Si la segunda ya tenía marco abierto, termina.
12. #046 en la Reserva y Sibila #181 silencia los Oros → #046 conserva la habilidad; cuando se paga no queda silenciado. En cambio, si Alicia lo nombró, al pagarse queda silenciado.

## Preguntas que solo el usuario puede decidir (si las hay)

- **U1 (cambio estructural).** ¿Se añade el Paso A de objetivos a las activadas y disparadas (contrato 1) antes de dar #212 y #134 por completas? ¿O se acepta temporalmente la elección al resolver como desviación documentada? Afecta también a Semyazza (ECL-012 Q1).
- **U2.** ¿Se adelanta la expiración «hasta la Fase Final» y del Oro virtual al paso c? Es un cambio transversal de bajo impacto.
- **U3.** CP-047.4: ¿la protección alcanza solo a lo declarado (ECL-008 D1, recomendado) o también a lo capturado (lo implementado)?

— Especialista Claude
