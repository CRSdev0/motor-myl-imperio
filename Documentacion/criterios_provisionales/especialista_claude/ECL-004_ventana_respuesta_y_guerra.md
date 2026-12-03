# ECL-004 — Ventana de respuesta (Paso D) y prioridad en la Guerra de Talismanes
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no es un ruling oficial.
Consulta origen: F1/Q1, Q2, Q3, Q4 (`Documentacion/jugabilidad/F1_plan.md:61-70`)

## Pregunta

- **Q1.** En el Paso D de jugar una carta (`06_jugar_cartas.md:26-27`) o de utilizar una habilidad (`07_habilidades.md:61-62`), ¿«sólo una carta» significa una respuesta por jugador y ventana, o se alternan respuestas hasta que ambos pasen? ¿Puede responder también el controlador de la jugada original? ¿Una respuesta abre su propio Paso D?
- **Q2.** En la Guerra de Talismanes, ¿jugar un Talismán o activar una habilidad cede la prioridad al rival? ¿Cómo se reinicia el conteo de pases consecutivos? ¿Quién empieza?
- **Q3.** ¿Qué es una respuesta válida en el Paso D? ¿Solo lo que dice «en respuesta», o cualquier cosa que Anule, Cancele o Prevenga? ¿Puede usarse en D una habilidad activada o un Talismán que no tenga esa mención?
- **Q4.** ¿Puede el jugador sin turno jugar Talismanes y activar habilidades durante la Guerra? ¿Y en la Vigilia del rival, fuera de las ventanas de respuesta? ¿Cómo se leen «una vez en tu turno» y «una vez por turno» en esos momentos?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- DAR: `docs/dar/secciones/05_fases.md:27-39` (Vigilia), `:74-91` (C3, Guerra de Talismanes); `06_jugar_cartas.md:9-39` (pasos A–E); `07_habilidades.md:19-44` (tipos; prueba activada/disparada), `:45-65` (pasos A–E de una habilidad), `:78-88` (7.5, una vez por turno); `03_tipos_de_carta.md:16-19` (Talismanes); `00_cambios_recientes.md:26-31` (cambio 6, Respuesta); `08_glosario.md:29-35` (Anular), `:73-83` (Cancelar), `:106-122` (Condición), `:123-134` (Controlador), `:339-347` (Luego), `:412-423` (Prevenir, Redirigir), `:445-466` (Respuesta), `:572-603` (Anexo 2, secuencias).
- Cartas (`myl_vigilantes.sqlite`, tabla `cartas`): #001 Miguel, #003 Rafael, #008 Lucifer, #018 Guerra Celestial, #021 Gran Diluvio, #041 Visión de Enoc, #154 Abadón, #166 Canto de los Serafín, #206 Tumba de la Esperanza, #211 Santa Diestra, #228 Serafín, #231 Espada del Orden, #235 Lanza Argenta, #250 La Última Bestia, #258 Ciudad de los Césares, #280 Transformación.
- Proyecto: `Documentacion/jugabilidad/F1_plan.md`; `Documentacion/02_decisiones.md:42-53` (D3) y `:533`; `Especialista/RESOLUCION_REGLAS_6B.md:335-347` (D4); `Especialista/DICTAMEN_02_continuas_activadas.md:290-310`; `Especialista/COMPENDIO_REGLAS_IMPERIO_VIGILANTES.md:62, 85-91, 155, 366-368`; `Documentacion/criterios_provisionales/antecedentes_especialista_A/inventario.md` (sin entradas sobre esta materia).
- Código, solo lectura, para situar el contrato: `myl/engine/game.py:1006-1012`, `:4253-4266` (`_pasar_prioridad`), `:4288-4291`, `:4379-4391` (contador por `st.turno`), `:8629-8640` (`quien_decide`); `myl/engine/timing.py:72-89`.

## DAR literal (citas breves)

- **Paso D** (cartas, `06_jugar_cartas.md:26-27`): «Comenzando por el oponente y de manera intercalada, cada jugador podrá jugar sólo una carta o utilizar una habilidad "En respuesta", Anulación o prevención». En las habilidades (`07_habilidades.md:61-62`) dice lo mismo, con «cancelación o prevención».
- **Toda jugada recorre A–E** (`06_jugar_cartas.md:9`; `07_habilidades.md:50-65`): «Los pasos para jugar una carta son: …».
- **Anexo 2** (`08_glosario.md:579-586`): en el ejemplo, Jaculus usa su habilidad para anular un Talismán, y el Talismán queda anulado «si su habilidad no fue cancelada».
- **Guerra** (`05_fases.md:77-79`): «el jugador defensor tiene la prioridad … la prioridad se cede alternada entre ambos jugadores hasta que ambos decidan no jugar más Talismanes ni activar habilidades». En `:80-83`: quien no actuó «aún puede hacerlo cuando reciba nuevamente la prioridad … a menos que ambos jugadores hayan decidido no jugar cartas ni activar habilidades de manera consecutiva». En `:89-91`: «El jugador inactivo tiene la primera prioridad … hasta que ambos cedan prioridad de manera consecutiva».
- **Vigilia** (`05_fases.md:28`, `:39`): «Durante la Vigilia puedes jugar cartas de tu mano y utilizar habilidades». El paso 4 dice: «El jugador activo puede jugar cartas o utilizar habilidades». Los Talismanes «por regla básica sólo pueden jugarse en esta fase» (`:31-33`).
- **Activada o disparada** (`07_habilidades.md:37-44`): es activada la que puedes usar «en el momento en el que tú quieras dentro de la Vigilia o Guerra de Talismanes». El DAR pone como ejemplo de disparada «Puedes Descartar una carta para Anular un Talismán».
- **Respuesta** (`08_glosario.md:451-454`): «debe estar ocurriendo la acción a la que responde o que vaya a ocurrir no más allá del paso E». En `:460-466`: «No se puede jugar una carta que responda a una acción y haga algo más si no está ocurriendo la acción a la que se responde». Cambio 6 (`00_cambios_recientes.md:28-31`): de lo contrario la carta no puede jugarse en respuesta, «incluso si otra parte de su efecto pueda resolver más de un 0%».
- **Redirigir** (`08_glosario.md:418-419`): se hace «en el paso D … específicamente como una Carta "En Respuesta"».
- **Anular** (`08_glosario.md:31-32`): «Sólo se puede Anular una carta en el momento que es jugada y luego de que se hayan pagado todos sus costes».
- **7.5** (`07_habilidades.md:83-84`): «Todas las habilidades por regla general se pueden utilizar una vez por turno, a menos que se especifique lo contrario».
- **Copia** (`08_glosario.md:100-102`): al cambiar de zona, la carta es una copia distinta y «podría volver a utilizar una habilidad que ya utilizó ese mismo turno».

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **D3** (`02_decisiones.md:42-53`): «una vez por turno» se cuenta por instancia y se reinicia al cambiar de zona. **Se respeta** y se extiende a «una vez en tu turno».
- **`02_decisiones.md:533`**: hoy no existe jugar Talismanes ordinarios ni Guerra general. F1 levanta esa limitación por diseño. No hay conflicto reglamentario.
- **Antecedente D4** (`RESOLUCION_REGLAS_6B.md:335-347`, no vinculante): en el Paso D de jugar una carta, el oponente responde «únicamente con Anulación o prevención». **Es compatible pero incompleto.** Omite las cartas «En respuesta» que el DAR menciona expresamente y omite que el controlador también tiene turno («cada jugador»). Lo matizo; no lo contradigo.
- **Antecedente DICTAMEN_02, D14.2 y D14.4** (`:290-310`): la inmunidad se comprueba en el momento de cancelar o anular, en D. Es compatible y su detalle queda para Q13.
- **Antecedente Compendio** (`:62, 89-91, 366-368`): en la Vigilia el inactivo solo responde en D; en la Guerra empieza el defensor y se cambia de jugador «tras cada acción o pase». **Coincide** con lo que concluyo en Q2 y Q4. Es un antecedente sin verificación oficial independiente.
- El inventario A no contiene criterios sobre esta materia. Ningún CP adoptado trata la prioridad ni el Paso D.

## Interpretación y razonamiento

### Q1 — Alcance del Paso D

1. **«Cada jugador podrá jugar sólo una carta o utilizar una habilidad».** El sujeto es «cada jugador» y el cupo es «sólo una». Leído literalmente, cada jugador puede responder como máximo una vez por ventana, con una carta o una habilidad (no con ambas). «Comenzando por el oponente y de manera intercalada» fija el orden: primero el rival del controlador y después el controlador.
2. **Contraste con la Guerra.** Cuando el DAR quiere un bucle hasta que haya pases consecutivos, lo dice expresamente (`05_fases.md:78-83`, `:90-91`). En el Paso D no lo dice y pone un tope («sólo una»). Por eso descarto que D se alterne hasta dos pases.
3. **El controlador también puede responder.** «Cada jugador» lo incluye, y «intercalada» solo tiene sentido si hay al menos dos turnos de respuesta. Por ejemplo, un controlador puede usar #228 Serafín («prevenir que un Aliado o Tótem sea Anulado») sobre su propio Aliado, aunque ese caso concreto lo cubre mejor el D anidado (punto 4).
4. **Respuesta a la respuesta.** Una respuesta consiste en jugar una carta o utilizar una habilidad, y el DAR no exime a ninguna de las dos de los pasos A–E. Por tanto, cada respuesta tiene su propio Paso D, en el que empieza el rival de quien responde. El Anexo 2 lo confirma (`08_glosario.md:579-586`): la habilidad de Jaculus, que anula, puede a su vez ser cancelada, y el ejemplo describe procesos que se anidan uno dentro de otro. La contrarrespuesta sale de esta anidación, no de que una misma ventana admita varias respuestas.
5. **Orden temporal.** Si el oponente responde, su respuesta se resuelve entera (de A a E, con su propio D) antes de que el controlador reciba su turno en el D exterior. Esto es inferencia: el DAR no dice cuándo se resuelve una respuesta, pero el modelo de procesos anidados (Anexo 2: «antes de resolver las primeras dos») lo exige. Cuando el controlador llega a su turno, puede reaccionar con información completa.
6. **Pasar consume el turno.** Si el oponente no responde y luego el controlador sí, el oponente no recupera su turno en esa ventana. Puede reaccionar en el D anidado de la respuesta del controlador, donde empieza él.

### Q2 — Prioridad en la Guerra

1. **Quién empieza.** El texto es literal y aparece dos veces (`:77`, `:90`): empieza el defensor, que es el jugador inactivo. Antes vienen C3.a (disparadas «al comienzo») y C3.b (cartas «al comienzo»), que no forman parte del ciclo de prioridad.
2. **Una acción cede la prioridad.** «La prioridad se cede alternada entre ambos jugadores» (`:78`) describe una alternancia continua. La frase de `:80-82` («si un jugador no juega … durante su prioridad, aún puede hacerlo cuando reciba nuevamente la prioridad») presupone que la prioridad siempre vuelve al otro, pase o no. Concluyo que **cada prioridad admite una acción** (un Talismán o una activación) **o un pase**, y en ambos casos la prioridad pasa al rival. La otra lectura (quien actúa conserva la prioridad hasta pasar) no contradice el texto de forma frontal, pero deja sin sentido «alternada», porque solo se alternaría al pasar. Es la misma conclusión que el antecedente del Compendio.
3. **Conteo de pases.** El fin es «ambos … de manera consecutiva». Cualquier jugada o activación hecha con prioridad reinicia el contador a 0. Un pase lo incrementa. Con 2 termina la Guerra. Así, quien acaba de jugar puede cerrar la Guerra pasando después de que el rival pase.
4. **Las respuestas del Paso D no son acciones de prioridad.** Ocurren dentro del proceso de la jugada que se hizo con prioridad (`06:26-27`). No reinician ni consumen pases y no mueven la prioridad. Al cerrarse el Paso E de la jugada (con todo lo anidado), la prioridad pasa al rival de quien jugó con prioridad. Esto es inferencia: el DAR no conecta expresamente D con la Guerra.
5. **Las disparadas del Paso C** de una jugada hecha en la Guerra tampoco son acciones de prioridad, por la misma razón.
6. **Cancelar el ataque** no termina la Guerra (`08_glosario.md:82-83`).

### Q3 — Qué es una respuesta válida

1. **Hay cuatro categorías.** El Paso D admite «una carta o … una habilidad "En respuesta", Anulación o prevención» (o «cancelación o prevención» si lo que se juega es una habilidad). Entiendo que «En respuesta», «Anulación» y «prevención» son categorías alternativas. No hace falta la mención literal «en respuesta»: una carta o habilidad que Anula, Cancela o Previene cuenta por su efecto. Redirigir cae dentro de «En respuesta» (`08_glosario.md:418-419`).
2. **Que la categoría sea aplicable aquí y ahora.** Además de pertenecer a una categoría, la parte de respuesta tiene que poder aplicarse a la acción en curso: Anular una carta que se está jugando y no es inanulable, Cancelar una habilidad que se está utilizando y es cancelable, Prevenir una acción que va a ocurrir no más allá del Paso E, o «en respuesta a X» cuando X está ocurriendo. Si solo pudiera resolverse otra parte del efecto, no puede jugarse en D (cambio 6; `08_glosario.md:460-466`).
3. **Anular solo en el D de una carta; cancelar solo en el D de una habilidad.** Anular solo tiene sentido «en el momento que es jugada» (`08:31-32`). Cancelar solo cabe sobre habilidades disparadas o activadas (`08:74`).
4. **Habilidades con «para Anular / cancelar / prevenir».** El DAR (7.2, `07:41-44`) las clasifica como **disparadas**, no como activadas, porque dependen de un evento. En la práctica, #211 Santa Diestra, #154 Abadón, #003 Rafael (parte de cancelar), #228 Serafín y #141 Armadura Celestial solo pueden usarse en el Paso D de la acción a la que responden. No pueden usarse libremente en la Vigilia o en la Guerra. La parte de Q5 que pregunta si se usan en C o en D no se resuelve aquí; el texto de D las menciona expresamente, así que D es su lugar natural.
5. **Un Talismán sin la mención.** Vale si su efecto es Anular, Cancelar o Prevenir y ese efecto es aplicable. Ejemplos: #041 Visión de Enoc o #166 Canto de los Serafín sobre una carta oponente que se está jugando. Si el Talismán tiene modos (#021 Gran Diluvio), en D solo puede elegirse el modo que anula, y solo si hay una carta elegible que se está jugando. Una vez elegido el modo, sus otras partes («Destierra esa carta y tres cartas del tope») se resuelven con normalidad en el E de la respuesta.
6. **Lo que no vale en D.** Un Talismán ordinario sin parte de respuesta y una habilidad activada pura (por ejemplo, la segunda habilidad de #206 Tumba de la Esperanza, «Descarta una carta para Robar dos cartas») no son respuestas. D enumera categorías cerradas.
7. **Habilidades mixtas.** Algunas habilidades tienen un modo de respuesta y otro libre: #235 Lanza Argenta («cancelar una habilidad o Robar tres cartas»), #003 Rafael, #206 (primera habilidad, «Destruir o Anular»), #250 La Última Bestia y #258 Ciudad de los Césares. El DAR no las trata. Mi lectura, de confianza media-baja, aplica 7.2 **por modo**. El modo de respuesta solo puede usarse en D y solo si es aplicable. El modo libre se comporta como activado y solo puede usarse en las ventanas de activación, no en D. Las dos partes comparten el límite «una vez por turno» porque forman una sola habilidad. La decisión se eleva al usuario.

### Q4 — El jugador sin turno y los límites por turno

1. **En la Guerra.** El texto dice «ambos jugadores» y «pueden jugarse cartas y utilizarse habilidades que puedan ser usadas en esta fase» (`05:77-79`, `:89`). El defensor (sin turno) puede jugar Talismanes y activar habilidades cuando tiene la prioridad. No puede jugar Aliados, Armas ni Tótems salvo que la carta lo autorice, como #231 Espada del Orden («Puedes jugarla en Guerra de Talismanes»), por la Regla de Oro. Esa limitación vale para los dos jugadores.
2. **En la Vigilia del rival, fuera de D.** No puede. 5.B.4 concede expresamente la acción al «jugador activo» y los Talismanes «sólo pueden jugarse en esta fase» (la Vigilia, que es del jugador activo). Leo «dentro de la Vigilia» de 7.2 como la Vigilia de su controlador, porque 7.2 define tipos de habilidad, no concede ventanas. El jugador sin turno solo actúa en la Vigilia rival mediante el Paso D y las disparadas.
3. **«Una vez en tu turno».** Es una restricción doble: solo puede usarse en el turno de su controlador y solo una vez. Como la Guerra siempre ocurre en el turno del atacante, el defensor **nunca** puede usar en ella sus habilidades «una vez en tu turno» (por ejemplo, la segunda habilidad de #008 Lucifer o la de #001 Miguel). El atacante sí puede usarlas en su Vigilia o en su Guerra, una sola vez entre ambas.
4. **«Una vez por turno»** (y el valor por defecto de 7.5). Puede usarse una vez en cada turno, propio o ajeno, siempre que exista una ventana legal. Por ejemplo, la primera habilidad de #008 Lucifer (prevenir) o #154 Abadón (cancelar) pueden usarse una vez en el turno rival, en un D o en la Guerra si es activada, y otra vez en el turno propio. El contador es por instancia y se reinicia al cambiar de zona (D3).
5. **El jugador sin turno puede usar el modo libre de una habilidad mixta en la Guerra** (por ejemplo, «Robar tres cartas» de #235 si la Lanza está en juego), porque la Guerra es una ventana de activación para ambos.
6. **«Turno» significa el dueño del turno, no quien tiene la prioridad.** En el Paso C, «jugador activo» es el dueño del turno (`06:23-25`), y «tu turno» se refiere a ese mismo dueño. Tener la prioridad durante la Guerra no convierte al defensor en jugador activo.

## Respuesta

### Q1
- **Una respuesta como máximo por jugador y por ventana.** El orden es fijo: primero el rival del controlador de la jugada o habilidad y después el controlador. Cada uno puede jugar una carta o utilizar una habilidad que sea respuesta válida (Q3), o no responder. No hay bucle hasta dos pases.
- **El controlador original sí puede responder,** en su turno, que es el segundo.
- **Toda respuesta abre su propio Paso D** (es una jugada o un uso completo de A a E). En ese D empieza el rival de quien responde. Así se modelan las contrarrespuestas, con anidación sin límite fijo.
- Una respuesta se resuelve entera, incluido su D anidado, antes de que el siguiente jugador use su turno en la ventana exterior. No responder consume el turno de ese jugador en esa ventana.
- **Confianza: media.** El tope por jugador y el orden son literales. Que el controlador responda y que la respuesta abra su propio D son inferencias sólidas, apoyadas en el Anexo 2. Que pasar consuma el turno sin posibilidad de volver es inferencia.

### Q2
- **Empieza el defensor** (jugador inactivo), después de C3.a y C3.b.
- **Cada prioridad admite una acción o un pase, y en ambos casos la prioridad pasa al rival.** Jugar un Talismán o activar una habilidad (cerrando todo su proceso de A a E) cede la prioridad.
- **Contador:** cualquier jugada o activación hecha con prioridad lo pone a 0; un pase lo incrementa; con 2 termina la Guerra. Las respuestas del Paso D y las disparadas del Paso C no tocan el contador ni la prioridad.
- **Confianza:** media-alta en quién empieza (literal) y en el cierre por dos pases consecutivos; media en que una acción ceda la prioridad.

### Q3
- **Es respuesta válida** una carta o habilidad de una de estas categorías: (a) «en respuesta a X» con X ocurriendo o a punto de ocurrir antes del E, incluido Redirigir; (b) Anular la carta que se está jugando (solo en el D de una carta); (c) cancelar la habilidad que se está utilizando (solo en el D de una habilidad); (d) prevenir una acción que la jugada o el uso en curso producirá no más allá de su E. La parte de respuesta tiene que poder aplicarse; no basta con que se resuelva otra parte.
- **No hace falta la mención literal «en respuesta».** Un Talismán que Anula (#041, #166) o una habilidad «para Anular / cancelar / prevenir» (#211, #154, #228) es válida en D por su categoría.
- **No son respuesta válida** un Talismán ordinario sin parte de respuesta ni una habilidad activada pura. Con modos, en D solo puede elegirse el modo de respuesta.
- **Las habilidades «para Anular / cancelar / prevenir» son disparadas** según 7.2 y no se usan libremente en la Vigilia ni en la Guerra.
- **Confianza:** media-alta en las categorías y en exigir que sean aplicables (texto expreso y cambio 6); media en el tratamiento de los modos; media-baja en las habilidades mixtas (elevada al usuario).

### Q4
- **En la Guerra, sí.** El jugador sin turno juega Talismanes y activa habilidades cuando tiene la prioridad, igual que el atacante, sin poder jugar permanentes salvo que una carta lo autorice.
- **En la Vigilia del rival, fuera de D, no.** Solo actúa mediante el Paso D y las disparadas.
- **«Una vez en tu turno»:** solo en el turno de su controlador y una vez. El defensor nunca puede usarla en la Guerra.
- **«Una vez por turno»** (y el valor por defecto de 7.5): una vez en cada turno, propio o ajeno, siempre que haya una ventana legal. Es por instancia (D3).
- **Confianza:** alta en la Guerra; media-alta en la Vigilia rival; alta en «una vez en tu turno»; alta en «una vez por turno».

## Confianza: media — es el agregado de Q1 (media), Q2 (media-alta / media), Q3 (media-alta / media / media-baja) y Q4 (alta / media-alta)
El DAR es explícito en el orden y en el cupo, pero no regula cómo se relacionan el Paso D y la prioridad de la Guerra, ni las habilidades mixtas. Ninguna de las conclusiones contradice criterios ya adoptados.

## Alternativas descartadas y riesgo si fueran las correctas

| Alternativa | Por qué se descarta | Riesgo si fuera la correcta |
| --- | --- | --- |
| **Q1-alt:** el Paso D alterna hasta que haya dos pases, como en la Guerra. | El DAR dice «sólo una» y reserva el cierre por pases consecutivos para la Guerra. | Medio. Cambia el cierre de `RESPUESTA` (contador de pases frente a turnos), pero no los marcos. Conviene parametrizarlo. |
| **Q1-alt2:** solo responde el oponente (lectura de D4). | Contradice «cada jugador» e «intercalada». | Bajo. Se quita el segundo turno de la ventana. |
| **Q1-alt3:** las respuestas no tienen su propio D. | Contradice A–E y el Anexo 2 (Jaculus cancelable). | Alto para la etapa 5. Las contrarrespuestas no existirían y la matriz de anulación cambiaría. |
| **Q2-alt:** quien actúa conserva la prioridad hasta pasar. | Deja sin sentido «alternada» y `:80-82`. | Medio. Cambia el tránsito de prioridad tras una jugada; el contador y el cierre se mantienen. |
| **Q3-alt:** solo vale la mención literal «en respuesta». | D enumera «Anulación o prevención» como categorías propias, y 7.2 trata «para Anular» como disparada de evento. | Alto. Ninguna anulación de las cartas de prueba (#041, #275 como objetivo) se podría usar en D. |
| **Q3-alt2:** en D vale cualquier carta o habilidad (respuesta amplia). | Contradice las categorías cerradas y el cambio 6. | Alto. Abriría ventanas de acción libre al rival dentro de la Vigilia. |
| **Q4-alt:** el inactivo puede activar habilidades en la Vigilia rival (7.2 «dentro de la Vigilia»). | 5.B.4 concede la acción solo al jugador activo. | Medio. Haría falta una ventana extra de prioridad en la Vigilia y aumentaría las decisiones del bot. |
| **Q4-alt2:** «una vez en tu turno» equivale a «una vez por turno». | «Tu turno» es una referencia expresa al turno del controlador. | Bajo. Bastaría quitar el filtro `turno_de == controlador`. |

## Contrato técnico sugerido para el motor (no normativo)

**Coherencia con F1_plan.md.** El diseño de `TipoEleccion.RESPUESTA`, la continuación en `programa_restante`, `Game.en_curso: list[Marco]`, `NO_RESPONDER` (distinta de `PASAR_PRIORIDAD`) y `_actor_de` es **compatible** con este dictamen. El criterio de cierre de la etapa 2 («Empieza el defensor, se alternan y dos pases cierran; jugar reinicia los pases») coincide con Q2. Hay que ajustar o precisar los puntos marcados con ⚠.

### Paso D (Q1)

```
EleccionPendiente(tipo=RESPUESTA,
    marco=<id del Marco en curso>,
    orden=(rival(controlador_marco), controlador_marco),   # fijo
    turno=0|1,                                              # índice en orden
    dueño=orden[turno])
```

- Responder (jugar una carta o usar una habilidad) o `NO_RESPONDER` **consume** el `turno`. Con `turno == 2` la ventana se cierra y continúa el Paso E del marco.
- Responder empuja un `Marco` nuevo (el de la respuesta), cuyo propio D crea **otra** `RESPUESTA` con `orden=(rival(responde), responde)`. La ventana exterior queda en `programa_restante` y se reanuda cuando se cierra el E de la respuesta, en el siguiente turno.
- ⚠ **Ámbito del objetivo.** Por defecto, conservador, una respuesta ofrecida en una ventana solo puede responder al marco que la abrió (el más interior). Responder desde un D interior a un marco exterior que todavía se está jugando no se ofrece hasta que el usuario lo decida (ver preguntas). Se relaciona con Q5.
- **Modo `solo_si_hay_respuesta`:** se salta el turno de un jugador sin respuesta legal y no se registra `NO_RESPONDER` sintético. **Modo `siempre`:** se pregunta igualmente. En ambos casos el log y el RNG deben ser idénticos cuando nadie responde (criterio de la etapa 4).
- No hay un límite de profundidad reglamentario. Conviene un límite técnico defensivo (`ErrorDeInvariante` si se superan, por ejemplo, 64 marcos) que el fuzz de la etapa 7 nunca debería alcanzar.

### Guerra (Q2)

- ⚠ **Separar la prioridad de `activo`.** Hoy `game.py:1006-1012` y `_pasar_prioridad` (`:4253-4266`) **intercambian `st.activo`/`st.inactivo`** para representar la prioridad. Pero el Paso C («disparadas del jugador activo» primero), «tu turno» y el contador de pases se refieren al **dueño del turno**. Se sugiere un campo `st.prioridad` y dejar `activo == turno_de` durante la Guerra, o al menos que C, D y los filtros «en tu turno» usen `turno_de` y nunca `activo`. Sin este cambio, una jugada del defensor en la Guerra ordenaría sus disparadas de C como si fuera el jugador activo, lo que es incorrecto.
- Entrada: `prioridad = rival(turno_de)` y `pases_consecutivos = 0`.
- `PASAR_PRIORIDAD`: `pases += 1`. Con 2 se termina; si no, `prioridad = rival(prioridad)`.
- `JUGAR_TALISMAN` / `ACTIVAR` con prioridad: `pases = 0`. Al cerrarse el marco raíz (después de E, con todo lo anidado y las disparadas posteriores), `prioridad = rival(quien_jugó)`. La flag de configuración `guerra_tras_jugada` del F1_plan debe tomar por defecto el valor «cede».
- `NO_RESPONDER` y las respuestas dentro de D **no** modifican `pases_consecutivos` ni `prioridad`.
- `acciones_legales` en `GUERRA_TALISMANES` para `prioridad`: `[PASAR] + Talismanes jugables + activaciones con momento ∈ {guerra}` + permanentes autorizados por su texto (#231).

### Validez de la respuesta (Q3)

- Función pura `respuestas_legales(jugador, marco) -> list[Action]`: sin log, sin RNG y sin elecciones. Corrige B4 antes.
- Clasificación por **modo** en el JSON (`respuesta` del F1_plan): `{"categoria": "anular"|"cancelar"|"prevenir"|"en_respuesta"|"redirigir", "evento": ..., "filtro": ...}`. Un modo sin `respuesta` no se ofrece nunca en D.
- Requisitos de cada categoría:
  - `anular`: el marco es `MarcoJugada`, la carta no es Oro, pasa el filtro (coste, tipo, oponente, «jugada sin pagar su coste») y no es inmune (la inmunidad se mira en el momento, Q13).
  - `cancelar`: el marco es `MarcoHabilidad` y la habilidad es cancelable.
  - `prevenir`: la acción prevenida está en el programa del marco hasta su E. En F1, solo las formas ligadas al marco («que una carta sea Anulada», «que sea afectada por un efecto oponente» si el marco la afecta).
  - `en_respuesta`: el evento coincide con el marco.
- Si una carta con modos se juega en D, la elección de modo del Paso A se restringe a los modos con `respuesta` que sean aplicables.
- Las habilidades cuyo único modo es de respuesta **no** aparecen en `VIGILIA_LIBRE` ni en la Guerra con prioridad. ⚠ El F1_plan menciona `momentos` para activadas (etapa 2b): conviene que `respuesta` y `momentos` sean excluyentes por modo.

### Ventanas y límites por turno (Q4)

- `momentos` de una activada: `{"vigilia_propia", "guerra"}` por defecto. No existe `vigilia_rival`.
- El jugador sin turno no tiene acciones en `VIGILIA_LIBRE` salvo `RESPUESTA` (lo resuelve `_actor_de`).
- Filtro `limite`: `"por_turno"` (por defecto, 7.5) o `"en_tu_turno"` (añade `controlador == st.turno_de`). La clave del contador sigue siendo `(clave_habilidad)` con `(st.turno, zona)` como hoy (`game.py:4379-4391`, D3). Como `st.turno` cambia entre turnos, el contador ya funciona en el turno ajeno.
- ⚠ `_validar_contexto_activacion` exige hoy `TP.VIGILIA_LIBRE` y `st.activo == jugador` (`game.py:4288-4291`). En la etapa 2b debe aceptar `GUERRA_TALISMANES` con `jugador == st.prioridad`, y aceptar la ventana `RESPUESTA` con `jugador == dueño` para las habilidades de respuesta.

## Casos de prueba sugeridos (entrada → resultado esperado)

**Q1**
1. P1 (turno) juega #169 Primer Sello. P2 no tiene respuestas; P1 tampoco. → En modo `solo_si_hay_respuesta` no se abre ninguna `RESPUESTA`. En modo `siempre` se abren dos turnos en orden P2 → P1, y los dos `NO_RESPONDER` llevan a E. Log y RNG idénticos entre modos, salvo los eventos de la ventana, si se registran.
2. P1 juega #169 Primer Sello (coste 1). En el D, P2 juega #041 Visión de Enoc para anularlo. → Se abre el D de Visión con orden (P1, P2). P1 responde con una anulación de fixture sobre Visión. Visión queda anulada; se cierra su E; vuelve el D exterior y es el turno de P1, que no responde. → Primer Sello resuelve.
3. Igual que el caso 2, pero P2, después de responder con Visión, intenta una segunda respuesta en el D exterior. → Rechazo previo, sin mutar nada; P2 ya consumió su turno.
4. P2 hace `NO_RESPONDER` y P1 responde en su turno (respuesta de fixture). → P2 no recupera turno en la ventana exterior, pero sí recibe el primer turno en el D de la respuesta de P1.
5. Fuzz de anidación con 4 respuestas encadenadas → termina; `en_curso` vacío al final; `jugandose` limpio (auditor R20).

**Q2**
6. Entrada en la Guerra → `quien_decide() == defensor`, `pases == 0`, `activo == turno_de` (tras separar la prioridad).
7. Defensor pasa y atacante pasa → la Guerra termina (2 pases).
8. Defensor juega un Talismán (pases = 0) → la prioridad pasa al atacante. El atacante pasa (1) → el defensor pasa (2) → la Guerra termina.
9. Defensor pasa (1), atacante juega (0), defensor pasa (1), atacante pasa (2) → termina; el defensor pudo actuar de nuevo tras pasar.
10. Dentro del D de una jugada del atacante en la Guerra, el defensor anula. → `pases_consecutivos` sigue siendo 0 tras E y la prioridad pasa al defensor (rival de quien jugó), no al anulador por haber anulado.
11. Jugada del defensor en la Guerra que dispara habilidades de ambos en C → se resuelven primero las del **atacante** (dueño del turno).

**Q3**
12. #166 Canto de los Serafín en el D de una carta **propia** → no se ofrece («Anula una carta oponente»).
13. #021 Gran Diluvio en el D de un Aliado → no se ofrece (el modo de anular excluye Aliados y los otros modos no son respuesta). En el D de un Talismán → se ofrece solo con el modo de anular. Al resolverse destierra ese Talismán y tres del tope.
14. #211 Santa Diestra en el D de una carta pagada normalmente → no se ofrece. En el D de una carta jugada sin pagar su coste → se ofrece.
15. #211 o #154 Abadón en `VIGILIA_LIBRE` propia, sin ningún marco → no se ofrece como activación.
16. Un Talismán ordinario (#169) en un D → nunca se ofrece.
17. #275 Aniquilar Titanes («No puede ser Anulado») en el D del oponente → no se ofrece ninguna respuesta de categoría `anular`; sí se ofrecen las de prevención aplicables.
18. #018 Guerra Celestial en el D de un Aliado de coste 4 → no se ofrece; con coste 3 → se ofrece.

**Q4**
19. P2 (sin turno) con #154 Abadón en juego, en la Vigilia de P1 sin marco → `acciones_legales(P2) == []`.
20. P2 defensor en la Guerra con prioridad y un Talismán ordinario en Mano → se le ofrece jugarlo.
21. P2 defensor con #008 Lucifer en la Guerra → su habilidad «Una vez en tu turno …» no se ofrece; su habilidad de prevenir («Una vez por turno») sí, en un D aplicable.
22. P2 usa la habilidad de prevenir de Lucifer en el turno T (de P1) y quiere usarla en T+1 (suyo) → legal; un segundo uso en T+1 → rechazado.
23. P1 (atacante) usa «Una vez en tu turno» de #001 Miguel en la Vigilia y lo intenta otra vez en su Guerra → rechazado. Si Miguel sale y vuelve a entrar (copia nueva, D3) → se ofrece de nuevo.
24. Pureza: comparar estado, log, RNG y elecciones antes y después de `acciones_legales` en cada ventana (`VIGILIA_LIBRE`, Guerra con prioridad, `RESPUESTA`) → idénticos.

## Preguntas que solo el usuario puede decidir

1. **Habilidades mixtas** (#235 Lanza Argenta, #003 Rafael, #206 primera habilidad, #250, #258). ¿Se adopta la clasificación por modo de Q3? Es decir: modo de respuesta solo en D y solo si es aplicable; modo libre como activado (Vigilia propia y Guerra); límite «una vez por turno» compartido. Confianza media-baja.
2. **Ámbito de la respuesta en ventanas anidadas.** Desde el D de una respuesta, ¿puede un jugador responder también al marco exterior, que sigue jugándose? Por ejemplo, anular de nuevo la carta original desde el D de la anulación de otro. El default propuesto es no: solo se responde al marco que abrió la ventana. Conviene decidirlo junto con Q5.
3. **Confirmar Q2:** que una jugada o activación con prioridad cede la prioridad al rival y no permite encadenar varias. Es la lectura adoptada (confianza media) y la que ya supone el F1_plan.
4. **Confirmar Q1:** que no responder consume el único turno de ese jugador en esa ventana, aunque el otro jugador responda después.

— Especialista Claude
