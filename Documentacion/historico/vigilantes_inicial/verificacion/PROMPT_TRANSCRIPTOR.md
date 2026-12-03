# PROMPT — Transcriptor de cartas (Ángeles y Demonios: Vigilantes)

Copia este bloque entero. Cambia solo la línea **LOTE** en cada tanda.

---

## TAREA

Transcribe **5 a 10 cartas** del directorio `imagenes_vigilantes/`. Los archivos se llaman
`NNN_nombre_de_la_carta.png`, donde `NNN` es el número de carta con ceros a la izquierda
(`001_miguel_secreta.png`, `002_angel_gabriel_secreta.png`…).

**LOTE ACTUAL: cartas 006 a 010**  ← cambia esto en cada tanda

Cada archivo es la imagen de UNA carta. Para cada una extrae los campos del esquema de abajo
y escribe el texto de habilidad **literalmente**, sin reescribirlo, resumirlo ni "arreglarlo".

---

## LOS DOS NÚMEROS — LÉELO ANTES DE NADA

Este es el punto donde fallaste en las cinco cartas anteriores, así que va primero y sin
ambigüedad:

| Dato | Dónde está en la carta | Cómo se ve |
|---|---|---|
| **PODER** (fuerza) | escudo de la **esquina superior IZQUIERDA** | el número grande dentro del escudo |
| **COSTE** | moneda de la **esquina superior DERECHA** | el número dentro de la moneda de oro |

En la carta 001 el escudo dice **5** y la moneda dice **3**. Por tanto esa carta es
**poder 5, coste 3**. Si en algún punto dudas, usa ese ejemplo como referencia.

**No intercambies los dos campos aunque parezcan simétricos.** No son simétricos: la izquierda
es poder y la derecha es coste. En las cinco cartas anteriores esto se invirtió en las cinco.

Si un número no se ve o no existe (por ejemplo un Talismán puede no tener poder), escribe
`ninguno`. No lo deduzcas ni lo pongas 0.

---

## CAMPOS A EXTRAER

Por cada carta, en este orden:

- `numero` — el `NNN` del nombre de archivo, con ceros. Ejemplo: `001`
- `nombre` — el nombre de la carta, **con sus tildes y mayúsculas** ("Ángel Gabriel", no
  "Angel Gabriel")
- `tipo` — Caballero/Guerrero/Sacerdote/Eterno/Adalid/Heroe/Fe/Tótem/Arma/Talismán **O** lo que
  ponga el marco lateral. Los Allies llevan su clase o Raza en la esquina superior izquierda,
  bajo el escudo.
- `raza` — la palabra que aparece bajo el poder (por ejemplo "Caballero", "Eterno",
  "Sacerdote"). Si no hay ninguna, escribe `ninguna`.
- `poder` — el número del escudo (arriba izquierda)
- `coste` — el número de la moneda (arriba derecha)
- `serie` — el código del pie de carta, con este formato exacto: `AYDV 161 S`
- `habilidad` — el texto del recuadro inferior, **completo y literal**

---

## REGLAS DE TRANSCRIPCIÓN DEL TEXTO

Estas reglas importan más que cualquier otra cosa del prompt. Un texto correcto pero
"reformulado" no sirve, porque se usa como fuente de verdad.

1. **Literal.** Reproduce cada frase tal cual aparece. No corrijas redacción, no
   reinterpretes, no unifíques lo que está en cursiva con lo que está en redonda.
2. **Con tildes.** "Tótem", "más", "próximo", "mínimo", "sólo". Sin tildes el texto deja de
   servir para buscar cosas.
3. **Mayúsculas significantas.** Respétalas: "Roba", "Baraja", "Destierra", "Bota",
   "Descarta", "Anular", "Aliado", "Oro", "Cementerio", "Castillo", "Mazo Castillo", "Talismán".
4. **Cursiva.** En estas cartas hay texto en *cursiva* dentro del recuadro. Márcalo con
   asteriscos: `*Este texto va en cursiva*`. Es importante: distingue restricciones y
   advertencias, y el motor necesita poder separar unas de otras.
5. **Keywords al principio.** Muchas empiezan con `Furia.` `Imbloqueable.` `Indestructible.`
   `Única.` etc. Transcríbelas y SEPÁRALAS del resto con ` | ` para que se vean como bloque,
   pero sin alterar su texto.
6. **Saltos de línea.** No hace falta conservarlos. Separa las frases con un punto y sigue.
7. **Párrafos largos.** Si la habilidad tiene varios párrafos o una lista de efectos,
   transcribe TODOS, en orden. No resumas "y así sucesivamente".
8. **Menús.** Si el texto dice algo como "Elige un efecto" o "Elige uno o dos efectos", es un
   Talismán con efectos alternativos. Transcribe **todas** las alternativas, separadas y
   numeradas. No elijas tú una.

---

## CONTROL DE INTEGRIDAD

Cada carta lleva en el pie un código de serie con el formato `AYDV <n> S`. Se ha comprobado
que en las cartas 001 a 005 el código sigue la regla `n = 159 + número`:

| número | serie esperado |
|---|---|
| 001 | AYDV 160 S |
| 002 | AYDV 161 S |
| 003 | AYDV 162 S |
| 004 | AYDV 163 S |
| 005 | AYDV 164 S |

- Escribe el código **que leas en la imagen**, no el que esperas.
- Al final del informe, comprueba si la serie que leíste sigue la regla y **avisa de cualquier
  salto, hueco o duplicado**. Es la única forma de detectar que falta una imagen.
- Si el número de archivo y el número impreso en la carta no coinciden, dilo.

---

## CUANDO NO SEPAS LEER

No adivines. Si algo está borroso, cortado, tapado por la ilustración o no se distingue:

- escribe `[ilegible: qué parte]` en el punto exacto
- y anótalo en la sección `SIN LEER` del final

Un `[ilegible]` es información útil. Una palabra inventada es un error que se propaga a todas
las reglas de esa carta y no se detecta hasta turnos después.

---

## FORMATO DE SALIDA

Un archivo Markdown por tanda, en `datos/verificacion/transcripcion_NNN_NNN.md`:

````markdown
# Transcripción — cartas 006 a 010

Fuente: `imagenes_vigilantes/`, serie AYDV 168 S a 172 S.

| numero | nombre | tipo | raza | poder | coste | serie |
|--------|--------|------|------|-------|-------|-------|
| 006 | ... | ... | ... | ... | ... | AYDV 168 S |
| 007 | ... | ... | ... | ... | ... | AYDV 169 S |

---

## 006 · <nombre>
**poder X · coste Y · <tipo> · AYDV nnn S**

<texto de habilidad literal, con *cursiva* marcada>
````

Al final del archivo, dos secciones obligatorias:

```markdown
## CONTROL DE SERIE
- serie leída: 168, 169, 170, 171, 172
- esperada por la regla (159 + número): 168, 169, 170, 171, 172
- resultado: COINCIDE  /  DISCREPANCIA EN: ...

## SIN LEER
- (lista de lo que no pudiste leer, o "nada")
```

---

## ANTES DE EMPEZAR, CONFIRMA

Escribe estas cuatro líneas y luego empieza:

```
LOTE: 006 a 010
PODER = escudo ARRIBA IZQUIERDA
COSTE = moneda ARRIBA DERECHA
TEXTO: literal, con tildes, cursiva marcada
```

---

## POR QUÉ INSISTO TANTO EN LOS NÚMEROS Y EN EL TEXTO LITERAL

Lo digo porque ya se comprobó con las cinco primeras cartas:

- Los números salen **invertidos en las 5 de 5**, y en las 5 la base de datos tenía razón.
- El texto literal sale **perfecto en las 5 de 5**, y la base de datos le faltaban frases
  enteras en dos de ellas (las que iban en cursiva).

O sea: de tu transcripción se va a fiar el texto de habilidad, y los números se van a
comparar contra la base. Por eso el texto tiene que ser literal y los números tienen que ir
en la columna correcta. Si uno de los dos sale mal, se rompe una de las dos mitades.
