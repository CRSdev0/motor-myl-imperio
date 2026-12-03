# ECL-003 — Mostrar: destino pendiente de una carta que sale y reentra al Castillo como copia nueva
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-06. Interpretación de IA; no ruling oficial.
Consulta origen: BR-11/Q6 (fila BR11-21)

## Pregunta

Mostrar revela una carta B del Castillo y la asigna a un destino. Antes de mover B queda pendiente una elección; por ejemplo, el ETB de otra carta mostrada A abre una elección. Durante la espera, B sale del Castillo y vuelve a él. En el motor conserva la misma UID física, pero según el Glosario es una copia nueva. Al reanudar Mostrar, ¿qué ocurre?

- (a) ¿El destino se aplica a la nueva copia de B, es decir, se «reencuentra» la carta?
- (b) ¿Se pierde la instrucción sobre B, sin moverla ni sustituirla, y el resto de Mostrar continúa?
- (c) ¿Se aborta todo Mostrar?

Subpreguntas:
- ¿Y si B vuelve a otra posición?
- ¿Y si otro efecto la revela de nuevo?
- ¿El «Baraja el resto» posterior la incluye?
- ¿Cómo se compara con CP-022?
- ¿La respuesta sale del DAR literal o es un contrato técnico?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- `docs/dar/secciones/08_glosario.md:85-105` (Copia), `:361-370` (Mostrar), `:630-651` (Resolver en la medida de lo posible), `:10-21` (Afectar).
- `docs/dar/secciones/07_habilidades.md:7-14` (7.1: efectos en medida de lo posible).
- `docs/dar/secciones/00_cambios_recientes.md:6-10` (cambios de zona en medida de lo posible).
- `docs/dar/secciones/02_zonas.md:12` (el Castillo es una zona de información privada).
- `docs/dar/secciones/06_jugar_cartas.md:34-37` (cartas que se están jugando; solo para la nota sobre Q5).
- `Documentacion/criterios_provisionales/blindaje_trazabilidad/br11_mostrar_oro_pagado.md`: ruta histórica (líneas 12-16), Q6 (97), límite (b) (174), BR11-20 y BR11-21 (124-125), BR11-Q2-08 (240).
- `Documentacion/criterios_provisionales/antecedentes_especialista_A/inventario.md:230-238` (CP-022).
- `Documentacion/criterios_provisionales/CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md` (alcance; deja Q6 expresamente abierta).
- `Documentacion/01_arquitectura.md:36, 79, 83, 99, 101, 103, 133` (identidad de copia; Mirar, Poner y costes rechazan sin sustituir).
- `Documentacion/07_verbos.md:37, 65, 149-150, 156, 301-305` (Mostrar; identidad de copia en otros verbos).
- Código, solo lectura:
  - `myl/engine/efectos.py:4062-4190` (`mostrar`) y `:4210-4330` (`_continuar_mostrar_destinos`, que localiza por UID en `st.jugadores[propietario].castillo`, sin comparar identidad).
  - `myl/engine/state.py:159-171` (`identidad_copia`: se renueva en cada transición real; reordenar dentro del Castillo la conserva).
  - `tests/test_mostrar_auditoria.py:654-675` (`test_br11_observacion_salida_reentrada_misma_uid_copia_nueva`, que es síncrono: hoy Mostrar mueve la copia nueva).
- Catálogo (`myl_vigilantes.sqlite`, en lectura): el único texto Mostrar con destino Oro Pagado es **#279 Activar Tenshi Z**, que cubre CP-037: los ETB se difieren hasta después de los destinos y del barajado, de modo que Q6 no surge entre destinos. Otros textos donde la cuestión podría reaparecer en el futuro, sin que este dictamen decida su conexión:
  - **#198 Ragnarok**: «Cada jugador muestra… pone uno al azar en su mano, juega el otro sin pagar su coste y Baraja el resto».
  - **#301 Escritura Sagrada**: «juega mostrando las primeras dos cartas… y puedes jugar cartas… de ahí… por el turno».

## DAR literal (citas breves)

1. **Cambio de zona = copia distinta.** `08_glosario.md:101-102`: «al cambiar de zona se considera una copia distinta».
2. **Zona privada: no se puede rastrear.** `08_glosario.md:103-105`: una carta en zona privada «no se diferencian ni se puede rastrear o identificar». `02_zonas.md:12`: el Castillo «es de información privada».
3. **Mostrar.** `08_glosario.md:362-370`: las cartas «se muestran una a una»; cuando se pide mostrar una cantidad determinada, se resuelve «en medida de lo posible»; Mostrar interviene el Castillo y, después de resolver el efecto, «debes barajar tu Castillo».
4. **Resolución parcial.** `07_habilidades.md:9-14`: los efectos «podrían cumplirse parcialmente»; los movimientos entre zonas fuera del juego son siempre en medida de lo posible. `08_glosario.md:631-635`: la resolución parcial se admite si el efecto se resuelve en una medida «mayor a un 0%».
5. **Lo que el DAR no dice.** No regula expresamente qué ocurre con una instrucción posterior de Mostrar cuando la carta mostrada ya no es la misma copia. Tampoco dice si una espera intermedia aborta el efecto.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **CP-022** (ETB capturado sobrevive a la salida de su fuente). **Se respeta, no se extiende.** Trata de la *fuente* de una tarea ya capturada: la tarea sigue resolviéndose. Además dice expresamente: «Requisitos expresos de presencia se revalidan para pasos dependientes». Q6 trata del *objeto* de una instrucción pendiente. Por tanto, CP-022, leído entero, encaja con (b): la resolución de Mostrar sobrevive, y el paso dirigido a B revalida la presencia de esa copia. Esto no contradice la advertencia de BR-11 («no inferirla de CP-022»): CP-022 no decide Q6, solo es compatible con la respuesta.
- **CP-004** (Mostrar la última carta: revelar no vacía el Castillo). **Se respeta.** Mientras esperan destino, las cartas mostradas siguen físicamente en el Castillo.
- **CP-037** (perfil Tenshi Z). **Se respeta.** Deja Q6 abierta en su propio texto. En su perfil, Q6 no se plantea entre destinos.
- **BR11-20** (objetivo movido durante la elección: no se recupera desde otra zona; se registra y Mostrar sigue). Es un PASS técnico, no un CP. Este dictamen lo **generaliza de forma coherente**: una copia nueva de vuelta en el Castillo recibe el mismo trato que una carta que se fue a otra zona.
- **Contrato de identidad de copia en otros verbos.** `01_arquitectura.md:79, 83, 99, 101, 103` y `07_verbos.md:149-150, 156` describen Poner en Castillo, Poner en juego, Poner en Oro Pagado, Mirar y los costes. Todos coinciden en un punto: **nunca mover ni marcar la copia nueva ni sustituir el objetivo**. En cuanto al resto de la operación difieren de (b): esos verbos *cierran la operación entera* y no ejecutan el exterior. La diferencia se explica abajo. **No se contradice ningún criterio adoptado**, porque esos contratos son de otros verbos y el propio documento BR-11 prohíbe transportarlos por analogía.

## Interpretación y razonamiento

1. **¿A qué se refiere la instrucción de destino?** «Pon el Oro en tu Oro Pagado» (o «ponlos en tu mano») designa las cartas que *este* Mostrar reveló. No dice «pon un Oro de tu Castillo» ni autoriza una búsqueda. Es una referencia a una carta concreta, identificada públicamente al mostrarla.
2. **La copia nueva no es esa carta.** Por la literalidad de la cita 1, al salir del Castillo B dejó de existir como la copia mostrada. La que vuelve es otra copia. La cita 2 lo refuerza: al regresar a una zona privada, la carta «no se puede rastrear o identificar». Reencontrarla por su UID física sería rastrear justamente lo que el DAR declara irrastreable. La UID es un artefacto del motor, no una identidad de juego. Esto descarta (a).
3. **Volver a mostrarla no la reconecta.** Si otro efecto revela de nuevo la copia nueva, esa revelación pertenece a ese otro efecto. No restablece la referencia del primer Mostrar, que apuntaba a una copia que ya no existe.
4. **La posición no cambia nada.** Que B vuelva al tope, al fondo o a una posición barajada es irrelevante: sigue siendo una copia nueva. La única distinción relevante es otra: si B **nunca salió** del Castillo (por ejemplo, Mirar la recolocó en el fondo dentro de la misma zona), no hubo cambio de zona ni copia nueva. En ese caso la referencia sigue viva y el destino se aplica en su nueva posición. El DAR no aborda expresamente el subcaso de un barajado del Castillo sin salida de zona; ver Preguntas.
5. **¿Perder B aborta todo?** No. El efecto de Mostrar se resuelve en medida de lo posible (citas 3 y 4). Mostrar ya produjo efecto (reveló y, al menos, movió A), así que supera el umbral del 0%. Los destinos de las demás cartas son instrucciones independientes sobre otras cartas mostradas y no hay un «Luego» que las encadene (`08_glosario.md:340-343`). Además, el barajado del Castillo es una obligación literal posterior al efecto (cita 3), que un aborto no puede suprimir. Esto descarta (c) como regla de juego.
6. **Por qué no se copia el cierre total de Mirar/Poner.** En esos verbos, lo que se invalida es el *plan propio pendiente* de la operación (un orden, una distribución o un paquete de pago que debe aplicarse completo). No puede ejecutarse parcialmente sin reconstruirlo a partir de datos viejos. En Mostrar, la revelación ya terminó, los destinos son per carta y el DAR exige resolver en medida de lo posible y barajar después. Lo común a todos, no sustituir, se conserva. La diferencia, cerrar todo o seguir con el resto, se justifica por la naturaleza de cada instrucción.
7. **«Baraja el resto» y el barajado final.** La copia nueva de B está físicamente en el Castillo. El barajado manda barajar el Castillo (cita 3), así que la incluye. Lo mismo vale para «Baraja el resto» de los textos impresos: las cartas mostradas y no colocadas nunca salieron del Castillo, y el resultado práctico es barajar el mazo entero. No hay base para excluir la copia nueva.
8. **No hay sustitución ni nueva búsqueda.** La fase de revelación terminó cuando se cumplieron los requisitos. Reanudar no reabre el «hasta mostrar…». No se revelan más cartas para reemplazar a B. Esto es coherente con el principio del proyecto de no sustituir selecciones invalidadas.
9. **Privacidad.** Si B volvió al Castillo por una ruta privada (de la Mano al Castillo sin mostrarse), el rival no tiene por qué saber que está de nuevo en el Castillo. El registro de la omisión no debe distinguir públicamente entre «reentró» y «está en otra zona».

## Respuesta

**Variante elegida: (b).** La instrucción sobre B se pierde sin sustitución y el resto de Mostrar continúa.

- **Salió y reentró al Castillo (cualquier posición, cualquier ruta, actor P0 o P1, Castillo propio o rival):** B no se mueve. La instrucción sobre B queda sin efecto, sin mover la copia nueva, sin buscar ni revelar otra carta y sin reasignar el destino. Los destinos de las demás cartas mostradas se aplican normalmente. Después se cierra Mostrar y se baraja el Castillo **una vez**, incluida la copia nueva de B, salvo que la partida ya haya terminado por derrota. El programa exterior continúa.
- **Otro efecto la revela de nuevo:** igual que el caso anterior. La nueva revelación no reconecta la instrucción original.
- **Reentró en un Castillo distinto (dueño ≠ tenedor del Castillo mostrado):** igual. Tampoco hay sustitución.
- **Su salida vació el Castillo:** derrota inmediata en ese momento. No hay barajado, destinos restantes ni programa exterior (contrato vigente BR11-12/13).
- **No salió del Castillo, solo cambió de posición dentro de él** (por ejemplo, Mirar la recolocó en el fondo o en otro orden): es la misma copia y el destino se aplica en su posición actual. Confianza media: ver Preguntas.
- **Origen de la respuesta:**
  - El rechazo de (a), es decir, no mover la copia nueva, se apoya en el **DAR literal** (`08_glosario.md:101-105`).
  - Que el resto continúe y no se aborte es una **interpretación** apoyada en el DAR literal (7.1; Mostrar; resolver en medida de lo posible).
  - Cómo detectar la copia (token de identidad), el evento y su audiencia son **contrato técnico**.

## Confianza: media-alta — por qué

- **Alta** en que no se reencuentra la copia nueva. Dos cláusulas literales apuntan en la misma dirección: copia distinta al cambiar de zona e irrastreable en zona privada.
- **Media** en continuar frente a abortar. El DAR no trata expresamente este supuesto, aunque la resolución en medida de lo posible y la obligación de barajar hacen de (c) una lectura difícil de sostener.
- **Media-baja** en el subcaso sin salida de zona pero con barajado o recolocación privada.

## Alternativas descartadas y riesgo si fueran las correctas

- **(a) Reencontrar por UID**, que es la conducta actual observada en BR11-21. Contradice `08_glosario.md:101-105` y trata la UID física como identidad de juego. Si fuera la correcta, el motor solo tendría que seguir como está. Pero (a) abre un efecto que «persigue» una carta a través de zonas privadas e incluso de una salida al juego y un regreso, lo que contradice la propia descripción de Copia. Riesgo de adoptarla por error: alto.
- **(a′) Reencontrar «cualquier copia» del mismo nombre en el Castillo**, leyendo «se considera cualquier copia de la misma» como intercambiabilidad. Esa cláusula impide distinguir copias, no autoriza a buscarlas. Mostrar no tiene permiso de Buscar. Si fuera la correcta, haría falta una búsqueda privada no impresa. Riesgo: alto, porque introduciría una búsqueda inexistente.
- **(c) Abortar todo Mostrar**, por analogía con Mirar y Poner. Contradice la resolución en medida de lo posible y obligaría a decidir si el barajado se hace igualmente (el DAR lo exige). Además rompe la coherencia con BR11-20, donde B se fue a la Mano y Mostrar siguió. Si fuera la correcta, (b) movería de más las cartas restantes C… y ejecutaría el exterior de más. Riesgo moderado: es el mismo que ya asume BR11-20.
- **(d) Volver a revelar desde el tope para cumplir el «hasta mostrar»**. Reabre una fase ya cumplida y sustituye el objetivo. Sin base textual. Riesgo: alto.

## Contrato técnico sugerido para el motor (no normativo)

1. **Captura.** Al terminar la fase de revelación, cada entrada de `seleccionadas` captura `(uid, identidad_copia, propietario, destino)`. La identidad se toma con `GameState.identidad_copia(carta)` en el momento de la selección. Se transporta en la continuación `mostrar_reanudar`, del mismo modo que la Q2 transporta sus capturas.
2. **Revalidación antes de cada movimiento,** tanto en la ruta síncrona como en la reanudada. La prueba BR11-21 es síncrona: la carta debe seguir en `st.jugadores[propietario].castillo` **y** su identidad actual debe ser igual a la capturada. Si no se cumple: no mover, no buscar en otras zonas, no revelar más, no reasignar, y pasar a la siguiente entrada.
3. **Evento.** Reutilizar `mostrar_objetivo_ya_movido` con el mismo formato público para «ausente» y «copia nueva»: no publicar la ubicación actual ni distinguir públicamente si reentró. Un motivo detallado (por ejemplo `copia_no_vigente`), si se desea, solo en el historial interno o para el tenedor físico, según el contrato de privacidad de `eventos_para()`.
4. **Cierre.** `_cerrar_mostrar` sin cambios: barajar todo el Castillo intervenido una vez, salvo derrota. El programa exterior continúa. No es un aborto: no se marca `abortar` ni se propagan errores por esta omisión.
5. **Recolocación dentro del Castillo.** `colocar_bloque_castillo` y `reordenar_tope_castillo` conservan la identidad (`state.py:159-168`), así que el destino se aplica en la nueva posición. No cambiar esto sin la decisión del usuario sobre el subcaso de barajado.
6. **Alcance.** No afecta al perfil CP-037: allí los destinos preceden a cualquier ETB y la verificación es inocua. Si ECL-001 (Q1) acabara adoptando el lote para varios Oros, este contrato seguiría rigiendo cualquier suspensión carta a carta que se mantenga.
7. **Dependencia con Q5.** Revalidar también `puede_interactuar()` antes de mover a destinos que no sean Oro Pagado depende de ECL-002 (Q5). Aquí no se decide.
8. **Fuera de alcance.** Para Buscar múltiple con elección intermedia no se verificó aquí si `carta not in origen["coleccion"]` detecta la reentrada como copia nueva. Si el director lo considera oportuno, podría revisarse en otra consulta.
9. **Trazabilidad.** Si se adopta, la omisión tiene una base literal fuerte pero también una parte interpretativa (continuar en lugar de abortar). Que emita un aviso CP lo decide el director o el usuario. En su caso, audiencia interna, como en CP-037.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. **Síncrono (fixture actual de BR11-21).** `mostrar(n=2, filtro="oro", destino="oro_pagado")`; el ETB de A mueve B del Castillo a Oro Pagado y de vuelta al tope del Castillo → `movidas == [A]`; B sigue en el Castillo; un `mostrar_objetivo_ya_movido` para B; un `barajar_castillo`; cero CP-020/021. **Sustituye** la observación actual (B en Oro Pagado).
2. **Suspendido.** El ETB de A abre una elección; antes de resolverla, otra ruta mueve B a la Mano y de la Mano al fondo del Castillo; la tercera carta C también está seleccionada → tras reanudar, B en el Castillo y no movida; C en su destino; un barajado; el exterior se ejecuta una vez.
3. **Variantes de actor y Castillo.** Caso 2 con actor P0 y P1, y con `objetivo="castillo_rival"` → el mismo resultado; owner y controller de C correctos.
4. **Re-revelación.** Tras reentrar, un Mostrar interior del ETB revela la copia nueva de B sin darle destino → el Mostrar exterior no mueve B; dos cierres y dos barajados, sin contaminación (como BR11-Q2-12).
5. **Recolocación sin salida.** Mirar del ETB (#025 Trono del Cielo) recoloca B en el fondo sin sacarla del Castillo → el Mostrar exterior mueve B a su destino; identidad igual a la capturada.
6. **Regresión BR11-20.** B va a la Mano y no vuelve → sin cambios: omitida, sin recuperarla desde la Mano.
7. **Derrota.** El ETB saca B y vacía el Castillo → derrota inmediata; sin barajado ni exterior; B no vuelve a moverse.
8. **Privacidad.** B vuelve de la Mano al Castillo sin mostrarse → las vistas pública y P1 del evento de omisión son indistinguibles del caso «B en la Mano»; ninguna vista no autorizada revela que B está en el Castillo.
9. **Sin sustitución.** Hay otro Oro D más abajo en el Castillo → D no se revela ni se mueve; el número de `mostrar_carta` no cambia tras la reanudación.
10. **Cierre único.** En los casos 1 a 4, exactamente un `mostrar_resuelto` por aplicación y un barajado; el RNG solo se consume en ese barajado.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **(b) frente a (c).** ¿Se adopta (b) para Mostrar, continuando con el resto aunque Mirar y Poner cierren la operación entera ante una reentrada, por las razones del punto 6 del razonamiento?
2. **Barajado o recolocación privada sin salida de zona.** Si mientras B espera su destino otro efecto baraja el Castillo o lo reordena en privado sin que B salga, ¿se mantiene la referencia a B? Propuesta: sí, porque es la misma copia y no hubo cambio de zona. Pero `08_glosario.md:103-105` admite leer que, tras perderse su rastro dentro de la zona privada, ya no puede identificarse. Confianza media-baja.
3. **Aviso de trazabilidad.** ¿La omisión por copia nueva debe registrarse como aplicación interpretativa (aviso CP interno) o basta con el evento técnico existente?

— Especialista Claude
