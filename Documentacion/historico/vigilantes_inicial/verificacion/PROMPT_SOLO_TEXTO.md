# PROMPT — Solo texto de habilidad

Este prompt **sustituye** a `PROMPT_TRANSCRIPTOR.md` para el trabajo de corregir
la base de datos. No le pidas números, ni raza, ni tipo: esa información ya está
bien en la base y en las cartas anteriores el agente los invirtió 5 de 5. Aquí no
hay nada que ver con eso.

Copia este bloque entero. Cambia solo la línea **LOTE ACTUAL** en cada tanda.

**LOTE ACTUAL: cartas 010 a 030**

---

## TAREA

Transcribe **el texto de habilidad** de las cartas indicadas. Eso es todo.

Los archivos están en `imagenes_vigilantes/` y se llaman
`NNN_nombre_de_la_carta.png`. Cada archivo es UNA carta. El texto que te pido es
**únicamente el del recuadro inferior de habilidades**, el que va sobre el marco
con las alas o la gárgola. Nada más de la carta.

**No extraigas:** poder, fuerza, coste, raza, tipo, clase, ilustrador, el texto de
sabor, ni el código de serie. Nada de eso. Si lo escribes, sobra.

---

## CARTAS QUE NO DEBES TRANSCRIBIR

**Las cartas 015, 016 y 017 están fuera de alcance.** Son de arte conceptual y su
recuadro no lleva texto de habilidad normal. No las abras, no las transcribas, no
pongas nada de ellas en el fichero. Si te las encuentras al recorrer el rango,
sáltatelas sin comentar.

El rango de este lote es **010 a 030**, o sea 21 cartas, de las que se
transcriben **18**. Si te salen 21, te has saltado la exclusión.

---

## LO QUE IMPORTA

La base de datos de este proyecto está mal en este campo y solo en este campo. El
error que tiene es **que le faltan frases enteras**, sobre todo las que van en
cursiva, que son las restricciones: *"No puedes…"*, *"Sólo puedes…"*, *"Esta
habilidad no puede ser cancelada"*, *"Este efecto no puede ser prevenido"*, etc.

Así que tu trabajo es copiar **TODO** lo que hay en el recuadro, en orden, sin
saltarte nada. Si el recuadro tiene cinco frases, cinco frases. Si una frase te
parece ambiguo o redundante, **da igual: se copia igual**. No es tu
trabajo decidir qué es importante, es tu trabajo no perder nada.

### Reglas de copia

1. **Literal.** Reproduce el texto tal cual está. No lo reescribas, no lo resumas,
   no lo arregles, no unifiques dos frases parecidas.
2. **Con tildes.** "Tótem", "más", "próximo", "mínimo", "sólo", "Única". Sin
   tildes el texto deja de servir para buscar cosas.
3. **Mayúsculas como están.** "Roba", "Baraja", "Destierra", "Bota", "Descarta",
   "Anular", "Aliado", "Oro", "Cementerio", "Castillo", "Mazo Castillo",
   "Talismán". Si un verbo va con mayúscula en la carta, con mayúscula.
4. **Puntuación.** Punto entre frases. Comas donde las haya. Las comillas y los
   paréntesis también.
5. **No normalices los nombres.** Si la carta imprime `ANGEL JOFIEL` sin tilde,
   se copia `ANGEL JOFIEL`. No lo arregles por parecerte más correcto.
6. **Los puntos y las comas van por texto**, no por la carta. La base de datos ya tiene
   bien los números; no los toques aunque los veas.

### Los tres estilos del recuadro

Distínguelos, porque no es decoración: cada estilo significa algo distinto.

| Estilo | Qué es | Qué hago con él |
|---|---|---|
| **Negrita** al principio | keywords: `Furia.` `Imbloqueable.` `Exhumar.` `Única.` `Indesterrable.` `Indestructible.` | van en su campo `keywords` |
| *Cursiva* | restricciones y advertencias | van en su campo `cursiva` |
| Redonda | el resto de la habilidad | va en `texto` |

Un mismo recuadro puede tener los tres. Escribe el texto **completo y plano** en
`texto`, y además rellena `keywords` y `cursiva` con lo que va en cada estilo. La
información de estilo no se pierde: va aparte.

En `cursiva`, si hay varios tramos, **uno por línea**. Copia solo el texto en
cursiva, sin los asteriscos.

---

## CUANDO NO SEPAS LEER

No adivines y no completes por sentido común. Si algo está borroso, tapado por la
ilustración o no se distingue:

- escribe `[ilegible: qué parte]` en el punto exacto, y
- anótalo en la sección `SIN LEER` del final.

Un hueco declarado es información. Una palabra inventada se propaga a todas las
reglas de esa carta y aparece tres turnos después, cuando ya no se sabe de dónde
salió.

---

## FORMATO DE SALIDA

Un `.md` por tanda en `datos/verificacion/texto/`. Formato **exactamente** así,
porque se lee con una herramienta y no quiero que haya que interpretarlo:

````markdown
# Texto de habilidad - cartas 010 a 030

### 010
keywords: ninguna
cursiva: ninguna
texto:
Una vez por turno, puedes Barajar una carta que no sea Oro o Robar hasta dos cartas.

### 014
keywords: Furia. Imbloqueable.
cursiva: |-
  Esta habilidad no puede ser cancelada.
texto:
Furia. Imbloqueable. Cuando entra en juego, tu oponente Descarta dos cartas y tú Robas hasta dos cartas. Esta habilidad no puede ser cancelada.

### 015
(excluida, no transcribir)
````


Reglas de formato, para que el parser no se rompa:

- Cada carta empieza con `### NNN`, exactamente tres dígitos, el número del archivo.
- `keywords:` en una línea. Si no hay, pon `ninguna`.
- `cursiva:` seguido de los tramos. **Un tramo por línea**, o el bloque `|-` si
  hay varios. Si no hay, pon `ninguna`.
- `texto:` y debajo el texto, que puede ocupar varias líneas. Acaba cuando empiece
  el siguiente `###`.
- Todo el texto de `texto:` **en el orden en que se imprime**, sin reordenar
  cláusulas para que quede más lógico.
- No añadas explicaciones, ni comentarios, ni reinterpretaciones entre cartas.

Al final, dos secciones obligatorias:

```markdown
## SIN LEER
- qué no pudiste leer, o "nada"
```

Y una tercera, de control, que es gratis y ya ha servido:

```markdown
## CONTROL
- rango pedido: 010 a 030
- cartas en el rango: 21
- transcritas: 18
- excluidas por ser arte conceptual: 015, 016, 017
- leídas con texto en cursiva: (cuenta)
- leídas con keyword: (cuenta)
- [ilegible] en total: (cuenta)
```

No analices ni comentes las cartas excluidas. No busques reimpresiones ni
compares textos entre cartas: eso se mira aparte, con herramientas, y no te hace
falte a ti.

---

## ANTES DE EMPEZAR, ESCRIBE ESTAS TRES LÍNEAS

```
LOTE: 010 a 030
EXTRAIGO: solo el texto del recuadro de habilidad, nada más
TAREA: copiar TODO, y en especial lo que va en cursiva
```

Si esas tres líneas no son correctas, no sigas: significa que no has entendido el
encargo, y es mejor pararse que devolver 287 transcripciones equivocadas.

---

## POR QUÉ ESTE ENCARGO ES ASÍ

Conviene que lo sepas, porque explica por qué el prompt es tan repetitivo:

- La base de datos se copió de una API pública sin revisar. En la comparación de
  285 cartas, la base coincide con la API en 285. O sea, la base es una copia
  fiel de una fuente que viene incompleta.
- Lo que le falta a esa fuente son cláusulas. En la revisión de las cartas 001 a
  005 faltaban *"No puedes poner en juego más de un Rafael por turno"* y
  *"Sólo puedes poner en juego un Uriel por turno"*, las dos en cursiva. Y en la
  127 la fuente se inventó una regla distinta.
- Por eso el texto que envíes va a **manda sobre la base**. Y por eso lo único que
  importa es que no falte ninguna frase.
