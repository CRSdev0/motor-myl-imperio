# 06 — Verificación de cartas

Qué cartas se han comprobado **contra la imagen impresa**, que es la fuente
de verdad del texto. **Nota de estado (29-09-2026):** el cuerpo de este documento
registra una etapa histórica de la transcripción. Las 302 fichas ya se
transcribieron e importaron; las cifras «pendientes de importar» y el hueco
#211–#240 que aparecen abajo describen el diagnóstico anterior a esa importación.
No equivalen a trabajo aún pendiente. La verificación visual exhaustiva de las
302 imágenes no se ha demostrado aquí.

## Resumen de controles (las primeras cifras son históricas)

| Comprobación | Resultado |
|---|---|
| Verificadas contra imagen en esta muestra histórica | **25** cartas, 25 correctas |
| Comparadas con una fuente ya verificada en esta muestra | 15 fichas, 13 idénticas y 2 por tipografía |
| Transcritas e importadas ahora | **302** fichas; no todas verificadas individualmente contra imagen |
| Hueco #211-#240 | **resuelto** en la transcripción posterior |
| Excluidas a propósito | **#015-#017** (3, arte conceptual) |

## Las 10 primeras (mías, leídas imagen a imagen)

| # | Carta | Resultado |
|---|---|---|
| 001 | Miguel | ✅ texto, poder 5, coste 3 |
| 002 | Ángel Gabriel | ✅ poder 4, coste 3 |
| 003 | Rafael | ✅ poder 3, coste 2 — a la base anterior le faltaba una frase |
| 004 | Uriel | ✅ poder 2, coste 1 — a la base anterior le faltaba una frase |
| 005 | Chamuel | ✅ poder 4, coste 3 |
| 006 | Ángel Jofiel | ✅ poder 2, coste 1, "Indesterrable." en negrita |
| 007 | Zadquiel | ✅ poder 3, coste 1 |
| 008 | Lucifer | ✅ poder 4, coste 2 |
| 009 | Satanás | ✅ poder 4, coste 2 |
| 010 | Belcebú | ✅ poder 3, coste 2 |

Lo que seAprendió de las 10:

- **La base acierta los números**, 10/10. Y hay prueba interna: escudo
  arriba-izquierda = poder, moneda arriba-derecha = coste, y en #127 se vio la
  imagen y la base lo tenía bien.
- **La base anterior acertaba el texto** en 8 de 10. Las otras dos (#003, #004)
  perdían la frase en cursiva del principio; se incluyeron en la importación posterior.
- Las series son `AYDV 160 S` a `169 S`, y siguen `n = 159 + número`. **Solo para
  el set principal.**

## El lote 006-010 (agente externo, revisado por mí)

5/5 correctas: poder, coste, texto literal, keywords y series. El agente acertó
incluso "Indesterrable." (raíz de *Desterrar*, no de *Destruir*), que es la
distinción que más caro costó en el motor.

Dos observaciones suyas que se corrigieron:

- `tipo = raza` no es una transcripción: la palabra bajo el escudo es la **raza**,
  y el tipo de carta (Aliado/Tótem/Arma/Talismán/Oro) **no está impreso**.
- Los nombres vienen sin tilde: la carta imprime `ANGEL JOFIEL` y `ANGEL GABRIEL`.

## Las 15 fichas `perfil_ok = 0`

**15/15 correctas.** Sus textos no salieron de la API sino que se transcribieron a
mano, y están bien. Reparto:

| # | Carta | Serie |
|---|---|---|
| 229 | Santo, Santo, Santo | AYDV 176 P |
| 254 | Fusión Nuclear | AYDV 201 P |
| 256 | Cañón Helios | AYDV 203 P |
| 272 / 290 | Sacrificio Solar | AYDV 219 P |
| 276 / 291 | Colapso Global | AYDV 223 P |
| 277 / 293 | Acabar la esperanza | AYDV 224 P |
| 278 / 295 | Duelo Espacial | AYDV 225 P |
| 294 | Cañón Helios | AYDV 203 P |
| 299 | Ángel Miguel, el Protector | AYDV 246 P, **3 razas** |
| 300 | Lucifer, el Caído | AYDV 247 P, **3 razas** |

#299 y #300 llevan tres razas y la base las guarda bien (`eterno/faerie/sacerdote`,
`bestia/dragon/sombra`).

## El control cruzado más útil que ha salido

Las 15 fichas anteriores tienen su texto en la base **verificado contra imagen**.
La transcripción nueva las cubre otra vez, de forma independiente. Cruzarlas no
necesita la imagen y es un control de calidad gratis.

**13 de 15 coinciden.** Las 2 que difieren son #278 y #295, y es lo mismo en
ambas: el agente usa comillas tipográficas `“…”` donde la carta usa `"…"`. Cero
errores de contenido.

Suma de todo: **23 cartas comprobadas contra imagen o contra una fuente ya
verificada, sin un solo error de contenido.**

## Del lote 010-030

De 18 cartas: **8 idénticas, 10 con diferencia**, de las cuales 4 son de texto
estructurado. Verificadas 5 contra imagen:

| # | Carta | Transcripción | Base | Error de la base |
|---|---|---|---|---|
| 019 | El Gran Descenso | ✅ | ❌ | **el texto de otra carta** (Santo, Santo, Santo) |
| 022 | El Arca | ✅ | ❌ | "Robar 2" → "pagar un Oro para Robar 3"; "Barajarlo" → "subirlo a tu mano" |
| 023 | Fuego Purificador | ✅ | ❌ | **coste inventado** ("Barajar una carta de tu mano para") |
| 024 | Estirpe Maldita | ✅ | ❌ | falta "de distinto coste" y "ganan 2" en vez de 1 |
| 025 | Trono del Cielo | ✅ | ✅ | ninguna — el "FALTA" aquí era un fallo de mi diff |

## Diferencias que estaban sin verificar en esa muestra histórica

Del lote 010-030, 6 diferencias sin comprobar contra imagen: **010, 013, 014,
018, 020, 029**.

- #018 y #020 son casi con seguridad puntuación y una conjugación (*"Nombra"* vs
  *"Nombre"* una carta).
- #010, #013, #014 y #029 huelen a diferencia de regla y merecen imagen.

Del resto del pool, la transcripción fue importada sin una verificación manual
individual completa. La muestra de control apoyó esa decisión operativa, pero
no demuestra que los 302 textos sean perfectos.

## Cómo se verifica

```
# una carta concreta
python tools\diff_texto.py datos\verificacion\texto\transcripcion_XXX.md

# qué falta transcribir
python tools\auditar_cobertura.py
```

Y para leer una imagen: `imagenes_vigilantes/NNN_nombre.png`. Todas son
709×1016 y el texto está en el recuadro inferior, que es lo único que hay que
mirar.

## El registro

Las 15 verificadas a mano están documentadas en
`datos/verificacion/verificado/lote_00_perfil_incompleto.md`, con el texto verbatim
y la cursiva marcada.
