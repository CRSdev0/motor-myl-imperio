# Verificación por imagen — Lote 0: las 15 fichas con `perfil_ok = 0`

Fecha: 2026-09-26
Método: lectura directa de `imagenes_vigilantes/`, una imagen por texto único
(6 parejas de reimpsión verificadas con una sola imagen cada una).

## Resultado: 15/15 correctas. No hay nada que cambiar.

Estas fichas estaban marcadas `perfil_ok = 0` porque **la API devolvió 404**
(6 slugs: `acabar_la_esperanza`, `canon_helios`, `colapso_global`,
`duelo_espacial`, `fision_nuclear`, `sacrificio_solar`, que cubren 12 números al
repetirse, más #229, #299 y #300). El texto de la base **no** vino de la API:
alguien lo transcribió desde las imágenes a mano, y esa transcripción está bien.

Eso cambia el mapa del problema: **el error vive en las 287 cartas que sí
salieron de la API**, no en estas 15. La transcripción manual es fiable; la
fuente web no.

## Serie: estas cartas son de otro set

El pie dice `AYDV nnn P`, no `AYDV nnn S`. La regla `n = 159 + numero` que se
verificó en las cartas 001-010 **solo vale para el set principal "S"**. Estas
15 llevan numeración propia y por eso la búsqueda por `edid` de la API falló.

| # | Nombre | Tipo | Poder | Coste | Serie | Raza |
|---|--------|------|-------|-------|-------|------|
| 229 | Santo, santo, santo | Talismán | — | 2 | AYDV 176 P | — |
| 254 | Fisión Nuclear | Talismán | — | 1 | AYDV 201 P | — |
| 256 | Cañón Helios | Arma | — | 1 | AYDV 203 P | — |
| 272 | Sacrificio Solar | Talismán | — | 0 | AYDV 219 P | — |
| 276 | Colapso Global | Talismán | — | 1 | AYDV 223 P | — |
| 277 | Acabar la esperanza | Talismán | — | 1 | AYDV 224 P | — |
| 278 | Duelo Espacial | Talismán | — | 1 | AYDV 225 P | — |
| 290 | Sacrificio Solar | Talismán | — | 0 | AYDV 219 P | — |
| 291 | Colapso Global | Talismán | — | 1 | AYDV 223 P | — |
| 292 | Fisión Nuclear | Talismán | — | 1 | AYDV 201 P | — |
| 293 | Acabar la esperanza | Talismán | — | 1 | AYDV 224 P | — |
| 294 | Cañón Helios | Arma | — | 1 | AYDV 203 P | — |
| 295 | Duelo Espacial | Talismán | — | 1 | AYDV 225 P | — |
| 299 | Ángel Miguel, el Protector | Aliado | 3 | 2 | AYDV 246 P | Eterno/Faerie/Sacerdote |
| 300 | Lucifer, el Caído | Aliado | 5 | 3 | AYDV 247 P | Bestia/Dragón/Sombra |

#299 y #300 llevan **tres razas** y la base las guarda bien en `raza` y
`raza_slug` (`eterno/faerie/sacerdote`, `bestia/dragon/sombra`). Verificado que
el filtro de raza del motor habría sido el que más sufriera con este dato, y no
sufre.

## Texto verificado (idéntico al de la base en las 15)

Verbatim, con `*` marcando cursiva en la carta impresa. La base no guarda el
formato, así que en la base va todo plano:

- **#229** `*Sólo puede jugarse pagando su coste impreso.* Tu oponente Descarta
  tres cartas al azar de su mano. Por cada carta Descartada de esta forma, tu
  oponente puede Desterrar cuatro cartas del tope de su Castillo para subir esa
  carta del Cementerio a su mano y tú Robas una carta.`
- **#254** `*Cuando lo juegues, Destiérralo.* Hasta tu próximo turno, no puedes
  ser afectado por efectos oponentes y para afectar tus cartas en juego tu
  oponente debe Desterrar una carta de su mano. En la próxima Fase Final
  oponente, Baraja una carta de coste 2 o menos o Roba dos cartas.`
- **#256** `El portador gana 2 de Fuerza y **Furia**. Cuando entra en juego,
  Roba dos cartas. Cuando el portador ataca, puedes elegir un Aliado oponente
  para que lo bloquee. Puedes Desterrarlo para Anular un Talismán o prevenir que
  un Aliado sea afectado por un efecto oponente.`
- **#272** `**Única.** Anula o cancela la habilidad de una carta de coste 0 o
  jugada sin pagar su coste este turno. Puedes pagar un Oro y Barajar esta
  carta desde tu mano para Desterrar o Barajar una carta de coste 2 o menos y
  Robar una carta.`
- **#276** `*En respuesta a que tu oponente fuera a mirar tu mano o buscar
  cartas en un Castillo, puedes Desterrar una carta de tu mano para jugarlo sin
  pagar su coste.* Prevén que tu oponente mire tu mano o busque cartas y tú
  Robas una carta.`
- **#277** `**Exhumar.** *Si es Anulado, genera un Oro y Roba una carta.*
  Convierte un Oro o carta de coste 3 o menos en una carta del mismo tipo, sin
  habilidad. Muestra cartas del tope de tu Castillo hasta mostrar hasta dos
  cartas de ese tipo, ponlas en tu mano y Baraja el resto.`
- **#278** `Busca una carta en un Castillo o Cementerio y ponlo en tu Oro Pagado
  como un Oro sin habilidad. *Este efecto no puede ser prevenido.* En tu
  Cementerio, no puede ser Desterrado y gana la habilidad "*En tu Vigilia,
  puedes Robar una carta. Sólo puedes utilizar esta habilidad de Duelo
  Espacial una vez por turno*."`
- **#299** `**Indestructible.** Cuando entra en juego o bloquee, Baraja y/o
  Destierra hasta seis cartas de los Cementerios. Si controlas o jugaste Tótem
  en tu turno anterior, los Aliados oponentes de coste 2 o menos no disparan
  sus habilidades al entrar en juego.`
- **#300** `**Exhumar. Indesterrable.** Cuando entra en juego, Destierra todos
  los Aliados oponentes. Cuando un Oro o una carta de un Cementerio entre en
  juego bajo tu control, dos veces por turno, una carta en juego o en el
  Cementerio pierde su habilidad hasta tu próximo turno.`

## Hallazgo lateral: la frase en la que la API ya falló una vez
、その後リング制限を补充で

**#299 termina en "...no disparan sus habilidades al entrar en juego."** Esa es
literalmente la frase que la API **inventó** en #127, donde la carta dice otra
cosa. Aquí la frase es correcta y está en su sitio: es un efecto real de Ángel
Miguel contra los Aliados oponentes de coste 2 o menos.

O sea que la API acertó esa frase en una carta y se la inventó en otra. Es un
error **por carta**, no una sustitución sistemática del mismo texto. Pero
justamente por eso merece una búsqueda dirigida: cualquier carta de la base que
termine en esa frase merece verificación, porque es donde la API ya falló una
vez.
