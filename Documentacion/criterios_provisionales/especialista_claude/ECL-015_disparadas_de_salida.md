# ECL-015 — Disparadas de salida: APNAP y Paso D para todas, controlador y mezcla obligatoria/opcional
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-09. Interpretación de IA; no ruling oficial.
Consulta origen: dudas 1–3 de `Documentacion/jugabilidad/F3_salida_apnap.md`.

## Pregunta
1. ¿Deben todas las disparadas de salida (y toda disparada) declararse, ordenarse por APNAP y abrir su Paso D, aunque en el lote no haya ninguna opcional?
2. Si sale del juego una carta cuyo controlador no es su dueño, ¿quién declara, ordena, evalúa condiciones, controla el Paso D y aplica el efecto?
3. Mezcla de obligatoria y opcional en una declaración: hay que seleccionar la obligatoria, y para omitir la opcional se reenvía la selección. ¿Hay algo que objetar?

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/07_habilidades.md:20-44` (tipos), `:46-65` (pasos A–E), `:66-71` (habilidades simultáneas).
- `docs/dar/secciones/06_jugar_cartas.md:23-27` (Pasos C y D al jugar).
- `docs/dar/secciones/08_glosario.md:99-105` (características al entrar o salir), `:106-122` (Condición), `:123-134` (Controlador), `:218-221` (Dueño).
- #172 Garras de Demonio (Arma): «Cuando salga del juego, tu oponente Bota dos cartas de su Castillo.»
- #257 Carcosa (Tótem): «[…] Al comienzo de tu turno y cuando salga del juego, tu oponente Bota cuatro cartas.»
- #124 Castiel (Aliado): «Cuando entra o sale del juego, puedes Barajar una carta oponente de coste 3 o menos. […]»
- Criterios: `F1_adopciones.md:20-22` (Q12), CP-001 (`CP-001*/caso.md:41,49`), ECL-014 Q3 (`ECL-014_agrupar_exhumar.md:69-76,109,141`), `F3_adopciones.md:54`, `F4_adopciones.md:8-12` (E.CONTROL), ECL-010 (`:139-150`), `F3_salida_apnap.md`.

## DAR literal (citas breves)
- 07:58-60: «Se disparan y resuelven todas las habilidades disparadas del jugador activo en el orden que su controlador elija. Luego […] del jugador oponente en el orden que él elija.» (igual en 06:23-25).
- 07:61-62: el Paso D se abre «comenzando por el oponente y de manera intercalada» para la habilidad utilizada; los pasos A–E son los de «utilizar una habilidad», sin distinguir activadas de disparadas (07:46-65).
- 07:67-71: ante disparadas simultáneas, el jugador activo «debe declarar todas las habilidades disparadas que utilizará (sólo si el estado de juego es el correcto […]) y utilizarlas en el orden que quiera. Luego su oponente puede declarar y utilizar las […] que quiera».
- 08:99-101: al entrar o salir, «se consideran las características que tenía la carta en su zona de origen».
- 08:124-125: el controlador de una carta en juego es «el jugador dueño de esa Zona».
- 08:133-134: «El controlador de un efecto es el jugador que utilizó la habilidad […]».
- 08:220-221: la carta va a la zona fuera del juego de su dueño, «independiente de quién la controlaba antes de salir del juego».

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- **F1 Q12** («Cada disparada tiene su propio Paso D»): adoptado y sin excepción para obligatorias. El camino histórico de las salidas sin opcional **no lo respeta**.
- **CP-001** (todas las obligatorias + subconjunto de opcionales, luego ordenar): se respeta y se confirma (Q3).
- **ECL-014 Q3** (contrato técnico punto 3: «Declaración opcional común con orden APNAP y Paso D» para `salida`; la salida la controla quien controlaba la carta antes de salir): la implementación actual lo aplica solo a lotes con opcional. No hay conflicto con el criterio; hay una aplicación parcial.
- **E.CONTROL (ECL-010)**: control = dueño de la zona; al salir, la carta va al dueño. No regula quién controla la disparada de salida; se respeta.

## Interpretación y razonamiento
**Q1.** El DAR no distingue disparadas obligatorias de opcionales, ni de entrada y de salida: toda disparada se «utiliza» con los pasos A–E (07:46-65), tiene su Paso D (07:61-62 y F1 Q12) y, si coincide con otras, se ordena por APNAP (07:58-60, 07:67-71). La opcionalidad solo decide si se declara, no si se ordena o abre Paso D. Por eso #172 y #257 (obligatorias) deben ordenarse frente a otras disparadas simultáneas y dar a ambos jugadores su ventana de respuesta (p. ej. cancelar la habilidad de Carcosa antes de que el rival bote cuatro). El camino histórico priva de esa ventana y fija un orden que el jugador debería elegir. Vale igual para toda disparada (comienzo de turno o fase, ataque, descarte…), no solo para la salida.

**Q2.** La disparada de salida se evalúa con la información de la carta en su zona de origen (08:99-101). En juego, el controlador de la carta era el dueño de la zona (08:124-125), es decir, el controlador previo. Quien «utiliza» la habilidad es ese jugador, y por tanto también es el controlador del efecto (08:133-134). La regla del dueño (08:220-221) solo fija el **destino físico** de la carta, y el propio texto lo separa del controlador previo («independiente de quién la controlaba»). Así que todo lo atribuible a la habilidad (declarar, ordenar en su bloque APNAP, condiciones del Paso A, costes, controlador del marco en el Paso D, efecto y «tu» / «tu oponente») corresponde al **controlador previo**. Atribuir el efecto al dueño invierte el sentido de #172/#257: si un rival controla Garras (Arma portada por un Aliado robado, E.CONTROL) y esta sale, «tu oponente Bota dos» debe recaer en el dueño de Garras, no en quien la controlaba. Hoy el motor hace botar al controlador previo, al revés de esta lectura. Una salida desde una zona privada (mano o Castillo) no es una salida del juego, así que el caso no se plantea allí.

**Q3.** El DAR exige utilizar las disparadas obligatorias «sólo si el estado de juego es el correcto» (07:68-69) y deja las opcionales a elección («las que quiera», 07:70-71). Que la interfaz exija marcar la obligatoria es una formalidad de CP-001, no una regla nueva, siempre que: (a) una obligatoria **no utilizable** (sin objetivo, condición incumplida, silenciada antes de su Paso A, coste imposible) no se exija ni bloquee la declaración; (b) una selección que omita una obligatoria utilizable se rechace sin mutar estado, log ni RNG; (c) reenviar la selección como confirmación sea idempotente y no duplique ni reordene. No hay objeción reglamentaria.

## Respuesta
1. **Sí.** Toda disparada, obligatoria u opcional y de cualquier evento, se declara (las obligatorias de forma automática), se ordena por APNAP dentro de su bloque si hay más de una del mismo jugador y abre su propio Paso D. **El motor debe cambiar**: el camino histórico de `disparar_salidas_lote` sin opcionales (y cualquier otro despachador que resuelva disparadas sin Paso D) viola F1 Q12 y 07:58-71. Se esperan cambios en las huellas de #172, #257 (también en `oleada1_turno.json`), Samyaza de `oleada1_continuas.json` y en otras salidas.
2. **El controlador previo** (quien controlaba la carta justo antes de salir) en todo: declaración, orden, condiciones, costes, controlador del marco en el Paso D y efecto, incluido el sentido de «tu» y «tu oponente». El dueño solo determina la zona de destino. **El motor debe cambiar** en el efecto y en `d_controlador`, que hoy usan al dueño.
3. Sin objeción, con las salvaguardas (a)–(c) de la interpretación.

## Confianza: Q1 alta | Q2 media | Q3 alta
- Q1: el texto de 07:58-71 es general y F1 Q12 ya está adoptado.
- Q2: se basa en 08:133-134 y 08:99-101 por inferencia. El DAR no dice expresamente quién controla una disparada de una carta que ya no está en juego.
- Q3: es un detalle de interfaz coherente con 07:67-71 y CP-001.

## Alternativas descartadas y riesgo si fueran las correctas
- **Q1, obligatorias sin Paso D** (como «efectos de estado»): el DAR no tiene esa categoría para las disparadas. Si fuera correcta, se abrirían ventanas de respuesta de más; el riesgo es bajo (permite cancelar algo que no debía poder cancelarse).
- **Q2, el dueño como controlador** (lectura actual del efecto): se apoyaría en 08:220-221, pero esa regla habla de zonas, no de efectos. Si fuera correcta, el motor de hoy acierta en el efecto pero yerra en la declaración, que sería entonces del dueño. El riesgo afecta solo a cartas robadas (Gabriel, Belcebú, Leviathan o Armas que siguen al portador) que salen del juego.
- **Q2, mezcla actual** (declara el controlador previo y aplica el efecto el dueño): incoherente con 08:133-134, porque el controlador del efecto es quien utilizó la habilidad. Se descarta.

## Contrato técnico sugerido para el motor (no normativo)
1. `disparar_salidas_lote` envía **siempre** el lote a `_continuar_disparadores_entrada` (verbo `salida`). Las obligatorias se autoaceptan. La elección ORDEN solo se pide si el bloque de un jugador tiene 2 o más tareas, y la de declaración solo si hay alguna opcional declarable. Cada tarea pasa por `_disparar` con su Paso D. Se aplica lo mismo a cualquier otro despachador de disparadas que hoy las resuelva en línea.
2. La tarea de salida guarda `controlador_previo`, y ese valor se usa en la declaración, el bloque APNAP, las condiciones del Paso A, los costes, el `d_controlador` del Paso D y el `jugador` del efecto («tu oponente» = rival del controlador previo). El evento `salida_dispara` conserva `dueno` y `controlador_previo`.
3. Cuando una salida no tiene controlador previo (no estaba en juego), se mantiene el dueño. Es un caso defensivo.
4. Declaración mixta: rechazar sin mutar si se omite una obligatoria utilizable; no exigir las obligatorias no utilizables; la confirmación por reenvío es idempotente.
5. Si ya hay un CP que lo cubra, se registra con él; para Q2 conviene un CP nuevo (controlador de la disparada de salida).

## Casos de prueba sugeridos (entrada → resultado esperado)
1. Carcosa #257 (A) es destruida en el turno de A, sin opcionales en el lote → se abre el Paso D de su salida y B puede responder (cancelar) antes de botar cuatro.
2. #172 y #257 de A salen a la vez → A elige el orden; dos Pasos D, uno tras cada Paso C.
3. Salidas obligatorias de A y de B a la vez, en el turno de B → primero resuelve el bloque de B (activo) y después el de A.
4. B controla a Garras #172 de A (portada por un Aliado robado) y Garras es destruida → declara y ordena B; el `d_controlador` del Paso D es B; quien bota dos es **A**; Garras va al Cementerio de A.
5. Castiel #124 de A, controlado por B, sale → B decide si lo usa y elige una carta del rival de B (es decir, de A) de coste 3 o menos.
6. Lote con obligatoria + opcional y una selección que omite la obligatoria → se rechaza sin cambiar estado, log ni RNG. Si la obligatoria no tiene objetivo legal, no se exige.
7. Consulta pura (`acciones_legales`) con la declaración u ORDEN pendiente → sin mutación.
8. Disparada obligatoria sola de comienzo de turno → abre su Paso D (regresión de Q1 generalizado).

## Preguntas que solo el usuario puede decidir (si las hay)
- **U1 (alcance):** ¿se generaliza Q1 a todas las disparadas (comienzo de fase o turno, ataque, descarte) en esta etapa, o solo a la salida? Cambia muchas huellas y escenarios del Paso D.
- **U2 (Q2, confianza media):** confirmar el controlador previo como controlador del efecto de la salida, porque invierte el resultado actual en las cartas robadas.
