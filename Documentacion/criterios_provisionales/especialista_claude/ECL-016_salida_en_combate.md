# ECL-016 — Disparadas de salida/destrucción surgidas en combate frente al daño al Castillo
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-11. Interpretación de IA; no ruling oficial.
Consulta origen: duda 1 de `Documentacion/jugabilidad/F3_ecl015.md` (orden salida-efecto frente al reparto de daño).

## Pregunta
Q1. Un Aliado (o el Arma que porta) es Destruido durante la asignación de daño de combate y tiene una disparada de salida/destrucción (#172 Garras de Demonio, #257 Carcosa, #296 La Serpiente del Edén, #231 Espada del Orden, #124/#203/#249/#258 «entra o sale»). ¿Cuándo se declara y resuelve respecto del daño al Castillo?
Q2. ¿Vale lo mismo para las disparadas que surgen del daño al Castillo (Botar) y de la entrada al Cementerio?

## Fuentes consultadas
- `docs/dar/secciones/05_fases.md:92-110` (C4 y C4.1); `05_fases.md:64-67` (bloqueador que sale antes de la asignación).
- `07_habilidades.md:45-65` (pasos A–E), `:66-71` (simultáneas).
- `08_glosario.md:51-56` (Botar = daño; de una en una), `:188-198` (Daño de Combate), `:214-217` (Destruir = sale del juego), `:426-431` (daño de combate en un solo paso), `:572-599` (Anexo 2: secuencias; Seiryu se dispara «Finalmente», tras resolver Bifrost).
- `02_zonas.md:11` (Castillo vacío = derrota en cualquier momento); `03_tipos_de_carta.md:13` (el Arma sale con su portador).
- Cartas: #172, #257, #296, #231, #124, #203, #249, #258; daño: #007/#048, #032, #108, #148, #177 («cuando haga daño de combate»), #052, #075, #082, #084, #074 («cuando haga daño»); Castillo/Cementerio: #041 Visión de Enoc, #251 La Ira de Dios, #112 Diadema Angelical, #235 Lanza Argenta; escudos #089, #194, #233, #281.

## DAR literal (citas breves)
- 05:99-101: «c.- Se aplican las Reglas de Asignación de Daño de Combate. d.- Se disparan y resuelven todas las habilidades que interactúen con el Daño de Combate o con Aliados destruidos en Batalla.»
- 05:103-106: en C4.1 la destrucción del bloqueador y el daño al Castillo forman una sola regla; el daño «pasará al Castillo oponente como un solo daño total».
- 08:427: «El daño de combate se asigna una sola vez, en un solo paso».
- 08:599: en el ejemplo de Bifrost, la disparada de entrada de Seiryu se dispara «Finalmente», tras terminar de resolverse el efecto en curso.

## Criterios del proyecto relacionados
- ECL-015 Q1 (usuario): toda disparada se declara, se ordena por APNAP y abre su propio Paso D. **Se respeta.**
- ECL-015 Q2 (usuario): la salida la controla quien controlaba la carta al salir. **Se respeta.**
- Ventana de evento en combate entre C4.b y C4.c (F3_adopciones:32). **Se respeta**: es anterior a C4.c y no cambia nada aquí.
- D16 (escudos de daño solo por daño) y D17 (la derrota corta el efecto de inmediato). **Se respetan.**
- La duda 1 de F3_ecl015 no es un criterio adoptado, sino una nota de implementación. Ver el conflicto en «Respuesta».

## Interpretación y razonamiento
El DAR da al paso C4 un orden propio y explícito: en c se aplican las reglas de daño (destrucciones y daño al Castillo, todo junto en C4.1) y en d se disparan las habilidades ligadas al daño de combate «o con Aliados destruidos en Batalla». Una salida por destrucción en combate es justo eso, una habilidad que interactúa con un Aliado destruido en Batalla. Por eso pertenece a C4.d, que empieza cuando C4.c ha terminado entero. Dos textos refuerzan esta lectura. El daño es «un solo daño total» asignado «en un solo paso» (05:106, 08:427), así que no hay un punto intermedio en el que una disparada pueda interrumpirlo. Y el Anexo 2 (08:599) muestra que la disparada nacida durante un efecto espera a que ese efecto termine. El Anexo 2 también describe disparadas «en medio» de una habilidad (08:573), pero eso pasa en el paso C de una habilidad que se está utilizando, y el combate no es una habilidad. La regla específica de C4 prevalece.

Las disparadas de «cuando haga daño (de combate)» y las de Botar por daño de combate (#041, #251, #112, #235) también nacen en C4.c. Todas se acumulan y se declaran juntas en C4.d, en un único bloque APNAP (07:66-71). Los escudos (#089, #194, #233, #281) no son disparadas: modifican el propio Botar mientras ocurre, como reemplazo dentro de C4.c (D16).

El daño directo (Botar por efecto, por ejemplo el de Garras o Carcosa al resolverse en C4.d) sigue el mismo principio que el Anexo 2. Las disparadas que nacen de ese Botar se declaran cuando termina de resolverse el efecto que botó, nunca entre carta y carta. Como forman una secuencia (08:572-577), se usan antes de pasar a la siguiente disparada pendiente del bloque original. Esta última parte es inferencia.

## Respuesta
**Q1.** El reparto de daño no se interrumpe. Primero se completa C4.c entero: todas las destrucciones, la salida de las Armas portadas y el daño total al Castillo, con los escudos aplicándose durante el Botar. Después, en C4.d, se declaran todas las disparadas surgidas en C4.c en un solo bloque APNAP: primero las del jugador activo (atacante), en el orden que elija, y luego las del defensor. Cada una abre su propio Paso D y resuelve en su Paso E. Si el Castillo del defensor se vacía en C4.c, la partida termina en ese instante (02:11) y C4.d no llega a ocurrir.
- **Lo que el motor debe cambiar:** el modo `siempre`, donde la salida resuelve tras el daño, coincide con el DAR. El camino `solo_si_hay_respuesta` sin respuestas, donde la salida resuelve antes del daño, lo contradice. El orden de resolución no puede depender de cómo esté configurada la ventana. Además, la declaración (Paso A) también debe hacerse en C4.d, no al destruirse la carta.

**Q2.** Sí, en combate es exactamente igual: las disparadas por Botar por daño de combate, por entrar al Cementerio y por «hacer daño» se declaran en el mismo bloque C4.d, junto a las de salida. Fuera del combate (daño directo, incluido el que provoca una salida en C4.d) se declaran cuando termina el efecto que botó o destruyó, y se usan antes de seguir con las disparadas pendientes. Pasar del Castillo al Cementerio no es salir del juego, pero la disparada sigue el mismo procedimiento de ECL-015 Q1.

## Confianza: alta en Q1 y en Q2 dentro del combate (texto expreso 05:99-101); media en el anidamiento con daño directo (inferencia desde el Anexo 2).

## Alternativas descartadas y riesgo si fueran las correctas
- *La salida resuelve antes del daño al Castillo* (comportamiento previo a ECL-015). Contradice 05:99-101 y 08:427. Si fuera la correcta, un Botar de Garras o Carcosa podría vaciar el Castillo del atacante antes de que el defensor reciba daño, lo que cambiaría quién gana en los finales ajustados.
- *Interrumpir el Botar carta a carta.* No hay base en el texto: los escudos son reemplazos, no disparadas.

## Contrato técnico sugerido para el motor (no normativo)
1. Durante C4.c, `disparar_salida_del_juego` y los eventos de daño o Cementerio solo encolan tareas `Disparador` con la información de la zona de origen (08:99-101). No declaran nada ni abren ventanas.
2. Al cerrar C4.c, si `st.ganador is None`, se abre C4.d. El coordinador recibe todas las tareas de la cola en un bloque APNAP, con ORDEN si un jugador tiene dos o más disparadas, y cada una pasa por su propio Paso D. Este orden debe ser el mismo con `siempre` y con `solo_si_hay_respuesta`.
3. Las disparadas que nazcan durante un Paso E se encolan como subsecuencia y se usan cuando ese efecto termina, antes de la siguiente tarea pendiente.
4. La Fase Final empieza solo cuando la cola de C4.d está vacía.

## Casos de prueba sugeridos (entrada → resultado esperado)
1. Un bloqueador del defensor porta #172. El atacante, de Fuerza 5, destruye al bloqueador, de Fuerza 2 → el defensor Bota 3 por combate y después el atacante Bota 2 por Garras. Mismo resultado en ambos modos de ventana.
2. Como el caso 1, pero al defensor solo le quedan 3 cartas en el Castillo → el defensor pierde en C4.c y Garras no llega a declararse.
3. Un Aliado atacante con Fuerza igual a la de su bloqueador. Ambos son destruidos y cada lado tiene una disparada de salida → el defensor no recibe daño; en C4.d se declara primero el bloque del atacante y después el del defensor, cada disparada con su propio Paso D.
4. El defensor bota #041 por daño de combate y un Aliado suyo con #296 es destruido → ambas disparadas forman el bloque del defensor en C4.d, con ORDEN para él.
5. En C4.d, Carcosa hace botar #251 al defensor y queda otra disparada pendiente del atacante → #251 se usa al terminar el Botar de Carcosa, antes de esa disparada pendiente.
6. #281 aparece durante el daño de combate → se deja de botar y se destierra dentro de C4.c; no genera ninguna disparada (D16).
7. Mientras hay ORDEN o declaración pendiente en C4.d, `acciones_legales` no muta estado, log ni RNG.

## Preguntas que solo el usuario puede decidir
- ¿Se confirma que el orden de C4.d no puede depender del modo de ventana? Para eso hay que cambiar el camino `solo_si_hay_respuesta`, y eso cambia huellas: el criterio previo a ECL-015 resolvía la salida antes del daño.
- ¿Se adopta la regla del caso 5 (una subsecuencia de disparadas nacida en un Paso E se usa antes de las pendientes del bloque)? Su confianza es media.
