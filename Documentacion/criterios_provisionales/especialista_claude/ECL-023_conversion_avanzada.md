# ECL-023 — Conversión avanzada: expiración, concesiones y conversión al resolver un Talismán
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-18. Interpretación de IA; no ruling oficial.
Consulta origen: DUDAS de `Documentacion/jugabilidad/F3_etapa_7A.md` (2, 4, 5; 1 y 3 de paso), `F3_etapa_7B.md` (1, 2, 6, 9) y `F3_etapa_7C.md` (1–6, 8).

## Pregunta
1. Expiración de una conversión temporal: (a) ¿se comprueban copias/«Única»/capacidad de estar en juego al recuperar el tipo? (b) ¿la reubicación reinicia «una vez por turno»?
2. Concesiones: (a) ¿una conversión posterior retira la habilidad concedida por otra anterior? (b) concesión sobre carta silenciada o protegida; (c) «su coste» en #143; (d) «tu» en un texto concedido (#289).
3. Talismán que se convierte al resolver: (a) efecto abortado o parcial; (b) ¿es entrar en juego? (límites «un X por turno», «cuando entre/pongas en juego»); (c) exhumado; (d) prohibiciones de convertir sobre el propio Talismán; (e) «tu zona» si quien lo juega no es el dueño.

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/08_glosario.md:85-102` (Copia), `:106-114` (Condición), `:123-134` (Controlador), `:135-144` (Convertir), `:145-153` (Coste), `:233-248` (Exhumar).
- `06_jugar_cartas.md:27-38` (Paso E; cartas siendo jugadas). `07_habilidades.md:9-17` (7.1), `:22-25` (Única = construcción), `:72-77` (7.4, el negativo prevalece), `:78-84` (7.5). `05_fases.md:118-120` (paso c de la Fase Final). `03_tipos_de_carta.md:16-18` (Talismanes).
- Cartas: #143 Puerta del Firmamento, #289 Los Olvidados, #275 Aniquilar Titanes, #151 Azi Demoniaco, #152 Azi del Abismo, #288 Lucha Celestial, #114 Los Siete Sellos, #238 Brujas de Belial, #046 Libro de Revelaciones, #013 Asmodeus, #123 Ángel Raziel, #003/#034 Rafael, #004/#054 Uriel, #091 Lilith, #179 Wyrm de la Plaga, #193 Expulsar del Edén, #260 Supremacía Kaiju, #300 Lucifer, el Caído, #224 Abu Simbel.
- Motor (solo lectura): `myl/engine/game.py:1734-1760` (`coste_efectivo`: coste de *jugar* la carta ahora), `:1856-1860` (`coste_en_juego`, CP-044), `:11953-12030` (`_finalizar_talisman_jugado`: error/aborto anulan la conversión); `efectos.py:3167`, `:4822`, `:5002` (orígenes reglamentarios de `abortar`, p. ej. «mirar bloqueado»).

## DAR literal (citas breves)
- Convertir: «el nuevo tipo reemplaza a todos los otros tipos anteriores» (`08_glosario.md:139-140`); «no pierde su habilidad, pero no podrá utilizar sus habilidades que requieran… un tipo diferente» (`:141-142`).
- Coste: «En cualquier Zona de juego y fuera de él, las cartas mantienen su coste impreso» (`:150-151`); la referencia al coste es «al coste de Oro» (`:152-153`). El coste modificado de B1 es el «de la carta que se está jugando» (`06_jugar_cartas.md:15-18`).
- Copia: «al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad» (`08_glosario.md:101-102`); para disparar entradas «se consideran las características que tenía la carta en su zona de origen» (`:99-101`).
- Controlador: «Al jugar una carta, esa carta entra bajo el control de quien la jugó… a la Zona dentro del juego correspondiente a su tipo» (`:129-131`); controlador del efecto = quien jugó el Talismán o usó la habilidad (`:133-134`).
- 7.4: «entre ganar una habilidad y perder esa habilidad, el negativo es perderla» (`07_habilidades.md:73-75`). 7.1: efectos «en medida de lo posible» (`:9-11`).
- Talismán: «resuelve su efecto y es puesto en el Cementerio de su dueño a menos que indique lo contrario» (`06_jugar_cartas.md:31-33`).
- Exhumar es condición (`08_glosario.md:237`); los Talismanes «se Destierran al jugarse mediante… Exhumar» (`:241-242`), «incluso si son Anulados» (`:247-248`); las condiciones que cambian la zona actúan como reemplazo del destino al terminar E (`:112-114`).
- El DAR no trata la expiración de una conversión, la superposición de concesiones ni la conversión de la propia carta al resolverse.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- D3 + ECL-008 P1 (mover dentro del juego reinicia «una vez por turno»; efectos con duración se conservan): se respeta; además coincide con `08_glosario.md:101-102`.
- ECL-008 D1/D4/D5/P3, CP-071/072/074/075/076: se respetan; en 2(c) se precisa la función de coste (ver conflicto C1).
- ECL-022 Q2/Q5 y U2 (protección sobre el tipo resultante; sin límites de copias; `turno_entrada_juego` en toda entrada): se respetan.
- E.COSTE0 / CP-044 (un Oro no tiene coste; en juego, impreso + modificadores continuos): se aplica a 2(c) y a «coste 2 o menos» de #289.
- ECL-005 Q8 y F1 (#275 «cuando se resuelva» se aplica si resuelve sin efecto, no si se anula), ECL-009 (exhumado → Destierro), ECL-012 Q9 («sólo puedes poner en juego un X por turno» cubre cualquier entrada): se respetan.
- **C1 (conflicto técnico, no de criterio):** CP-076 dice «coste vigente», pero el motor usa `coste_efectivo` (coste de *jugar* la carta, con reducciones de B1 como #123), no `coste_en_juego` de CP-044.
- **C2 (precisión de CP-077):** el título «SIN-ETB» se lee como «no hay entrada»; este dictamen sostiene que **sí es una entrada en juego**, evaluada con las características de origen (Talismán). El resultado coincide en todo el catálogo salvo el caso de #300 (ver 3b).

## Interpretación y razonamiento
**1(a).** «Única» y el máximo de copias son de construcción (`07_habilidades.md:22-25`); «solo puedes controlar una copia» cuenta por nombre, que no cambia al expirar (ECL-022 Q5). Expirar no es entrar: no se comprueba nada de eso. Todo tipo impreso de Aliado, Tótem u Oro puede estar en juego, así que el único problema real sería recuperar un tipo **sin zona propia en juego**: Talismán (`03_tipos_de_carta.md:16-18`) o Arma sin portador. No hay ninguna en el catálogo (las temporales son #143, #151, #152, todas de Aliado/Tótem). Lo conservador es no admitir hoy esas conversiones temporales en lugar de inventar un destino. Si llegaran, la analogía más próxima es la salida del juego al Cementerio del dueño (confianza baja).
**1(b).** La reubicación es un cambio de zona dentro del juego; por D3 + P1 y por la letra de `08_glosario.md:101-102`, reinicia el contador. En la práctica no tiene efecto con los momentos actuales: en el paso c de la Fase Final el turno termina y «hasta tu próximo turno» expira al comenzar un turno nuevo, cuando los contadores ya se reinician. Varias expiraciones simultáneas: el orden es irrelevante salvo por disparadas (p. ej. Armas al Cementerio), que van por el bloque ordinario APNAP. Si una expiración ocurriera en Batalla (no posible hoy), se aplica CP-073.
**2(a).** La concesión forma parte de la habilidad de la carta, y la carta convertida «no pierde su habilidad» (`:141`). Lo único que reemplaza la nueva conversión es el **tipo** (`:139-140`). Por tanto las concesiones coexisten, cada una con su duración; solo una conversión «sin habilidad» las suprime mientras dure (D1). Las concedidas que requieran otro tipo no se pueden usar (`:141-142`).
**2(b).** Con la carta silenciada, el tipo cambia y la concesión queda suprimida mientras dure el silencio (7.4, negativo prevalece; D1); vuelve si la conversión aún está vigente cuando el silencio termina. Un silencio permanente la suprime para siempre. Con «no puede perder su habilidad» la concesión se recibe (ganar no es perder) y queda protegida como el resto de la caja. La protección condicional se evalúa sobre el tipo y la zona resultantes (ECL-022 Q2: #046 deja de proteger fuera de la Reserva; #064 y #224 según el tipo).
**2(c).** Literalmente es el coste de Oro impreso (`:150-153`). CP-044 añade los modificadores continuos **en juego** (#013 Asmodeus, Regla de Oro). No cuentan las reducciones o aumentos de B1, que solo existen mientras se juega la carta (`06:15-18`; p. ej. #123 Raziel «si no controlas Aliados, reduce su coste»), ni los recargos de B2. Un Tótem sin coste impreso (un Oro convertido en Tótem por #288) no tiene coste (E.COSTE0) → Fuerza 0 (`08_glosario.md:143-144`). Los Olvidados convertido en Tótem tiene coste 1. Se fija al resolver (CP-076).
**2(d).** La habilidad concedida es una habilidad de la carta y la usa quien la controla (`:133-134`): «tu» es el **controlador actual** de la carta, no quien la convirtió. Si cambia de controlador, cambia el «tu». En #289 la carta oponente convertida dispara en la Vigilia de su controlador y roba el jugador de #289.
**3(a).** El disparador es que el Talismán «se resuelva» (ECL-005 Q8). Un aborto reglamentario (una parte que el estado no permite, p. ej. «mirar bloqueado», `efectos.py:4822`) es resolver «en medida de lo posible» (7.1): el Talismán se resolvió y debe convertirse, como en «sin efecto» (F1). Solo la anulación y la derrota lo impiden. Un `error_de_efecto` (fallo técnico del motor) queda fuera de las reglas: mantener el Cementerio como salvaguarda es aceptable.
**3(b).** Es una entrada en juego. La carta pasa de una zona fuera del juego (donde estaba siendo jugada, `06:34-36`) a una zona en juego bajo el control de quien la jugó (`08_glosario.md:129-131`). No es CP-071, que trata cartas que ya estaban en juego. Cuenta para «sólo puedes poner en juego un X por turno» (ECL-012 Q9; por nombre, así que ninguna carta del catálogo se ve afectada) y fija `turno_entrada_juego` (U2). Las disparadas de entrada leen las características **de origen** (`:99-101`), es decir, un Talismán. Por eso no la cuentan #179 («un Oro entre»), #193 («Aliado o Tótem») ni #260 («Oro que ponga»), y el Talismán no tiene ETB propio. Sí activaría un filtro por zona de origen: #300 «una carta de un Cementerio entre en juego bajo tu control», si el Talismán se jugó desde el Cementerio por un efecto que no sea Exhumar (CP-067).
**3(c).** El Destierro de Exhumar es una condición fijada en A que rige hasta E (`:109-114`, `:241-242`) y prevalece incluso sobre la anulación (`:247-248`). «Conviértelo» es un efecto de la caja. Lo más conservador es que prevalezca la condición del juego, como ya adoptó ECL-009: Destierro, sin conversión (confianza media).
**3(d).** Las prohibiciones del catálogo no alcanzan al Talismán: #114 solo se protege a sí misma, #238 protege a un Aliado y #046 protege a «los demás Oros». En el instante de convertirse, la carta es un Talismán siendo jugado, no un Oro. Una prohibición universal futura que lo alcanzara prevalecería (7.4): no se convertiría e iría al Cementerio (`06:31-33`). Que se salte la regla de no interactuar con una carta siendo jugada está justificado: es su propio texto.
**3(e).** «Tu» es el controlador del efecto, quien jugó el Talismán (`:133-134`), y la carta entra bajo su control (`:129-131`). Al salir del juego va a la zona de su **dueño** (`:131-132`). Riesgo marginal: con #224 Abu Simbel en juego no se impide, porque entrar al jugarla no es «ganar el control» (confianza baja).

## Respuesta
1. (a) No se comprueban copias ni «Única». Si el tipo recuperado no tiene zona en juego (Talismán o Arma sin portador), no admitir esa conversión temporal hasta que una carta lo necesite. (b) Sí reinicia (D3 + P1 + `08:101-102`); hoy no tiene efecto práctico.
2. (a) Coexisten, cada una con su duración. (b) Silenciada: se concede pero queda suprimida mientras dure el silencio. Protegida: se concede y queda protegida, según el tipo resultante. (c) Coste en juego de CP-044: impreso más modificadores continuos, sin B1 ni B2; sin coste → Fuerza 0. (d) El controlador actual de la carta.
3. (a) Se convierte también tras un aborto reglamentario o un cumplimiento parcial; no tras una anulación ni una derrota; tras un error técnico, Cementerio. (b) Sí es entrar en juego: cuenta para los límites por nombre y para `turno_entrada_juego`, y las disparadas de entrada miran sus características de Talismán de origen. (c) Destierro. (d) No le afectan las del catálogo; una prohibición que sí lo alcance impide la conversión → Cementerio. (e) Quien lo jugó; al salir del juego va a la zona de su dueño.

## Confianza: 1a alta (copias), baja (tipo sin zona) | 1b alta | 2a media-alta | 2b media-alta | 2c media (CP-044 manda sobre la letra) | 2d media-alta | 3a media | 3b media (entrada), media-baja (características de origen para disparadas ajenas) | 3c media | 3d alta (catálogo), baja (universal) | 3e alta

## Alternativas descartadas y riesgo si fueran las correctas
- 2(a) «la última conversión sustituye las concesiones»: el texto solo reemplaza tipos. Riesgo: #288 sobre un Azi convertido perdería su texto; cambio localizado.
- 2(c) coste impreso puro: ignoraría #013, que CP-044 ya adoptó. «Coste de jugar ahora» (lo que hace el motor): incluye reducciones que solo existen al jugar.
- 3(a) no convertir tras un aborto: trata un cumplimiento parcial legal como si fuera una anulación.
- 3(b) «no es entrada» (lectura actual de CP-077): falla solo con #300 desde el Cementerio y en los límites por nombre. Riesgo bajo.
- 3(c) convertir aunque esté exhumado: contradice `08:241-242` y ECL-009.

## Contrato técnico sugerido para el motor (no normativo)
- **Debe cambiar:**
  1. `_fuerza_de_conversion` (`fuerza: "coste"`) debe usar `Game.coste_en_juego(carta)` (None → 0), no `coste_efectivo - coste_adicional_total` (C1).
  2. `_finalizar_talisman_jugado`: no anular la conversión cuando `abortado` sea reglamentario y no haya derrota; mantener la anulación en `error`. Si `abortar` mezcla ambos orígenes, separar la marca.
  3. Validación de `convertir` temporal: rechazar (`ErrorDeEfecto`) si el tipo impreso de la carta es Talismán o Arma.
- **Opcional (C2):** en la conversión al resolver, emitir la entrada con «características de origen» para los oyentes de entrada en lugar de suprimirlos. Hoy solo afecta a #300.
- **Sin cambios:** 1(a) copias, 1(b), 2(a), 2(b), 2(d), 3(c), 3(e). 3(d): `forzar=True` es aceptable en el catálogo; si se quiere robustez, evaluar `_puede_convertirse` con el tipo Talismán.

## Casos de prueba sugeridos (entrada → resultado esperado)
1. #151 convertido; expira al comenzar el turno del controlador → vuelve a Defensa, sin comprobación de copias; su activada vuelve a estar disponible ese turno.
2. Conversión temporal sobre una carta de tipo impreso Talismán o Arma → `ErrorDeEfecto`; el estado y el log no cambian.
3. #288 da a un Tótem una habilidad permanente; después #143 lo convierte en Aliado → conserva Indesterrable y la activada; Fase Final c: vuelve a Tótem con la concesión de #288.
4. Una conversión «sin habilidad» posterior → suprime la concesión de #288 mientras dure; al expirar, vuelve.
5. Concesión sobre una carta con silencio «hasta tu próximo turno» → no usable; tras expirar el silencio, usable si la conversión sigue vigente.
6. Concesión sobre un Aliado con #224 en juego, convertido en Tótem → la protección no aplica al Tótem; un silencio posterior la suprime.
7. #143 sobre un Tótem de coste 2 con #013 rival en juego → Fuerza 3; con #123 «reduce su coste» → Fuerza 2 (sin B1); Oro convertido en Tótem por #288 → Fuerza 0.
8. #289 sobre una carta rival; en la Vigilia del rival → roba el jugador de #289; si cambia el control, roba el oponente del nuevo controlador.
9. #275 cuyo efecto aborta reglamentariamente → Oro sin habilidad en el Oro Pagado; anulado → Cementerio; derrota → sin conversión.
10. #275 resuelto con #179 del jugador en juego → #179 no se dispara; `turno_entrada_juego` fijado.
11. #289 jugado desde el Cementerio por un efecto con #300 en juego → #300 se dispara (si se adopta C2).
12. #275 exhumado → Destierro, sin conversión.
13. #275 con #046 en la Reserva → se convierte igualmente.
14. Talismán del rival jugado por mí → Tótem en mi Línea de Apoyo; al destruirse, va al Cementerio del rival.

## Preguntas que solo el usuario puede decidir (si las hay)
- **U1 (C2, 3b):** ¿la conversión al resolver es una entrada en juego con características de origen (recomendado; solo cambia #300 desde el Cementerio) o se mantiene «sin entrada» para los oyentes, como hoy en CP-077?
- **U2 (3a):** ¿se convierte tras un aborto reglamentario (recomendado), o solo tras una resolución completa o «sin efecto»?
- **U3 (2c):** ¿se confirma el coste en juego de CP-044 para «su coste» de #143 (recomendado), frente al coste impreso puro?

Especialista Claude
