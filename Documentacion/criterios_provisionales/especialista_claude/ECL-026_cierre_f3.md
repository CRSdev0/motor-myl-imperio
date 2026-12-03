# ECL-026 — Cierre de F3: tipo requerido, «no puede salir del juego», Talismán jugado por efecto desde la Mano, Exhumar en el Paso D, #245, Armas sin portador por conversión y #228

Especialista: Especialista Claude (sub agente de IA, modelo Claude Opus). Fecha: 2026-10-24. Interpretación de IA; no es un ruling oficial ni tiene verificación oficial independiente.
Consulta origen: `Documentacion/jugabilidad/F3_etapa_9.md` §8, DUDAS 1 a 7 (con `F3_etapa_7B.md` dudas 3 y 4, `F3_etapa_8C3.md` dudas 1 y 2, `F3_etapa_6.md` duda 7, `F3_ecl025.md` dudas 6 y 7, `F3_ecl021.md` duda 4 y `F3_ecl014.md` duda 2).

## Pregunta

1. **Tipo requerido tras convertir** (#151, #152). ¿Qué habilidades «requieren» un tipo? Si una carta con una activada de Aliado queda convertida en Oro, ¿puede seguir usándola?
2. **«No puede salir del juego» concedido** (#151). ¿Qué alcance tiene frente a Barajar, Desterrar, Subir, poner en el Castillo, la destrucción y los costes?
3. **Jugar un Talismán desde la Mano por efecto** (#001/#015/#028 Miguel). ¿Puede jugarse? ¿Dónde se eligen sus objetivos? ¿Cómo se aplica la reducción «en un Oro, hasta un mínimo de 0»?
4. **Exhumar en el Paso D.** ¿Puede jugarse desde el Cementerio, como respuesta, un Talismán de respuesta con Exhumar?
5. **#245 Custodios, «Barajar un Arma que controles».** ¿Qué zonas abarca y a qué Castillo va un Arma de otro dueño?
6. **Armas que van al Cementerio por una conversión.** ¿Disparan «cuando salga del juego» o «cuando vaya al Cementerio»?
7. **#228 Serafín y cancelar.** Si la habilidad de un Aliado o Tótem se usó desde el Cementerio o la Mano, o si su fuente ya salió del juego, ¿puede prevenirse su cancelación?

## Fuentes consultadas

**DAR** (`docs/dar/secciones/`; líneas propias de cada archivo):
- `02_zonas.md:8-12, 13-21, 37-54` (zonas dentro y fuera del juego).
- `03_tipos_de_carta.md:9-15` (Armas: control y destino al salir el portador), `:16-19` (Talismanes), `:24-28` (Oros: no se juegan).
- `05_fases.md:20-22` (Agrupación, paso 1), `:27-33` (Vigilia), `:74-91` (Guerra de Talismanes), `:118-122` (Fase Final, paso c).
- `06_jugar_cartas.md:3-8, 10-12, 13-22, 26-27, 28-33, 34-39`.
- `07_habilidades.md:3-18, 30-36, 45-65, 72-77`.
- `08_glosario.md`: Afectar `:10-28`; Anular `:29-35`; Barajar `:36-49`; Cancelar `:73-84`; Copia `:99-105`; Condición `:106-122`; Controlador `:123-134`; Convertir `:135-144`; Coste `:145-186`; Desterrar `:207-212`; Destruir `:214-217`; Dueño `:218-221`; Exhumar `:233-256`; Indesterrable e Indestructible `:319-333`; Interactuar `:334-338`; Mover `:371-376`; Pagar `:387-392`; Portar `:393-409`; Prevenir `:412-415`; Reemplazo `:442-444`; Respuesta `:445-466`; Restricción `:467-474`; Subir `:492-494`; Anexo 2, secuencia de cartas jugadas `:587-602`; reducción de costes `:603-629`.

**Texto impreso** (`myl_vigilantes.sqlite`, tabla `cartas`). La fe de erratas (`Especialista/fe_de_erratas_extracted.txt`) no tiene entradas para ninguna de estas cartas.
- #151 Azi Demoniaco (Aliado 0/1): «Única. Una vez en tu turno, convierte este Aliado hasta tu próximo turno en un Oro con la habilidad “No puede salir del juego. En tu Fase Final, Baraja o Destierra una carta de un Cementerio.” y ponlo en tu Oro Pagado.»
- #152 Azi del Abismo (Aliado 1/3): «Una vez por turno, Descarta una carta de tu mano para convertir este Aliado hasta tu próximo turno en un Oro con la habilidad “Reduce el daño recibido por tu Castillo en 1 por cada Oro Azi que controles.” Tus demás Aliados ganan 1 de Fuerza.»
- #001/#015/#028 Miguel (Aliado 3/5): «… Una vez en tu turno, juega una carta de tu mano o de un Cementerio reduciendo su coste en un Oro, hasta un mínimo de 0.»
- #245 Custodios: «… Una vez por turno, puedes Barajar un Arma que controles o de tu mano para prevenir un efecto que fuera a afectar una de tus cartas.»
- #228 Serafín: «… Puedes Desterrarlo para prevenir que un Aliado o Tótem sea Anulado o su habilidad cancelada.»
- «No puede salir del juego» en otras cartas: #085 Cam, #125 Turiel, #132 Jared, #134 Azrael, #159 Jafet (efectos sobre Aliados); #213 Salmón del Saber («No puede salir del juego por efectos de Talismanes»); #244 Altar de Moloch («… no pueden salir del juego en Batalla Mitológica …»).
- Armas con disparadas de salida: #141 Armadura Celestial («Cuando esta Arma salga del juego…»), #172 Garras de Demonio («Cuando salga del juego, tu oponente Bota dos cartas…»), #231 Espada del Orden («Cuando sea Destruida…»), #235 Lanza Argenta («Cuando sea puesta en tu Cementerio…»).
- Talismanes con Exhumar: #105, #135, #241, #242, #277/#293. Ninguno anula, previene ni dice «en respuesta».
- Otras cartas citadas: #139 Rito del Bandido (reducción propia hasta un mínimo de 1), #229 Santo, santo, santo («Sólo puede jugarse pagando su coste impreso»), #259 Golpe Solar (análoga a Miguel), #041 Visión de Enoc (Talismán de respuesta), #235 Lanza Argenta (cancela).

**Criterios y contexto:** `Documentacion/jugabilidad/F1_adopciones.md`, `F3_adopciones.md`, `F4_adopciones.md`; fichas CP-044, CP-066 a CP-071, CP-075, CP-079 y CP-084; dictámenes ECL-008, ECL-009, ECL-014, ECL-018, ECL-021, ECL-022, ECL-023 y ECL-025; `02_decisiones.md` D24 y D32; `F3_etapa_9.md`, `F3_etapa_7B.md`, `F3_etapa_8C3.md`, `F3_ecl025.md`, `F3_ecl021.md`, `F3_etapa_6.md`; `myl/engine/game.py` (`_validar_resolucion_talisman`, solo para confirmar el rechazo actual).

## Criterios del proyecto relacionados

| Criterio | Contenido pertinente | ¿Se respeta? |
|---|---|---|
| ECL-008 D1/D4/P1 | La conversión no es entrar ni salir; las concesiones duran lo que la conversión y se purgan al salir del juego | Sí (P1, P2, P6) |
| ECL-023 7B(a)-(d) | Las concesiones coexisten; «las concedidas que requieran otro tipo no se pueden usar»; «tu» es el controlador actual | Sí (P1, P2) |
| CP-071 | Un Aliado que deja de serlo envía sus Armas al Cementerio de su dueño | Sí; P6 lo completa con las disparadas |
| CP-075 | La habilidad concedida se añade a la caja de texto y dura la conversión | Sí (P2) |
| ECL-014 Q2 y Q4 | Momentos por defecto de las activadas; Exhumar usa los tiempos normales de la carta | Sí; P4 es un hueco de Q4, no una duda nueva |
| ECL-015 Q2 | La disparada de salida la controla quien controlaba la carta al salir | Sí (P5, P6) |
| ECL-017 Q1 | Una disparada nacida durante un efecto se declara al terminar el efecto más externo | Sí (P6) |
| ECL-018 R1 y su contrato | El tipo de la fuente es el que tiene en ese momento | Sí (P7) |
| ECL-019 Q1 | Inmunidad parcial: el objetivo es elegible si el resto supera el 0 % | Sí (P2) |
| ECL-021 Q1, rama (usuario), CP-066 a CP-069 | Desde la Mano se elige en el Paso E; la rama se declara en el Paso A; el coste alternativo equivale a «sin pagar su coste»; jugar desde el Cementerio por efecto no es Exhumar | Sí (P3) |
| CP-044 | Para anular se usa el coste B1 de la jugada | Sí (P3) |
| F4 Q1 | «que controles» = cartas en juego | Sí (P5) |
| ECL-024 / CP-079 | `poner_en_castillo` desde el juego es salir del juego | Sí (P2) |
| ECL-025 P7 y su adopción por el director | La cancelación que cubre #228 es solo la de Aliados o Tótems **en juego** | **Conflicto** (ver P7). No se sustituye: se eleva al usuario |
| AGENTS.md §2.4 | Las cartas `jugandose` no pueden ser recursos de coste | Sí (P2, P5) |

---

## P1 — Tipo requerido tras convertir (#151, #152)

### (a) DAR literal
- `08:139-140`: «el nuevo tipo reemplaza a todos los otros tipos anteriores».
- `08:141-142`: «Una carta que se convierte en otro tipo de carta no pierde su habilidad, pero no podrá utilizar sus habilidades que requieran que sea de un tipo diferente de carta».
- `07:45-49`: para utilizar una habilidad debe poder resolverse «más de un 0%» y deben existir «los objetivos necesarios».
- `07:30-36`: las continuas «no se utilizan en un instante particular», sino que funcionan mientras la carta esté en juego.
- `07:15-17`: la habilidad es «toda la caja de texto».

### (b) Interpretación
1. **Regla por defecto: se conserva todo** (`08:141`). La única excepción son las habilidades que requieren ser de otro tipo. El DAR no las enumera, así que hay que leer cada texto.
2. **Requiere un tipo X** la habilidad cuyo texto designa a la propia carta por ese tipo, o por un papel que solo ese tipo puede tener:
   - «este Aliado», «este Tótem», «esta Arma», «este Oro», «este Talismán»;
   - «el portador» (en un Arma solo existe si es un Arma anexada);
   - disparadores que solo un tipo puede cumplir («cuando ataque», «cuando bloquee», «cuando haga daño de combate» en un Aliado).

   **No requieren tipo:** la autorreferencia por nombre o neutra («Azi Demoniaco», «esta carta», «-lo»), las condiciones de zona («Si está en tu Reserva…»), que se evalúan por sí mismas, y las habilidades de construcción.
3. **#151 convertido en Oro:** «convierte **este Aliado**…» designa a la carta como Aliado. Siendo Oro, no hay «este Aliado» que convertir. Por `08:141-142` no puede utilizarse, y por `07:45-48` resolvería un 0 %. Las dos vías llevan al mismo resultado. #152 está en el mismo caso.
4. **Continuas.** `08:141-142` habla de «utilizar», y las continuas no se utilizan (`07:30-36`). Aun así, una continua cuyo texto exige el tipo («Este Aliado gana…», «El portador gana…») no tiene sujeto sobre el que actuar mientras la carta sea de otro tipo, así que no produce efecto. Una continua que no nombra el tipo de la fuente sigue funcionando. Ejemplo: #152 como Oro, «Tus demás Aliados ganan 1 de Fuerza». «Demás» excluye a la fuente pero no exige que sea Aliado, así que siendo Oro todos tus Aliados son «demás». Lo marco como decisión del usuario.
5. **Palabras clave de tipo** (Furia, Imbloqueable en un no Aliado): la carta las conserva, pero no hacen nada porque solo un Aliado ataca. No hace falta una regla.
6. **Momento de la comprobación:** en el Paso A, al declarar (es una condición: `08:106-111`), y otra vez al resolver por el umbral del 0 %.
7. **Casos límite.**
   - **Silencio:** si la carta está silenciada, no hay nada que usar.
   - **Expiración:** al volver a ser Aliado (ECL-008 P2, al comienzo del siguiente turno, `05:20-22`), la activada vuelve a estar disponible. El movimiento a la Línea de Defensa reinicia «una vez por turno» (D3).
   - **Dueño distinto del controlador:** no cambia nada, porque el tipo es el de la carta.

### Respuesta
- No: #151 y #152 convertidos en Oro no pueden usar su activada «convierte este Aliado…» mientras sean Oro.
- Requieren tipo las habilidades que designan a la carta por su tipo o por un papel exclusivo de un tipo. Las demás se conservan y funcionan, también las continuas que no nombran el tipo de la fuente.

### (c) Contrato técnico sugerido (no normativo)
- Clave declarativa **`requiere_tipo`** (`"aliado" | "totem" | "arma" | "oro" | "talisman"`) en cada declaración de activada, disparada, continua o restricción, impresa o concedida. Se fija explícitamente en los datos de la carta. No se infiere en tiempo de juego.
- **Comprobación en los cuatro puntos** contra `GameState.tipo_efectivo(inst)`:
  - `_evaluar_activacion` (consulta pura, que no se ofrezca);
  - la declaración y el Paso A de las disparadas (como «inutilizable», sin bloquear el bloque, ECL-015 Q3);
  - `_auras_de_calc` y `restricciones_activas` para las continuas;
  - la revalidación en el Paso E.
- **Validador de catálogo:** avisar si el texto impreso o concedido contiene «este Aliado|este Tótem|esta Arma|este Oro|el portador» y la declaración no lleva `requiere_tipo`.
- Sin aviso CP mientras se aplique el literal de `08:141-142`. Si el usuario fija el punto 4 (continuas), ese punto se canoniza con un CP.

### Confianza
- **Alta** para la autodesignación explícita por tipo (literal más el umbral del 0 %).
- **Media** para las continuas que nombran el tipo.
- **Media-baja** para las continuas que no lo nombran (#152) y para los disparadores implícitos.

### Alternativas descartadas
- **Toda habilidad impresa de un Aliado requiere ser Aliado.** Contradice «no pierde su habilidad» (`08:141`). Si fuera la correcta, la carta convertida perdería en la práctica toda su caja, igual que una conversión «sin habilidad».
- **Ninguna requiere tipo salvo que lo diga expresamente con la palabra «requiere».** Vaciaría de contenido `08:141-142`.

### ¿Debe cambiar el motor?
**Sí.** Hay que añadir `requiere_tipo` y comprobarlo, y es requisito para conectar #151 y #152. Hoy la activada de #151 se seguiría ofreciendo siendo Oro.

### Casos de prueba
1. #151 en la Línea de Defensa → usa su activada → queda como Oro en Oro Pagado. En el mismo turno, `acciones_legales` no ofrece la activada de #151. La consulta es pura (estado, log y RNG intactos).
2. Siguiente turno del controlador: la conversión expira en la Agrupación, #151 vuelve a la Línea de Defensa y la activada se ofrece de nuevo.
3. #152 convertido en Oro: no se ofrece «Descarta… para convertir este Aliado». Con la regla propuesta, otro Aliado propio tiene +1 de Fuerza. Prueba gemela con la alternativa del usuario.
4. #143 (Tótem) convertido en Aliado por otro #143: su activada «buscar un Tótem…» sigue ofrecida (no requiere tipo).
5. Fixture: Aliado con una continua «Este Aliado gana 2 de Fuerza», convertido en Tótem y de vuelta en Aliado → el bono no se aplica mientras es Tótem y vuelve después.
6. Fixture: Arma con «El portador gana 1 de Fuerza» que deja de ser Arma → no da Fuerza a nadie.
7. Disparada `requiere_tipo: aliado` («Cuando este Aliado ataque…») en una carta convertida en Tótem → no se declara ni bloquea la declaración del bloque.
8. Un intento de pago o activación con `requiere_tipo` incumplido se rechaza antes de cobrar, sin mutar estado, log ni RNG.

---

## P2 — «No puede salir del juego» concedido (#151)

### (a) DAR literal
- **Salir del juego:**
  - Desterrar desde las Líneas, la Reserva o el Oro Pagado «se considera que “Sale del juego”» (`08:209-210`);
  - Destruir, también (`08:214-217`);
  - Subir, también (`08:493-494`);
  - Barajar «cartas en juego» las lleva al Castillo de su dueño (`08:40-42`), que es una zona fuera del juego (`02:12`);
  - al salir del juego, la carta va a la zona fuera del juego de su dueño (`08:129-132`).
- **No es salir del juego:** Agrupar y mover entre zonas dentro del juego (`08:3-9`, `08:371-376`; `02:13-36`).
- **Costes:**
  - «Los costes y condiciones deben poder cumplirse en su totalidad» (`07:9-11`);
  - «si un efecto de reemplazo o una prevención se aplica al coste … esa carta no puede jugarse o esa habilidad no puede utilizarse» (`08:168-171`);
  - los costes no pueden reemplazarse (`08:442-444`).
- **Conflicto entre una acción y una restricción:** prevalece «la restricción» (`07:72-75`).
- **Analogía para los efectos globales:** Indesterrable e Indestructible: «Destierran en medida de lo posible…» (`08:322-326`, `:331-333`).
- **Combate:** la destrucción de Aliados en la Asignación de Daño es Destruir (`08:328-330`; `05:103-110`).

### (b) Interpretación
1. **Qué es.** «No puede salir del juego» es una **restricción continua sobre la propia carta**. Al ser absoluta, alcanza **toda causa** que la llevaría de una zona dentro del juego a una fuera:
   - efectos de cartas y de habilidades (de ambos jugadores);
   - destrucción en combate;
   - Barajar, Desterrar, Destruir, Subir, poner en el Castillo (CP-079) o en la Mano;
   - costes, incluidos los de su propio controlador.

   La versión limitada de #213 («por efectos de Talismanes») muestra que, cuando el texto quiere restringir la causa, lo dice. #151 no lo dice.
2. **Costes.** Un coste que la sacaría del juego **no puede pagarse con ella**:
   - la restricción prevalece sobre la acción (`07:72-75`) y el coste debe cumplirse en su totalidad (`07:9-11`, `08:168-171`);
   - no es candidata de costes como «Baraja/Destierra un Oro que controles»;
   - una habilidad cuyo coste es sacarse a sí misma («Desterrarlo», #228) no puede utilizarse;
   - pagar Oro (Reserva → Oro Pagado) no es salir del juego, así que no la impide.
3. **Efectos.**
   - **Efecto global** («Destierra todos los Oros»): la omite y resuelve el resto «en medida de lo posible».
   - **Efecto con objetivo:** se aplica ECL-019 Q1 (inmunidad parcial). Solo es elegible si el resto de la habilidad supera el 0 %; si no, no es objetivo legal. Si gana la restricción entre los pasos A y E, la parte que la sacaría del juego se omite al resolver (CP-041).
4. **No impide** cambiar de zona dentro del juego, la expiración de su conversión (vuelve a la Línea de Defensa: CP-074), ser convertida (CP-071), cambiar de controlador ni perder la habilidad.
5. **Silencio.** Como es una habilidad (concedida) de la carta, desaparece si la carta pierde su habilidad (ECL-008 D1; CP-075). Desde ese momento puede salir del juego, y al salir se purga la concesión (P1).

   El marcador de instancia `no_puede_salir_hasta_turno` (#085, #125, #132, #134, #159) es distinto: es un **efecto de otra carta aplicado a esta**, no una habilidad de esta. Por eso **no** desaparece con el silencio de la carta afectada. #134 lo muestra: quita la habilidad y añade «no puede salir» a la vez.
6. **Combate** (no aplica a #151, porque un Oro no combate; sí al marcador sobre Aliados): el Aliado no se destruye. Las demás reglas de cálculo de C4.1 no cambian: la diferencia de Fuerza se sigue asignando, como con Indestructible. Esto último es una analogía, de confianza media-baja.
7. **Casos límite.**
   - **Ambos jugadores:** la restricción vale contra todos.
   - **Dueño distinto del controlador:** sin efecto.
   - **Castillo vacío:** la partida termina por regla (`02:11`) con independencia de la restricción.
   - **`jugandose`:** no aplica, porque la restricción solo existe en juego.
   - **Arma con «no puede salir del juego» que pierde su portador:** ninguna carta del catálogo lo produce. Por la Regla de Oro (`07:17-18`) y `08:401-402`, que reconoce un Arma en la Línea de Apoyo sin portador, quedaría en juego sin portador. Queda fuera de alcance, con confianza baja.

### Respuesta
- **Mientras #151 sea un Oro con esa habilidad, nada lo saca del juego:** ni Barajar, Desterrar, Destruir, Subir, poner en el Castillo o en la Mano, ni efectos de cualquiera de los dos jugadores, ni costes.
- **Como coste no puede usarse:** no es candidato y, si el coste es la propia carta, la habilidad no puede utilizarse.
- **Con objetivo:** solo es elegible si el resto de la habilidad supera el 0 %. Los efectos globales lo omiten.
- **No impide** moverse dentro del juego, la expiración de la conversión, convertirse ni cambiar de control.
- **Desaparece** si la carta pierde la habilidad. El marcador `no_puede_salir_hasta_turno` es la misma restricción con otra fuente y no desaparece con el silencio.

### (c) Contrato técnico sugerido (no normativo)
- **Predicado único** `GameState.puede_salir_del_juego(inst, *, causa, fuente_inst=None) -> (bool, motivo)`, puro. `causa` ∈ {`efecto`, `coste`, `combate`, `regla`}, y la fuente da su tipo para #213. Fuentes de la restricción:
  1. el marcador `no_puede_salir_hasta_turno` (efecto externo, inmune al silencio de la carta);
  2. la continua `no_puede_salir` en `continuas`/`restricciones` (impresa o concedida, suprimida por el silencio y conservada por la protección CP-048), con variantes `solo_efectos_de_tipo: "talisman"` (#213) y `solo_en_fase: "batalla"` (#244).
- **Lo usan todas las rutas** que llevan de una zona en juego a una fuera del juego:
  - verbos: `destruir`, `desterrar`, `barajar`, `subir`, `poner_en_castillo`, poner en mano;
  - destrucción en combate;
  - candidatas y autocoste en `puede_pagar_accion`/`pagar_accion` (la misma regla en consulta y pago, con el rechazo antes de cobrar);
  - `_saldria_del_juego` y `acciones_previstas`.
- Se reutiliza el motivo existente `no_puede_salir_del_juego` en el conjunto de motivos parciales.
- Sin CP nuevo: es la aplicación de `07:72-75` y de las definiciones literales. Si el usuario adopta el punto 6 (combate), se canoniza.

### Confianza
- **Alta:** efectos y verbos.
- **Media-alta:** costes.
- **Media:** la diferencia entre el marcador y la habilidad frente al silencio.
- **Media-baja:** el cálculo de daño en combate con un Aliado que no puede salir del juego.

### Alternativas descartadas
- **Solo efectos, no costes.** Contradice `07:72-75` y la necesidad de pagar los costes completos. Si fuera la correcta, #151 podría Barajarse como coste («Baraja un Oro que controles») pese a su texto.
- **Solo efectos oponentes.** El texto no lo restringe (compárese con #213).

### ¿Debe cambiar el motor?
**Sí**, para conectar #151: crear la continua y unificarla con el marcador en un único predicado. Las rutas que ya consultan el marcador no cambian de comportamiento.

### Casos de prueba
1. #151 como Oro, el rival juega «Destierra un Oro» → si esa es la única parte, #151 no es objetivo legal (no se ofrece). Con otro Oro, solo ese es candidato.
2. «Destierra todos los Oros» (fixture) → los demás Oros salen y #151 queda, con el motivo `no_puede_salir_del_juego` en el log.
3. Coste «Baraja un Oro que controles» con #151 como único Oro → `puede_pagar_accion` es `False`. Una selección explícita con su UID se rechaza antes de cobrar, sin mutar estado, log ni RNG (`tests/test_costes.py`).
4. #245 con un Arma en juego bajo la restricción del marcador → no es candidata (ya fijado en 8C-3).
5. #228 Serafín bajo #085 Cam («no puede salir del juego») → su activada «Puedes Desterrarlo para prevenir…» no se ofrece en el Paso D.
6. #151 como Oro silenciado por otra carta → «Destierra un Oro» puede elegirlo, sale del juego, la concesión se purga y la carta va al Destierro de su dueño.
7. Aliado con el marcador de #134 y silenciado → sigue sin poder salir del juego.
8. #151 como Oro: la conversión expira al comienzo del turno siguiente y vuelve a la Línea de Defensa; luego puede ser destruido normalmente.
9. Subir o `poner_en_castillo` con objetivo #151 → no elegible si es la única parte, y omitido en el E si ganó la restricción después del Paso A.
10. #213 Salmón del Saber: «Destierra un Oro» de un Talismán → no sale; el coste de un Talismán («Destierra un Oro que controles» como coste) → sí puede pagarse con él; el efecto de un Aliado → sí sale.

---

## P3 — Jugar un Talismán desde la Mano por efecto (#001/#015/#028)

### (a) DAR literal
- **Jugar por efecto dentro de un efecto:** el Anexo 2, «Secuencia de cartas jugadas» (`08:587-602`), dice que Bifrost juega «Rugido Intimidador» (un **Talismán**) por su habilidad: «primero se juega el Talismán completamente y luego…». Además, «Juega un Aliado y Roba una carta»: tras el paso E de jugar el Aliado se roba (`06:37-39`).
- **Pasos de la carta jugada:**
  - en el paso A se seleccionan sus objetivos (`06:10-12`);
  - en el paso B se calcula el coste (`06:13-22`): «B1.- Se aumenta y/o reduce el coste (si no indica nada, hasta un mínimo de 1)… El resultado de este cálculo es el coste de la carta que se está jugando y que interactúa con otros efectos (Anula una carta de coste X…)»; «B2.- … se suman los costes adicionales … y se restan los Oros menos».
- **Reducción:** «Cuando una carta Reduce su coste … es una Condición de Juego» (`08:177-179`). «… puede indicar un coste mínimo distinto … reduce su coste en un Oro hasta un mínimo de 0. En los casos en los que se suman reducciones … se toma el menor valor entre ellos como coste mínimo» (`08:180-186`). Ejemplo de Golpe Solar y El Cuero (`08:624-629`).
- **Requisitos generales:** «Siempre que se juega una carta desde cualquier zona, se requiere pagar todos sus costes, a menos que se especifique lo contrario» (`08:390-392`). Los Oros no se juegan (`03:24-28`; `08:35`). La carta jugada debe poder resolverse más de un 0 % y tener sus objetivos (`06:3-8`).
- **Respuestas:** una carta que «responda a una acción» no puede jugarse «si no está ocurriendo la acción» (`08:460-466`).
- **Restricciones de coste:** se mira el coste impreso (`08:473-474`).

### (b) Interpretación
1. **¿Puede jugarse?** **Sí.** El texto dice «una carta de tu mano»: abarca Aliados, Armas, Tótems y Talismanes, y excluye los Oros (no se juegan). El Anexo 2 muestra literalmente un Talismán jugado por una habilidad, así que la jugada por efecto de un Talismán está prevista en el DAR.

   Que la Mano sea el origen ordinario de las jugadas no convierte esta jugada en ordinaria. La autoriza el efecto, con lo que eso implica: el momento lo da el efecto, se juega dentro del Paso E de Miguel y tiene la reducción.
   - **Momento:** «Una vez en tu turno» (ECL-014 Q2) significa la Vigilia propia y la Guerra de Talismanes del turno propio.
   - **Restricciones del jugador:** siguen aplicándose («un Talismán por turno», #135).
2. **¿Cuándo y dónde se elige?**
   - **La carta:**
     - **rama Mano:** en el Paso E de Miguel (ECL-021 Q1, Mano, adoptado);
     - **rama Cementerio:** como objetivo del Paso A de Miguel (CP-068/CP-069).
   - **Los objetivos del Talismán:** en el **Paso A del propio Talismán**, que ocurre dentro del Paso E de Miguel (`06:10-12`; Anexo 2). Después siguen sus pasos propios:
     - B: paga su coste reducido;
     - C: disparadas, como «cuando juegues un Talismán»;
     - D: el rival puede anularlo;
     - E: se resuelve y va al Cementerio de su **dueño** (`03:16-19`; `06:31-33`), salvo que su texto diga otra cosa.

     El Talismán está `jugandose` en su zona de origen desde su A hasta su E (`06:34-39`). El Paso E de Miguel termina cuando termina el Talismán.
3. **Umbral y respuestas.**
   - Un Talismán sin objetivos legales, o que resolvería un 0 %, no es elegible. Si no hay ninguno jugable, la parte de Miguel resuelve sin efecto («en medida de lo posible»; la rama Mano no revela nada, F3_ecl021 duda 1).
   - Un Talismán de **respuesta** (anular, prevenir, «en respuesta»; p. ej. #041) **no** puede jugarse así: durante el Paso E de Miguel no está ocurriendo la acción a la que respondería (`08:460-466`).
   - En un Talismán con modos mixtos, solo los modos que no son respuesta.
4. **La reducción es B1.**
   - **Cálculo:** al coste impreso se le aplican los aumentos y las reducciones vigentes (los de Miguel y las condiciones propias de la carta, p. ej. #139). Como mínimo se toma el **menor** de los mínimos indicados (`08:184-186`). Con Miguel es 0, aunque la carta traiga su propia reducción «hasta un mínimo de 1».
   - **Límites del mínimo:** solo limita las reducciones; nunca sube el coste (un Talismán de coste 0 sigue en 0) y el resultado nunca baja de 0.
   - **El resultado es «el coste de la carta»** para anular y para «cuando juegues una carta de coste X» (`06:16-18`; CP-044 punto 3). Las restricciones por coste siguen mirando el impreso (`08:473-474`).
   - **Después, B2:** se suman los costes adicionales y los Oros adicionales (p. ej. «A tu oponente le cuesta un Oro adicional jugar Talismanes» de #139) y se restan los Oros menos.
   - **No es jugar «sin pagar su coste»:** la carta se juega pagando su coste, aunque reducido (`08:154-159` distingue el coste alternativo, y el ejemplo de `08:624-629` trata la reducción hasta 0 como pago del coste). No aplica el recargo de #208 (CP-070) y la carta no queda marcada `sin_pagar_coste` (CP-066). Confianza media.
5. **«Sólo puede jugarse pagando su coste impreso» (#229).** La reducción de Miguel es obligatoria («reduciendo») y el coste B1 deja de ser el impreso. Lo conservador es que #229 no sea elegible por Miguel. Confianza baja; ver Decisiones.
6. **Rama Cementerio con un Talismán con Exhumar** (#105, etc.): no es Exhumar (CP-067; `08:255-256`). Va al Cementerio de su dueño tras resolverse y no se destierra por la regla de Exhumar. Un Talismán de un Cementerio rival vuelve al Cementerio de su dueño.
7. **Armas:** necesitan un portador válido, que se elige y revalida (D24).

### Respuesta
- **Sí:** Miguel puede jugar un Talismán de la Mano (o de un Cementerio) que no sea de respuesta.
- **Cuándo se elige:** el Talismán se elige en el Paso E de Miguel (rama Mano) o en su Paso A (rama Cementerio). Los objetivos del Talismán se eligen en el Paso A del propio Talismán, dentro del Paso E de Miguel, y el Talismán sigue sus pasos B a E completos, incluido un Paso D donde puede ser anulado.
- **La reducción es B1:** impreso, más aumentos, menos reducciones, con el menor de los mínimos (0 con Miguel), sin subir nunca el coste y sin bajar de 0. Ese resultado es su coste a efectos de anular. Después se aplican B2 (adicionales y Oros menos).
- **No cuenta como «sin pagar su coste».**

### (c) Contrato técnico sugerido (no normativo)
- **`_validar_resolucion_talisman`:** sustituir el rechazo `origen is Zone.MANO and autorizado_por_efecto` por la aceptación de una autorización de efecto explícita (`jugar` con `origen: mano`). La jugada ordinaria sigue sin autorización. El momento lo da la fuente, no las ventanas del Talismán.
- **Verbo `jugar`:** nuevo parámetro `reduccion_coste: {"cantidad": 1, "minimo": 0}`. Se suma en B1 al cálculo existente (`modcoste`), con la regla del menor mínimo y sin subir el coste. El coste B1 resultante se guarda en `MarcoJugada` para anular y para los observadores de coste. Sin la marca `sin_pagar_coste`.
- **Candidatas de la rama Mano** (Paso E): las cartas no Oro con jugada legal ahora:
  - un Talismán: con `resolucion_talisman`, sin modos de respuesta exclusivos, con objetivos legales en su Paso A y resolución > 0 %, compatible con «Sólo puede jugarse pagando su coste impreso»;
  - un Arma: con portador válido.

  Consulta pura `puede_jugar_por_efecto(..., reduccion_coste=…)`, la misma regla en consulta y en pago.
- **Marco anidado:** el `MarcoJugada` del Talismán se abre dentro del Paso E de Miguel (como la secuencia del Anexo 2), con su Paso D. Las disparadas nacidas se declaran según ECL-017 Q1.
- Si se adopta el punto 4 («reducida ≠ sin pagar su coste»), conviene canonizarlo con un CP.

### Confianza
- **Alta:** que puede jugarse un Talismán (Anexo 2) y que sus objetivos se eligen en su propio Paso A.
- **Alta:** el cálculo B1 con el menor de los mínimos.
- **Media:** que no es «sin pagar su coste».
- **Media-alta:** la exclusión de los Talismanes de respuesta.
- **Baja:** #229.

### Alternativas descartadas
- **Desde la Mano solo se juega de forma ordinaria, así que Miguel no puede jugar Talismanes de la Mano.** El texto dice «una carta» sin excluir tipos, y el Anexo 2 juega un Talismán por habilidad. Si fuera la correcta, la rama Mano de Miguel solo serviría para permanentes.
- **La reducción es un «Oro menos» (B2).** El texto dice «reduciendo su coste … hasta un mínimo de 0», que es la fórmula de B1 (`08:180-183`, `:610-613`). Si fuera B2, la carta conservaría su coste impreso a efectos de anular.

### ¿Debe cambiar el motor?
**Sí.** Hay que levantar el rechazo para las autorizaciones de efecto desde la Mano y añadir `reduccion_coste` al verbo `jugar`. Es un **cambio estructural** (AGENTS.md §1.2): avisar al usuario antes. Es requisito para conectar #001/#015/#028.

### Casos de prueba
1. P0 controla Miguel en su Vigilia, tiene en la Mano un Talismán de coste 1 con un objetivo y 0 Oros disponibles. Usa la activada (rama Mano), elige el Talismán en el E, elige su objetivo en el Paso A del Talismán, paga 0 y el Talismán resuelve y va a su Cementerio.
2. Ídem, pero en el Paso D del Talismán P1 lo anula con «Anula un Talismán de coste 0» (fixture) → es legal (coste B1 = 0). Con «coste 1» → no es legal.
3. Talismán de coste 0 → paga 0 y el coste B1 sigue en 0. Talismán de coste 3 → paga 2.
4. #139 (reducción propia hasta un mínimo de 1) con dos Bandidos más Miguel: 3 − 2 − 1 = 0, mínimo 0 → paga 0.
5. Recargo B2: con «A tu oponente le cuesta un Oro adicional jugar Talismanes» activo → paga coste B1 + 1.
6. #208 en juego: Miguel juega una carta reducida a 0 → no hay recargo, no hay `sin_pagar_coste` y no se emite CP-070.
7. Talismán de respuesta (#041) en la Mano → no es candidato en el E de Miguel. Rama Mano sin candidatas → se resuelve sin efecto, sin revelar la Mano.
8. Talismán sin objetivo legal → no es candidato.
9. Rama Cementerio: #105 (Exhumar) en el Cementerio propio, elegido en el A de Miguel → tras resolver va al Cementerio (no al Destierro).
10. Rama Cementerio con un Talismán del Cementerio rival → tras resolver vuelve al Cementerio de su dueño (el rival).
11. Restricción «un Talismán por turno» ya consumida → ningún Talismán es candidato.
12. #229 en la Mano → no es candidato (si el usuario adopta lo conservador).
13. Consultas puras: `acciones_legales` con Miguel no muta estado, log ni RNG. Una selección inválida en el E (UID ajena, Oro, duplicado) se rechaza sin mutación.
14. Jugada ordinaria de un Talismán desde la Mano sin efecto: sin cambios (regresión).

---

## P4 — Exhumar en el Paso D

### (a) DAR literal
- `08:234-236`: «Puedes jugar esta carta desde tu Cementerio pagando su coste. Si es un Talismán, destiérralo. No se aplican los costes Alternativos…».
- `08:237-239`: la reducción por condición de juego sí se aplica.
- `08:243-244`: «se deben respetar todos los tiempos normales para jugar una carta de ese tipo».
- `08:245-248`: puede ser anulada, y «Los Talismanes jugados con Exhumar, se Destierran incluso si son Anulados».
- `06:26-27` y `07:61-62`: en el Paso D cada jugador puede jugar «sólo una carta o utilizar una habilidad “En respuesta”, Anulación o prevención».

### (b) Interpretación
Ya está resuelto por un criterio adoptado. ECL-014 Q4 (adoptado: «Exhumar usa los tiempos normales de la carta») concluyó que un Talismán con Exhumar que sea una respuesta válida **sí** puede exhumarse en el Paso D. Es un **hueco** de aplicación, no una duda nueva. Lo confirmo con estas condiciones:
- solo desde el Cementerio de su **dueño** («tu Cementerio»);
- paga su coste, admite reducciones por condición y no admite costes alternativos (ninguna vía gratuita de respuesta, como la de #023/#059 o #276/#291, se aplica a la copia exhumada);
- cuenta como la única carta o habilidad del jugador en esa ventana (ECL-004 Q1);
- su parte de respuesta debe ser aplicable (`08:460-466`);
- tras resolverse, o si es anulado, va al Destierro (CP: R24 del auditor).

**Casos límite:**
- La carta que se está respondiendo no puede exhumarse en su propio Paso D: está `jugandose` en su zona de origen, no en el Cementerio.
- Una copia que llegó al Cementerio durante la misma ventana es una copia nueva y puede usarse si sus condiciones se cumplen.
- Las ventanas de evento (ECL-009, CP-079) son ventanas de respuesta: el mismo criterio.

### Respuesta
**Sí.** Un Talismán de respuesta con Exhumar puede jugarse desde el Cementerio de su dueño como respuesta en un Paso D (o en una ventana de evento) en la que su respuesta sea aplicable. Paga su coste, sin costes alternativos, y se destierra aunque sea anulado. Hoy ninguna carta del catálogo lo exige.

### (c) Contrato técnico sugerido (no normativo)
`exhumables(jugador, ventana)` cruza con la ventana `RESPUESTA` igual que la Mano, con el filtro de «modo de respuesta aplicable». Hay que reutilizar el marco `exhumada` (Destierro al cerrar, también si es anulada) y excluir los costes alternativos. Prioridad baja: solo cuando haya una carta que lo necesite, o con un fixture.

### Confianza
**Media-alta.** Es literal por remisión (`08:243-244`) y está adoptado. Es hipotético en el catálogo.

### Alternativas descartadas
**«El Paso D no es un tiempo normal».** ECL-014 ya la descartó: la regla remite a los tiempos de la carta, no a la zona.

### ¿Debe cambiar el motor?
**Sí, pero sin urgencia.** Es un defecto latente: no afecta a ninguna carta conectada.

### Casos de prueba
1. Fixture: Talismán «Exhumar. Anula un Talismán de coste 2 o menos» en el Cementerio de P1. P0 juega un Talismán de coste 2 → en el Paso D se ofrece a P1 exhumarlo. Lo juega, paga su coste, anula el Talismán y va al Destierro de P1.
2. Ídem, pero P0 anula el exhumado → también va al Destierro.
3. Mismo fixture en el Cementerio de P0 (no es su dueño P1) → no se ofrece a P1.
4. El fixture con una vía gratuita de coste alternativo → la vía no se ofrece desde el Cementerio.
5. Si P1 ya respondió en esa ventana → no se ofrece una segunda respuesta.
6. Talismán objetivo de coste 3 (respuesta no aplicable) → no se ofrece.
7. La consulta de la ventana es pura.

---

## P5 — #245 Custodios, «Barajar un Arma que controles»

### (a) DAR literal
- «Las cartas en Zonas dentro del juego tienen un controlador … una carta en el Cementerio oponente no es controlada por el oponente» (`08:123-128`).
- El Arma «se considera que la controla quien controle al portador» (`03:12-13`).
- Las cartas en juego que se barajan «siempre son Barajadas en los Mazos Castillos de sus respectivos dueños» (`08:40-42`).
- Las cartas solo van a zonas fuera del juego de su dueño (`08:218-221`).
- La legalidad de una carta tomada de una zona privada debe demostrarse (`07:89-96`).

### (b) Interpretación
1. **Alcance de «que controles».** Implica estar en juego (solo lo que está en juego tiene controlador): abarca las cinco zonas en juego del pagador, y en la práctica las Armas anexadas a sus Aliados o en su Línea de Apoyo. «De tu mano» es la otra opción, que el texto da expresamente. Coincide con F4 Q1 adoptado («que controles» = en juego).
2. **Arma de otro dueño.** Si el pagador controla un Arma de otro dueño (porque controla al portador), la puede usar. Va al Castillo de su **dueño**, que es el que se baraja. Es literal.
3. **Detalles:**
   - «un Arma» es por el **tipo actual** (`tipo_efectivo`);
   - las cartas `jugandose` quedan fuera;
   - también las que «no pueden salir del juego» (P2);
   - como es un coste, no se consulta la prevención (D8.5) ni la inmunidad a efectos;
   - un Arma de la Mano se muestra (`07:89-96`); una en juego ya es pública.
   - **Barajar un Arma en juego es salir del juego.** Dispara sus disparadas de salida, que controla el pagador (ECL-015 Q2): p. ej. #172 hace Botar al oponente del pagador. Esas disparadas se declaran en el paso C de la habilidad (ECL-017 Q2).
4. **Castillo vacío:** recibir una carta no causa derrota. Si el Castillo del dueño estaba vacío, la partida ya había terminado.

### Respuesta
Sí a las dos cosas, como ya se aplicó:
- «que controles» = Armas en cualquiera de las zonas en juego bajo control del pagador, sin cartas `jugandose` ni cartas que no puedan salir del juego;
- un Arma controlada de otro dueño se baraja en el Castillo de su dueño.

### (c) Contrato técnico sugerido
El de F3 etapa 8C-3 (`Coste.o_en_juego`) es correcto. Solo hay que asegurar que la salida del Arma pase por el despachador de salidas (disparadas de salida del Arma con el controlador previo).

### Confianza
**Alta** (literal: `08:40-42`, `08:123-128`, `03:12-13`).

### Alternativas descartadas
- **Al Castillo del pagador.** Contradice `08:40-42` y `08:220-221`.
- **Solo la Línea de Defensa o de Ataque.** Ningún texto limita la zona; el control es la única condición.

### ¿Debe cambiar el motor?
**No.** Basta añadir la prueba de las disparadas de salida, si no existe ya.

### Casos de prueba
1. P0 controla a un Aliado propio que porta un Arma cuyo dueño es P1. Paga #245 con esa Arma → va al Castillo de P1, se baraja el Castillo de P1 y el de P0 no cambia.
2. Ídem con #172 Garras (dueño P1, controlada por P0) → se dispara su salida, controlada por P0, y «tu oponente» (P1) Bota dos.
3. Arma de P0 portada por un Aliado que controla P1 → P0 no puede usarla.
4. Arma en el Cementerio propio → no es candidata.
5. Arma `jugandose` en la Mano → no es candidata.
6. Selección con UID `bool`/`str`, duplicada o ajena → se rechaza antes de cobrar, sin mutar estado, log ni RNG.

---

## P6 — Armas que van al Cementerio por una conversión

### (a) DAR literal
- «Si en algún momento un Arma que está o fuera a entrar en juego queda sin portador válido, esa Arma es **enviada** al Cementerio» (`08:406-409`).
- Cuando el portador sale del juego, el Arma «es **enviada** a la misma Zona de destino» (`03:13-15`).
- **Destruir:** «Enviar una carta desde la Línea de Defensa, Línea de Ataque, Línea de Apoyo, Reserva de Oro o Zona de Oro Pagado al Cementerio de su dueño»; «Una carta Destruida, se considera que “Sale del juego”» (`08:214-217`).
- Indestructible impide ser Destruida «por efecto de cartas o habilidades» y, en el caso de los Aliados, en la Asignación de Daño (`08:328-330`).
- «Cuando una carta entra o sale del juego, para disparar las habilidades de entrada o salida se consideran las características que tenía la carta en su zona de origen» (`08:99-101`).
- Al salir del juego, la carta va a la zona fuera del juego de su dueño (`08:129-132`).

### (b) Interpretación
1. **Sí sale del juego.** El Arma pasa de una zona en juego a una fuera del juego (el Cementerio de su dueño). Que la conversión del portador no sea una salida (CP-071) no cambia lo que le ocurre al Arma.
   - **«Cuando salga del juego»** (#141, #172): se dispara. Hoy el motor la mueve sin disparar, así que hay un hueco.
   - **«Cuando sea puesta en tu Cementerio»** (#235): se dispara si el Cementerio donde cae es el del controlador de la disparada (ECL-015 Q2: el controlador del Arma al salir). Si el dueño no es el controlador, el Arma cae en el Cementerio del dueño, que no es «tu Cementerio» para el controlador, y no se dispara. Confianza baja.
2. **¿Es «Destruida»?** El DAR usa a propósito «enviada» para la acción de regla (`08:406-409`, `03:13-15`), mientras que la Indestructibilidad describe la destrucción como un acto de efectos y del combate (`08:328-330`). Lo conservador es que **no** sea Destruir, así que «Cuando sea Destruida» (#231) no se dispara.

   La definición de `08:214-216` es solo de movimiento y permitiría la lectura contraria. Ver Decisiones.
3. **Características de origen** (`08:99-101`): el Arma dispara con la habilidad que tenía antes de salir.
4. **Cuándo se declara:** la disparada nace durante el efecto de conversión, así que se declara al terminar el efecto más externo (ECL-017 Q1). Si la conversión fue un coste, en el paso C (ECL-017 Q2).
5. **Expiración de una conversión** (p. ej. un Tótem que #143 convirtió en Aliado y que tenía un Arma): mismo trato.
6. **Al reconvertir el portador**, el Arma no vuelve.
7. **Prevención:** el envío es una acción de regla, no un efecto que la conversión dirija al Arma. Lo conservador es no ofrecer «prevenir que salga del juego» al Arma en el Paso D de la conversión: aunque se previniera, el Arma seguiría sin portador y la regla («en algún momento») volvería a aplicarse. Confianza baja; sin carta afectada.

### Respuesta
- Un Arma enviada al Cementerio porque su portador dejó de ser Aliado **sale del juego**: dispara «cuando salga del juego», con el controlador que tenía al salir y sus características de origen.
- Dispara «cuando sea puesta en tu Cementerio» solo si ese Cementerio es el de ese controlador.
- **No** se considera Destruida: no dispara «cuando sea Destruida» (decisión del usuario).

### (c) Contrato técnico sugerido (no normativo)
- En `efectos._convertir_cartas` (y en la expiración, CP-074), enviar las Armas por la ruta común de salida con `causa: "regla_sin_portador"`, no con `mover` en crudo. La ruta común es el despachador de salidas: las captura con sus características de origen y el controlador previo.
- Los observadores «destruida» filtran por `causa in {"destruir", "combate"}`.
- Si se adopta, se canoniza en una revisión de CP-071 (sin aviso nuevo, o con uno `solo_auditoria`).

### Confianza
- **Media-alta:** que sale del juego y dispara «cuando salga».
- **Media-baja:** que no es «Destruida».
- **Baja:** «tu Cementerio» con dueño distinto del controlador.

### Alternativas descartadas
- **Mover sin disparar** (estado actual). Contradice `08:99-101` y `08:129-132`: hay una salida del juego real.
- **Contarlo como Destruir.** Es posible por `08:214-216`. Se descarta como default por la palabra «enviada» y por `08:328-330`. Si fuera la correcta, #231 se dispararía.

### ¿Debe cambiar el motor?
**Sí**, con prioridad baja. Ninguna carta conectada la combina hoy con una conversión, pero #141, #172 y #235 se verían afectadas al conectarse.

### Casos de prueba
1. P0 controla un Aliado con #172 Garras (dueño P0) y lo convierte en Oro (#151 o fixture) → Garras va al Cementerio de P0 y se dispara su salida al terminar el efecto: P1 Bota dos.
2. Ídem con #141 Armadura → se ofrece la disparada opcional «Descartar una carta para ponerla en tu mano».
3. Ídem con #231 Espada del Orden → no se ofrece «Cuando sea Destruida».
4. #235 Lanza Argenta: con dueño igual al controlador → se dispara al caer en su Cementerio. Con dueño P1 y controlador P0 → cae en el Cementerio de P1 y no se dispara (default).
5. Tótem convertido en Aliado por #143, «por el turno», con un Arma anexada → al expirar, el Arma va al Cementerio y se dispara su salida.
6. Conversión como coste (fixture) → la salida del Arma se declara en el paso C de esa habilidad.
7. Determinismo y consultas puras: `acciones_previstas` de la conversión no incluye la salida del Arma.

---

## P7 — #228 Serafín y la cancelación fuera de juego

### (a) DAR literal
- **Cancelar:** las disparadas o activadas pueden ser canceladas. «La cancelación no afecta ni hace objetivo a la carta que es fuente de esa habilidad sino al efecto» (`08:73-77`).
- **Anular:** solo se anula una carta «en el momento que es jugada» (`08:29-33`), y una carta que se juega está fuera del juego (`06:34-36`).
- **Afectar:** «Si un efecto no especifica que Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego» (`08:14-15`). Afectar es «modificar las facultades … y/o las características» de una carta (`08:11-14`).
- «Para utilizar la habilidad de una carta, esta debe estar en juego a menos que especifique lo contrario» (`07:45-46`).
- **Prevenir:** «impedir que se realice una acción de juego en particular» (`08:412-415`).
- Texto de #228: «prevenir que **un Aliado o Tótem** sea Anulado **o su habilidad** cancelada».

### (b) Interpretación
1. **El adoptado frente al DAR.** ECL-025 P7 (media-baja) y la adopción del director limitaron la cancelación cubierta a fuentes **en juego**, aplicando `08:14-15`. Al revisarlo encuentro tres argumentos textuales en contra:
   - **(i) `08:14-15` regula lo que un efecto *afecta*.** La prevención de #228 no modifica facultades ni características del Aliado. La cancelación tampoco lo afecta, según `08:76-77`, y lo mismo vale para su prevención. Ese criterio de zona no tiene a qué aplicarse.
   - **(ii) Un solo sintagma rige las dos ramas.** «Un Aliado o Tótem» es el sujeto de «sea Anulado» y de «su habilidad cancelada». En la primera rama designa necesariamente a una carta **fuera** del juego (la que se está jugando). Leer el mismo sintagma como «en juego» en la segunda rama es incoherente.
   - **(iii) Las habilidades usadas fuera del juego siguen siendo de un Aliado o Tótem.** `07:45-46` admite habilidades usadas fuera del juego cuando el texto lo especifica (#132 Jared, #159 Jafet, desde la Mano o el Cementerio), y siguen siendo «habilidades de un Aliado». El proyecto ya lo lee así en ECL-018 R1 («por un X» = habilidad de una carta de tipo X, sea cual sea su zona).

   No es una contradicción frontal con el literal: el adoptado es una lectura posible. Pero creo que es la más débil. **No lo sustituyo:** lo marco como conflicto y lo elevo al usuario.
2. **Con la lectura amplia** (recomendada), #228 previene la cancelación de una habilidad cuya fuente es una carta de tipo Aliado o Tótem:
   - usada desde el juego, la Mano o el Cementerio;
   - aunque la fuente haya salido del juego (p. ej. como coste) antes del Paso D del cancelador.
3. **Qué tipo cuenta.** Si la fuente cambia de zona o de tipo, lo estable es el tipo que tenía al usar la habilidad (Paso A). Coincide con «se consideran las características que tenía la carta en su zona de origen» (`08:99-101`) y con la permanencia de las condiciones desde el A (`08:109-111`). Con fuentes que no se movieron, coincide con ECL-018 («el tipo en ese momento»).
   - Un Oro convertido en Aliado que usó su habilidad siendo Aliado → cubierto.
   - #152 convertido en Oro que usa una habilidad siendo Oro → no cubierto.

   Confianza baja en este punto.
4. **Lo que no cambia:**
   - #228 debe estar en juego para usarse (`07:45-46`) y su coste «Desterrarlo» exige que pueda salir del juego (P2);
   - la respuesta debe ser aplicable (`08:460-466`): debe haber una cancelación en curso de una habilidad de Aliado o Tótem;
   - las partes ligadas a la anulación siguen siendo las de ECL-005 Q13.2 / CP-084;
   - puede cubrir habilidades propias o rivales (no dice «oponente»).
5. **Caso límite:** un segundo Serafín puede prevenir la cancelación de la habilidad del primero, cuya fuente ya está en el Destierro (salió como coste). Con el adoptado no puede; con la lectura amplia, sí.

### Respuesta
- **Criterio vigente:** solo se cubre la fuente **en juego** (ECL-025 P7 adoptado). Sigue en vigor hasta que decida el usuario.
- **Lectura que recomiendo** (conflicto elevado, confianza media-baja): #228 cubre la cancelación de cualquier habilidad cuya fuente fuera un Aliado o Tótem al usarla (Paso A), tanto si se usó desde la Mano o el Cementerio como si la fuente ya salió del juego.

### (c) Contrato técnico sugerido (solo si el usuario adopta la lectura amplia)
- En `Game._objetos_anular_cancelar_previstos`, la cancelación cubierta por #228 se identifica por el marco de la habilidad cancelada: `marco.tipo_fuente_en_paso_a in {"aliado", "totem"}`, capturado al declarar la habilidad. No se mira la zona actual de la fuente.
- Revisar CP-084 (versión documental nueva) y reemplazar la prueba que fija «solo en juego».

### Confianza
**Media-baja** para la lectura amplia, **baja** para el momento en que se fija el tipo. El adoptado también es de confianza media-baja.

### Alternativas descartadas o en conflicto
- **Mantener «solo en juego»** (vigente). Es coherente con una lectura literal de `08:14-15` aplicada a «un Aliado o Tótem», pero los argumentos (i) a (iii) la debilitan. Riesgo si la correcta fuera la amplia: #228 no protegería #132, #159 ni a otro Serafín. El impacto en el catálogo es pequeño.
- **Usar el tipo actual de la fuente fuera del juego (el impreso).** Es más simple. Difiere solo con fuentes convertidas que salieron del juego.

### ¿Debe cambiar el motor?
**Solo si el usuario adopta la lectura amplia.** Si no, no.

### Casos de prueba
1. P0 usa #132 Jared desde su Cementerio («Desterrarlo … y pagar un Oro para que un Aliado que controles…»). P1 la cancela con #235 Lanza Argenta («Destruir esta Arma para cancelar una habilidad»). En el Paso D de Lanza, P0 tiene #228 en juego.
   - Con el adoptado: #228 no se ofrece.
   - Con la amplia: se ofrece. Si P0 lo usa, Jared se resuelve y la cancelación queda prevenida.
2. Tótem fixture con «Destiérralo para Robar una carta», cancelado → #228: no se ofrece con el adoptado; sí con la amplia.
3. Dos Serafín de P0: P1 cancela la prevención del primero → el segundo puede prevenir solo con la amplia.
4. Habilidad de un Arma cancelada → #228 no se ofrece en ninguna de las dos lecturas.
5. #228 bajo «no puede salir del juego» (#085) → no se ofrece en ninguna.
6. La fuente fue un Oro convertido en Aliado que usó su habilidad como Aliado y luego salió del juego → cubierta con la amplia (tipo del Paso A).
7. Consultas puras en todos los casos.

---

## Resumen de respuestas

| # | Respuesta corta | Confianza | ¿Cambia el motor? |
|---|---|---|---|
| 1 | Requieren tipo las habilidades que designan a la carta por su tipo («este Aliado», «el portador»…). #151 y #152 como Oro no pueden usar «convierte este Aliado». El resto se conserva | Alta (explícito) / media-baja (continuas sin tipo) | Sí: `requiere_tipo` |
| 2 | Restricción absoluta: ningún efecto, verbo, destrucción ni coste la saca del juego. No es candidata de costes y no puede pagar un autocoste. Los globales la omiten. Desaparece con el silencio (el marcador no) | Alta / media-alta (costes) | Sí: predicado único y continua |
| 3 | Sí, un Talismán no de respuesta. Objetivos en su propio Paso A dentro del E de Miguel. Reducción B1 con el menor de los mínimos (0), sin subir el coste. El B1 es su coste para anular. No es «sin pagar su coste» | Alta / media | Sí (estructural): Mano por efecto y `reduccion_coste` |
| 4 | Sí (ya adoptado, ECL-014 Q4): desde el Cementerio propio, si la respuesta es aplicable, pagando su coste sin alternativos y al Destierro aunque se anule | Media-alta | Sí, sin urgencia |
| 5 | «que controles» = en juego, en cualquier zona. Va al Castillo de su dueño | Alta | No |
| 6 | Sale del juego: dispara «cuando salga del juego». «Tu Cementerio» solo si coincide con el del controlador. No es «Destruida» | Media-alta / media-baja | Sí, prioridad baja |
| 7 | Vigente: solo fuente en juego. Recomiendo cubrir toda habilidad de una fuente Aliado o Tótem (tipo del Paso A), en cualquier zona. Conflicto elevado | Media-baja | Solo si se adopta |

## Decisiones para el usuario

1. **P1 · Continuas que no nombran el tipo de la fuente** en una carta convertida (#152 como Oro: «Tus demás Aliados ganan 1 de Fuerza»). ¿Siguen funcionando? Recomiendo **sí**, por el literal «no pierde su habilidad» (`08:141`).
2. **P1 · Alcance de «requiere tipo».** ¿Solo la autodesignación explícita por tipo y los papeles exclusivos («el portador», «cuando ataque»)? Lo recomiendo así: es el criterio mínimo y auditable.
3. **P2 · Combate con «no puede salir del juego».** El Aliado no se destruye, pero ¿la diferencia de Fuerza se sigue asignando como con Indestructible? Recomiendo **sí** (analogía, media-baja). No afecta a #151.
4. **P3 · Cambio estructural:** autorizar la jugada por efecto desde la Mano de Talismanes (y de otras cartas con autorización de efecto) y la `reduccion_coste` en `jugar` (AGENTS.md §1.2).
5. **P3 · Una carta reducida a 0 por Miguel no se juega «sin pagar su coste»** (no aplica #208 ni CP-066). Recomiendo adoptarlo.
6. **P3 · #229 «Sólo puede jugarse pagando su coste impreso».** ¿Se excluye de Miguel por la reducción obligatoria? Recomiendo **sí** (conservador, confianza baja).
7. **P6 · Un Arma enviada al Cementerio por quedarse sin portador no es «Destruida»** (#231 no se dispara). Recomiendo **no es Destruida** (media-baja).
8. **P6 · «Cuando sea puesta en tu Cementerio»** (#235) con dueño distinto del controlador: ¿solo si cae en el Cementerio del controlador de la disparada? Recomiendo **sí** (baja).
9. **P7 · Conflicto con el criterio adoptado de ECL-025 P7** («#228 solo cubre fuentes en juego»). ¿Se mantiene, o se adopta la lectura amplia (cualquier zona, con el tipo de la fuente en el Paso A de la habilidad cancelada)? Recomiendo la **amplia** (media-baja). Si se adopta, hay que revisar CP-084.

Especialista Claude (modelo Claude Opus). Interpretación de IA; sin verificación oficial independiente.
