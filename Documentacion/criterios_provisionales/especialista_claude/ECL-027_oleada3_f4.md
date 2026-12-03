# ECL-027 — Dudas de reglas de F4: oleada 3 (D.CANT, D.FUERZA), Miguel y cierre de ECL-026
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-31. Interpretación de IA; no ruling oficial.
Consulta origen: `F4_oleada3_cant.md` §8 (dudas 1–9), `F4_miguel.md` «Pendiente / DUDAS» (1–2), `F4_oleada3_fuerza.md` §6 (dudas 1, 3, 4, 5, 6), `F3_ecl026.md` «DUDAS» (3–4).

## Pregunta

Resolver las dudas **de reglas** que dejaron registradas los encargos de F4 (oleada 3, Miguel) y el cierre de ECL-026, filtrando antes las que ya tienen criterio adoptado. Las dudas puramente técnicas se descartan y se dice por qué.

## Filtro previo (qué no se reabre)

| Duda | Estado | Fuente vinculante |
|---|---|---|
| `F4_miguel` 2 — #229 no elegible por Miguel | **Ya decidida por el usuario.** No se reabre. | `F3_adopciones.md:168` (ECL-026 P3, decisiones 4–6 del usuario: «#229 queda fuera del alcance de Miguel») |
| `F3_ecl026` 3 — #231 no se dispara con Arma sin portador; #235 solo en el Cementerio del controlador previo | **Ya decidida por el usuario.** No se reabre. | `F3_adopciones.md:171` (ECL-026 P6, decisiones 7–8) |
| `F4_oleada3_cant` 6 (parte) — «En tu Fase Final» como disparada propia opcional | **Ya resuelta.** | ECL-020 Q2/Q3 (`F3_adopciones.md:109-110`): «En la Fase Final» es disparada del paso a; «tu» la limita a la propia |
| `F4_oleada3_cant` 2 (parte) — #201 sin «En tu Vigilia» | **Ya resuelta.** | ECL-004 Q4 / ECL-014 Q2 (`F3_adopciones.md:56`): Vigilia propia y Guerra de Talismanes |
| `F4_oleada3_cant` 8 — `controladas_filtro` con coste en juego | **Ya resuelta** (aplicación de E.COSTE0/CP-044). | `F4_adopciones.md` E.COSTE0 |
| `F4_oleada3_cant` 9 — Oro de prueba y `solo_controlas_aliados` | **Técnica, descartada.** El Oro de prueba (`def_id` −1) es un artefacto de pruebas, no una carta. | — |
| `F4_miguel` 3 — fixtures con Miguel | **Técnica, descartada.** | — |

## Fuentes consultadas

**DAR local** (`docs/dar/secciones/`):
- `01_elementos.md:11-12` (Fuerza: valores enteros positivos o cero).
- `05_fases.md:13-24` (Agrupación, pasos 1–2), `:111-128` (Fase Final, pasos a–f).
- `07_habilidades.md:3-18` (7.1), `:33-36` (continuas desde la entrada), `:45-53` (7.3: umbral 0 %, Paso A), `:66-71` (7.4), `:78-88` (7.5).
- `08_glosario.md:8-9` (primer turno sin Agrupación), `:16-19` (cambios aleatorios no afectan), `:37-49` (Barajar; Barajar 0), `:67-72` (Buscar), `:99-102` (Copia; características de origen), `:107-114` (Condición), `:149-153` (coste impreso en cualquier zona), `:177-186` (reducción de coste), `:199-204` (Descartar), `:219-221` (Dueño), `:257-259` y `:268-272` (Fuerza), `:289-295` (Hasta), `:349-360` (Mirar), `:377-386` (Objetivo), `:406-409` (Portar: Arma sin portador), `:492-494` (Subir), `:587-602` (secuencia de cartas jugadas), `:624-629` (ejemplo de Golpe Solar), `:630-651` (en la medida de lo posible).

**Cartas** (`myl_vigilantes.sqlite`, sin fe de erratas aplicable):
- #119 Paladín de la Esperanza: «…puedes buscar hasta dos Aliados y/o Armas en tu Castillo y ponerlas en tu Cementerio. Si lo haces, por cada Aliado puesto en tu Cementerio de esta forma puedes Robar una carta.»
- #201 Karakórum: «Una vez por turno, puedes mirar tantas cartas del tope de tu Castillo como Aliados controles, pon dos cartas de ahí en tu mano y Baraja el resto.»
- #009/#027 Satanás: «Una vez en tu turno, sube un Aliado de tu Cementerio a tu mano y tu oponente Bota tantas cartas como su Fuerza. Roba dos cartas o genera un Oro…»
- #005/#078 Chamuel: «Una vez por turno, tu oponente Bota tantas cartas como coste tenga una carta en juego.»
- #184 Saltigue (Sacerdote): «Cuando entra en juego, si sólo controlas Sacerdotes, puedes Barajar y/o Desterrar hasta dos cartas de los Cementerios y Robar esa misma cantidad de cartas.»
- #142 Cadenas del Abismo: «El portador gana 1 de Fuerza. … En tu Fase Final, puedes Barajar y/o Desterrar hasta tantas cartas de los Cementerios como Fuerza tenga el portador.»
- #189 Spada da Lato: «El portador gana 1 de Fuerza. Cuando esta Arma entra en juego, puedes Robar tantas cartas como Fuerza tenga el portador.»
- #153 Sandalfón: «…muestra cartas del tope de tu Castillo hasta mostrar una carta de coste 4 o más. Ponla en tu mano, Baraja el resto y tu oponente Bota cartas igual a su coste.»
- #259 Golpe Solar: «Cuando juegues esta carta, Destiérralo. Descarta hasta dos cartas y juega un Aliado de tu mano o Cementerio reduciendo su coste en tantos Oros como cartas hayas Descartado, hasta un mínimo de 0. Baraja hasta una carta oponente de coste 2 o menos.»
- #043 Espada del Juicio: «…Cuando entra en juego y en tu Agrupación, Destierra tres cartas del tope de un Castillo y Roba una carta…»
- #087 Abel (Héroe): «…En tu Vigilia, una vez por turno, un Aliado gana Fuerza igual a la cantidad de Héroes que controles o Aliados que controle tu oponente…»
- #173 Altar del Juramento: «Cuando entra en juego, hasta dos Aliados ganan o pierden 2 a la Fuerza permanentemente. Puedes Desterrarlo para subir del Cementerio a tu mano hasta dos cartas al azar.»
- #222 Udjat: «Una vez por turno, dos Aliados ganan y/o pierden 1 de Fuerza por el turno o Baraja una carta de tu mano para Robar una carta. En tu Fase Final, puedes Desterrar una carta de tu Cementerio para Desterrar hasta dos cartas del Cementerio oponente.»
- #141 Armadura Celestial, #172 Garras de Demonio (salidas de Arma); #143 Puerta del Firmamento (conversión por el turno).

## Criterios del proyecto relacionados

| Criterio | Contenido | ¿Se respeta? |
|---|---|---|
| CP-041 (ECL-006 Q6) | Objetivo no vigente en el Paso E: falla solo su parte | Sí (P4, P3) |
| F1 Q2 / Q4 (`F1_adopciones.md:86, 90`) | La configuración declarada debe superar el 0 %; si no, se rechaza antes del pago | Sí; se aplica a P2 y P4 |
| ECL-019 Q1 y complemento (`F3_adopciones.md:98, 102`) | Umbral del 0 % también en disparadas; objetivos en el Paso A | Sí |
| ECL-021 Q1, CP-068/069 (`F3_adopciones.md:118`) | Jugar desde zona pública: objetivo del Paso A; rama en el Paso A | Sí (P9) |
| CP-088 (ECL-026 P3) | Reducción de coste por efecto = B1, menor de los mínimos | Sí; P9 lo amplía a cantidad dinámica |
| E.COSTE0 / CP-044 | Un Oro no tiene coste; en juego, impreso + continuas | Sí (P4, P7) |
| ECL-011 P1, ECL-012 Q9 (`ECL-012:199`) | «Un Cementerio» / «un Castillo» se eligen en el Paso A | Sí; P11 y la observación O1 señalan desvíos de implementación |
| ECL-012 Q5 | «Al comienzo del turno» no se dispara en el turno 1 | Sí (P11) |
| ECL-017 Q1, ECL-016/F3 Q1, ECL-023 1(b) | Disparadas nacidas de una acción se declaran al terminarla, bloque APNAP | Sí (P16) |
| ECL-015 Q2 / CP-056 | La salida la controla el controlador previo | Sí (P16) |
| E.ADAN1 (ECL-010) | Condición inicial = Paso A; condición a mitad del efecto = Paso E | Sí (P5) |

No se detecta contradicción entre ningún criterio adoptado y el DAR literal.

---

## P1 — #119 «por cada Aliado puesto… puedes Robar una carta» (D.CANT duda 1)

**(a) DAR literal.** «Hasta»: el controlador decide cuántas, incluso 0, y elegir 0 cumple el efecto al 100 % (`08:289-293`). No hay entrada específica para «por cada X puedes».

**(b) Interpretación.** «Por cada Aliado… puedes Robar una carta» es una opción por cada unidad: cada Robo es facultativo por separado. El resultado práctico es elegir de 0 a N, que es exactamente `hasta N`. La lectura todo-o-nada exigiría un «puedes Robar tantas cartas como…», que no es lo impreso. «Si lo haces» remite a la acción facultativa anterior (buscar y poner); con 0 Aliados puestos el número de Robos es 0 en cualquier lectura, así que la diferencia no tiene efecto práctico. Cuenta el tipo de la carta al ser puesta (en el Castillo solo existe el impreso); las Armas no cuentan.

**Respuesta.** Correcto como está: `hasta` de 0 al número de Aliados realmente puestos en el Cementerio por esta resolución.

**Confianza:** alta.

**Cambio:** ninguno.

---

## P2 — #201 Karakórum con 0 Aliados (D.CANT duda 2)

**(a) DAR literal.**
- Para utilizar una habilidad, esta debe poder resolver su efecto «más de un 0 %» (`07:46-48`).
- Barajar 0: «pon una carta de ahí en tu mano y Baraja el resto cuando es sólo una carta… En esos casos, no se debe Barajar el mazo a menos que se deba Barajar por otro motivo, como haber buscado en el Castillo… o haber mostrado cartas del Castillo» (`08:45-49`). La obligación general de Barajar nace de «buscar o mostrar» (`08:37-39`); Mirar no está en esa lista y las cartas miradas vuelven al tope salvo indicación (`08:358-360`).

**(b) Interpretación.**
1. **Con 0 Aliados** se miran 0 cartas, se ponen 0 en la mano y no hay «resto»: ninguna parte cambia el estado de juego. Es un 0 %, así que **la activada no puede utilizarse** (F1 Q4 y complemento de ECL-019, ya adoptados). No llega a barajarse nada.
2. **Con 1 o 2 Aliados** se miran 1 o 2 cartas y todas van a la mano (en la medida de lo posible, `08:354-355`). El «resto» es 0: por `08:45-49` **no se baraja**, porque Mirar no es buscar ni mostrar.
3. Con 3 o más Aliados, el resto es ≥ 1 y se baraja.

**Respuesta.** Con 0 Aliados la habilidad no se ofrece (consulta y Paso A). Cuando el resto es 0, `barajar_resto` no baraja.

**Confianza:** alta en (1) (umbral adoptado); media-alta en (2) (literal de `08:45-49` aplicado a Mirar).

**Cambio:** **sí**, pequeño. Hoy con 0 Aliados se usa y se baraja el Castillo. Debe rechazarse por umbral y `barajar_resto` con resto vacío no debe barajar (comprobar que el mismo código no baraje tampoco con 1–2 Aliados).

---

## P3 — Fuerza de una carta fuera del juego (#009/#027 Satanás) (D.CANT duda 3)

**(a) DAR literal.**
- «Fuerza. Número impreso en la esquina superior izquierda en las cartas de Aliado» (`08:257-259`); «Sólo los Aliados tienen Fuerza» (`01:12`).
- «Para efectos de cartas y habilidades, se considera como “Fuerza” de un Aliado **en juego**, la suma de su Fuerza base… y los modificadores» (`08:268-272`).
- Para el coste hay regla expresa: «En cualquier Zona de juego y fuera de él, las cartas mantienen su coste impreso» (`08:149-151`). No hay frase gemela para la Fuerza.

**(b) Interpretación.**
- La definición base de Fuerza es el número impreso (`08:257-259`). La regla de suma de `08:268-272` se limita expresamente al Aliado en juego: fuera del juego no hay modificadores (al salir la carta es una copia nueva, `08:101-102`), así que solo queda la base impresa.
- La carta de Aliado en el Cementerio o en la Mano sigue siendo un Aliado por su tipo impreso, y por tanto tiene Fuerza (`01:12`).
- La lectura «0 / no se resuelve» deja sin sentido la cláusula de Satanás, que **siempre** mide un Aliado fuera del juego («sube un Aliado… y tu oponente Bota tantas cartas como **su** Fuerza»). El texto de una carta no debe leerse de forma que nunca tenga efecto si hay otra lectura compatible con el DAR.
- Distinto es un **papel** que deja de existir («el portador», P6): ahí no hay carta a la que referirse.
- Si el Aliado objetivo ya no está en el Cementerio en el Paso E (no vigente, CP-041), la parte que lo usa falla: no se sube y la cantidad es 0 (coherente con P4).

**Respuesta.** Fuera del juego, la Fuerza de una carta de tipo impreso Aliado es su **Fuerza impresa**. Una carta que no es Aliado no tiene Fuerza (0, no resuelta). En juego, la Fuerza efectiva (base + modificadores, con suelo 0, P10).

**Confianza:** media-alta. Se apoya en la definición base y en el paralelo explícito del coste; no hay frase literal para la Fuerza fuera del juego.

**Cambio:** **sí.** `fuerza_carta` fuera de juego debe devolver la Fuerza impresa (tipo impreso Aliado). Desbloquea esta cláusula de Satanás (sus otras piezas siguen pendientes). Conviene canonizarlo como **CP nuevo** (primer número libre, p. ej. CP-090) porque cambia el resultado de una resolución efectiva.

---

## P4 — #005/#078 Chamuel: objetivo no vigente y carta de coste 0 (D.CANT duda 4)

**(a) DAR literal.** Elegir «una carta» entre varias la hace objetivo (`08:377-386`), que se elige en el Paso A (`07:50-53`). Umbral del 0 % (`07:46-48`). Un Oro no tiene coste (`03:24-28`; E.COSTE0).

**(b) Interpretación.**
1. «Una carta en juego» es objetivo del Paso A: correcto (ECL-013 Q1 por analogía; `08:377-386` directo).
2. **Objetivo no vigente en el E:** CP-041 dice que falla la parte que usa ese objetivo. Aquí la única parte depende de él, así que la cantidad es 0 y la habilidad se resuelve sin efecto. Usar el valor del Paso A sería guardar información de una carta que ya no está, lo que el proyecto no hace en ninguna otra referencia (CP-041 punto 3: nunca se sustituye). Se mantiene.
3. **Oro o carta de coste 0 como objetivo:** la cantidad a Botar sería 0 desde la declaración, la única parte del efecto resolvería un 0 % y, por F1 Q2 (`F1_adopciones.md:86`: «la jugada declarada debe superar el umbral… con su configuración concreta; si no lo supera, se rechaza antes del pago»), **esa elección no es legal**. Elegirla no «vale 0»: no se puede declarar.
4. El coste de la carta en juego se lee en el Paso E (E.COSTE0: impreso + continuas en juego). Si entre A y E baja a 0 por una continua, se resuelve sin efecto (sin devolver costes).

**Respuesta.** (1) y (2) correctos como están. (3) cambia: un Oro o una carta con coste en juego 0 no es objetivo legal en el Paso A de esta habilidad; si no hay ninguna carta en juego con coste ≥ 1, la habilidad no se ofrece.

**Confianza:** media-alta (aplicación directa de criterios adoptados).

**Cambio:** **sí** en (3): filtro de umbral en el Paso A (consulta y declaración).

---

## P5 — #184 Saltigue: «esa misma cantidad» y la condición (D.CANT duda 5)

**(a) DAR literal.** Condición: «requerimientos del estado de juego que se necesitan para… utilizar una habilidad»; «se cumplen en el paso A y permanecen hasta resolver en el paso E» (`08:107-111`; `07:3-5`).

**(b) Interpretación.**
1. **«Esa misma cantidad»** remite a la cantidad de cartas efectivamente Barajadas y/o Desterradas. Si un objetivo deja de estar en el Cementerio, no se mueve y no cuenta. Es la misma lectura que el proyecto ya aplica a #270 Adán («Robar esa misma cantidad», `plan de implementacion de poner_en_castillo.md:57`).
2. **«Si sólo controlas Sacerdotes»** abre la frase y condiciona el uso de toda la disparada: es una condición (`08:107-111`) y se comprueba en el Paso A sin revalidarse. Esto encaja con E.ADAN1 (ECL-010), que distingue la condición inicial (Paso A, como Enoc) de la que aparece a mitad del efecto (Paso E, como Adán). El propio Saltigue cuenta (está en juego en su ETB) y con él basta (ECL-012 Q4 no se activa).

**Respuesta.** Correcto como está.

**Confianza:** alta en (1); media-alta en (2).

**Cambio:** ninguno.

---

## P6 — #142 / #189: sin portador y Fuerza del portador (D.CANT duda 6)

**(a) DAR literal.** Las continuas funcionan desde la entrada, antes de las habilidades de entrada (`07:33-36`). Fuerza en juego = base + modificadores (`08:268-272`). Un Arma sin portador válido se envía al Cementerio (`08:406-409`).

**(b) Interpretación.**
- La Fuerza del portador **incluye** el +1 de la propia Arma: es un modificador continuo vigente desde que entra (`07:33-36`). Alta.
- **Sin portador** no hay a quién medir: «el portador» es un papel, no una carta concreta, y deja de existir. La cantidad es 0. Las características de origen (`08:99-101`) solo sirven para disparar las habilidades de la carta que se mueve, no para medir otras cartas. En #189, si el portador sale antes de resolverse el ETB, el Arma ya está en el Cementerio y el Robo es 0.
- La parte de Fase Final queda resuelta por ECL-020 (ver Filtro previo).

**Respuesta.** Correcto como está.

**Confianza:** alta (el +1); media (0 sin portador, frente a la alternativa de recordar la última Fuerza).

**Cambio:** ninguno. Ver la observación O1 sobre el momento de elegir las cartas de los Cementerios.

---

## P7 — #153 Sandalfón: «cartas igual a su coste» (D.CANT duda 7)

**(a) DAR literal.** «En cualquier Zona de juego y fuera de él, las cartas mantienen su coste impreso» (`08:149-151`).

**(b) Interpretación.** La carta ya está en la Mano: su coste es el impreso. Es literal. La reducción del propio Sandalfón («cada carta de coste 3 o más que controles») cuenta el coste en juego (E.COSTE0, adoptado); los Oros no cuentan.

**Respuesta.** Correcto como está.

**Confianza:** alta.

**Cambio:** ninguno.

---

## P8 — #229 y Miguel (F4_miguel duda 2)

Ya decidida por el usuario el 2026-10-24 (ECL-026 P3, `F3_adopciones.md:168`): #229 queda fuera del alcance de Miguel. Se mantiene `solo_coste_impreso`. **No se reabre.** Retirar la marca exigiría una nueva decisión expresa del usuario.

---

## P9 — #259 Golpe Solar: ¿cuándo se calcula la reducción? (F4_miguel duda 1)

**(a) DAR literal.**
- **Ejemplo oficial:** «si jugamos un El Cuero con Golpe Solar, podemos Descartar una carta por Golpe solar, reduciendo su coste en 1 Oro hasta un mínimo de 0 y Descartar otra carta por la condición de El Cuero… el mínimo es el menor indicado» (`08:624-629`).
- **Secuencia de cartas jugadas:** la carta jugada por un efecto se juega completa dentro de la resolución de la fuente (`08:587-602`).
- **Reducción:** es una condición de juego de B1 (`08:177-186`; CP-088).
- **Zonas privadas y públicas:** las cartas de la Mano no se eligen como objetivo en el Paso A (ECL-007 Q1); una carta jugada desde una zona pública sí (CP-068).
- **Hasta** (`08:289-295`).

**(b) Interpretación.**
1. **Orden en el Paso E de Golpe Solar:** «Descarta hasta dos cartas **y** juega un Aliado». Primero se descarta (cuántas y cuáles se eligen en el E, porque es la Mano), después se juega el Aliado. El conector es «y», no «Luego»: se juega aunque se hayan descartado 0 cartas (sin reducción).
2. **Momento del cálculo:** la reducción vale el número de cartas **realmente** descartadas por este Golpe Solar en su Paso E, y se aplica en el **Paso B del Aliado** (B1, CP-088). En ese punto el descarte ya ha ocurrido, así que la cantidad es conocida y fija. El ejemplo de `08:624-629` lo confirma: la reducción es de 1 por cada carta descartada, hasta un mínimo de 0, y se suma a otras reducciones con el menor de los mínimos.
3. **Rama Cementerio:** el Aliado es objetivo del Paso A de Golpe Solar y la rama se declara en ese paso (CP-068/069). En el Paso A todavía no se sabe cuánto se descartará. Lo conservador es lo siguiente:
   - en el A es legal si podría jugarse con la **máxima reducción alcanzable**: min(2, cartas de la Mano distintas del propio Golpe Solar, que está `jugandose`);
   - en el E se revalida (CP-041) y se comprueba el pago con la reducción real;
   - si no puede pagarse, esa parte se resuelve sin efecto, sin sustituir el objetivo, y el resto (Barajar) se aplica.
4. **Rama Mano:** el Aliado se elige en el E, tras el descarte. Una carta descartada ya no está en la Mano. Un Aliado descartado tampoco puede jugarse por la rama Cementerio, porque esa rama fijó su objetivo en el Paso A, cuando la carta aún no estaba en el Cementerio.
5. «Baraja hasta una carta oponente de coste 2 o menos»: objetivo del Paso A (0 o 1), en juego.

**Respuesta.** La reducción es dinámica: = cartas efectivamente descartadas en el Paso E de Golpe Solar, medida justo antes del Paso B del Aliado y tratada como B1 con mínimo 0 (CP-088). La legalidad de la rama Cementerio en el Paso A se mide con la reducción máxima alcanzable y se revalida en el E.

**Confianza:** alta en el momento del cálculo y en B1 (ejemplo literal); media en la regla de legalidad del Paso A de la rama Cementerio.

**Cambio:** **sí**, para conectar #259:
- `reduccion_coste.cantidad` admite una cantidad dinámica (`resultado_paso` del descarte);
- la ranura `jugable` del Cementerio se valida en el A con la cota máxima y se revalida en el E.

**Revisión de la ficha CP-088:** añadir que la cantidad de la reducción puede ser dinámica y se fija en el B1 de la carta jugada. No hace falta un aviso nuevo.

---

## P10 — Suelo de la Fuerza en 0 (D.FUERZA duda 1)

**(a) DAR literal.** «Sólo los Aliados tienen Fuerza y esta toma valores enteros **positivos o cero**» (`01:12`). Fuerza en juego = suma de la base y los modificadores (`08:268-272`).

**(b) Interpretación.**
- La duda partía de que el DAR no fija un suelo, pero `01:12` sí lo fija: **la Fuerza nunca es negativa.** Lo implementado (`max(0, suma)`) es literal.
- Los modificadores se suman sin recortarse uno a uno, y el suelo se aplica a la lectura. Es la forma natural de leer «la suma… representa la Fuerza» (`08:268-272`): la Fuerza es la suma, acotada por `01:12`. Así, +X tras −X vuelve a la base.
- En combate, un bloqueador con suma −1 frente a un atacante de Fuerza 0 tiene Fuerza 0: hay empate y **ambos son Destruidos** (`05:107-108`). Es el resultado correcto.

**Respuesta.** Correcto como está, y ahora con base literal.

**Confianza:** alta en el suelo; media-alta en la acumulación sin recorte. La alternativa sería recortar cada modificador al aplicarlo; no tiene apoyo textual.

**Cambio:** ninguno. Basta con citar `01:12` en la documentación del contrato. No requiere CP (es DAR literal).

---

## P11 — #043 «en tu Agrupación» y «de un Castillo» (D.FUERZA duda 3)

**(a) DAR literal.**
- Agrupación, paso 2: «Se disparan y resuelven las habilidades que indiquen “Al comienzo del turno” o “Al comienzo de la Agrupación” o “En la agrupación”» (`05:23-24`).
- «En el primer turno del juego, se salta la Fase de Agrupación» (`08:8-9`).
- Un objetivo puede ser una zona de juego (`08:379-380`).

**(b) Interpretación.**
1. **«En tu Agrupación»** es la disparada del paso 2 de la Agrupación propia, nombrada literalmente en `05:23-24`. Modelarla como `comienzo_turno` tras agrupar coincide con ese paso. En el primer turno no hay Agrupación, así que no se dispara (literal; coincide con ECL-012 Q5).
2. **«De un Castillo»:** elegir el Castillo es elegir una zona entre varias, es decir, un objetivo (`08:377-382`). El proyecto ya adoptó que «un Castillo» se elige en el Paso A (ECL-012 Q9 para Asmodeus, `ECL-012:199`, por analogía con ECL-011 P1). Elegirlo al resolver es un **desvío de implementación** frente a un criterio adoptado. El impacto es bajo: el rival conoce el Castillo en el Paso D y una inmunidad de jugador se evalúa contra lo declarado.

**Respuesta.** (1) Correcto como está. (2) El Castillo debe elegirse en el Paso A de la disparada (ETB y Agrupación) y revalidarse en el E.

**Confianza:** alta en (1); media-alta en (2), porque ya está adoptado.

**Cambio:** **sí** en (2): bajo, sin urgencia.

---

## P12 — #087 Abel: «Héroes que controles o Aliados que controle tu oponente» (D.FUERZA duda 4)

**(a) DAR literal.**
- 7.3 A: «se selecciona el efecto que se quiere utilizar en caso de que la habilidad te permita elegir» (`07:52-53`).
- 7.5: los efectos que modifican la Fuerza sin duración son siempre por el turno (`07:79-81`).
- Efectos múltiples, «eligiendo uno o más» (`08:225-227`).

**(b) Interpretación.**
- En el catálogo, la «o» entre dos alternativas indica elección (ver #222, que usa «y/o» cuando quiere combinar). Leerla como elección de la cuenta en el Paso A es lo más fiel a la letra.
- Una alternativa es la cuenta de la unión («la cantidad de [Héroes propios] o [Aliados rivales]» = cuántos elementos cumplen una u otra descripción). Como los dos conjuntos son disjuntos, eso equivale a la **suma**. Es gramaticalmente posible, pero exigiría leer «o» como «y» y duplica la potencia de la carta.
- Como el jugador elige libremente, la lectura «modo» equivale en la práctica a «el mayor de los dos».
- «Héroes» = Aliados de Raza Héroe que controles, **incluido Abel**: el texto no dice «otros».
- La cuenta se mide en el Paso E.
- Un modo cuya cuenta sea 0 en la declaración daría una ganancia de 0 (0 %) y no puede elegirse (F1 Q2).
- Por el turno (7.5, literal).

**Respuesta.** Elección de la cuenta en el Paso A (lo implementado), medida en el E, por el turno, con Abel incluido. Añadir: un modo con cuenta 0 no es elegible.

**Confianza:** media.

**Cambio:** mínimo (umbral del modo con cuenta 0).

**Para el usuario:** ¿«o» = elegir una de las dos cuentas (recomendado) o la suma de ambas? Cambia de forma notable la potencia de la carta.

---

## P13 — #173 Altar del Juramento (D.FUERZA duda 5)

**(a) DAR literal.**
- Subir = enviar «a la mano de su dueño» (`08:492-494`); las cartas solo van a zonas fuera del juego de su dueño (`08:219-221`).
- Hasta (`08:289-295`).
- Los cambios de zona aleatorios desde zona privada no afectan (`08:16-19`); el Cementerio es zona pública.

**(b) Interpretación.**
1. **«Ganan o pierden 2»** con sujeto plural y «o» simple: un solo signo para todos los elegidos, elegido en el Paso A. El contraste con el «y/o» de #222 (P14) refuerza esta lectura. Hasta dos Aliados, elegidos en el Paso A (0 a 2). Media.
2. **«Del Cementerio a tu mano»:** Subir lleva la carta a la mano de su **dueño**. Una carta del Cementerio rival iría a la mano del rival, lo que contradice «a tu mano». Por tanto es el Cementerio propio. Media-alta.
3. **«Hasta dos cartas al azar»:** el controlador elige cuántas (0 a 2, `08:289-293`) y las cartas concretas se sacan al azar. No son objetivos (el azar excluye la selección, `08:377-386`). Elegir 0 cumple al 100 %. Con menos cartas en el Cementerio, en la medida de lo posible (`08:646-651`). Media-alta.

**Respuesta.** Correcto como está.

**Confianza:** media en (1); media-alta en (2) y (3).

**Cambio:** ninguno.

---

## P14 — #222 Udjat «y/o» (D.FUERZA duda 6)

**(a) DAR literal.** Objetivos necesarios para utilizar la habilidad (`07:45-49`); Hasta (`08:289-295`).

**(b) Interpretación.**
1. **«Dos Aliados ganan y/o pierden 1»:** cada Aliado con su propio signo (ambos ganan, ambos pierden o uno y uno). «Dos Aliados» son dos objetivos distintos y necesarios. Con un solo Aliado en juego no existen los objetivos requeridos y el modo de Fuerza no se ofrece (7.3; ECL-019 Q1). Media-alta.
2. **Fase Final: «hasta dos cartas del Cementerio oponente»:** son cartas de una zona pública elegidas con «hasta», así que en rigor se eligen en el Paso A (`08:294-295`; ECL-011 P1). Implementado al resolver (`op: hasta`): ver la observación O1.

**Respuesta.** (1) Correcto como está. (2) Ver O1.

**Confianza:** media-alta en (1).

**Cambio:** ninguno por (1).

---

## P15 — #231 / #235 sin evento (F3_ecl026 duda 3)

Ya decidida por el usuario (ECL-026 P6, decisiones 7–8; `F3_adopciones.md:171`):
- #231 «Cuando sea Destruida» **no** se dispara por la razón `arma_sin_portador`;
- #235 solo si el Cementerio es el del controlador previo.

**No se reabre.** Cuando se añadan esos eventos, aplicar tal cual.

---

## P16 — Salida opcional de un Arma al expirar una conversión: momento de la elección (F3_ecl026 duda 4)

**(a) DAR literal.**
- Fase Final, paso c: «Concluyen todos los efectos que digan… “Este turno”…» (`05:118-122`); el paso d es el Robo (`05:123`).
- Agrupación, paso 1: «Concluyen los efectos que digan “hasta el próximo turno”…» (`05:20-22`); el paso 2 son las disparadas «Al comienzo del turno» (`05:23-24`).
- 7.4: el jugador activo declara primero sus disparadas simultáneas y luego el oponente (`07:67-71`).
- «Si en algún momento un Arma… queda sin portador válido, esa Arma es enviada al Cementerio» (`08:406-409`).

**(b) Interpretación.**
1. El envío del Arma ocurre **en** el paso de expiración (c de la Fase Final o 1 de la Agrupación), como acción de regla («en algún momento»).
2. La disparada de salida nace en ese paso. Por el mismo principio que ECL-017 Q1, ECL-016 y F3 Q1 (la disparada nacida de una acción se declara al terminar esa acción completa), y como ya indicó ECL-023 1(b) («van por el bloque ordinario APNAP»), se declara **al terminar todas las expiraciones del paso**, en un bloque APNAP (primero el jugador activo). Lo hace el **controlador previo** del Arma (CP-056), con su elección «puedes» y sus costes (#141: Descartar) en ese momento.
3. **Fase Final:** el bloque se resuelve dentro del paso c, antes del Robo (d) y del límite de Mano (e). Una elección pendiente en el paso c es correcta: el turno no avanza hasta que se resuelva.
4. **Agrupación:** el bloque se resuelve al terminar el paso 1, **antes** de las disparadas «Al comienzo del turno» del paso 2. No se mezcla con ellas, porque nació en una acción anterior.
5. Si el controlador previo es el jugador no activo, decide él. Las elecciones las hace cada controlador, no el jugador activo.

**Respuesta.** Hay que elegirlo en ese mismo momento. La salida (obligatoria u opcional) se declara y resuelve al cerrar el paso de expiración, en bloque APNAP, por el controlador previo, antes de seguir con el paso siguiente (Robo / disparadas del comienzo del turno).

**Confianza:** media-alta en la Fase Final; media en la Agrupación (cabe leer que se unen al bloque del paso 2).

**Cambio:** probablemente ninguno en el diseño (el motor despacha tras `_concluir_efectos_de_turno` / `_avanzar_turno`). Falta una prueba de punta a punta con #141 y verificar que, en la Agrupación, el despacho ocurre antes de las disparadas de `comienzo_turno`. Conviene añadir una línea a la ficha **CP-071** (revisión menor, sin aviso nuevo).

---

## Observación transversal O1 — Cartas de los Cementerios con «hasta» elegidas al resolver

**Cartas afectadas:** #142, #005/#078 (Fase Final), #184 (vía `repartir`) y #222 (Fase Final, vía `op: hasta`).

**Qué hace el motor:** elige las cartas de los Cementerios en el Paso E.

**Qué dicen el DAR y los criterios adoptados:**
- «Hasta»: «en general las cartas elegidas, de ser mayor a 0, se eligen en el paso A» (`08:294-295`);
- las cartas de zona pública son objetivos (`08:67-70`, ECL-019);
- ECL-011 P1 (adoptado): «Elige el controlador en el Paso A; puede elegir 0».

**Por qué importa:** el rival no ve los objetivos en el Paso D, y la cota dinámica (#142: Fuerza del portador) se mediría en el A, no en el E.

**Valoración:** es un desvío de implementación preexistente, ya presente en #121 y #225, no una duda de regla nueva. Recomiendo:
- registrarlo como desviación conocida;
- corregirlo en bloque cuando se toque `repartir`, reutilizando `objetivos_declaracion`, con cota medida en el A y revalidación por objetivo en el E (CP-041).

No bloquea ninguna carta. Confianza: media-alta en el criterio; prioridad baja.

---

## Alternativas descartadas y riesgo

- **P3, Fuerza 0 fuera del juego:** deja muerta la cláusula de Satanás. Si fuera la correcta, Satanás nunca haría Botar por esa vía.
- **P4, usar el coste del Paso A** si el objetivo ya no es vigente: contradice CP-041 punto 3. Riesgo: el rival Botaría 0 en lugar de N en ese caso límite.
- **P9, reducción calculada en el Paso A** (por cartas «a descartar»): el descarte ocurre en el E y el ejemplo de `08:624-629` lo vincula a lo descartado. Riesgo: permitiría reducir sin descartar.
- **P12, suma:** ver «para el usuario». Riesgo: Abel daría hasta el doble de Fuerza.
- **P16, unir la salida al bloque del paso 2 de la Agrupación:** solo cambia el orden entre disparadas. Riesgo bajo.

## Contrato técnico sugerido para el motor (no normativo)

1. `_resolver_cantidad_dinamica` / `fuerza_carta`: fuera del juego y con tipo impreso Aliado, devolver la Fuerza impresa. Si el objetivo no es vigente, 0 con `objetivo_no_vigente`. «portador» inexistente: 0.
2. Umbral del Paso A para cantidades nulas: los objetivos o modos cuya cantidad declarada sería 0 y son la única parte del efecto no se ofrecen (#005 Oro/coste 0, #087 modo con cuenta 0, #201 con 0 Aliados).
3. `barajar_resto`: no barajar si el resto es vacío y el efecto no buscó ni mostró.
4. `reduccion_coste.cantidad` admite `{"tipo": "resultado_paso", ...}`; se evalúa justo antes del B1 de la carta jugada. Ranura `jugable` del Cementerio: en el A, cota máxima min(2, Mano interactuable); en el E, revalidación.
5. #043: ranura de Castillo en el Paso A (`jugador`/`castillo` como objetivo) para el ETB y la disparada de Agrupación.
6. Despacho de salidas de Armas en las expiraciones: bloque APNAP al cerrar el paso c / el paso 1, antes de continuar.

## Casos de prueba sugeridos

1. Satanás: Aliado de Fuerza 4 en el Cementerio, Subido → el rival Bota 4. Ídem si el Aliado sale del Cementerio antes del E → no se sube y el rival Bota 0.
2. Chamuel con solo Oros y cartas de coste 0 en juego → la habilidad no se ofrece. Con una carta de coste 3, elegida y Destruida antes del E → Bota 0, sin efecto.
3. Karakórum con 0 Aliados → no se ofrece. Con 2 Aliados → mira 2, ambas a la mano y sin evento de barajado.
4. Golpe Solar con 2 cartas más en la Mano, rama Cementerio con un Aliado de coste 3 y 1 Oro: en el A es legal (3−2=1). En el E se descartan 2 → paga 1. Si se descarta 1 → coste 2, no puede pagar: la parte de jugar se resuelve sin efecto y Barajar se aplica.
5. Golpe Solar descartando un Aliado → ese Aliado no es candidato en ninguna rama.
6. Bloqueador con suma de Fuerza −1 frente a un atacante de Fuerza 0 → ambos Destruidos.
7. #043 en el turno 1 del jugador → sin disparo de Agrupación. En el turno 2 → elige el Castillo en el Paso A.
8. Abel con 0 Héroes propios (imposible, porque él cuenta) y 0 Aliados rivales → solo el modo Héroes es elegible.
9. Tótem convertido por #143 «por el turno» portando #141 → en el paso c, el controlador previo elige si Descarta. El Robo del paso d ocurre después.
10. Ídem con el Arma controlada por el jugador no activo → decide ese jugador.

## Tabla de decisiones

| # | Duda | Recomendación | ¿Coincide con lo implementado? | Confianza | ¿Para el usuario? |
|---|---|---|---|---|---|
| P1 | #119 «por cada… puedes» | `hasta` de 0 a N (Aliados puestos) | Sí | alta | no |
| P2 | #201 con 0 Aliados | No utilizable (umbral 0 %); resto vacío no baraja | **No**: cambia | alta / media-alta | no |
| P3 | Fuerza fuera de juego | Fuerza impresa (tipo impreso Aliado) | **No**: cambia; CP nuevo | media-alta | no |
| P4 | #005 objetivo no vigente; Oro/coste 0 | No vigente → 0 (sí); Oro/coste 0 no elegible | Parcial: cambia lo del Oro | media-alta | no |
| P5 | #184 «esa misma cantidad»; condición | Cartas efectivamente movidas; condición en el Paso A | Sí | alta / media-alta | no |
| P6 | #142/#189 sin portador; +1 propio | 0 sin portador; incluye el +1 | Sí | alta / media | no |
| P7 | #153 coste impreso | Impreso (literal `08:149-151`) | Sí | alta | no |
| P8 | #229 y Miguel | Ya decidido por el usuario: fuera | Sí | — | no (cerrado) |
| P9 | #259 reducción dinámica | Cartas realmente descartadas, en el B1 del Aliado; rama Cementerio con cota máxima en el A | Nuevo: requiere implementación | alta / media | no |
| P10 | Suelo de Fuerza | `max(0, suma)`; literal `01:12` | Sí | alta | no |
| P11 | #043 Agrupación; «un Castillo» | Paso 2 de la Agrupación propia (sí); Castillo en el Paso A | Parcial: cambia el Castillo | alta / media-alta | no |
| P12 | #087 Abel «o» | Modo elegido en el Paso A; modo con cuenta 0 no elegible | Sí (+ umbral) | media | **sí** |
| P13 | #173 signo, Cementerio, al azar | Un solo signo; Cementerio propio; cuántas se elige y cuáles al azar | Sí | media / media-alta | no |
| P14 | #222 «y/o» | Signo por Aliado; dos Aliados distintos necesarios | Sí | media-alta | no |
| P15 | #231/#235 | Ya decidido por el usuario | Sí | — | no (cerrado) |
| P16 | Salida opcional al expirar | Elección en el momento, bloque APNAP al cerrar el paso c / el paso 1, controlador previo | Sí (falta prueba) | media-alta / media | no |
| O1 | «Hasta» en Cementerios al resolver | Desvío conocido; mover al Paso A cuando se toque `repartir` | No (preexistente) | media-alta | no |

## CP nuevos o revisados

- **CP nuevo** (primer número libre, p. ej. CP-090): P3, Fuerza fuera del juego = impresa. Cambia el resultado de resoluciones efectivas.
- **Revisión de CP-088:** P9, cantidad de reducción dinámica, fijada en el B1 de la carta jugada.
- **Revisión menor de CP-071:** P16, momento de declaración de la salida del Arma en las expiraciones.
- **Sin cambios:** CP-086, CP-087 y CP-089. P2, P4, P11 y P12 aplican criterios ya adoptados (F1 Q2/Q4, ECL-012 Q9) y no requieren CP.

## Preguntas que solo el usuario puede decidir

1. **P12 (#087 Abel):** «la cantidad de Héroes que controles o Aliados que controle tu oponente», ¿se lee como **elegir una de las dos cuentas** (recomendado, lo implementado) o como **la suma de ambas**?

— Especialista Claude
