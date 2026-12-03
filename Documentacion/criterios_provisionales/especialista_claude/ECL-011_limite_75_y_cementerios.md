# ECL-011 — «Un Cementerio» frente a «los Cementerios», límite por defecto de DAR 7.5 y Paladín #150
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-07. Interpretación de IA; no es un ruling oficial.
Consulta origen: F4 Lote 0 (#226 hueco, #150), dudas 2 y 3 de `jugabilidad/F3_etapa_0.md`; preguntas P1–P5 del director.

## Pregunta

- **P1.** «Baraja hasta tres cartas de **un** Cementerio» (#226) frente a «de **los** Cementerios» (#233, #115, #062, #159, #004/#054). ¿Se puede elegir el Cementerio de cualquier jugador? ¿Todas las cartas deben salir del mismo? ¿«los Cementerios» permite mezclar? ¿Quién elige y cuándo? ¿Una carta del Cementerio rival va al Castillo de su dueño?
- **P2.** ¿El límite por defecto de 7.5 («una vez por turno») se aplica a las disparadas? ¿Y a las continuas o a los ETB de copias distintas?
- **P3.** ¿El contador va por habilidad o por carta? ¿Se reinicia al reentrar? ¿Las copias simultáneas tienen contadores independientes?
- **P4.** ¿Qué formulaciones impresas del catálogo cambian el límite? ¿«Una vez en tu turno» es distinto de «una vez por turno»?
- **P5.** #150: (a) ¿cuánto dura el Oro «para Armas»? (b) Si la búsqueda no encuentra un Arma, ¿el coste Descartar queda pagado? ¿Se puede elegir una rama que se sabe imposible?

## Fuentes consultadas (archivo:líneas; texto de carta con número)

**DAR**
- `docs/dar/secciones/07_habilidades.md:3-18` (7.1), `:19-44` (7.2: tipos y continuas), `:45-65` (7.3), `:66-71` (7.4), `:78-88` (7.5).
- `docs/dar/secciones/08_glosario.md`:
  - `:36-49` Barajar;
  - `:58-72` Buscar;
  - `:73-81` Cancelar;
  - `:85-105` Copia;
  - `:123-134` Controlador;
  - `:145-176` Coste;
  - `:207-221` Desterrar y Dueño;
  - `:280-287` Generar;
  - `:289-295` Hasta;
  - `:377-386` Objetivo;
  - `:630-652` Resolver en la medida de lo posible.
- `docs/dar/secciones/00_cambios_recientes.md:6-14`.
- `docs/dar/secciones/02_zonas.md:37-41`.

**Cartas (`myl_vigilantes.sqlite`, tabla `cartas`)**
- #226 Hidromiel (Oro): «Cuando entra en juego, Baraja hasta tres cartas de un Cementerio y Roba dos cartas.»
- #233 Miguel Grau: «Cuando entra en juego, Baraja hasta tres cartas de los Cementerios y Roba dos cartas. […]»
- #115 Libro de las Obras: «[…] Cuando entra en juego, Baraja hasta cuatro cartas de los Cementerios y Roba una carta. […]»
- #062 Quinto Sello: «[…] Baraja hasta cinco cartas de los Cementerios y juega hasta un Aliado de tu Cementerio […]»
- #159 Jafet: «Cuando entra en juego, puedes Barajar y/o Desterrar hasta cinco cartas de los Cementerios y Robar tres cartas. […]»
- #004/#054 Uriel: «[…] Una vez por turno, Baraja y/o Destierra hasta tres cartas de los Cementerios […]»

Usos de «un Cementerio» que sirven de contraste:
- #092 Samael: «Destierra hasta una carta de coste 1 o menos, hasta dos cartas de un Cementerio y dos cartas del fondo de un Castillo»;
- #001/#015/#028 Miguel: «juega una carta de tu mano o de un Cementerio»;
- #235 Lanza Argenta: «hasta otras dos cartas de un Cementerio en el Castillo de su dueño»;
- además #090, #094, #118, #125, #138, #177 y #300.

**#150 y #179**
- #150 Paladín del Fuego Blanco: «Cuando entra en juego, puedes Descartar una carta para generar un Oro para Armas o buscar en tu Castillo o Cementerio un Arma de coste 1 y ponerla en tu mano.»
- #179 Wyrm de la Plaga: «[…] Cuando un Oro entre en juego bajo tu control, tu oponente Bota dos cartas. Puedes utilizar esta habilidad más de una vez por turno.»

**Barrido para P4.** Se recorrió el campo `habilidad` de las 302 cartas con expresiones regulares (`vez`, `veces`, `por turno`, `cada vez`, `más de una vez`, `cualquier cantidad`).

**Proyecto**
- D3 (`Documentacion/02_decisiones.md:42-51`).
- CP-001 (`caso.md`, punto 7 del contrato, y `decision_usuario_uso_por_turno.md`).
- F1_adopciones (ECL-004 Q3/Q4, ECL-006 Q6/Q11, ECL-007 Q1).
- F3_adopciones (ECL-008 P1, D6).
- F4_adopciones (E.BUSCAR_REEMPL).
- `jugabilidad/F3_etapa_0.md:36-70`.
- `Documentacion/07_verbos.md:287,293`.
- `Documentacion/auditoria_generar_oro.md`.
- `datos/programas/lote0.json` (0150).
- `myl/engine/game.py:331` y `:5622`.

## DAR literal (citas breves)

**Barajar y cambios de zona**
- Las cartas barajadas desde otras zonas «siempre son Barajadas en los Mazos Castillos de sus respectivos dueños» (`08_glosario.md:40-42`).
- Las cartas que llegan desde un Cementerio deben mostrarse (`:43-44`).
- Barajar 0 no obliga a barajar el mazo (`:45-49`).
- Una carta sale del juego siempre hacia la zona de su dueño (`:131-132`, `:220-221`).

**Elegir cartas**
- Con «hasta», «el controlador del efecto puede decidir cuántas cartas seleccionar pudiendo incluso elegir 0»; esa opción se considera cumplida al 100 % (`:290-293`).
- Las cartas «se eligen en el paso A donde se hacen objetivo» (`:294-295`).

**Uso de «un Castillo»**
- «Si un efecto indica que se deben Desterrar cartas de un Castillo, estas son siempre del tope […]» (`:211-212`). El DAR usa «un Castillo» de forma genérica: el de cualquier jugador.

**Límite por turno**
- «Todas las habilidades por regla general se pueden utilizar una vez por turno, a menos que se especifique lo contrario» (`07_habilidades.md:83-84`).
- Las continuas «no se utilizan en un instante particular sino que comienzan a funcionar desde que la carta entra en juego» (`:33-36`).
- «En caso de que una habilidad se pueda activar múltiples veces en el mismo turno, cancelarla una vez no impedirá que vuelva a activarse» (`08_glosario.md:78-80`).
- El coste alternativo y las condiciones de juego «no se trata[n] de una habilidad» (`:80-81`).

**Copias**
- «al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese mismo turno» (`08_glosario.md:101-102`).
- En el juego, todas las cartas con el mismo nombre son copias (`:92-95`).

**Generar**
- «Los Oros generados duran sólo por el turno en el que fueron generados a menos que se especifique lo contrario» (`08_glosario.md:285-287`).

**Uso de una habilidad y costes**
- Para usar una habilidad, esta debe poder resolver «más de un 0%» (`07_habilidades.md:47-48`).
- En el Paso A se elige el efecto (`:50-53`); en el Paso B se pagan los costes (`:55-56`).
- Costes y condiciones se cumplen por completo; los efectos pueden cumplirse en parte (`:9-11`).

**Buscar**
- Buscar en una zona privada no hace objetivo, así que la búsqueda puede «fallar voluntariamente».
- Buscar en una zona pública «requiere hacer objetivo a la carta» (`08_glosario.md:67-70`).
- Tras buscar en el Castillo hay que barajarlo (`:71-72`).

**Cancelar**
- Los costes pagados «no se recuperarán» (`08_glosario.md:75-76`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **D3:** el límite va por instancia y se reinicia al cambiar de zona. **Se respeta** y se extiende a las disparadas (P2/P3).
- **ECL-008 P1 (adoptado):** D3 también se aplica a los movimientos dentro del juego. **Se respeta.**
- **D6 (adoptado):** perder y recuperar la habilidad no restituye el uso. **Se respeta.**
- **ECL-004 Q4 (adoptado):** «una vez en tu turno» solo vale en el turno del controlador; «una vez por turno» vale en cualquier turno. **Se respeta** (P4).
- **ECL-004 Q3 (adoptado):** los modos de una habilidad mixta comparten el límite. **Se respeta** (P3).
- **ECL-006 Q11 (adoptado):** una habilidad cancelada consume su uso y conserva el coste pagado. **Se respeta.**
- **ECL-007 Q1 (adoptado):** en zonas privadas se elige en el Paso E; en zonas públicas, en el Paso A. **Se respeta** (P1, P5b).
- **CP-001:**
  - el modo de Paladín se elige en el Paso A y Descartar es coste del Paso B;
  - un fallo posterior conserva el pago;
  - el uso se consume al empezar el Paso A individual, y una opcional rechazada no lo consume.

  **Se respeta.** CP-001 ya habla del «uso por turno» de Paladín, una disparada: presupone que el límite se aplica a las disparadas.
- **F4 E.BUSCAR_REEMPL:** el límite «dos veces por turno» de Lilith va por instancia. **Se respeta.**
- **`auditoria_generar_oro.md`:** la duración ordinaria es `fin_turno`. **Se respeta** (P5a).
- **Ningún criterio adoptado entra en conflicto.**
- **Discrepancia con el motor (no con un criterio):** hoy las disparadas solo se limitan con `una_vez_por_turno: true` explícito (`game.py:331` toma `False` por defecto; `:5622`). P2 pide invertir ese defecto, como ya se hizo con las activadas en F3 etapa 0. Ver «Preguntas».

## Interpretación y razonamiento

### P1

1. **¿El Cementerio de cualquier jugador?** Sí.
   - El catálogo dice «tu Cementerio» cuando quiere el propio: #062 contrapone «de los Cementerios» a «de tu Cementerio».
   - El DAR usa el artículo indefinido de forma genérica («cartas de un Castillo», `:211`).
   - En #001 («de tu mano o de un Cementerio») y #094, «un Cementerio» solo tiene sentido como cualquier Cementerio.
2. **¿Todas del mismo?** Sí: «un» es singular y el catálogo dispone de la forma plural «los Cementerios» para la mezcla.
   - El paralelismo de #092 lo confirma: «hasta dos cartas de un Cementerio y dos cartas del fondo de un Castillo». Lo natural es que las dos cartas del fondo salgan del mismo Castillo, y se lee igual para el Cementerio.
   - No hay definición en el DAR: la base es lingüística y sistemática.
3. **«De los Cementerios» permite mezclar** cartas de ambos en cualquier proporción, incluido todo de uno solo. El motor ya lo modela así en `repartir` (`07_verbos.md:293`).
4. **Quién y cuándo:** elige el controlador del efecto (`:290-292`). El Cementerio es zona pública, así que la elección es de objetivos en el Paso A del uso de la disparada (`:294-295`, ECL-007 Q1).
   - Para #226, el Cementerio elegido queda fijado en ese momento.
   - Con «hasta», elegir 0 es legal y cuenta como cumplido al 100 %; en ese caso no se baraja nada (`:45-49`).
5. **Destino:** sí, cada carta va al Castillo de su dueño, por el texto literal de `:40-42`.
   - Un Cementerio solo contiene cartas de su dueño (`:220-221`), así que barajar desde el Cementerio rival va al Castillo rival, que se baraja.
   - La regla `:45-49` impide barajar ese Castillo si no recibe ninguna carta.
   - Las cartas se muestran (`:43-44`). #235 lo dice expresamente («en el Castillo de su dueño»), lo cual es coherente aunque redundante.
6. Si una carta elegida deja el Cementerio antes del Paso E, falla solo esa parte (ECL-006 Q6, CP-041). «Roba dos cartas» se resuelve igualmente.

### P2

1. **Disparadas: sí.** 7.5 dice «Todas las habilidades». Además, el catálogo confirma el defecto por contraste: #145 y #179 son disparadas y necesitan imprimir «Puedes utilizar esta habilidad más de una vez por turno». Esa frase no haría falta si las disparadas no tuvieran límite.
   - El glosario prevé las habilidades que se pueden usar «múltiples veces» como un caso que debe especificarse (`:78-80`).
   - Algunas disparadas repiten «Una vez por turno, cuando…» (#006, #071, #072). Es un recordatorio redundante y no contradice el defecto.
   - **Consecuencia práctica:**
     - un ETB propio («Cuando entra en juego») casi nunca choca con el límite, porque cada entrada es una copia nueva;
     - sí limita las disparadas por eventos ajenos, como «Cuando un Oro entre en juego bajo tu control» sin cláusula de exención, o «cuando una carta sea Descartada»;
     - si dos eventos que cumplen la condición llegan juntos en un mismo lote, la habilidad se usa una sola vez y la segunda captura no es utilizable.
2. **Continuas: no.**
   - 7.2 las define como habilidades que no se utilizan en un instante (`:33-36`). No hay «uso» que contar.
   - Eso incluye las palabras clave (Furia, Imbloqueable…) y las que modifican el pago, como «genera un Oro adicional para pagar esa Arma», que el glosario clasifica como continuas (`:172-176`).
   - Tampoco cuentan las condiciones de juego ni los costes alternativos (Exhumar, «Puedes jugarlo de tu Destierro»), que «no se trata[n] de una habilidad» (`:80-81`).
   - Un efecto suspendido no es un nuevo uso (7.5, `:84-88`).
3. **ETB de copias distintas: cada copia tiene su propio contador** (ver P3), así que dos Hidromiel que entran el mismo turno disparan cada una su ETB.

### P3

1. **Por habilidad:**
   - el sujeto de 7.5 es «las habilidades»;
   - #273 («esta habilidad de Pecado Original») y #145/#179 («esta habilidad») cuentan por habilidad;
   - por tanto, dos activadas distintas de la misma carta son independientes.
2. **Qué es «una habilidad»:** el bloque de condición, coste y efecto (7.1).
   - Una habilidad con modos alternativos («A o B», como #150) es una sola habilidad y sus modos comparten el contador (coherente con ECL-004 Q3).
3. **Copia que reentra: se reinicia.** Es literal (`:101-102`) y es D3. Por ECL-008 P1 también se reinicia en los movimientos dentro del juego.
4. **Dos copias simultáneas: contadores independientes.** Si el contador fuera por nombre, la reentrada no lo reiniciaría, porque la copia nueva tiene el mismo nombre. El reinicio que concede `:101-102` solo es coherente si el contador está ligado a la copia física.
   - La regla de «copias» por nombre (`:92-95`) sirve para restricciones nominales impresas («Sólo puedes poner en juego un Uriel por turno», «No puedes controlar más copias»). Esas son restricciones aparte, no el contador de 7.5.
5. **Habilidad concedida por otra fuente** («gana la habilidad…»): cuenta para la copia que la tiene. Si dos fuentes conceden el mismo texto, se pueden leer como dos habilidades. Confianza baja; no hay ninguna carta que lo exija hoy.

### P4: barrido del campo `habilidad` (302 cartas)

**A. Formulaciones que cambian el límite**

| Formulación | Cartas | Efecto |
|---|---|---|
| «Puedes utilizar esta habilidad más de una vez por turno» | #145 Llave del Abismo, #179 Wyrm de la Plaga (disparadas) | Sin límite |
| «Dos veces por turno, cuando…» | #091 Lilith, #300 Lucifer, el Caído | Límite 2 |
| «Hasta dos veces por turno, cuando…» | #114 Los Siete Sellos | Límite 2 |
| «hasta tres veces por turno» | #273 Pecado Original (disparada desde el Cementerio) | Límite 3 |

**B. Formulaciones que confirman o acotan sin cambiar el número**
- **«Una vez por turno»:** 91 cartas. Es el mismo límite de 1, explícito.
- **«Una vez en tu turno»:** 19 cartas (#001, #008, #009, #012, #013, #015, #017, #027, #028, #035, #064, #069, #074, #093, #151, #158, #163, #212, #267). Límite de 1 y, además, solo en el turno del controlador.
- **Ventanas de momento** («En tu Vigilia», «En tu Fase Final», «Al comienzo de tu Vigilia», «En cada Fase Final»): acotan cuándo se usa la habilidad y se suman al límite de 1.

**C. Falsos positivos: no son excepciones a 7.5**
- **Repetición dentro de una sola resolución:** #165 «hasta un máximo de tres veces».
- **Un efecto que dura el turno, no un uso repetido:** #057 «Este turno, cada vez que un Aliado fuera a ganar Fuerza…».
- **Restricciones a los jugadores:**
  - #116, segunda frase: «No se puede […] jugar cartas sin pagar su coste más de una vez por turno»;
  - #268: «tu oponente puede utilizar hasta tres habilidades por turno»;
  - #171: atacar con un solo Aliado por turno;
  - #062: no más de cinco Aliados por turno.
- **Condición de disparo:** #116 «por segunda vez en el turno».
- **Restricciones nominales de juego:** #003/#034 Rafael, #004/#054 Uriel, #091 Lilith, #133 Azazel, #196 Manipular Destino («un X por turno»).
- **«Por cada»** (27 cartas): fija cantidades, no frecuencia.
- **No hay ninguna carta** con «cualquier cantidad de veces» ni equivalente fuera de las de la tabla A.

**«Una vez en tu turno» frente a «una vez por turno».** Sí difieren: es el criterio adoptado de ECL-004 Q4, y aquí solo se aplica. Las dos comparten la cuenta de 1 por turno y por copia.

### P5 (#150)

**(a) Duración del Oro.**
- La regla específica de Generar (`:285-287`) fija que dura el turno salvo que se especifique otra cosa.
- Prevalece sobre la regla general de 7.5 de duración indefinida (`:79-81`), porque es la norma particular del verbo.
- El motor usa `fin_turno`, que es correcto. Si Paladín entra en el turno rival, el Oro caduca al final de ese turno.
- «Para Armas» solo autoriza a pagar el coste de jugar un Arma, no habilidades de Armas (coherente con `02_decisiones.md:639`).

**(b) Coste pagado y ramas imposibles.**
1. **El coste queda pagado.**
   - Descartar es el coste del Paso B (CP-001, punto 7).
   - Costes y condiciones se cumplen por completo y el efecto puede fallar (7.1). Un fallo posterior conserva el pago (CP-001 test_36; por analogía, Cancelar `:75-76`).
   - El uso queda consumido, porque se empezó el Paso A (decisión de uso por turno de CP-001).
2. **Elegir una rama que se sabe imposible** depende de la zona, porque el modo y la zona se eligen en el Paso A y el uso debe superar el 0 % (7.3, `:47-53`):
   - **«Buscar en tu Castillo»:** siempre es elegible, aunque el jugador sepa que no hay ningún Arma de coste 1. Es una zona privada, la búsqueda no hace objetivo y puede «fallar voluntariamente» (`:67-69`). El Castillo se baraja igualmente (`:71-72`). Esta es la única regla del DAR que admite expresamente iniciar una búsqueda sin éxito, y deja sin efecto el requisito de verificar la legalidad (7.6) para ese resultado.
   - **«Buscar en tu Cementerio»:** zona pública y búsqueda con objetivo. Hace falta un Arma de coste 1 en el Cementerio al declarar. Sin ella esa opción no se ofrece: no hay objetivo (glosario `:642-645`, ejemplo de Goetia).
   - **«Generar un Oro para Armas»:** siempre supera el 0 % (crea un Oro), aunque no haya ningún Arma que jugar. Es legal.

   Si el Arma elegida en el Cementerio desaparece antes del Paso E, falla esa parte y el Descartar sigue pagado (ECL-006 Q6).

## Respuesta

**P1**
- «Un Cementerio»: el controlador del efecto elige en el Paso A el Cementerio de cualquier jugador, y todas las cartas salen de ese.
- «De los Cementerios»: permite mezclar cartas de ambos en cualquier proporción.
- Se puede elegir 0. Cada carta se baraja en el Castillo de su dueño, se muestra y solo se barajan los Castillos que reciben alguna carta.

**P2**
- Disparadas: sí, por defecto una vez por turno, salvo que el texto diga otra cosa (#145/#179 sin límite; #091/#114/#300 dos veces; #273 tres veces).
- Continuas, palabras clave, costes alternativos o condiciones y efectos suspendidos: no.
- ETB de copias distintas: cada copia tiene su propio uso.

**P3**
- El contador va por habilidad y por copia física, y se reinicia con la copia nueva (D3, ECL-008 P1).
- Dos copias simultáneas son independientes.
- Los modos de una misma habilidad comparten el contador.

**P4**
- La tabla A recoge las únicas formulaciones que cambian el número.
- «Una vez en tu turno» se limita al turno del controlador (ECL-004 Q4, adoptado).

**P5**
- (a) El Oro dura hasta el fin del turno en que se genera.
- (b) El Descartar queda pagado aunque la búsqueda falle.
- «Buscar en tu Castillo» es elegible aunque se sepa que fallará.
- «Buscar en tu Cementerio» exige un Arma de coste 1 al declarar.
- «Generar Oro» es siempre elegible.

## Confianza: alta | media | baja — <por qué>

- **P1, cualquier jugador:** media-alta (contraste sistemático entre «tu» y «un», y uso del DAR en `:211`).
- **P1, mismo Cementerio:** media (solo base lingüística y #092).
- **P1, destino al Castillo del dueño, y P1, quién elige y en el Paso A:** alta (texto literal).
- **P2, disparadas:** alta (7.5 «todas» y las cláusulas de exención impresas en #145/#179).
- **P2, continuas:** alta.
- **P2, ETB de copias:** media-alta.
- **P3:** media-alta. La independencia entre copias se deduce de `:101-102`, sin texto expreso.
- **P4:** alta en el inventario. La exhaustividad depende de la base local; las erratas no se revisaron carta por carta.
- **P5a:** alta (texto literal).
- **P5b, coste conservado:** alta.
- **P5b, ramas:** media-alta.

## Alternativas descartadas y riesgo si fueran las correctas

1. **«Un Cementerio» = solo el propio.** Se descarta porque el catálogo usa «tu Cementerio» para ese caso. Si fuera correcta, #226 perdería su uso defensivo; para cambiarlo bastaría restringir el origen.
2. **«Un Cementerio» permite mezclar**, con «un» como genérico por carta. Riesgo bajo: es una diferencia de poder pequeña y se corrige con un parámetro (`uno` frente a `cualquiera`).
3. **Las disparadas no tienen límite por defecto** (lectura actual del motor). Se descarta por 7.5 y porque las cláusulas de #145/#179 quedarían vacías.
   - Si fuera correcta, el límite por defecto restringiría de más a las disparadas por eventos ajenos.
   - En Lote 0, #150 no cambia, porque un ETB de la propia copia se usa una vez por entrada.
4. **Contador por nombre de carta.** Se descarta: contradice el reinicio por copia distinta de `:101-102`.
5. **No se puede elegir «buscar en el Castillo» sin Arma.** Contradice `:67-69`.

## Contrato técnico sugerido para el motor (no normativo)

**Disparadas**
- Invertir el defecto de las disparadas igual que se hizo con las activadas: `una_vez_por_turno` ausente ⇒ limitado; solo `False` explícito lo libera.
- Generalizar a un `limite_usos: int | None` por clave (1 por defecto; `None` = «más de una vez»; 2 o 3 según el texto), conservando la clave `(identidad_copia, clave, turno)` de CP-001.
- El uso se marca al empezar el Paso A individual. Una opcional rechazada no lo consume; una cancelada sí.
- Tras el cambio, regenerar la huella de `tools/auditar_partidas.py` y revisar las disparadas de `base.json` que dependían del defecto ilimitado.

**Cementerios**
- Parámetro `cementerio: "propio" | "uno_cualquiera" | "ambos"`. Con `uno_cualquiera`, la elección del Paso A valida que todas las UIDs tengan el mismo `owner`. La consulta es pura y rechaza una selección mixta antes de cualquier mutación.
- `barajar` ya envía cada carta al Castillo de su dueño y baraja solo los Castillos que reciben cartas: hay que conservarlo.

**#150**
- Al elegir el modo `buscar_arma_coste_1`, en el Paso A el jugador elige el subtipo de origen:
  - `cementerio`: UID objetivo obligatoria y existente;
  - `castillo`: se resuelve en el Paso E con la opción de no elegir nada, y el Castillo se baraja siempre.
- `generar_oro` con `duracion="fin_turno"` y restricción `Armas`.

## Casos de prueba sugeridos (entrada → resultado esperado)

**P1 (Hidromiel #226 y #233)**
1. #226 con 3 cartas propias y 3 rivales en los Cementerios; se eligen 2 rivales → van al Castillo rival, que se baraja; el propio no se baraja; se roban 2.
2. #226 con una selección de 1 propia y 1 rival → rechazo en la validación, sin mutación.
3. #226 «hasta 0» → no se baraja ningún Castillo; se roban 2.
4. #233 con 2 propias y 1 rival → cada carta va al Castillo de su dueño y se barajan ambos.
5. #226 con una carta elegida que se destierra antes del Paso E → se barajan las demás y se roban 2.

**P2**
6. Fixture de disparada «Cuando un Oro entre en juego bajo tu control» sin cláusula; entran dos Oros en turnos de lote distintos → solo se dispara la primera vez.
7. #179 con tres Oros → se dispara tres veces.
8. Dos copias de una carta con esa disparada en juego → cada una se dispara una vez.
9. Disparada usada; la carta sale y vuelve a entrar → se puede usar otra vez.
10. Opcional rechazada → no consume el uso; un evento posterior la ofrece de nuevo.

**P3**
11. Carta con dos activadas distintas → cada una una vez.
12. Habilidad con modos A/B: usar A → B queda bloqueada ese turno.

**P4**
13. #273 desde el Cementerio con cuatro Aliados rivales entrando → tres usos.
14. Una habilidad «Una vez en tu turno» en el turno rival → no se ofrece.

**P5 (#150)**
15. #150 con Castillo sin Arma de coste 1 y modo buscar/castillo → se descarta la carta, se baraja el Castillo, la mano no gana nada y el uso queda consumido.
16. #150 con buscar/cementerio y sin Arma de coste 1 en el Cementerio → la opción no se ofrece.
17. #150 con buscar/cementerio y el Arma desterrada en respuesta → el Descartar sigue pagado y no se obtiene nada.
18. #150 en modo generar → el Oro paga un Arma ese turno; no paga un Aliado; expira al final del turno.

## Preguntas que solo el usuario puede decidir (si las hay)

1. **Defecto de las disparadas (P2).** Adoptarlo cambia el comportamiento del motor (`game.py:331`) y puede cambiar la huella de las partidas. ¿Se aplica ya en F4 (recomendado, antes de conectar más disparadas por eventos ajenos) o se pospone? No contradice ningún criterio adoptado.
2. **«Un Cementerio» = el mismo Cementerio (P1).** La confianza es media. ¿Se adopta, o se prefiere la lectura laxa que permite mezclar?
