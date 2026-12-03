# ECL-002 — Recorrido de Mostrar ante una carta que se está jugando (`jugandose=True`)
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no ruling oficial.
Consulta origen: BR-11/Q5 (fila BR11-09 y subfila BR11-Q2-04 de `blindaje_trazabilidad/br11_mostrar_oro_pagado.md`)

## Pregunta

Un Talismán T que se está jugando (por ejemplo #279 Activar Tenshi Z, o cualquier Talismán jugado por Buscar/Jugar desde su propio Castillo) permanece físicamente en el Castillo y no es interactuable. Si un efecto Mostrar recorre ese Castillo desde el tope («hasta mostrar X» o «muestra N cartas»), ¿qué hace al llegar a T?

- (a) La omite sin revelarla y sigue con las siguientes.
- (b) Se detiene antes de ella.
- (c) La revela (mostrar ≠ interactuar), pero no la mueve.

Además: ¿T cuenta para «N cartas»? ¿Qué pasa con T al «Barajar el resto» (comparado con CP-012)? ¿Cambia algo si T es la última carta física del Castillo?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR literal local**
- `docs/dar/secciones/06_jugar_cartas.md:3-8`: definición de jugar una carta. Exige que pueda resolver su efecto «en alguna medida, más de un 0%».
- `docs/dar/secciones/06_jugar_cartas.md:28-33`: paso E. El Talismán «resuelve su efecto y es puesto en el Cementerio».
- `docs/dar/secciones/06_jugar_cartas.md:34-39`: permanencia en el origen, prohibición de interactuar y duración de «siendo jugada» (pasos A–E).
- `docs/dar/secciones/02_zonas.md:11-12`: derrota con el Castillo en cero. El Castillo es zona privada.
- `docs/dar/secciones/08_glosario.md:10-21` (Afectar), `33` (los Oros no se juegan), `36-48` (Barajar), `106-115` (Condición, mención de la carta «siendo jugada»), `289-310` (Hasta), `334-338` (Interactuar), `349-360` (Mirar), `361-370` (Mostrar), `475-482` (Robar).
- El Glosario local **no tiene una entrada** «Jugándose / siendo jugada». Las reglas sobre ese estado son las de `06_jugar_cartas.md:34-39`, más las menciones incidentales de `08_glosario.md:112` y `:400-404`.

**Textos de carta** (`myl_vigilantes.sqlite`, tabla `cartas`, consulta en solo lectura)
- #279 Activar Tenshi Z (Talismán): «Muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem. Pon el Oro en tu Oro Pagado, la otra carta en tu mano y Baraja el resto.»
- #165 Falso Profeta (Talismán): «Muestra la primera carta de tu Castillo. […] Puedes repetir este efecto […] hasta un máximo de tres veces.»
- #277/#293 Acabar la esperanza (Talismán): «[…] Muestra cartas del tope de tu Castillo hasta mostrar hasta dos cartas de ese tipo, ponlas en tu mano y Baraja el resto.»
- #103 Ascenso de Enoc (Talismán): «Muestra cartas del tope de tu Castillo hasta mostrar dos Aliados y ponlos en tu mano.»
- #198 Ragnarok (Talismán): «Cada jugador muestra cartas de la parte superior de su Castillo hasta mostrar dos Aliados de coste 2 o menos […]»
- #110 Monte Hermón (Tótem): «[…] mostrar cartas del tope de tu Castillo hasta mostrar un Talismán y ponlo en tu mano.» T podría cumplir este filtro.
- #182 Príncipe Ur Nammu / #286 Angelus: «muestra las cinco primeras cartas de tu Castillo». Son el caso de N fijo.

**Criterios del proyecto**
- `Documentacion/criterios_provisionales/antecedentes_especialista_A/inventario.md:61-119`: CP-008 a CP-012.
- `Documentacion/02_decisiones.md:511-567` (D25, en especial `:549-556`), `:569-583` (D26), `:585-616` (D27, en especial `:600-607`).
- `Documentacion/Mecanicas y reglas confusas.md:136-174` (§4, en especial `:156` y `:160-161`).
- `AGENTS.md` §2.4.
- `Documentacion/07_verbos.md:7`, `:17`, `:23`, `:138`, `:218`, `:265`, `:269`.
- `Documentacion/criterios_provisionales/CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md`.
- `Documentacion/criterios_provisionales/blindaje_trazabilidad/br11_mostrar_oro_pagado.md:89-97`, `:113`, `:174`, `:236`.

**Código, solo lectura**
- `myl/engine/efectos.py:4142-4170`: bucle de revelación de Mostrar.
- `myl/engine/efectos.py:4192-4207`: `_cerrar_mostrar`, barajado ordinario.
- `myl/engine/efectos.py:2885-2887`: barajado ordinario de Buscar.
- `myl/engine/state.py:1086-1130`: `barajar_castillo(..., solo_interactuables=)`.
- `myl/engine/game.py:7903-7943`: veto preventivo de Mostrar sobre el mismo Castillo.

## DAR literal (citas breves)

1. **Prohibición sobre la carta.** Las cartas que se juegan «permanecen en la zona desde la que se juegan hasta resolverse» y no se puede interactuar con ellas «a menos que un efecto indique específicamente que interactúa con una carta que se está jugando» (`06_jugar_cartas.md:34-36`). La prohibición recae sobre la carta. El texto no dice nada sobre la zona ni sobre las cartas vecinas.
2. **Mostrar es interactuar.** El Glosario define interactuar como «cambiar sus características […] o utilizarla de alguna forma como coste o condición para realizar una acción (por ejemplo mostrarla, convertirla, etc)». Contar, verificar características o nombrar «no es interactuar» (`08_glosario.md:334-338`).
3. **Mostrar.** Da información de una zona privada. Las cartas «se muestran una a una», por lo que los efectos que piden mostrar una cantidad determinada «se resuelven en medida de lo posible». Mostrar «se considera como intervenir el Castillo» y obliga a barajar «después de resolver el efecto» (`08_glosario.md:361-370`).
4. **Hasta.** Una acción «hasta que ocurra algo» se resuelve en la medida de lo posible si está acotada por un número o por un final posible. Si no hay final posible, la acción no se realiza (ejemplo del Tótem y el Destierro, `08_glosario.md:296-310`). El texto solo prevé dos maneras de terminar: cumplir la condición o agotar el material.
5. **Barajar.** Se baraja cuando el Castillo «sea intervenido» por buscar o mostrar. Un Barajar de 0 cartas no obliga a barajar, salvo que haya otro motivo, como haber mostrado cartas del Castillo (`08_glosario.md:36-48`).
6. **Paso E.** El Talismán «resuelve su efecto y es puesto en el Cementerio» (`06_jugar_cartas.md:32-33`). El barajado que forma parte del efecto ocurre, por tanto, antes de que T salga del Castillo.
7. **Castillo vacío.** «Si en algún momento del juego, no tienes cartas en el Mazo Castillos, pierdes el juego» (`02_zonas.md:11`).

El DAR **no** contiene ninguna regla expresa sobre cómo recorre un efecto «desde el tope» una zona que contiene una carta no interactuable.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

| ID | Contenido pertinente | ¿Se respeta? |
| --- | --- | --- |
| CP-008 / D25.1-6 | Robar omite T y toma las siguientes interactuables. Buscar excluye T. T sigue contando para el Castillo vacío y la derrota se produce en su cierre. | Sí. Es la analogía principal para un verbo de efecto (no de coste) que opera «desde el tope». |
| CP-009 / D27 / AGENTS §2.4 | Los costes desde el tope omiten las protegidas y exigen N elegibles (regla de suficiencia). | Se respeta, pero **no se extiende**. Este dictamen no lo usa como fundamento, y la regla de suficiencia (todo o nada) se descarta expresamente para Mostrar. |
| CP-010 / CP-011 | Mirar omite T, ordena las cartas legales a su alrededor y T no congela la geometría del mazo. | Sí. Mirar es el gemelo privado de Mostrar: ambos revelan del tope, una a una y en medida de lo posible. |
| CP-012 | Barajar el resto con protegidas: mezclar solo las interactuables en sus huecos. Elección del usuario limitada a Mirar/`barajar_resto`; no cambia el Barajar ordinario. | Se respeta su límite. Se **recomienda** aplicar el mismo modelo a Mostrar, pero como contrato técnico que el usuario debe decidir (ver «Preguntas»). |
| CP-004 | Revelar no vacía el Castillo; la derrota ocurre al retirar físicamente la última carta. | Sí. |
| CP-037 | En el perfil #279, destinos, barajado y cierre del Talismán preceden al ETB. | Sí. No se modifica. Este dictamen solo define qué cartas forman el conjunto mostrado. |
| D25.7 / Mecánicas §4.7 | Mostrar sobre el mismo Castillo que contiene a T conserva un veto preventivo «hasta contar con dictámenes reglamentarios específicos». | Este ECL es ese dictamen específico. Levantar el veto le corresponde al usuario. |
| `07_verbos.md:17`, `:23` (poner_en_juego) | Un objetivo protegido «no se muestra y queda bloqueado». Las pruebas `test_39`/`test_40` trataron como **defecto** la revelación de seleccionados protegidos. | Sí. Es un precedente directo del proyecto: revelar una carta protegida es un defecto. |

No encuentro ninguna contradicción entre los criterios adoptados y el DAR literal en este punto.

## Interpretación y razonamiento

**1. La opción (c) contradice el Glosario.** La premisa «mostrar ≠ interactuar» va contra `08_glosario.md:334-338`, que cita «mostrarla» como ejemplo de interactuar. La frase admite dos lecturas: (i) mostrar es una forma general de interactuar, o (ii) mostrar es un ejemplo de «utilizarla como coste o condición». Ambas llevan a la misma conclusión. En «hasta mostrar X», cada carta revelada se evalúa como condición de parada y como candidata a moverse. En «muestra N cartas […] pon una de ahí», las cartas mostradas forman el conjunto del que se elige. En los dos casos la carta mostrada se usa como condición de la acción. Revelar T es, por tanto, interactuar con T. Ningún texto de Mostrar del catálogo indica «específicamente que interactúa con una carta que se está jugando», así que la excepción de `06_jugar_cartas.md:35-36` no se aplica. Que la identidad de T sea quizá ya conocida, por haberse declarado su jugada, no cambia nada: la regla habla de interactuar, no de filtrar información. Este razonamiento también descarta la conducta actual del motor, que revela T y además le deja ocupar un hueco del requisito (variante c1). Ese uso como condición es todavía más claro.

**2. La opción (b) crea un estado de terminación que el DAR no prevé.** Según el Glosario «Hasta» y «Mostrar», un efecto de mostrar termina al cumplirse su condición o su número, o se resuelve en la medida de lo posible al agotarse el material. Detenerse ante T dejaría el efecto sin cumplir su condición mientras quedan cartas legales en la zona. Además haría que la *presencia* de T decidiera el resultado del efecto, que es una forma de interacción por la puerta de atrás. Y añadiría una barrera que la prohibición literal no establece: `06:34-36` protege la carta, no congela la zona.

**3. La opción (a) es la lectura más coherente con el texto y con los criterios de efectos ya adoptados.**
- Literalmente, la prohibición recae sobre T. Las demás cartas del Castillo siguen siendo interactuables y Mostrar puede actuar sobre ellas «una a una».
- «Del tope» se lee igual que en Robar (CP-008): la primera carta *interactuable* desde el tope. Robar es un verbo de efecto, no de coste, así que la analogía no depende de AGENTS §2.4.
- Mirar (CP-010/011) es el verbo informativo gemelo y ya omite T al revelar cartas del tope en privado. Sería incoherente que la versión pública revelara lo que la privada no puede ver.
- El proyecto ya consideró defecto revelar un objetivo protegido en poner_en_juego (`07_verbos.md:17`, `:23`).

**4. T no cuenta para N.** Si T no se muestra, no es una «carta mostrada». No cuenta para «muestra N cartas», no satisface «hasta mostrar X» aunque cumpla el filtro (por ejemplo #110 buscando un Talismán, o #279 si T fuese un Arma/Tótem), y no forma parte de «de ahí» ni de «el resto». La diferencia con los costes es deliberada: si no hay N cartas interactuables, Mostrar resuelve **en la medida de lo posible** (`08_glosario.md:362-365`). No se aplica la regla de suficiencia de CP-009, que es propia de los costes (DAR 7.1: los costes se pagan por completo).

**5. «Baraja el resto» y el barajado obligatorio.**
- «El resto» son las cartas *mostradas* que no fueron a otro destino. T no fue mostrada, así que no forma parte del resto.
- El barajado del Castillo intervenido (`08_glosario.md:369-370`; en #279 coincide con «Baraja el resto», que es un solo barajado) ocurre al final del efecto. Según el paso E (`06:32-33`), en ese momento T sigue físicamente en el Castillo. La pregunta es si ese barajado puede mover a T.
- Literalmente, el Glosario no incluye la posición dentro de la zona entre las «características» que se cambian al interactuar (coste, fuerza, habilidades, zona…, «etc.»). El DAR no lo resuelve de forma inequívoca.
- Hay una observación técnica que reduce mucho lo que está en juego. T siempre sale del Castillo en su cierre (paso E), y todos los verbos adoptados que operan desde el tope (Robar, Mirar, costes y ahora Mostrar) saltan a T. Por eso el orden relativo de las cartas interactuables queda **uniformemente aleatorio en ambos modelos**: barajado en huecos y barajado ordinario producen estados de juego con la misma distribución. La diferencia solo afecta al consumo de RNG, a la traza y a la posición absoluta de T mientras sigue en la zona.
- Por coherencia con CP-012 (el gemelo Mirar con `barajar_resto`) y por el principio de no manipular una carta no interactuable, recomiendo barajar solo las interactuables en sus huecos cuando el Castillo contenga protegidas. Como CP-012 se limitó expresamente a Mirar, extenderlo es decisión del usuario, no regla.
- Observación lateral: el barajado de Buscar dentro de la resolución de un Talismán sobre su propio Castillo (`efectos.py:2885-2887`) es hoy ordinario y mueve a T. CP-008 no regula ese barajado. Lo dejo señalado; no lo resuelvo.

**6. T como última carta física.**
- **Castillo = [T]:** no hay cartas interactuables. Se muestran 0 cartas, no se revela ni se mueve nada y no hay derrota (T sigue contando: CP-008, D25.5 y CP-004). Un «hasta mostrar X» acotado se resuelve en 0. Uno sin final posible no ejecuta su acción posterior (`08_glosario.md:304-310`). El barajado en huecos es un no-op. La derrota se produce solo en el cierre de T, si deja el Castillo en cero (D25.5). Si un Talismán puede jugarse siquiera cuando su efecto resolvería 0 % es una cuestión del paso A (`06:4-6`), ajena al recorrido de Mostrar.
- **T al fondo:** mover la última carta interactuable no vacía el Castillo, porque T permanece. No hay derrota en ese momento; la derrota llega en el cierre de T. En el perfil CP-037 eso significa: destinos, barajado y cierre con derrota, sin despacho del ETB capturado (igual que BR11-Q2-05).
- **T en el interior:** se aplica la misma omisión. Las cartas más profundas siguen siendo accesibles.

**7. Alcance de ambos jugadores y casos límite.** La protección es por instancia (D25.6). Lo dicho vale igual si el Castillo recorrido es el del rival (por ejemplo, #198 «cada jugador muestra», o un efecto jugado en respuesta en el paso D mientras el rival juega una carta desde su Castillo), y vale sea cual sea el actor y el dueño de T. Si hay varias protegidas, se omiten todas.

## Respuesta

1. **Recorrido: opción (a).** Mostrar omite T sin revelarla, sin evaluarla contra ningún filtro y sin registrarla como mostrada, y continúa con la siguiente carta interactuable en orden físico. «Del tope» y «la primera carta» (#165) significan la primera carta interactuable desde el tope. Se omiten todas las protegidas, estén en el tope o en el interior, en el Castillo propio o en el rival.
2. **¿Cuenta para N?** No. T no cuenta para «muestra N cartas», no satisface «hasta mostrar X» aunque cumpla el filtro y no forma parte de «de ahí» ni de «el resto». Si hay menos cartas interactuables que las necesarias, el efecto se resuelve **en la medida de lo posible**, sin la regla de suficiencia de los costes.
3. **«Baraja el resto».** T no forma parte del resto. Se hace un único barajado del Castillo intervenido al final del efecto, mientras T sigue en su origen. Recomendación (contrato técnico, sujeto a decisión del usuario): barajar solo las cartas interactuables en sus huecos, como en CP-012, y dejar a T en su posición. Para el estado de juego posterior es equivalente en distribución al barajado ordinario.
4. **Última carta física.**
   - Si T es la única carta: se muestran 0 cartas, no hay revelación, movimiento ni derrota inmediata, y el barajado es un no-op.
   - Si T queda como última carta tras mover las demás: no hay derrota hasta el cierre de T.
   - En ambos casos la derrota ocurre, si procede, en el cierre reglamentario de T (D25.5), y corta lo que venga después (ETB diferidos de CP-037, programa exterior).
5. **Conducta actual del motor.** Revelar T, permitir que ocupe un requisito y luego no moverla **no es correcto** según este dictamen. Ver «Contrato técnico».

## Confianza: media — por qué

- Descartar (c): confianza **alta**. El Glosario cita literalmente «mostrarla» como ejemplo de interactuar, y ambas lecturas de la frase llevan a lo mismo.
- Elegir (a) frente a (b): confianza **media**. No hay texto expreso sobre recorrer una zona con una carta no interactuable. Se apoya en la estructura de terminación de «Hasta»/«Mostrar» y en la coherencia con CP-008/010/011 y `07_verbos.md:17`.
- Barajado en huecos: confianza **baja-media** como regla, pero de bajo impacto, porque los dos modelos son equivalentes en distribución del estado resultante.

## Alternativas descartadas y riesgo si fueran las correctas

- **(c) Revelar sin mover.** Si fuese correcta, la traza actual estaría bien, pero T seguiría sin poder satisfacer requisitos (uso como condición). Riesgo de adoptar (a) siendo correcta (c): se oculta una información que quizá ya era pública; no cambia ningún movimiento de carta. Riesgo bajo.
- **(b) Detenerse ante T.** Si fuese correcta, los efectos de Mostrar lanzados desde un Talismán que está en el tope de su propio Castillo (#165, #279, #103, #277) resolverían 0 cartas. Riesgo de adoptar (a) siendo correcta (b): el jugador obtiene cartas que no debería. Es un riesgo de resultado real, por eso la confianza es media y el criterio debe registrarse como provisional.
- **(c1) Conducta actual (revelar y contar).** Se descarta en cualquier caso. Combina la revelación prohibida con el uso como condición, y deja sin encontrar cartas legales más profundas.
- **Regla de suficiencia de costes aplicada a Mostrar.** Se descarta: Mostrar resuelve en la medida de lo posible (`08_glosario.md:362-365`).
- **Barajado ordinario que incluye a T.** No se descarta por el DAR literal. Es una alternativa admisible y equivalente en distribución. Se prefiere la de huecos por coherencia con CP-012.

## Contrato técnico sugerido para el motor (no normativo)

1. **Recorrido** (`efectos.py`, bucle de `mostrar` desde Castillo): antes de `revelar_publicamente`, `if not puede_interactuar(c): continue`. No añadir T a `reveladas`, no evaluar filtros sobre ella y no asignarla a ningún grupo. Mantener el orden físico y la revelación una a una de las demás cartas.
2. **Cantidad:** los requisitos se satisfacen solo con cartas interactuables. Si faltan, el efecto se resuelve parcialmente, sin error y sin aplicar la suficiencia de costes.
3. **Revalidación antes de mover:** si una carta ya seleccionada adquiere `jugandose=True` durante una espera, no se mueve ni se sustituye. Se mantiene la línea de `07_verbos.md:17` y queda pendiente lo que decida ECL-003/Q6 sobre identidad.
4. **Cierre:** en `_cerrar_mostrar`, si el Castillo intervenido contiene alguna carta con `not puede_interactuar(c)`, usar `barajar_castillo(..., solo_interactuables=True)`. Si no la contiene, el barajado ordinario, para no alterar el RNG de las suites existentes. Un solo barajado, también cuando el texto dice «Baraja el resto». Sin barajado tras una derrota (guard existente).
5. **Derrota:** no adelantar la derrota mientras T siga físicamente en el Castillo. La derrota del cierre de T sigue el flujo de D25 y CP-037.
6. **Traza:** ningún evento público de revelación de T. Si se quiere instrumentar la omisión, usar el patrón de solo auditoría interna de CP-010/011/012 (`07_verbos.md:7`), con un ID CP que asigne el usuario o director. No inventar el ID.
7. **Veto D25.7:** levantarlo para Mostrar le corresponde al usuario. Observación hecha por lectura de código, sin ejecutar la jugada: la prevalidación de `game.py:7932-7943` solo compara `objetivo == "castillo"` sin normalizar. Los alias que `mostrar` sí acepta (`"castillo_propio"`, y `"castillo_rival"` cuando T se juega desde el Castillo rival) parecen saltarse el veto. Conviene revisarlo aunque no se levante.
8. **Defecto observado** (ejecutado en esta consulta con un fixture sintético por API directa: T=#279 marcado `jugandose=True` en el tope, `mostrar(n=1, destino="mano")` con y sin filtro de Talismán): se produce `ErrorDeInvariante` no capturado desde `GameState.mover`. T se selecciona como primera carta mostrada y su movimiento lanza la excepción.
9. **Fixture de BR11-09/Q2-04:** usa un **Oro** marcado `jugandose=True`. Según `08_glosario.md:33`, los Oros no se juegan, así que conviene que la regresión nueva use un Talismán (o un Aliado en curso de jugarse) como carta protegida.

## Casos de prueba sugeridos (entrada → resultado esperado)

Hay que ejecutarlos para P0 y P1 como actor, sobre Castillo propio y rival.

1. `[T, Oro1, Arma, Oro2]`, T=Talismán `jugandose`, «hasta mostrar un Oro y un Arma/Tótem» (perfil #279) → reveladas `[Oro1, Arma]`. T no aparece en ningún evento de revelación. Oro1 en Oro Pagado, Arma en Mano, T en su hueco. Un solo barajado, en huecos.
2. `[T, A1, A2, A3]`, «hasta mostrar dos Aliados», Mano → A1 y A2 en Mano. T no revelada.
3. Filtro que T cumpliría: `[T(Talismán), X, Tal2]`, «hasta mostrar un Talismán» → se revela X y Tal2, y Tal2 va a Mano. T no satisface el requisito.
4. «Muestra N=3», `[T, A, B]` → reveladas `[A, B]`. Resolución parcial sin error. T no cuenta.
5. #165 «la primera carta»: `[T, A, …]` → se muestra A (primera interactuable).
6. Protegida interior: `[A, T, B, C]`, «hasta mostrar dos Aliados» con A no Aliado → reveladas A, B, C según el filtro. T se omite en el medio.
7. Varias protegidas: `[T1, A, T2, B]` → solo A y B son elegibles.
8. Castillo `[T]` → 0 reveladas, 0 movidas, sin derrota, barajado no-op. Al cerrar T: derrota.
9. `[Oro, T]` con perfil «hasta mostrar un Oro» → el Oro va a Oro Pagado. Sin derrota mientras T esté presente. Derrota en el cierre de T y sin despacho del ETB capturado (CP-037).
10. «Tu oponente muestra hasta mostrar un Tótem y pone todas esas cartas en su Destierro» sin Tótem interactuable (solo T, que es Tótem en curso de jugarse) → ninguna carta desterrada (sin final posible).
11. Barajado en huecos: con RNG espiado, la lista entregada a `shuffle` no contiene a T y T conserva su índice. Sin protegidas, barajado ordinario idéntico al actual.
12. Regresión del defecto: el `ErrorDeInvariante` de la observación 8 ya no se produce.
13. Consulta pura: no hay revelaciones ni RNG antes de comenzar el recorrido (el contrato existente se mantiene).

## Preguntas que solo el usuario puede decidir (si las hay)

1. ¿Adoptar la opción (a) como criterio provisional del proyecto, con su ID CP?
2. ¿Extender a Mostrar el modelo de barajado en huecos de CP-012 (recomendado) o usar el barajado ordinario, que es equivalente en distribución? ¿Alinear después el barajado de Buscar dentro de la resolución de un Talismán sobre su propio Castillo (`efectos.py:2885-2887`), que hoy mueve a T?
3. ¿Levantar el veto preventivo de D25.7 para Mostrar sobre el mismo Castillo una vez implementado (a)? Mientras se mantenga, ¿corregir la posible fuga por alias del punto 7 del contrato?
4. ¿Qué audiencia y qué ID tendrá la traza de la omisión? Se sugiere solo auditoría interna, como CP-010/011/012.
