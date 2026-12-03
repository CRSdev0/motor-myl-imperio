# 03 — Datos y la crisis de calidad del texto

Este capítulo conserva el diagnóstico **histórico** de la API anterior a la
transcripción. Al 29-09-2026 ya se transcribieron e importaron las 302 fichas;
las cifras y ejemplos de comparación con la API que siguen describen la línea
base anterior, no defectos aún presentes en la base actual. La calidad de un
texto transcrito no implica que la habilidad de esa carta tenga programa.

## Resumen

Originalmente, el texto de habilidad de las 302 cartas se copió de una API
pública. **La base anterior era una copia fiel de esa API**, y esa API estaba
incompleta. En la muestra histórica de 18 cartas, 10 no coincidían con el
impreso. Después se importó la transcripción de las 302 cartas.

Y la proporción de cartas afectadas es del **~56%**, no del 10% que se estimó al
principio. La estimación inicial salió de mirar 5 cartas y encontrar 2 errores; la
muestra real de 18 dio 10.

## La prueba de que la base es una copia fiel

`.cache_vigilantes/` guarda la respuesta original de la API, un JSON por carta
(287 de los 302 tienen dato; 6 dieron `404 CARD_NOT_FOUND`).

Al comparar la base contra la caché:

```
cartas en la base:            302
fichas con dato en la cache:  287
comparadas:                   287
texto IDENTICO:               285
texto DISTINTO:                1     <- solo #127, y la diferencia es MI corrección
```

**285 de 287 idénticas.** La base no reescribió nada: copió. Eso descarta la
hipótesis de que el error fuera una reconstrucción al importar, que fue la primera
teoría y era falsa.

## Qué hace mal la API

No es corrupción ni texto inventado al azar. Son **cláusulas que faltan**, y
ocasionalmente una regla distinta:

| Carta | Qué dice la carta | Qué tiene la base | Tipo de fallo |
|---|---|---|---|
| 003 Rafael | empieza con *"No puedes poner en juego más de un Rafael por turno."* | no está | frase ausente |
| 004 Uriel | *"Sólo puedes poner en juego un Uriel por turno."* | no está | frase ausente |
| 019 El Gran Descenso | *"No puede ser Anulado. Destierra una carta que no sea Oro…"* | el texto de **Santo, Santo, Santo** | texto de otra carta |
| 022 El Arca | *"puedes Robar dos cartas"* / *"Puedes Barajarlo…"* | *"pagar un Oro para Robar tres cartas"* / *"subirlo a tu mano"* | regla reescrita |
| 023 Fuego Purificador | *"puedes jugar este Talismán sin pagar su coste"* | *"puedes **Barajar una carta de tu mano para** jugar…"* | **coste inventado** |
| 024 Estirpe Maldita | *"Por cada Aliado **de distinto coste**"* / *"ganan **1** de Fuerza"* | falta la condición / *"ganan 2"* | dos fallos en una |
| 127 El Bandido Egipcio | *"Los jugadores no pueden activar habilidades de Oros que controlan."* | *"Los Oros no disparan sus habilidades al entrar en juego."* | regla distinta |

**El patrón: la cursiva.** Las frases que la API pierde son las que la carta
imprime *en cursiva*, y en las cartas que van en cursiva están casi siempre las
**restricciones** — *"No puede ser…"*, *"Sólo puedes…"*, *"Esta habilidad no puede
ser cancelada"*, *"Este efecto no puede ser prevenido"*. Es exactamente la capa
que el motor todavía no tiene implementada y la que más caro sale acertar.

## Por qué ningún test automático lo detectó

Porque la salida de la API es **español plausible**. Se buscó y no se encontró:

```
cláusulas duplicadas (empalme)              0
"Furia." en no-Aliados                      0
textos que citan otros números de carta     0
"Se considera X" redundante con el icono    0
imágenes con resolución distinta            0  (las 302 son 709x1016)
contradicciones texto/tipo                  6, todas falso positivo
```

Un texto reescrito bien no deja rastro mecánico. Solo se detecta contra el
original, y el único original son las imágenes.

## Las 15 fichas `perfil_ok = 0`

El origen marcó 15 fichas como incompletas. **Son las que mejor están.** Sus
textos no salieron de la API (que devolvió `404` en 6 slugs) sino que se
transcribieron a mano desde las imágenes, y están **15/15 correctas**.

Las 12 repetidas son 6 slugs × 2 números: `acabar_la_esperanza`, `canon_helios`,
`colapso_global`, `duelo_espacial`, `fision_nuclear`, `sacrificio_solar`. Más
#229, #299 y #300.

**Son un set aparte.** Su pie dice `AYDV nnn P`, y por eso la búsqueda por `edid`
de la API falló: la numeración es por set.

## Los conjuntos de cartas

El pie de cada carta lleva un código `AYDV <n> <sufijo>`, y **el sufijo indica el
set**, con numeración propia:

| Sufijo | Set | ¿Regla `n = 159 + número`? |
|---|---|---|
| `S` | principal | **sí**, verificada en 10 cartas |
| `P` | otro set | no (201-225) |
| `L` | otro set | no (152-158) |

**La regla del serie solo vale para el `S`.** Usarla como control de integridad
en los demás sets da falsos positivos.

## Números: la base acierta

`coste_oro` y `fuerza` se verificaron en 10 cartas contra la imagen, 10/10
correctas. Y hay una prueba interna: la posición de los números es
**escudo arriba-izquierda = poder**, **moneda arriba-derecha = coste**. En #127 se
vio la imagen y la base lo tenía bien.

Un agente transcriptor primerizo los invirtió 5 de 5; con la instrucción de
posiciones explícita, 10 de 10 correctos. La lección es que el error era de prompt,
no de modelo.

## La solución: transcribir desde las imágenes

El texto transcrito **manda sobre la base**. Se acumulo por lotes de 5-30 cartas,
en Markdown con formato fijo para poder parsearlo:

````
### 025
keywords: Única.
cursiva: ninguna
texto:
Cuando entra en juego, mira tres cartas del tope de tu Castillo...
````

La separación en tres campos existe porque la base solo tiene uno:

| Campo destino | Qué lleva |
|---|---|
| `cartas.habilidad` | keywords en línea + cuerpo, como lo espera el motor |
| `cartas.palabras_clave` | las keywords sueltas (la columna existía **vacía**) |
| `cartas.habilidad_cursiva` | los tramos en cursiva (columna **nueva**) |

La cursiva tiene columna propia porque es la que se pierde, y porque es la capa de
restricciones que falta. Si se perdiera al pegar, se perdería dos veces.

## Herramientas de esta fase

| Script | Qué hace |
|---|---|
| `tools/clasificar_habilidades.py` | genera `datos/habilidades_6b.json` desde la base. **Derivada, no editar a mano** |
| `tools/validar_habilidades.py` | comprueba que el JSON es coherente con el motor (17 aserciones) |
| `tools/comparar_cache.py` | base contra `.cache_vigilantes/`, y localiza los 404 |
| `tools/diagnosticar_textos.py` | busca las huellas mecánicas del error (todas clean) |
| `tools/diff_texto.py` | contrasta un `.md` con la base, frase a frase |
| `tools/importar_texto.py` | aplica la transcripción a la base, con copia de seguridad |
| `tools/auditar_cobertura.py` | **qué cartas están transcritas y cuáles faltan** |

`auditar_cobertura.py` existe por un motivo concreto: un importador que recibe
ocho ficheros y no dice nada puede estar importando 260 cartas o 180, y la
diferencia son muchas reglas que nadie ha mirado. El peligro no es que falle de
forma visible, es que **se salte un tramo entero y diga "todo correcto"**.

## El aviso final sobre las herramientas

Tres veces en este proyecto una herramienta produjo un resultado falso que
parecia evidencia y era un fallo del script:

1. El parser comparaba `texto:` contra `habilidad` sin tener en cuenta el campo
   `keywords:` → acusé al agente de haberse comido "Única." del Trono del Cielo
   cuando estaba en su campo.
2. Al arreglarlo, antepuse las keywords a ciegas y **duplicué** las que ya estaban
   dentro -> aparecieron #012 y #028 como \la base falta texto\ siendo identicas.
3. El parser no cortaba en las secciones `##` → la última carta salía con 519
   caracteres, mitad de ellos del encabezado.

Las tres se detectaron **comprobando contra la imagen**. Ninguna se habría detectado
con otra herramienta. Si un script de este proyecto discrepa de la realidad,
sospechar del script antes que de los datos.
