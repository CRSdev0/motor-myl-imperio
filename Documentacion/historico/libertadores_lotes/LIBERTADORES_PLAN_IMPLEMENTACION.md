# Plan de implementación — Edición Libertadores

**Fecha:** 2026-11-26  
**Base:** `myl_libertadores.sqlite` (edición 168, 256 fichas)  
**Catálogo:** `datos/programas_libertadores/libertadores.json` (0 implementadas)  
**Análisis de complejidad:** `Documentacion/jugabilidad/LIBERTADORES_COMPLEJIDAD.md`

## 1. Lectura rápida

- **256 fichas**, pero **242 textos únicos**: 14 pares son la misma carta con
  otra rareza/arte. Se implementan una vez y se replican.
- **No hay cartas vanilla.** Incluso las más simples tienen una o dos
  cláusulas; el texto más corto mide 75 caracteres.
- **31 lotes de 8 diseños únicos** (el último, de 2). Las reimpresiones van en
  el lote de su original.
- La mayoría son **datos, no motor**: Drácula dejó 60 verbos, 23 eventos y 10
  constructores. Solo un puñado de cartas pide una primitiva nueva.
- Orden recomendado: **Talismanes y Aliados simples → Armas → Tótems y Oros →
  Aliados de combate/control → compuestas**.
- **20 cartas tienen aclaración del FAQ** (`12. FAQ Libertadores.pdf`). No son
  errata: fijan interacciones y tests obligatorios (§5).

## 2. Radiografía del set

### Niveles de complejidad

| Nivel | Etiqueta | Criterio | Cartas |
|---|---|---|---:|
| N1 | Base | 1-2 cláusulas, primitivas directas | 18 |
| N2 | Simple | 2 cláusulas, elección o disparador simple | 43 |
| N3 | Media | 2-3 cláusulas, varias condiciones o zonas | 64 |
| N4 | Compleja | 3-4 cláusulas, combate/control/escalado | 83 |
| N5 | Compuesta | multi-modo o mecánica sin precedente | 48 |

La puntuación es una heurística explícita (cláusulas, keywords, disparadores,
condiciones, zonas, tipos, verbos y banderas de interacción). No es una
verdad absoluta: ordena y hace discutible el plan.

### Tipo × nivel

| Tipo | N1 | N2 | N3 | N4 | N5 | Total |
|---|---:|---:|---:|---:|---:|---:|
| Aliado | 6 | 20 | 35 | 58 | 23 | 142 |
| Talismán | 10 | 15 | 6 | 9 | 7 | 47 |
| Oro | 1 | 2 | 8 | 10 | 8 | 29 |
| Tótem | 0 | 3 | 8 | 3 | 6 | 20 |
| Arma | 1 | 3 | 7 | 3 | 4 | 18 |

Conclusión: **los Talismanes son la mejor puerta de entrada** (10 de 18 N1).
Los Oros y Tótems son casi todos N3+, y los Aliados concentran la cola
compleja (58 N4 + 23 N5).

## 3. Qué ya está resuelto en el motor

Drácula dejó implementados:

- **60 verbos** (`buscar`, `desterrar`, `robar`, `barajar`, `botar`, `mostrar`,
  `modificar_fuerza`, `conceder_keyword`, `destruir`, `jugar`,
  `poner_en_juego`, `perder_habilidad`, `anular`, `convertir`, `nombrar`,
  `ganar_control`, `prevenir`, `copiar_habilidad`, `intercambiar_control`,
  `cambiar_portador`, etc.).
- **23 eventos** (`etb`, `ataque`, `salida`, `fase_final`, `jugada`,
  `dano_combate`, `salir_del_juego`, `comienzo_vigilia`, `movida`,
  `ataque_declarado`, `bloqueo`, `buscar`, `jugar_carta`, `dano_aliado`,
  `afectado`, `carta_a_cementerio`, etc.).
- **10 constructores** (`secuencia`, `elegir_entre`, `si`, `por_cada`,
  `hasta`, `repartir`, `pagar_coste_disparador`, `registro_pasos`, etc.).
- Keywords: Furia, Exhumar, Indestructible, Imbloqueable, Indesterrable,
  Única, Oro Inicial, Ataque al entrar, No puede atacar/bloquear.
- Costes, APNAP, combate, control, silencio, anulación, prevención, fases y
  multi-raza.

Por eso el trabajo principal es **declarar programas**, no ampliar el motor.

## 4. Mecánicas que requieren decisión

El análisis contra los textos de Drácula marca 16 cartas con frases sin
precedente textual. No todas exigen motor nuevo; algunas solo hay que
verificarlas.

| Mecánica | Cartas | Qué decidir |
|---|---|---|
| **Dinosaurio** | 2086, 2088, 2127, 2157 | No es una raza del catálogo. ¿Subtipo nuevo, flag o filtro por nombre? |
| **Cambiar objetivos** | 2191 Héroes de la Concepción | Redirección de un efecto oponente; ¿extender `prevenir`/`redirigir`? |
| **Daño al Destierro** | 2159 Lanza de Madera | `modificar_destino_dano` ya existe; verificar que cubra Aliado → Destierro. |
| **Barajado desde la Mano** | 2057, 2059, 2099, 2100, 2101, 2141 | Evento `movida`/`salida` desde Mano por habilidad de Aliado; probablemente datos + condición. |
| **Vigilia oponente** | 2014, 2180 Escarapela Nacional | `momentos_jugar` con Vigilia oponente; verificar si ya está. |
| **Intercambio de control** | 2144 Bandido Salas | `intercambiar_control` ya existe; probablemente datos. |
| **Grupo «Pincheira»** | 2102, 2182 | Búsqueda por nombre; verificar filtro de nombre/subcadena. |
| **Arturo Prat 192/197** | 2192, 2197 | Mismo nombre, texto distinto; confirmar contra imagen antes de 2197. |

Ninguna de estas bloquea el arranque: se pueden dejar para los lotes N4/N5.
Varias tienen además aclaración del FAQ (§5): Héroes de la Concepción,
Escarapela Nacional, Trentren Vilu, El Huáscar y los grupos de búsqueda por
nombre.

## 5. FAQ Libertadores: aclaraciones normativas

`12. FAQ Libertadores.pdf` **no es una errata**: aclara interacciones y fija
cómo debe comportarse el programa. No cambia el texto de las cartas. Es
normativo para la implementación y para las pruebas; el detalle completo está
en `Documentacion/jugabilidad/LIBERTADORES_FAQ_ACLARACIONES.md`.

| Lote | Carta(s) | Aclaración clave | Test obligatorio |
|---:|---|---|---|
| 2 | Duelo Mágico | Empate = nadie se beneficia; la propia carta cuenta en el total | Empate y carta propia en el coste |
| 3 | Paula Jaraquemada | Talismán en Vigilia oponente cuesta **+1** Oro, no +2 | Coste +1 con Paula en juego |
| 4 | Haka Pei | Sin objetivo de coste ≤1 no se puede jugar | Sin objetivo → ilegal |
| 5 | Cancha Rayada | Las Armas del efecto no se anulan; sus habilidades sí después | Anular Arma durante el efecto → no; cancelar habilidad después → sí |
| 6 | Ta Kona | En batalla oponente agrupa, pero no da batalla adicional | Batalla oponente vs propia |
| 6 | Tukuturi | La continua solo afecta Oros **en juego** | Oros fuera del juego conservan habilidad |
| 8 | Cénuku | «Hasta» permite 0, parcial o máximo; el robo no depende | 0 / 1 / máximo |
| 10 | Pistolas de Duelo | No repite una habilidad de entrada ya disparada este turno | ETB ya disparada → no |
| 11 | Hiva | Solo afecta Oros en juego controlados | Oros fuera del juego no se ven afectados |
| 13 | Cañón Naval | No puede desterrar cartas botadas por la misma habilidad | Objetivo previo al botar |
| 14 | Juan Mackenna | Elegir y mirar la mano son parte del efecto, no condición | Sin precondición; elección al resolver |
| 16 | Héroes de la Concepción | El nuevo objetivo respeta los filtros del efecto fuente; solo se cambia uno | Múltiples objetivos → uno cambia |
| 17 | Recta Provincia | Dispara **después** de la búsqueda | Trigger posterior a buscar |
| 17 | ¡Aún tenemos patria! | Habilidad disparada al comienzo del turno, no continua | Mover la carta después no revierte |
| 19 | Escarapela Nacional | Dos disparos simultáneos: solo uno entra; un Oro por Vigilia | Dos Escarapelas → solo una |
| 26 | Trentren Vilu | No puede elegir un Aliado botado por su propia habilidad | Objetivo previo al botar |
| 26 | El Huáscar | Bonos previos se duplican; los posteriores no | +1 antes / +1 después |
| 27 | Chilpilla | No se protege al jugarse; el no-daño es continua separada | Anular al jugar → sí; ya en juego → no |
| 28 | Abrazo de Maipú | No se baraja a sí misma; va a Destierro | Resolver → Destierro |
| 30 | Antonio Pincheira | No puede elegir un Oro botado por su propia habilidad | Objetivo previo al botar |

Estos tests son **obligatorios** al implementar el lote. Una carta del FAQ no
puede pasar a `completo_carta: true` sin ellos. El lote 1 no contiene cartas del
FAQ; el primer test obligatorio aparece en el lote 2 (Duelo Mágico).

## 6. Plan de lotes

El detalle completo de los 31 lotes está en
`LIBERTADORES_COMPLEJIDAD.md`. Resumen:

| Bloques | Lotes | Niveles | Contenido |
|---|---|---|---|
| Arranque | 1-2 | N1 | Talismanes y Aliados de primitivas directas |
| Consolidación | 3-7 | N1-N2 | Talismanes, Armas, primeros Oros y Aliados |
| Media | 8-15 | N3 | Tótems, Oros, Aliados con 2-3 cláusulas |
| Compleja | 16-25 | N4 | Combate, control, escalado, portadores y mecánicas nuevas |
| Cierre | 26-31 | N5 | Multi-modo, Únicas y composiciones |

### Lote 1 — calibración (8 cartas)

Es un lote de **calibración**, no de volumen: toca seis áreas distintas para
fijar el patrón de programas y pruebas.

| # | Carta | Tipo | Qué ejercita | Riesgo |
|---|---|---|---|---|
| 2155 | Bajo la Higuera | Talismán | Robar 4; el oponente puede desterrar 5 del Castillo | Elección del oponente + condicional |
| 2156 | Vuelo del Raiquén | Talismán | Desterrar Aliado con Furia/Exhumar/Indestructible de coste ≤2 | Filtro OR de keywords |
| 2131 | Manuel de Salas | Aliado | Continuo: Imbloqueable a tus Aliados; Furia y +1 a los que porten Armas | Continua sobre subconjunto |
| 2138 | Pucatrihuekeche | Aliado | Exhumar; destruirlo para robar 1 o barajar 2 de Cementerios | Coste de destruir la fuente + elección |
| 2136 | Coquena | Aliado | Indestructible; activada de buscar carta a la Mano | Bajo |
| 2117 | Lucerna | Talismán | Mostrar Mano; si no hay Oros, buscar Oro a la Reserva sin habilidad por el turno | Mostrar Mano propia + condición |
| 2119 | Brown Bess | Arma | Portador +2; trigger al jugar Arma o cambiar portador; +1 permanente repetible | Trigger de cambio de portador |
| 2150 | Yekamus | Aliado | Activada de desterrar de Mano; no bloquear/hacer daño; trigger de salida | Dos restricciones + búsqueda por nombre |

**Estado 2026-11-26:** lote implementado. **6 completas** (2155, 2156, 2131,
2138, 2136, 2117) y **2 parciales** (2119 Brown Bess y 2150 Yekamus), con los
huecos documentados en `LIBERTADORES_DECISIONES_LOTE_01.md`. Suite
`tests/test_lote_libertadores_01.py`: **25/25**.

Nota: tras aplicar la errata de julio 2026, el analizador mueve Lucerna al
lote 2 por la cláusula «sin habilidad por el turno»; se mantiene en el lote 1
porque sigue siendo más simple que Desafiar la Autoridad, que exige buscar y
jugar una carta del Castillo oponente. El orden del analizador es una guía; la
curaduría manual manda en el lote de calibración.

Si el lote 1 se atasca, dividirlo en **1a** (2155, 2156, 2117, 2136) y **1b**
(2131, 2138, 2119, 2150).

### Lotes 2-7 — consolidación

Siguen los N1/N2: Talismanes de un solo efecto, Aliados con ETB o activada
simple, las primeras Armas y los Oros más directos (Cruz de Borgoña, Tesoro de
la Marquesa, Tukuturi). Es el bloque donde se estabilizan los helpers y el
ritmo de pruebas.

**Estado 2026-11-26 (avance):**

- Lote 2 re-curó el plan original: 2159, 2104, 2183, 2147, 2163, 2154, 2118 y
  2205 (7 completas, 1 parcial). Las cuatro complejas del plan original
  (2066, 2076, 2116 y 2042) quedan para un lote posterior.
- Reimpresiones: 2010/2176, 2198, 2013, 2035 y 2245.
- Lote 4: 2039, 2058, 2132, 2149, 2090 y 2050.
- Lote 5: 2037, 2048, 2073 y 2086.
- Lote 6: 2056, 2070, 2074, 2079, 2083 y 2089.
- Lote 7: 2097, 2098, 2102, 2103, 2120 y 2122.
- Lote 8: 2116 (compleja), 2124, 2129, 2130 y 2135.
- Lote 9: 2042 (compleja). Lote 10: 2066 (compleja). Lote 11: 2076
  (compleja). Lote 12: 2139. Lote 13: 2110, 2107 y 2140. Lote 14: 2099 y
  2113. Lote 15: 2153, 2158, 2189, 2222 y 2239. Lote 16: 2182, 2213, 2193,
  2217 y 2148. Lote 17: 2143, 2208, 2257 y 2177. Lote 18: 2036, 2027, 2062 y
  2069. Lote 19: 2051, 2054, 2084, 2128 y 2038. Lote 20: 2097, 2138, 2147,
  2122 y 2102. Lote 21: 2105, 2129, 2145 y 2114. Lote 22: 2164, 2187, 2204 y
  2181. Lote 23: 2203, 2157, 2178 y 2196. Lote 24: 2227, 2175, 2199 y 2216. Lote 25: 2009, 2030, 2012, 2015 y 2016. Lote 26: 2005, 2171 y 2019. Lote 27: 2246, 2221, 2251 y 2254. Lote 28: 2231, 2256, 2008 y 2174. Lote 29: 2245 y 2248. Lote 30: 2252. Lote 31: 2255. Lote 32: 2211 y 2152. Lote 33: 2034. Lote 34: 2160, 2137 y 2134. Lote 35: 2095. Lote 36: 2226 y 2250. Lote 37: 2061. Lote 38: 2033. Lote 39: 2064 y 2065. Lote 40: 2091. Lote 41: 2070 y 2106. Lote 42: 2078. Lote 43: 2081. Lote 44: 2059 y 2141. Lote 45: 2057 y 2101. Lote 46: 2096 y 2162. Lote 47: 2026 y 2228. Lote 48: 2112 y 2115. Cierre: 2150 Yekamus. Lote 49: 2240. Lote 50: 2200. Lote 51: 2072. Lote 52: 2021. Lote 53: 2087. Lote 54: 2207. Lote 55: 2126. Lote 56: 2111. Lote 57: 2142. Lote 58: 2088. Lote 59: 2190. Lote 60: 2214. Lote 61: 2220. Lote 62: 2121. Lote 63: 2236. Lote 64: 2093 y 2133. Lote 65: 2234. Lote 66: 2127. Lote 67: 2224. Lote 68: 2194. Lote 69: 2230. Lote 70: 2071. Lote 71: 2184+2023. Lote 72: 2046+2043. Lote 73: 2017+2028. Lote 74: 2031+2011. Lote 75: 2014+2180+2151. Lote 76: 2002+2168+2080+2179. Lote 77: 2001+2167 (parcial). Lote 78: 2004+2170+2094. Lote 79: 2044+2077. Lote 80: 2041. Lote 81: 2244. Lote 82: 2108. Lote 83: 2191. Lote 84: 2001+2167. Lote 85: 2006+2172. Lote 86: 2003+2169. Lote 87: 2022. Lote 88: 2007+2173. Lote 89: 2206. Lote 90: 2205. Lote 91: 2144. Lote 92: 2092. Lote 93: 2247. Lote 94: 2119. Lote 95: 2232. Lote 96: 2185. Lote 97: 2202. Lote 98: 2060. Lote 99: 2025. Lote 100: 2063. Lote 101: 2055. Lote 102: 2197. Lote 103: 2068. Lote 104: 2125. Lote 105: 2123. Lote 106: 2029. Lote 107: 2020. Lote 108: 2219. Lote 109: 2047. Lote 110: 2235. Lote 111: 2100. Lote 112: 2192. Lote 113: 2238. Lote 114: 2241. Lote 115: 2243. Lote 116: 2215.
- Las **cuatro complejas del plan original** (2066, 2076, 2116 y 2042) están
  implementadas y probadas.
- Manifiesto: **224 completas · 0 parciales · 32 pendientes**; 479
  cláusulas y 765 pruebas. Suites `test_lote_libertadores_02..116` y perfil
  `libertadores` (117/117). Decisiones en
  `LIBERTADORES_DECISIONES_LOTE_02.md`,
  `LIBERTADORES_DECISIONES_LOTE_04_05.md`,
  `LIBERTADORES_DECISIONES_LOTE_06_07.md` y
  `LIBERTADORES_DECISIONES_LOTE_08_10.md`.

### Lotes 8-15 — media

Entran Tótems y Oros con 2-3 cláusulas y Aliados con ETB + activada. Aquí
aparecen los primeros `continuas`/`restricciones` y las elecciones de efecto.
Conviene agrupar por familia: Tótems juntos, Oros juntos, Aliados de una misma
raza juntos.

### Lotes 16-25 — compleja

Combate, control, escalado, portadores y las mecánicas a revisar (Dinosaurio,
redirección, barajado desde Mano, Vigilia oponente). Es el bloque de los
**picos de motor**: si una primitiva no existe, se implementa aquí y se prueba
con test de núcleo antes de seguir.

### Lotes 26-31 — compuesta

Las 47 N5: multi-modo, Únicas, composiciones de varias zonas y las cartas
emblemáticas (Mocha Dick, Bernardo O'Higgins, El Caleuche, Batalla de
Rancagua, Plaza de Armas, Drácula). Dejar para el final.

## 7. Reimpresiones

14 pares comparten texto exacto:

- Mocha Dick, Bernardo O'Higgins, Trentren Vilu, Ngenechén, Millalobo,
  Antonio Pincheira, Manuel Rodríguez, Chilpilla, El Trauco, El Caleuche,
  Espada de O'Higgins, Escarapela Nacional, Abrazo de Maipú y Plaza de Armas.

Se implementa el programa una vez y se copia en la variante. Cada variante
necesita su entrada y una prueba de contrato que verifique que comparte texto
y programa. **Arturo Prat 192/197 es la excepción**: texto distinto, se
implementa por separado y 197 debe verificarse contra imagen.

Si la carta tiene FAQ (Antonio Pincheira, Chilpilla, Trentren Vilu, Abrazo de
Maipú, Escarapela Nacional), los tests del FAQ se ejecutan sobre el
representante y la variante se prueba como alias.

## 8. Flujo por lote

1. Elegir 8 diseños del lote correspondiente en `LIBERTADORES_COMPLEJIDAD.md`.
2. Implementar en `datos/programas_libertadores/libertadores.json`:
   `programa`, `activadas`, `continuas`, `restricciones`,
   `resolucion_talisman`, `coste_propio`, `limites`… lo que pida el texto.
3. Crear `tests/test_lote_libertadores_XX.py` con:
   - una prueba `test_cNNNN_<clausula>_valido` por cláusula;
   - `_invalido` y `_limite` cuando exista borde;
   - prueba de contrato nombre/texto/número;
   - smoke de jugarla sin excepción;
   - si el lote contiene una carta del FAQ (§5), **sus tests obligatorios**.
4. Marcar `completo_carta: true` **solo** si todas las cláusulas están
   implementadas y probadas. `pendiente` debe decir lo que falte.
5. Regenerar el manifiesto y registrar la suite en `run_all.py`.
6. Ejecutar la suite del lote, `test_programas`, `test_catalogo_fragmentos` y
   el perfil `libertadores`.
7. L3 al cerrar cada bloque de ~50 cartas; L4 al cerrar la edición o si se
   toca el núcleo.

## 9. Comandos

```text
python tools/analizar_libertadores.py
python tools/manifiesto_cobertura_libertadores.py
python tools/manifiesto_cobertura_libertadores.py --check-actualizado

python -B -m unittest tests.test_lote_libertadores_01
python -B -m unittest tests.test_programas tests.test_catalogo_fragmentos
python tests/run_all.py --perfil libertadores --jobs 6
python tests/run_all.py --perfil lote --jobs 6
python tests/run_all.py --perfil completo --jobs 10
```

## 10. Criterios de aceptación del plan

- Cada lote tiene 8 diseños únicos (o los que queden en el último).
- Cada carta tiene una prueba por cláusula y un smoke.
- Cada carta del FAQ tiene su test obligatorio de §5.
- `completo_carta` refleja la realidad; no se marca por optimismo.
- Las reimpresiones se prueban como alias, no se implementan dos veces.
- Las mecánicas nuevas se resuelven como pico de motor antes de usarlas en
  varias cartas.
- L3/L4 verdes al cierre de cada bloque/edición.
- El manifiesto y el análisis de complejidad quedan al día.

## 11. Primera decisión

Antes de escribir el lote 1 hay que decidir **Dinosaurio**: no es una raza del
catálogo y afecta a 4 cartas. Opciones:

1. Añadir un flag/subtipo `dinosaurio` al motor y a la DB.
2. Resolverlo como filtro por nombre (`Dinosaurio` en el nombre) si el texto
   siempre se refiere a esas cartas.
3. Dejar esas 4 cartas para el final y empezar por el lote 1 sin tocarlas.

Recomendación: **opción 3 para arrancar** y decidir Dinosaurio en el lote 16,
cuando el patrón de programas ya esté asentado.
