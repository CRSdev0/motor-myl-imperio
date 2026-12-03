# CONSULTA 03 — Razas, "de nombre X" y la construcción de filtro por nombre

**Destinatario:** especialista de reglas de *Ángeles y Demonios: Vigilantes*
**Solicitante:** equipo de desarrollo del simulador
**Fecha:** 2026-09-28
**Documentos previos:** `docs/dar/resolucion_reglas_6b.md` (D1–D6),
`docs/dar/dictamen_02_continuas_activadas.md` (D7–D16)
**Motivo:** al verificar las 302 cartas contra sus imágenes se ha descubierto que
**D10.2 del dictamen 02 se apoya en una cláusula que no existe en este juego**, y
que hay una construcción de filtro por nombre que no estaba catalogada.

---

## 1. Qué ha pasado, en resumen

La base de datos de 302 cartas se copió de una API pública. Al cotejarla con las
imágenes impresas han salido **118 cartas con texto que no coincide**, y entre
ellas cuatro tenían esta frase:

> "Se considera Azi en todas las Zonas" (Dagon, #073)
> "Se considera Bandido en todas las Zonas" (Canaán #083, Cush #158)
> "Se considera Titán en todas las Zonas" (Azazel, #133)

**Las cuatro son invenciones de esa API.** Ninguna de esas cartas imprime esa
frase, y sus raza reales son las del icono: Dagon = Dragón, Canaán = Guerrero,
Cush = Guerrero, Azazel = Sombra. Verificado una a una contra la imagen.

Y en las 302 cartas **no hay ninguna que tenga la cláusula "Se considera X en
todas las Zonas"**. Ninguna. Por tanto D10.2 del dictamen 02, que la daba por
buena, describe una mecánica que no está en el juego, y su conclusión de que
"un Oro cuenta si su texto dice 'Se considera Azi'" no tiene ninguna carta que lo
cumpla.

Lo que sí aparece, y no estaba catalogado, es una construcción distinta:

> "una carta **de nombre** Azi" / "un Oro **de nombre** Azi"

Y hay un segundo matiz que no sé si es real o si estoy leyendo mal: la palabra
sola, sin "de nombre", usada como si fuera una categoría.

---

## 2. Los hechos, que son comprobables

### 2.1 Las únicas razas que existen son las del icono

Distribución de las 302 cartas por su raza **impresa**:

| Raza | Cartas |
|---|---|
| *(sin raza)* | 186 |
| Sombra | 14 |
| Caballero | 13 |
| Eterno | 13 |
| Bestia | 13 |
| Sacerdote | 12 |
| Dragón | 11 |
| Faerie | 11 |
| Guerrero | 10 |
| Héroe | 10 |
| Caballero/Guerrero/Héroe | 3 |
| Eterno/Faerie/Sacerdote | 3 |
| Bestia/Dragón/Sombra | 3 |

**Azi, Bandido y Titán no son raza de ninguna carta.** Cero.

Nueve cartas tienen **tres** razas a la vez: #245 Custodios, #246 Arcanistas,
#247 Nefandos, #248 Paladín David, #249 Ángel Samyaza, #250 La Última Bestia,
#298 Paladín de la luz, #299 Ángel Miguel, #300 Lucifer el Caído. (Las últimas
tres son las variantes `_enoc` de arte conceptual.)

### 2.2 Las tres cartas que usan "de nombre"

```
#073 Dagon [Aliado, Dragón, poder 2, coste 1]
Furia.
Cuando entra en juego, busca una carta de nombre Azi en tu Castillo y ponla en tu mano.
Gana 2 de Fuerza por cada Oro Azi de distinto nombre que controles.

#075 Valefor [Aliado, Dragón]
Furia.
Cuando haga daño, conviértelo en un Oro de nombre Azi hasta tu próximo turno con la
habilidad "En tu Fase Final, Baraja una carta de un Cementerio" y muévelo a tu Oro
Pagado o mira tres cartas del tope de tu Castillo, pon una carta en tu mano y otra en
tu Cementerio.

#167 Rugido de Titán [Talismán]
Reduce su coste en un Oro hasta un mínimo de 1 por cada Aliado que controles y/o
muestres de tu mano de nombre Titán.
Prevén que una carta Titán sea Anulada, cancelada o afectada por un efecto oponente.
```

### 2.3 Las cartas cuyo nombre contiene "Azi"

| # | Nombre | Tipo | Raza |
|---|---|---|---|
| 151 | Azi Demoniaco | Aliado | Bestia |
| 152 | Azi del Abismo | Aliado | Sombra |
| 175 | Escamas de Azi | Oro | — |

Y #175 dice, en su propia habilidad:

> "…para buscar un Oro o **un Azi** en tu Castillo y ponerlo en tu mano."

Es decir: **la misma palabra "Azi" aparece como nombre de carta (#175) y como
categoría** ("un Azi"), en dos construcciones distintas del mismo texto.

### 2.4 Los Oros con "Azi" en el nombre

Solo uno: **#175 Escamas de Azi**, un Oro impreso.

Pero hay caminos para crear más: #151 y #152 "convierten este Aliado hasta tu
próximo turno en un Oro", conservando su nombre, y #075 Valefor convierte a un
Aliado "en un Oro **de nombre Azi**".

---

## 3. Preguntas

### D17 — "de nombre X": ¿nombre exacto, o nombre que contiene X?  ⟨BLOQUEANTE⟩

**D17.1** ¿"una carta de nombre Azi" significa una carta cuyo nombre es
**exactamente** "Azi", o una carta cuyo nombre **contiene** "Azi"?

Esto decide si el ETB de Dagon encuentra algo:
- Con coincidencia exacta: no encuentra ninguna, porque ninguna de las 302 se
  llama exactamente "Azi".
- Con coincidencia parcial: encuentra #151 Azi Demoniaco y #152 Azi del Abismo.

**D17.2** El caso de prueba que hay que resolver: **#167 Rugido de Titán** dice
"Prevén que una carta **de nombre** Titán sea Anulada" y su propio nombre es
"Rugido de Titán". ¿Esa carta se protege a sí misma?

- Si es coincidencia exacta, no: se protege una carta que se llame
  exactamente "Titán", y no existe ninguna.
- Si es coincidencia parcial, sí, y además el Talismán sería auto-protector, lo
  que es un rasgo de diseño muy concreto.

**D17.3** #075 Valefor dice "conviértelo en un Oro **de nombre Azi**". ¿Eso
significa que la carta **pasa a llamarse** "Azi" (y por tanto es una carta de
nombre Azi a efectos de Dagon y de sí misma), o que **adquiere** la designation
Azi sin cambiar su nombre? Son cartas distintas para cualquier efecto futuro.

### D18 — "un Azi" y "una carta Titán" sin "de nombre": ¿categoría o nombre? ⟨BLOQUEANTE⟩

**D18.1** En #175, "busca un Oro **o un Azi**" y en #167 "Prevén que una carta
**Titán** sea Anulada": la palabra va **sola, sin "de nombre"**. ¿Es una categoría
de carta, como "un Aliado" o "un Talismán", o es una referencia al nombre?

**D18.2** Si es categoría: **no hay ninguna carta de esas categorías en la
edición de 302** que estamos usando. ¿Es una categoría que existe en el juego
pero vacía en esta edición, o una construcción que este producto no usa?

**D18.3** Si puede obtenerse por conversión o renombrado (ver D17.3), ¿entonces
una carta convertida cuenta como "un Azi" de categoría, o solo como "de nombre
Azi"? Son dos caminos distintos y no quiero implementar uno suponiendo el otro.

### D19 — "de distinto nombre" en Dagon ⟨BLOQUEANTE⟩

"…Gana 2 de Fuerza por cada Oro **Azi de distinto nombre** que controles."

**D19.1** ¿"de distinto nombre" es distinto **entre sí** (dos Oros Azi con
nombres diferentes cuentan 2), o distinto **respecto a la carta que lo dice**
(un Oro Azi cuenta si su nombre es distinto del de Dagon)?

**D19.2** En el pool solo hay **un** Oro con "Azi" en el nombre (#175 Escamas de
Azi). Con la lectura de "entre sí", Dagon ganaría como mucho +2. Con la lectura
"distinto respecto a la referencia", también +2, porque "Escamas de Azi" es
distinto de "Dagon". **¿Hay algún caso donde las dos lecturas den números
distintos?** Si no las hay, dilo, porque entonces es irrelevante y no merece la
pena modelarlo.

### D20 — Las 9 cartas de tres razas y el Trono del Dragón ⟨BLOQUEANTE⟩

#026 Trono del Dragón: "Si controlas **tres o más Aliados de la misma Raza**…"

**D20.1** Una carta de tres raza, como #245 Custodios
(Caballero/Guerrero/Héroe), ¿cuenta como Caballero, como Guerrero y como Héroe a
la vez? Es decir: ¿2 Caballeros + Custodios ya son "tres Aliados de la misma
Raza"?

**D20.2** Si cuenta en los tres grupos a la vez, ¿el orden de las tres rasa
importa para algo, o es un conjunto?

**D20.3** Esto cambia la condición **muchísimo**: con solo 9 cartas multi-raza
de 128 Aliados, la diferencia entre contarlas o no puede ser la diferencia entre
una carta que se activa a media partida y otra que casi nunca se activa.

### D21 — Confirmación de que "Se considera X en todas las Zonas" no existe ⟨BLOQUEANTE⟩

**D21.1** Se ha comprobado carta por carta que **ninguna de las 302** imprime esa
cláusula, y que las cuatro que la API les atribuyó son invenciones suyas. ¿Lo
confirmas? Es importante porque **D10.2 del dictamen 02 la daba por válida**, así
que esa parte del dictamen hay que corregirla.

**D21.2** Si en alguna edición o producto del juego esa cláusula sí existe,
dilo: significaría que la 302 no es el juego completo y que hay cartas que
nunca veremos.

### D22 — Las nueve carreras, y qué son las cartas "sin raza"

**D22.1** ¿La lista de 9 raza (Sombra, Caballero, Eterno, Bestia, Sacerdote,
Dragón, Faerie, Guerrero, Héroe) es la lista completa de las que existen en el
juego, o hay más que no aparecen en esta edición?

**D22.2** Las 186 cartas "sin raza" son Talismanes, Oros, Tótems y Armas. Como
"tus Aliados" solo incluye Aliados, ¿es correcto que un Tótem con Fuerza no
cuente nunca para "tres Aliados de la misma Raza"?

---

## 4. Formato de respuesta

Por cada pregunta:

```
### D17.1 — <BLOQUEANTE|SECUNDARIA>
**Veredicto:** <una o dos frases>
**Cita DAR:** <archivo>:<línea> — "<texto entrecomillado>", o "ninguna: es
construcción de texto de carta, no de regla general"
**Consecuencia para el motor:** <qué cambia>
**Caso de prueba:** <escenario concreto con resultado esperado>
```

Si el DAR no lo resuelve: `NO DETERMINADO POR EL DAR`, qué haría falta para
cerrarlo, y el **default conservador**.

Al final, una tabla resumen y una lista de **"Lo que esto corrige"**: qué partes
de D10.2 del dictamen 02, y del trabajo de programación que ya existe, quedan
anuladas.

## 5. Por qué esta consulta es urgente

El motor construyo sobre la premisa equivocada: un filtro de raza que reconoce
"raza adquirida", un contador de Oros Azi por raza, y la conclusión de que la
continua de Dagon era *inerte* porque ningún Oro del pool es Azi. **Las tres cosas
son falsas**: Dagon no filtra por raza sino por nombre, y hay al menos un Oro con
Azi en el nombre (#175) más al menos dos cartas que pueden convertirse en Oros.

Cualquier cosa que se construya antes de cerrar esto se construye sobre arena.
