# Libertadores — Fe de Erratas Julio 2026

**Fuente:** `Fe de erratas y Aclaraciones/Libertadores/Fe de Erratas JULIO 2026.pdf`  
**Aplicado:** 2026-11-26  
**Alcance:** solo las entradas de **Libertadores**. La errata mezcla varias
ediciones; las demás se ignoran.

## 1. Criterio

La errata numera las cartas de forma global (1–46). No todas son de
Libertadores. Se cruzó cada nombre con `myl_libertadores.sqlite`:

- **8 cartas de Libertadores** (9 entradas, porque Escarapela Nacional tiene
  dos impresiones).
- **2 correcciones de nombre** que ya estaban bien en nuestra base.
- **El resto son de otras ediciones** y no se tocan.

La corrección se incorporó a `Libertadores.md` (la errata manda). El
importador solo conserva la nota de procedencia en `ERRATA_JULIO_2026`, en la
columna `errata` de la base y en el campo `errata` del catálogo. El `.md` es
ahora la fuente del texto corregido.

## 2. Cartas corregidas

### Item 26 — Escarapela Nacional (2014 y 2180)

**Antes:**
> Puede ser puesto en juego en la Vigilia oponente como si fuera tu Vigilia
> si no controlas más Oros que él y no puedes poner Oros en juego en tu
> próximo turno. Cuando entra en juego, Roba dos cartas o busca un Aliado u
> Oro en tu Castillo y ponlo en tu mano.

**Después:**
> Al comienzo de la Vigilia oponente, si no controlas más Oros que él puedes
> ponerlo en juego como si fuera tu Vigilia y no puedes poner Oros en juego en
> tu próximo turno. Cuando entra en juego, Roba dos cartas o busca un Aliado u
> Oro en tu Castillo y ponlo en tu mano.

**Cambio:** deja de ser un permiso estático de puesta en juego y pasa a ser
una habilidad disparada **al comienzo de la Vigilia oponente**.

### Item 27 — Cancha Rayada (2029)

**Antes:**
> No se pueden jugar ni utilizar habilidades de cartas mientras juegas este
> Talismán. [...]

**Después:**
> No se pueden jugar **Talismanes** ni utilizar habilidades de cartas mientras
> juegas este Talismán. [...]

**Cambio:** la prohibición de jugar se limita a Talismanes, no a todas las
cartas. El resto del texto no cambia.

### Item 28 — ¡Al Abordaje Muchachos! (2195)

**Antes:**
> Convierte hasta tantas cartas de tu Cementerio como Oros **controles** en
> Aliados de Fuerza 3 con la habilidad “Furia. No pueden salir del juego en
> Guerra de Talismanes.” En la Fase Final, Baraja esas cartas en tu Castillo y
> Roba tres cartas.

**Después:**
> Convierte hasta tantas cartas de tu Cementerio como Oros **haya en juego** en
> Aliados de Fuerza 3 con la habilidad “Furia. No pueden salir del juego en
> Guerra de Talismanes” **y ponlos en juego**. En la Fase Final, Baraja esas
> cartas en tu Castillo y Roba tres cartas.

**Cambio:** cuenta los Oros **en juego** (no solo los controlados) y los
Aliados convertidos **entran en juego**. La errata también corrige la
puntuación de la cita.

### Item 29 — Hijo de la Rebeldía (2181)

**Antes:**
> Furia. Imbloqueable. Si esta carta es Anulada o Desterrada, busca en tu
> Castillo una carta y ponla en tu mano. [...]

**Después:**
> Furia. Imbloqueable. Si esta carta es Anulada o Desterrada **del juego**,
> busca en tu Castillo una carta y ponla en tu mano. [...]

**Cambio:** la búsqueda solo se dispara si sale del juego, no si es desterrada
desde otra zona.

### Item 30 — Plaza de Armas - SP (2184)

**Antes:**
> [...] Las cartas de ese tipo cuestan un Oro adicional. [...]

**Después:**
> [...] Las cartas de ese tipo cuestan un Oro adicional **mientras esta carta
> esté en juego**. [...]

**Cambio:** se explicita la duración del recargo.

**Nota:** la errata cita «No puede ser Anulado.»; nuestra ficha dice «No puede
ser Anulado ni su habilidad cancelada.». Se conserva la frase de la
transcripción y solo se aplica el cambio de duración. Conviene confirmar esa
frase contra la imagen de la carta.

### Item 33 — Lucerna (2117)

**Antes:**
> Muestra tu mano. Si no tienes Oros, busca en tu Castillo un Oro y ponlo en
> tu Reserva.

**Después:**
> Muestra tu mano. Si no tienes Oros, busca en tu Castillo un Oro y ponlo en
> tu Reserva **sin habilidad por el turno**.

**Cambio:** el Oro entra a la Reserva sin habilidad durante el turno.

### Item 35 — Manu Tara (2224)

**Antes:**
> [...] Cuando una carta sea puesta en tu Cementerio, hasta una vez por turno,
> puedes Barajarla en tu Castillo.

**Después:**
> [...] Cuando una carta sea puesta en tu Cementerio, hasta una vez por turno,
> puedes Barajarla en tu Castillo. **No puede ser agrupado por efectos.**

**Cambio:** se añade una restricción de agrupación.

### Item 41 — Tyet (2244)

**Antes:**
> [...] Puedes poner esta y otra carta de tu mano en el fondo de tu Castillo y
> Robar dos cartas.

**Después:**
> [...] Puedes poner esta y otra carta de tu mano en el fondo de tu Castillo y
> Robar dos cartas. **Sólo puedes utilizar esta habilidad de Tyet una vez por
> turno.**

**Cambio:** la última habilidad queda limitada a una vez por turno.

## 3. Correcciones de nombre ya aplicadas

| Item | Dice | Debe decir | Estado en la base |
|---:|---|---|---|
| 36 | Caleuche | El Caleuche | Ya era `El Caleuche` (2010, 2176) |
| 37 | Trempilcahue | Tempilcahue | Ya era `Tempilcahue` (2011) |

No requieren cambio de datos; se documentan para que no se «corrijan» al
revés.

## 4. Entradas de la errata que NO son de Libertadores

No se tocan. Se listan para dejar constancia de que se revisaron y se
descartaron:

- Items 1–25: Gullinbursti, Gusano Blanco, Idunn, Nefertari, Colosos de
  Memnon, Mandulis, Chupacabra, Akhenaton, La Bastilla, Heracles de Olimpia,
  Aud la Sabia, Jujitsu, Arpa de Any, Lobo de Muerte, Oniwaban, Espíritu de la
  Máquina, La Torre, Casa de Opio, Envidia Mortal, Sherlock Holmes, Was de
  Djedet, Pistola de dos Cañones, Llamada Salvaje, Hojo-Shi, Nehushtan.
- Item 31: Golpe Fulminante.
- Item 32: Y Vivieron Felices.
- Item 34: Paladín (no es `Legión Paladín`; su texto no coincide).
- Item 38: Cuervo Nocturno.
- Item 39: Contactar Ancestros.
- Item 40: Fuente de Ladurum.
- Item 42: Tamales.
- Item 43: Colaborador Titán.
- Items 44–46: Caos, Azi del Abismo, Enoc.

## 5. Verificación

- `test_errata_julio_2026_aplicada` comprueba las 8 cartas (9 entradas), el
  texto corregido y la nota `errata`.
- La base tiene **9 filas** con `errata <> ''`; el resto queda vacío.
- El catálogo `libertadores.json` repite `errata` por carta.
- `Libertadores.md` se actualizó con los 8 textos corregidos; el importador ya
  no reemplaza texto, solo anota la procedencia.

## 6. Relación con el FAQ

`12. FAQ Libertadores.pdf` no es una fe de erratas: contiene aclaraciones de
interacción (Antonio Pincheira, Chilpilla, TrenTren Vilu, Cénuku, Recta
Provincia, Juan Mackenna, Paula Jaraquemada, El Huáscar, Cañón Naval, Pistolas
de Duelo, Tuku Turi, Escarapela Nacional, Abrazo de Maipú, ¡Aún tenemos patria!,
Duelo Mágico, Ta Kona, Héroes de la Concepción, Haka Pei, Cancha Rayada). Se
usará al implementar esas cartas, no para corregir textos.
