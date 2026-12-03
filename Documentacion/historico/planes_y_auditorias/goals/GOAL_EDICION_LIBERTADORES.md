# GOAL — Implementar la edición Libertadores en el motor MyL

## Objetivo

Implementar en el motor las **256 fichas** de la edición Libertadores, por
lotes de 8 cartas, con una prueba por cláusula, sin modificar el catálogo de
Ángeles y Demonios (302 cartas) ni el de Drácula (240 cartas).

## Estado de partida

El terreno de datos ya está preparado:

- Fuente: `Edicion Libertadores/Libertadores.md` (transcripción de 256 fichas).
- Base: `myl_libertadores.sqlite` (256 cartas, edición 168, números
  2001..2257; el 2186 no existe porque la ficha 186 no está transcrita; el
  `.md` la trata como portada y la lista de la edición como carta).
- Catálogo esqueleto: `datos/programas_libertadores/libertadores.json`
  (256 entradas, todas `completo_carta: false`).
- Catálogo común: `datos/programas_libertadores/_comun.json`.
- Helpers: `tests/plantilla_libertadores.py`.
- Test de terreno: `tests/test_libertadores_terreno.py` (17/17).
- **Lote 1 (2026-11-26):** 2155, 2156, 2131, 2138, 2136, 2117, 2119 y 2150.
  6 completas, 2 parciales (2119 Brown Bess y 2150 Yekamus). Suite
  `tests/test_lote_libertadores_01.py` (25/25). Decisiones:
  `Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_01.md`.
- **Lote 2 (2026-11-26):** 2159, 2104, 2183, 2147, 2163, 2154, 2118 y 2205.
  7 completas y 1 parcial (2205 Cruz de Borgoña, falta el peaje de Barajar).
  Suite `tests/test_lote_libertadores_02.py` (18/18). Decisiones:
  `Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_02.md`.
- **Reimpresiones (2026-11-26):** 2010, 2176, 2198, 2013, 2035 y 2245.
  6 completas con programa reutilizado y pruebas propias. Suite
  `tests/test_lote_libertadores_03.py` (13/13).
- **Lote 4 (2026-11-26):** 2039, 2058, 2132, 2149, 2090 y 2050. 6 completas.
  Suite `tests/test_lote_libertadores_04.py` (16/16).
- **Lote 5 (2026-11-26):** 2037, 2048, 2073 y 2086. 4 completas. Suite
  `tests/test_lote_libertadores_05.py` (7/7).
- **Lote 6 (2026-11-26):** 2056, 2070, 2074, 2079, 2083 y 2089. 6 completas.
  Suite `tests/test_lote_libertadores_06.py` (13/13).
- **Lote 7 (2026-11-26):** 2097, 2098, 2102, 2103, 2120 y 2122. 6 completas.
  Suite `tests/test_lote_libertadores_07.py` (15/15).
- **Lote 8 (2026-11-26):** 2116 Magia de Serpientes (compleja), 2124, 2129,
  2130 y 2135. 5 completas. Suite `tests/test_lote_libertadores_08.py`
  (10/10).
- **Lote 9 (2026-11-26):** 2042 Desafiar la Autoridad (compleja). Suite
  `tests/test_lote_libertadores_09.py` (2/2).
- **Lote 10 (2026-11-26):** 2066 Huenchur (compleja). Suite
  `tests/test_lote_libertadores_10.py` (2/2).
- **Lote 11 (2026-11-26):** 2076 Duelo Mágico (compleja). Suite
  `tests/test_lote_libertadores_11.py` (4/4). Con esta carta quedan
  implementadas las **cuatro complejas del plan original**.
- **Lote 12 (2026-11-26):** 2139 Chuviño. Suite
  `tests/test_lote_libertadores_12.py` (2/2).
- **Lote 13 (2026-11-26):** 2110 Brujo Mendigo, 2107 Javiera Carrera y 2140
  Sumpall (completada con el observador global de `movida`). Suite
  `tests/test_lote_libertadores_13.py` (7/7).
- **Lote 14 (2026-11-26):** 2099 Huenchula y 2113 Invunche. Suite
  `tests/test_lote_libertadores_14.py` (5/5).
- **Lote 15 (2026-11-26):** 2153 Hanuch, 2158 Forma Canina, 2189 Chupilca del
  Diablo, 2222 Ahu Tongariki y 2239 Veborg. Suite
  `tests/test_lote_libertadores_15.py` (13/13).
- **Lote 16 (2026-11-26):** 2182 Los Pincheira, 2213 Chashkel, 2193 La
  Esmeralda, 2217 Espíritu Kotaix y 2148 María Cornelia. Suite
  `tests/test_lote_libertadores_16.py` (12/12).
- **Lote 17 (2026-11-26):** 2143 Vicente Benavides, 2208 Cueva de Xalpen,
  2257 Espíritu Desafiante y 2177 Abrazo de Maipú. Suite
  `tests/test_lote_libertadores_17.py` (10/10).
- **Lote 18 (2026-11-26):** 2036 Aurora de Chile, 2027 Voladora, 2062
  Calfucurá y 2069 Calchona. Suite `_18` (13/13).
- **Lote 19 (2026-11-26):** 2051 Nguruvilú, 2054 Viracocha, 2084 Rey de los
  Pájaros, 2128 Cahuelche y 2038 Bandido Esqueleto. Suite `_19` (13/13).
- **Lote 20 (2026-11-26):** 2097 Wayra Tata, 2138 Pucatrihuekeche, 2147
  Ignacio de la Carrera, 2122 Virreinato del Perú y 2102 Rosa Pincheira.
  Suite `_20` (13/13).
- **Lote 21 (2026-11-26):** 2105 Luis Carrera, 2129 Deñ, 2145 Hipólito
  Villegas y 2114 Ataque Bandido. Suite `_21` (10/10).
- **Lotes 22-44 (2026-11-26):** 2147, 2122, 2102, 2105, 2129, 2145, 2114,
  2164, 2187, 2204, 2181, 2203, 2157, 2178, 2196, 2227, 2175, 2199, 2216,
  2009, 2030, 2012, 2015, 2016, 2005/2171, 2019, 2246, 2221, 2251, 2254,
  2231, 2256, 2008/2174, 2245, 2248, 2252, 2255, 2211, 2152, 2034, 2160,
  2137, 2134, 2095, 2226, 2250, 2061, 2033, 2064, 2065, 2091, 2070, 2106,
  2078, 2081, 2059 Kanillu y 2141 Tres Pascualas. Suites
  `test_lote_libertadores_22..44`.
- **Lote 44 (2026-11-26):** 2059 Kanillu y 2141 Tres Pascualas. Suite `_44`
  (6/6). Marcador `cuando.propia` para ?Cuando SEA Barajado?.
- **Lote 45 (2026-11-26):** 2057 Pincoy y 2101 Laftrache. Suite `_45`
  (6/6). Filtro `aliado_fuerza_menor_que_fuente` y `barajar` con fuente
  en el Contexto.
- **Lote 46 (2026-11-26):** 2096 Illapa y 2162 Piedra de la Iglesia.
  Suite `_46` (7/7).
- **Lote 47 (2026-11-26):** 2026 Recta Provincia y 2228 Makemake; se
  refresca 2102 Rosa Pincheira (ya completa) con pruebas propias.
  Suite `_47` (9/9).
- **Lote 48 (2026-11-26):** 2112 La Fiura y 2115 Duelo a Siete Pasos.
  Suite `_48` (6/6).
- **Cierre 2150 (2026-11-26):** Yekamus pasa de parcial a completa con el
  estado `no_hace_dano` y la conservacion de la fuente al reanudar.
  Parciales restantes: 2119 y 2205.
- **Lote 49 (2026-11-26):** 2240 Depredar. Suite `_49` (3/3).
- **Lote 50 (2026-11-26):** 2200 Ca??n Naval. Suite `_50` (5/5).
- **Lote 51 (2026-11-26):** 2072 ?nimas de Cucao. Suite `_51` (3/3).
- **Lote 52 (2026-11-26):** 2021 Pachamama. Suite `_52` (3/3).
- **Lote 53 (2026-11-26):** 2087 Alicanto. Suite `_53` (3/3).
- **Lote 54 (2026-11-26):** 2207 Primer Escudo. Suite `_54` (4/4).
- **Lote 55 (2026-11-26):** 2126 Tesoro del Santiaguillo. Suite `_55` (4/4).
- **Lote 56 (2026-11-26):** 2111 Chon Ch?n. Suite `_56` (3/3).
- **Lote 57 (2026-11-26):** 2142 Pablo Pincheira. Suite `_57` (4/4).
- **Lote 58 (2026-11-26):** 2088 Dinosaurio Carnotaurus. Suite `_58` (4/4).
- **Lote 59 (2026-11-26):** 2190 Toma del Morro. Suite `_59` (3/3).
- **Lote 60 (2026-11-26):** 2214 C?nuku. Suite `_60` (3/3).
- **Lote 61 (2026-11-26):** 2220 Flechas Xoon. Suite `_61` (5/5).
- **Lote 62 (2026-11-26):** 2121 Casa Colorada. Suite `_62` (4/4).
- **Lote 63 (2026-11-26):** 2236 Cristo de Mayo. Suite `_63` (3/3).
- **Lote 64 (2026-11-26):** 2093 Culebr?n y 2133 Cuchivilu. Suite `_64` (5/5).
- **Lote 65 (2026-11-26):** 2234 Hiva. Suite `_65` (4/4).
- **Lote 66 (2026-11-26):** 2127 Dinosaurio Chilesaurus. Suite `_66` (4/4).
- **Lote 67 (2026-11-26):** 2224 Manu Tara. Suite `_67` (5/5).
- **Lote 68 (2026-11-26):** 2194 Salitre. Suite `_68` (5/5).
- **Lote 69 (2026-11-26):** 2230 Ava Rei P?a. Suite `_69` (4/4).
- **Lote 70 (2026-11-26):** 2071 Peripill?n. Suite `_70` (3/3).
- **Lote 71 (2026-11-26):** 2184 Plaza de Armas - SP y 2023 Mariano
  Osorio. Suite `_71` (9/9).
- **Lote 72 (2026-11-27):** 2046 Tue Tue y 2043 ¡Aún tenemos
  patria!. Suite `_72` (8/8).
- **Lote 73 (2026-11-27):** 2017 Padre de la Patria y 2028 Batalla de
  Rancagua. Suite `_73` (8/8).
- **Lote 74 (2026-11-27):** 2031 Pistolas de Duelo y 2011
  Tempilcahue. Suite `_74` (7/7).
- **Lote 75 (2026-11-27):** 2014 y 2180 Escarapela Nacional y 2151
  Viuda de Negro. Suite `_75` (12/12).
- **Lote 76 (2026-11-27):** 2002/2168 Bernardo O'Higgins y
  2080/2179 Plaza de Armas. Suite `_76` (13/13).
- **Lote 78 (2026-11-27):** 2004/2170 Ngenechén y 2094 Basilisco
  Chilote. Suite `_78` (9/9).
- **Mocha Dick (2001/2167):** sigue parcial. El intento de heredar el
  contexto de fuente en elecciones anidadas rompio suites de Dracula y se
  revirtio; el registro de pasos no se cierra a tiempo antes de `botar`.
- **Lote 79 (2026-11-27):** 2044 Gran Escape y 2077 Macuñ.
  Suite `_79` (8/8).
- **Lote 80 (2026-11-27):** 2041 Rey del Disfraz. Suite `_80` (6/6).
  #2108 Agueda queda parcial por la ranura mano+mesa.
- **Lote 81 (2026-11-27):** 2244 Tyet. Suite `_81` (4/4).
- **Lote 82 (2026-11-27):** 2108 Águeda Monasterio, cerrada
  desde parcial. Suite `_82` (5/5).
- **Lote 83 (2026-11-27):** 2191 Héroes de la Concepción.
  Suite `_83` (4/4).
- **Lote 84 (2026-11-27):** 2001/2167 Mocha Dick, cerrados desde
  parcial. Suite `_77` (7/7). #2232 Tapati queda parcial.
- **Lote 85 (2026-11-27):** 2006/2172 Antonio Pincheira.
  Suite `_85` (11/11).
- **Lote 86 (2026-11-27):** 2003/2169 Trentren Vilu. Suite `_86`
  (8/8).
- **Lote 87 (2026-11-27):** 2022 Pincoya. Suite `_87` (4/4).
- **Lote 88 (2026-11-27):** 2007/2173 Manuel Rodriguez. Suite `_88`
  (9/9).
- **Lote 89 (2026-11-27):** 2206 Patria Vieja. Suite `_89` (6/6).
- **Lote 90 (2026-11-27):** 2205 Cruz de Borgoña. Suite `_90` (4/4).
- **Lote 91 (2026-11-27):** 2144 Bandido Salas. Suite `_91` (5/5).
- **Lote 92 (2026-11-27):** 2092 Ambrosio O'Higgins. Suite `_92` (6/6).
- **Lote 93 (2026-11-27):** 2247 Drácula. Suite `_93` (5/5).
- **Lote 94 (2026-11-27):** 2119 Brown Bess. Suite `_94` (5/5).
- **Lote 95 (2026-11-27):** 2232 Tapati. Suite `_95` (4/4).
- **Lote 96 (2026-11-27):** 2185 Escudo Nacional. Suite `_96` (4/4).
- **Lote 97 (2026-11-27):** 2202 Humberstone. Suite `_97` (6/6).
- **Lote 98 (2026-11-27):** 2060 Santos Pincheira. Suite `_98` (4/4).
- **Lote 99 (2026-11-27):** 2025 Camilo Henríquez. Suite `_99` (4/4).
- **Lote 100 (2026-11-27):** 2063 Paula Jaraquemada. Suite `_100` (4/4).
- **Lote 101 (2026-11-27):** 2055 Antu. Suite `_101` (4/4).
- **Lote 102 (2026-11-27):** 2197 Arturo Prat (intercambio). Suite `_102`
  (4/4).
- **Lote 103 (2026-11-27):** 2068 Moraleda. Suite `_103` (4/4).
- **Lote 104 (2026-11-27):** 2125 Kultrung. Suite `_104` (3/3).
- **Lote 105 (2026-11-27):** 2123 Fuerte de Niebla. Suite `_105` (4/4).
- **Lote 106 (2026-11-27):** 2029 Cancha Rayada. Suite `_106` (5/5).
  Origen combinado Castillo+Cementerio con presupuesto de coste,
  `regla_global_batalla` con `fin_resolucion` y filtro de tipo.
- **Lote 107 (2026-11-27):** 2020 Caicai Vilu. Suite `_107` (6/6).
  Peaje global de Talismanes con `jugar_mismo_tipo`, coste Botar 4 + Oro
  para jugarlo desde el Cementerio y retorno a la Mano al ser Destruido.
- **Lote 108 (2026-11-27):** 2219 Tierra del Fuego. Suite `_108` (6/6).
  Talismán modal 1..3 con coste por modo y destierro al resolver.
- **Lote 109 (2026-11-27):** 2047 El Cuero. Suite `_109` (5/5).
  Descuento de 2 Oros descartando o destruyendo una carta, Bote por
  Fuerza en Vigilia y demás Aliados Imbloqueables.
- **Lote 110 (2026-11-27):** 2235 Tukuturi. Suite `_110` (4/4).
  Silencia los demás Oros al entrar y, cuando el oponente roba por un
  Oro, se convierte en Oro sin habilidad, silencia los Oros y roba dos.
- **Lote 111 (2026-11-27):** 2100 Ño Carmelito. Suite `_111` (5/5).
  Dos disparadores con límite compartido de dos por turno y aura de -1
  Fuerza a los Aliados oponentes.
- **Lote 112 (2026-11-27):** 2192 Arturo Prat. Suite `_112` (6/6).
  Ataque solo, duplicación de Fuerza, destrucción en Fase Final y
  Barajado una vez por turno al salir un Aliado o hacer daño.
- **Lote 113 (2026-11-27):** 2238 Ryujin el Atormentador. Suite `_113`
  (5/5). Botar 4 para 1 Oro, destierro de hasta dos cartas con coste
  total ≤ 3 y Barajado de tres del Cementerio con robo de dos.
- **Lote 114 (2026-11-27):** 2241 Shoki. Suite `_114` (4/4).
  Recargo filtrado a habilidades de coste ≤ 3, Destrucción de coste ≤ 3
  al atacar solo y Fase Final de destierro/robo.
- **Lote 116 (2026-11-27):** 2215 Danza Celestial. Suite `_116` (5/5).
  Cierra la parcial: carta propia EN JUEGO sin habilidad (por conversión o
  silencio), destierro y juego de la MISMA copia desde el Destierro con
  coste reducido en 1 (mínimo 0).
- **Lote 115 (2026-11-27):** 2243 Rey de Amarillo. Suite `_115` (4/4).
  Búsqueda Aliados+1, sacrificio para silenciar coste ≤ 3 o robar dos.
- **Lote 117 (2026-11-27, rama `edicion-libertadores-Gemini`):** 2075 Cruzar la Cordillera, 2218 Creación de Temaukel, 2229 Haka Pei *(FAQ)*, 2233 Aringa Ora y 2253 Pie de Cueca. Suite `_117` (**19/19**). Dictamen del especialista y escalados AMB-337..339 en `Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_117_GEMINI.md`.
- **Estado global:** 229 completas · 0 parciales · 27 pendientes;
  485 cláusulas y 784 pruebas; 0 completas sin prueba por cláusula.
- Manifiesto: `tools/manifiesto_cobertura_libertadores.py` y
  `tests/test_libertadores_cobertura.py` (6/6).
- Perfil de runner: `python tests/run_all.py --perfil libertadores --jobs 6`.

Documentación de datos: `Documentacion/EDICION_LIBERTADORES_TERRENO.md`.

## Alcance

1. Implementar `programa`, `continuas`, `restricciones`, `activadas`,
   `resolucion_talisman`, `coste_propio`, `limites`, etc. de cada carta en
   `datos/programas_libertadores/libertadores.json`.
2. Añadir una prueba por cláusula en `tests/test_lote_libertadores_XX.py`.
3. Actualizar `completo_carta`/`completo` solo cuando **todas** las cláusulas
   estén implementadas y probadas.
4. Mantener `pendiente` con lo que falte, de forma exacta.
5. Regenerar el manifiesto al cerrar cada lote y registrar la suite del lote
   en `tests/run_all.py`.
6. Ejecutar las pruebas del lote, las suites dirigidas y la regresión L3/L4
   cuando corresponda.

## Fuera de alcance

- No modificar `myl_vigilantes.sqlite`, `datos/programas/` ni las 302 cartas de
  Ángeles y Demonios.
- No modificar `myl_dracula.sqlite`, `datos/programas_dracula/` ni las 240
  cartas de Drácula.
- No reescribir el motor a Rust.
- No cambiar reglas para hacer pasar una carta.
- No inventar cláusulas que no estén en el texto.
- No usar `skip` silenciosos.
- No implementar la UI ni el deckbuilder visual.

## Convenciones de datos

- Números globales: **2001..2257**. El 2186 no existe (ficha 186 sin
  transcribir). El número impreso está en `codigo_coleccion`.
- Edición: `edicion_id = 168`, slug `libertadores`.
- Multiraza: `raza`/`raza_slug` separadas por `/` sin espacios.
- Oros: `coste_oro = NULL`; el "0" impreso es el emblema de laurel.
- Rarezas: `U` Ultra Real, `M` Mega Real, `R` Real, `C` Cortesano,
  `V` Vasallo, `L` Legendaria, `S` Secreta, `SP` Real SP. Las `HA` (Historia
  Alternativa) se mapean por carta (177–179 Ultra Real, 180–182 Mega Real,
  183–185 Real). Las tandas promocionales quedan como `Promocional`.
  **Ultra Real y Mega Real marcan la carta como Única.**
- Nombres repetidos: se conservan; 14 son la misma carta con otra
  rareza/arte. **Arturo Prat 192/197 tiene texto distinto y debe revisarse
  antes de implementarlo**.
- Makemake (2228): el `.md` imprime «Pacífico»; la raza correcta es
  `Eterno/Faerie/Sacerdote`. La corrección la aplica el importador.
- Huecos de catálogo conocidos: `LTD 186 «Libertadores»` (Oro Promocional) y
  `LTD 209 «Transformación»` (Talismán Promocional) figuran en la lista de
  cartas de la edición (Wiki MyL) pero no en el `.md`. No se añaden sin
  texto/coste y sin instrucción explícita.

## Estrategia por lotes

- Tamaño: 8 cartas.
- 256 fichas ⇒ 32 lotes.
- Un archivo `tests/test_lote_libertadores_01.py` por lote.
- Nombres de test: `test_c2001_<clausula>_valido`, `_invalido`, `_limite`.
- Reutilizar fixtures de `plantilla_libertadores` y `plantilla_cartas`.
- Para cartas simples, una prueba válida y una negativa; para límites, añadir
  borde.
- Si una carta es muy compleja, separarla en su propio archivo.

### Orden sugerido

1. Lote de calibración con 8 cartas simples (Oros/Tótems/Aliados sin
   cláusulas encadenadas).
2. Lotes por número.
3. Dejar para el final las Legendarias/Secretas/SP y las cartas con muchas
   cláusulas.

### Primer lote propuesto (2001–2008)

Mocha Dick, Bernardo O'Higgins, Trentren Vilu, Ngenechén, Millalobo, Antonio
Pincheira, Manuel Rodríguez y Chilpilla. Es un lote de calibración exigente
(cartas con Exhumar, Furia, Imbloqueable y varias cláusulas), útil para fijar
el patrón de pruebas; si se prefiere empezar más suave, usar **2010–2017**
(2 Talismanes, 1 Arma, 1 Tótem, 1 Oro y 3 Aliados HA).

## Requisitos de prueba

Cada lote debe incluir:

- pruebas por cláusula: efecto válido, caso inválido y límite cuando exista;
- prueba de entrada del catálogo: nombre, texto y número;
- smoke de la carta: ponerla/jugarla en un escenario mínimo sin excepción;
- pruebas de interacción si toca Armas, silencio, control, conversión,
  capacidades múltiples o triggers;
- si la carta tiene aclaración en
  `LIBERTADORES_FAQ_ACLARACIONES.md`, su test obligatorio del plan §5;
- actualización de `completo_carta` solo con cobertura real.

Archivos de referencia:

- `tests/plantilla_libertadores.py`
- `tests/test_libertadores_terreno.py`
- `tests/test_libertadores_cobertura.py`
- `tools/manifiesto_cobertura_libertadores.py`
- `Documentacion/jugabilidad/LIBERTADORES_COMPLEJIDAD.md`
- `Documentacion/jugabilidad/LIBERTADORES_PLAN_IMPLEMENTACION.md`
- `Documentacion/jugabilidad/LIBERTADORES_FAQ_ACLARACIONES.md` (tests
  obligatorios de las 20 cartas con aclaración)
- `tests/test_dracula_terreno.py`
- `tests/test_md_pa_interacciones.py`
- `tests/test_armas_silencio_p1.py`
- `tests/test_portar_armas_ab.py`, `test_portar_armas_b5.py`
- `tests/test_control_ganar.py`
- `tests/test_catalogo_fragmentos.py`

## Comandos de verificación

```text
python -B -m unittest tests.test_libertadores_terreno tests.test_libertadores_cobertura
python -B -m unittest tests.test_lote_libertadores_XX
python -B -m unittest tests.test_programas tests.test_catalogo_fragmentos
python tools/manifiesto_cobertura_libertadores.py
python tools/manifiesto_cobertura_libertadores.py --check-actualizado
python tests/run_all.py --perfil libertadores --jobs 6
python tests/run_all.py --perfil lote --jobs 6
python tests/run_all.py --perfil completo --jobs 10
```

- L3 al cerrar cada bloque de ~50 cartas.
- L4 al cerrar las 256.
- Si un lote toca el núcleo, L3/L4 inmediatas.
- `--perfil libertadores` ejecuta solo las suites de Libertadores y agrupa las
  pequeñas.
- El manifiesto se regenera al cerrar cada lote; `test_libertadores_cobertura`
  falla si queda desactualizado.

## Criterios de aceptación

1. Las 256 fichas tienen entrada en
   `datos/programas_libertadores/libertadores.json`.
2. Cada carta tiene al menos una prueba de contrato y una por cláusula.
3. `completo_carta: true` solo si todas sus cláusulas están implementadas y
   probadas.
4. No hay `skip` sin motivo documentado.
5. `test_libertadores_terreno` sigue verde.
6. Las suites de los lotes están registradas en `run_all.py`.
7. L3/L4 verdes al cierre.
8. No hay regresiones en las 302 cartas de Ángeles y Demonios ni en las 240 de
   Drácula.
9. No se modificó `myl_vigilantes.sqlite`, `myl_dracula.sqlite`,
   `datos/programas/` ni `datos/programas_dracula/`.
10. `LIBERTADORES_COBERTURA.json`/`.md` están al día y
    `tools/manifiesto_cobertura_libertadores.py --check-actualizado` sale 0.

## Entregables

- Programas y declaraciones de las 256 fichas.
- Suites `test_lote_libertadores_XX.py`.
- Informe de cobertura: carta → cláusulas → tests → estado.
- Informe de ambigüedades y cartas bloqueadas.
- Commits por lote o por bloque.
- Registro de tiempos L3/L4.

## Riesgos y puntos de detención

- **Arturo Prat 192/197:** confirmar si son dos cartas o un error de
  transcripción antes de implementar.
- **LTD 186 y LTD 209:** confirmar si faltan en el `.md` y conseguir texto,
  coste e imagen antes de añadirlas.
- **HA / SP:** HA = Historia Alternativa y ya tiene rareza mapeada; SP = Real
  SP. No reinterpretar las letras.
- **Rarezas:** la escala U/M/R/C/V/L/S/SP está mapeada; no reintroducir valores
  vacíos ni renombrar Ultra/Mega Real (rompería la regla de Única).
- **Nombres repetidos:** validar la regla de copias/Única.
- **Multiraza:** validar filtros y mazos raciales; Makemake ya está corregido a
  Faerie.
- **Verbos no soportados:** documentar y detenerse; no inventar mecánicas.
- **Reglas ambiguas:** registrar la interpretación y no forzar el motor.
- **Rendimiento:** medir cada lote; si una suite crece demasiado, dividirla.

## Definición de "terminado"

**Estado (2026-11-28, rama `edicion-libertadores-Gemini`):** **CUMPLIDA (256/256 completas · 0 parciales · 0 pendientes · 541 cláusulas · 869 pruebas · 0 textos divergentes · perfil `libertadores` 123/123).** Lotes finales 117–122 registrados en `Documentacion/TRASPASO_ARQUITECTO.md` y decisiones en `Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_117..122_GEMINI.md` (`AMB-336..353`).

La edición Libertadores está terminada cuando:

- las 256 fichas tienen programa o una declaración explícita de "sin
  habilidad";
- cada cláusula tiene prueba;
- `completo_carta` refleja la realidad;
- L4 está verde;
- el informe de cobertura está actualizado;
- no se tocó el catálogo de Ángeles y Demonios ni el de Drácula.
