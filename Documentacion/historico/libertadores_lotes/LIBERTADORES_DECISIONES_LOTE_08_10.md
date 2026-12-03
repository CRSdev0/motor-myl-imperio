# Decisiones de los Lotes 8-10 (Libertadores)

Fecha: 2026-11-26.

## 2116 Magia de Serpientes (compleja)

- `reduccion_por_destruir` con `minimo: 0`, `por_carta: 1` y
  `cualquier_carta`.
- El destino del Aliado es un Aliado de coste 2 o menos de cualquiera;
  `convertir` lo deja sin habilidad y con Fuerza 0.
- «Destierra dos cartas del tope de un Castillo» exige elegir UN Castillo.
  El motor no admite `elegir_entre` dentro de un Talismán (CP-081), así que se
  declaran **dos `modos_declaracion`** (`propio` y `rival`), cada uno con su
  ranura de Aliado y su `desterrar` al tope correspondiente. La elección se
  hace en el Paso A, como exige el contrato de Talismanes.
- Las dos ranuras de los modos usan claves distintas (`aliado_propio` y
  `aliado_rival`) porque el validador prohíbe repetir una clave entre modos.

## 2124 Garrote Vil

- ETB `mostrar` con dos requisitos (Tótem y Oro), ambos a la Mano, y baraja el
  resto.
- Activada: `convertir` la fuente en Oro sin habilidad y `repartir` 4 entre
  Barajar y/o Desterrar de los Cementerios. La conversión es permanente y deja
  la carta sin habilidad, por lo que la activación no se repite.

## 2129 Deñ

- ETB opcional: busca un Aliado en el Castillo propio y lo pone en el
  Cementerio.
- Activada 1/turno con coste Descartar 1 de la Mano: una carta en juego pierde
  su habilidad por el turno.

## 2130 Beauchef

- «Imbloqueable» impresa.
- Disparador `jugada` con `cuando {"jugador": "propio", "tipos": ["arma"]}` y
  `veces_por_turno: 2`: el oponente Descarta 1 y el controlador Baraja hasta 3
  de los Cementerios (`hasta`).
- La prueba usa un Arma con portador legal; el descarte del oponente es una
  elección suya y el barajado se resuelve con `hasta: 0` para observar el
  descarte sin mezclar el Cementerio.

## 2135 Lluhay

- Restricción `ser_afectado` con `fuentes_bloqueadas: "aliado"` sobre la
  propia carta.
- Disparador de `entrada` con `frecuencia_entrada: "por_carta"`,
  `tipos_entrada: ["Aliado"]`, `cuando {"filtro": "dragon"}` y
  `veces_por_turno: 2`.
- La cantidad «tantas cartas como Fuerza tenga **ese** Aliado» no puede usar
  `carta: "fuente"` (la fuente del disparador es Lluhay). Se añadió la fórmula
  `fuerza_evento`, que lee la primera UID de `evento_entrada` y usa su Fuerza.

## 2042 Desafiar la Autoridad (compleja)

- El Aliado con habilidad elegido es una **referencia viva** de coste y
  nombre. Se añadió el verbo `buscar_segun_aliado` y el filtro
  `mismo_coste_distinto_nombre`, que compara contra `Contexto.referencia`.
- El verbo no afecta al Aliado de referencia (solo lo lee), por eso se excluye
  de la comprobación de inmunidad `ser_afectado`.
- Orden de resolución: primero la búsqueda en el Castillo oponente y la puesta
  en juego sin coste, después el barajado del Aliado elegido. La referencia
  sigue vigente durante la búsqueda porque el Aliado aún está en juego; el
  barajado final completa la cláusula.
- El Talismán se destierra (`destino_final`).

## 2066 Huenchur (compleja)

- Coste alternativo: `reduccion_por_desterrar {n: 1, filtro:
  "aliado_sacerdote"}`. Se generalizó el flujo de `reduccion_por_descarte`
  para admitir la acción Desterrar y un filtro de candidato; el pago mueve la
  carta al Destierro antes de declarar la jugada.
- Respuesta: activada con `respuesta` categoría `anular`, filtro
  `no_aliado_coste_2_o_menos`, y programa `convertir` la fuente en Aliado sin
  habilidad + `anular` el objetivo. La conversión no es un coste formal del
  motor (no existe acción de coste Convertir), pero se resuelve antes de
  Anular y deja a Huenchur sin habilidad, que es el efecto observable del
  texto.

## 2076 Duelo Mágico (compleja)

- Se muestra la Mano propia y la rival (`mostrar` con `todas`), y el verbo
  `duelo_magico` calcula el coste impreso total de cada Mano (Oros 0) y marca
  a todos los jugadores empatados en el máximo.
- Los límites se guardan en `state.reglas_globales_temporales` con
  `duracion: "resto_de_partida"`: `limite_botar` (10) y `limite_mano` (1).
- `restante_botar_desterrar_castillo` combina el tope temporal global con el
  nuevo tope por jugador y usa el contador específico
  `botadas_castillo_2076_este_turno` (solo Botar, no Desterrar).
- `descartar_varias` y `desterrar_varias` rechazan mover más de una carta de
  la Mano por turno al jugador marcado. El contador
  `cartas_mano_2076_este_turno` se reinicia al empezar cada turno.
- La prueba cubre: marcado del jugador de mayor coste, límite de 10 al Botar,
  límite combinado Descartar/Desterrar y que el rival no queda marcado.

## 2139 Chuviño

- «Indestructible» impresa.
- Activada 1/turno: nuevo verbo `barajar_mezcla_mano_cementerio`, que abre una
  única selección 0..3 sobre la unión de la Mano y el Cementerio propios (sin
  duplicados) y baraja cada elegida al Castillo de su dueño. Después roba 1.
  El presupuesto es compartido: no se puede barajar 3 de cada zona.
- Continua de la propia fuente con efecto `dano_de_bloqueados` y modo `anula`:
  los Aliados que este Aliado bloquea no aportan daño de combate al Castillo.

## 2110 Brujo Mendigo

- «Ataque al entrar» viene en `palabras_clave` de la base y lo lee el motor.
- Restricción `portar_arma` sobre la propia carta.
- Disparador `ataque`: `modificar_fuerza` con `n` igual al número de Aliados
  en el Destierro propio (`conteo` con `zona: "destierro"`), por el turno.

## 2107 Javiera Carrera

- Nueva activada 1/turno con el verbo `duplicar_o_triplicar_carrera`: suma la
  Fuerza efectiva actual (duplicar) o el doble de esa Fuerza (triplicar) y, si
  el nombre contiene «Carrera», aplica `no_sale` hasta el próximo turno.
- Activada de Vigilia: elige Cementerio propio o rival, `hasta` 3 Desterrar y
  roba 1.

## 2140 Sumpall

- Jugable en la Guerra (`momentos_jugar: ["guerra"]`).
- ETB: hasta dos Aliados oponentes con Fuerza fijada a 0 por el turno.
- **Completada:** el disparador «cuando un Aliado sea Barajado de la Mano por
  la habilidad de un Aliado que controles» usa el nuevo observador global de
  `movida`: `_capturar_movida` recorre las cartas en juego con disparadores
  `movida` y despacha el evento a terceros, con `carta_evento` y el contexto
  del movimiento. `_barajar_al_dueno` crea el item aunque la carta movida no
  declare su propio `movida` cuando existe algún observador global.

## Lotes 14-15

### 2099 Huenchula
- Disparador `movida` propio (barajada de la Mano por un Aliado) que roba 1.
- ETB con `modos_declaracion` (destierra o baraja una carta de coste 3 o más,
  luego roba 1). No se usa `elegir_entre` con referencias dentro de las
  opciones: el motor solo admite referencias en pasos de nivel superior.
- Continua: Aliados oponentes -2.

### 2113 Invunche
- Límite `controlar_copias: 1` y restricción `portar_arma`.
- Disparador `buscar` cuando la búsqueda fue en el Castillo rival
  (`busqueda_en` con `castillo: "rival"`; se añadió ese modo al registro de
  condiciones). Una vez por turno, destierra el tope del Castillo rival.

### 2153 Hanuch
- ETB: baraja hasta 3 del Cementerio propio y roba 1.
- Disparador `buscar` en Castillo rival, hasta 3 veces por turno: +1 de Fuerza
  permanente.

### 2158 Forma Canina
- Talismán con `destino_final: destierro`.
- ETB: roba 1 y el oponente Bota 1 por cada carta de coste 1 o más en juego
  (`conteo` con `coste_1_o_mas`).
- Activada desde el Cementerio: coste Desterrar 2 del Cementerio (el jugador
  debe elegir dos cartas distintas de la fuente) y `subir` la fuente a la Mano.

### 2189 Chupilca del Diablo
- Oro con ETB de robo.
- Activada de destierro propio: hasta dos Aliados +2 por el turno.
- Activada 1/turno con dos opciones (Furia o Indestructible) sobre un Aliado
  de coste 2 o menos.

### 2222 Ahu Tongariki
- `inmunidades: ["anular"]`.
- ETB: baraja una carta de coste 2 o menos o roba dos.
- Continuas: Aliados de coste 1 o menos pierden Furia y 1 de Fuerza; los
  Aliados propios son Indestructibles.

### 2239 Veborg
- ETB: muestra hasta un Aliado y un Oro del tope, los pone en la Mano y baraja
  el resto.
- Respuesta `anular` con coste de autodestierro contra Talismán o Tótem de
  coste 2 o menos.

## Lote 16

### 2182 Los Pincheira
- `momentos_jugar: ["cualquier_fase"]` e `inmunidades: ["anular"]`.
- Destierra un Aliado de coste 1 o menos o Fuerza 2 o menos (nuevo filtro
  `aliado_coste_1_o_menos_o_fuerza_2_o_menos`) y roba tantas cartas como su
  coste, leído con `registro_pasos` y `coste_carta`.

### 2213 Chashkel
- ETB opcional: coste Botar 3 para barajar una carta oponente de coste 2 o
  menos.
- Activada 1/turno: elige Castillo propio o rival y busca una carta para
  ponerla en el Cementerio de su dueño.

### 2193 La Esmeralda
- Continua del portador: +3 de Fuerza y Furia.
- ETB: genera un Oro por el turno.
- Comienzo de cada turno: el oponente baraja una carta de su Mano; si
  controlas otra Arma, robas dos.

### 2217 Espíritu Kotaix
- Activada 1/turno inmune a cancelación: roba dos y baraja hasta una carta
  oponente que no sea Oro.
- Continuas: Aliados propios +2 y Furia; restricción `ser_afectado` con
  `fuentes_bloqueadas: "talisman"`.

### 2148 María Cornelia
- Coste reducido por cada tipo distinto en el Destierro, mínimo 1. Se añadió
  el contador de coste `tipos_distintos_en_zona`.
- ETB: reparte 3 entre Barajar y/o Desterrar de los Cementerios y roba 1.

## Lotes 17-21

### 2036 Aurora de Chile
- ETB roba 1. Al salir busca dos Oros que no sean Aurora de Chile: el primero
  al Oro Pagado y el segundo a la Mano (filtro `oro_no_aurora_de_chile`).
- Restricción `ser_afectado` / `talisman_oponente` para tus Aliados, solo en
  tu turno (`turno_propio`).

### 2027 Voladora
- No Anulable; resolución: busca una carta no Talismán en Castillo o
  Cementerio y genera Oro restringido a cartas de coste impreso 3 o más.
- Activada desde el Cementerio: paga 1 Oro + se destierra para buscar dos
  cartas de distinto tipo (`distinto_tipo_entre_ellas`).

### 2062 Calfucurá
- ETB opcional con el verbo nuevo `buscar_mezcla`: un único presupuesto de
  búsqueda sobre la unión Castillo + Cementerio (los `origenes` de `buscar`
  son alternativas y no combinan zonas).
- Filtro `aliado_distinto_coste_entre_ellas` y relación `distinto_coste`.
- Activada 1/turno: Oro restringido a Aliados o Armas.

### 2069 Calchona
- ETB destruye hasta dos cartas con suma de costes ≤ 3.
- Observador de `buscar` (una vez por turno): si buscas en cualquier Castillo,
  el oponente destierra dos del tope del suyo. `busqueda_en` solo registra
  búsquedas de Castillo único; las búsquedas con varios orígenes no disparan.

### 2051 Nguruvilú
- Coste reducido por Oros controlados + Aliados en el Cementerio, mínimo 3
  (contador `oros_y_aliados_en_cementerio`).
- ETB roba por `oros_pagados` de la propia carta.

### 2054 Viracocha
- ETB busca Aliado/Tótem de coste 1 y lo juega sin pagar coste.
- Restricciones: cartas propias no pierden habilidad y máximo dos atacantes.

### 2084 Rey de los Pájaros
- ETB opcional dispara el ETB de otro Aliado de coste 1 con `usar_etb`.
- Restricciones: Aliados de coste ≤ 1 no pueden ser Anulados ni perder su
  habilidad.

### 2128 Cahuelche
- Activada de Vigilia: busca Aliado al Cementerio y un Aliado en juego gana
  Fuerza igual a su coste (permanente; el texto no fija duración).
- Salida al Cementerio: el oponente Bota tantas como la Fuerza de un Aliado
  en juego.

### 2038 Bandido Esqueleto
- ETB roba 1 y permite jugar Aliado/Arma de Mano o Cementerio pagando coste.
- El Oro adicional solo se genera si lo jugado es un Bandido; se detecta con
  `resultado_paso` y `nombre_bandido_impreso` (el arquetipo histórico no
  incluye los Bandidos de Libertadores).

### 2097 Wayra Tata
- ETB busca Tótem; continua `silencia` sobre `oros_oponentes`; salida roba 1.

### 2138 Pucatrihuekeche
- Activada: se destruye para robar 1 o barajar dos cartas de los Cementerios.
- La opción de barajar solo se ofrece si hay cartas en algún Cementerio.

### 2147 Ignacio de la Carrera
- ETB busca Aliado; si es un Carrera (nombre), genera Oro para Aliados de
  coste 2 o más.

### 2122 Virreinato del Perú
- ETB roba 2 y el oponente Bota 4; activada se destruye para robar 2 y
  descartar 1; continua +2 a tus Aliados.

### 2102 Rosa Pincheira
- ETB busca un Pincheira; activada 1/turno destierra una carta del Cementerio
  para que el oponente Bote 4.

### 2105 Luis Carrera
- Jugable al comienzo del Bloqueo con coste −1. ETB: un Aliado Indestructible
  por el turno, roba 1 por Aliado y 1 adicional por Carrera
  (fórmula `controladas_con_filtro`).

### 2129 Deñ
- ETB busca Aliado al Cementerio; activada 1/turno descarta 1 para quitar la
  habilidad a una carta por el turno.

### 2145 Hipólito Villegas
- Indestructible; jugable al Bloqueo con coste −1; ETB y ataque declarado con
  un solo Aliado destruyen hasta dos cartas de coste 2.

### 2114 Ataque Bandido
- Resolución con dos modos: busca un Bandido (nombre impreso) o juega un
  Arma/Tótem de Cementerio/Destierro pagando coste.
- Activada desde el Cementerio: paga 1 Oro y se destierra para quitar la
  habilidad y destruir un Arma/Tótem de coste ≤ 3.

## Lotes 22-24

### 2164 Trapelacucha
- ETB: roba 1 o sube hasta dos cartas no Talismán del Cementerio a la Mano.
- Activada en Vigilia o Fase Final (1/turno): reparte hasta dos cartas de los
  Cementerios entre Barajar y/o Desterrar con un presupuesto compartido.

### 2187 Ignacio Carrera Pinto
- ETB y salida: busca un Arma o Aliado de coste ≤ 1 y lo juega sin pagar.
- Al jugar un Arma (1/turno): Baraja una carta de coste ≤ 2.

### 2204 La Estrella Solitaria
- Activada 1/turno pagando 1 Oro: busca una carta no Talismán al Castillo a la
  Mano.
- «Tus demás Oros» no son afectados por Talismanes oponentes (restricción con
  `excluye_fuente`) y tus Aliados no pierden habilidad.

### 2181 Hijo de la Rebeldía
- Al ser Anulado o desterrado busca una carta del Castillo a la Mano.
- Continua: todos los Aliados deben atacar si pueden.

### 2203 Combate Naval de Iquique
- Resolución: destierra hasta dos Armas/Tótems con suma de costes ≤ 4. Se
  añadió `suma_coste_max` a `desterrar` con validador de conjunto.
- Activada desde el Cementerio: paga 1 Oro y se destierra para quitar la
  habilidad a un Arma/Tótem este turno o el próximo (dos activadas).

### 2157 Monstruo de la Laguna
- Resolución con dos modos: roba 1 y busca un Aliado al Castillo para Mano o
  Cementerio; si es Dinosaurio, busca otro Aliado adicional al Cementerio.

### 2178 Espada de O'Higgins
- Portador +2 e Indesterrable; Vigilia 1/turno Baraja una carta no Oro o busca
  un Oro; Fase Final destierra hasta tres de los Cementerios y roba dos.

### 2196 Combate de Punta Gruesa
- Jugable al comienzo de cualquier Fase: el oponente muestra su Mano, tú
  descartas una carta no Oro y robas si su coste impreso es ≤ 2.

### 2227 Aku Aku
- Furia impresa; ETB juega un Aliado del Cementerio con −1 al coste (mínimo 1).
- Al hacer daño de combate destierra tantas cartas de los Cementerios como
  Fuerza tenga un Aliado (cantidad dinámica con `desterrar`).

### 2175 El Trauco
- Exhumar e Indesterrable; una vez en tu turno destruye todas las cartas
  oponentes de coste ≤ 1 o destierra una no Oro.
- Una vez por turno busca un Aliado en Castillo o Cementerio, lo sube y genera
  Oro restringido a Aliados.

### 2199 Abordaje
- Jugable en cualquier Fase: convierte una carta de cualquier Cementerio en
  Aliado de Fuerza 0 con «Indestructible. Tus Aliados pierden 2 de Fuerza» y lo
  pone en la Línea de Defensa oponente. La habilidad concedida usa `continuas`.

### 2216 Orígenes
- Jugable al comienzo del Bloqueo o en tu Fase Final; ETB baraja hasta seis
  cartas de los Cementerios y roba dos.
- En tu Agrupación, descarta una carta para subirse del Cementerio a la Mano.
  Las activadas con ventana de fase se ofrecen dentro de la ventana abierta.

## Lote 25

### 2009 El Trauco, 2030 Abrazo de Maipú y 2012 Espada de O'Higgins
- Reimpresiones exactas de 2175, 2177 y 2178: se copian sus programas,
  continuas y restricciones sin cambios. Las pruebas de la reimpresión
  verifican los mismos efectos sobre el número nuevo.

### 2015 Dragones de la Reina
- No Anulable ni cancelable; coste −2 si hay tres o más Aliados en el
  Cementerio. ETB y ataque: un Aliado gana Imbloqueable por el turno y el
  oponente Bota una carta por cada Oro que controles (`por_cada` con
  `contar: "oro"`).

### 2016 Húsar de las Sombras
- Exhumar y Furia impresas; ETB destierra hasta dos cartas oponentes de coste
  ≤ 2.
- Continua de Fuerza con el contador de aura `aliados_en_destierro` (`de:
  "oponente"`) y destino del daño de combate al Destierro.

## Lote 26

### 2005/2171 Millalobo
- Indesterrable impreso y restricción propia de no perder habilidad.
- ETB y comienzo de la Vigilia oponente (opcional): genera un Oro restringido
  a Aliados y destierra hasta una carta oponente que no sea Oro.
- Continua: Aliados oponentes −2 de Fuerza.
- 2171 es reimpresión exacta de 2005.

### 2019 San Martín
- Imbloqueable impreso; ETB muestra del tope hasta dos Armas y las pone en la
  Mano (baraja el resto).
- Respuesta de Anulación: se destierra para Anular un Talismán o Tótem de
  coste ≤ 2. El filtro `talisman_o_totem_coste_2_o_menos` ya existía.

## Lote 27

### 2246 Dragón Dorado
- Talismán de respuesta de Anulación, coste 0, que se destierra al jugarse.
- Criterio de implementación: se Barajan las cartas de la Mano antes de
  Anular, para poder leer el coste de la carta objetivo mientras sigue en
  curso. Funcionalmente el peaje de Barajar es el mismo; se documenta por si
  el especialista prefiere el orden literal «Anula. Luego, Baraja».

### 2221 Pintura Sagrada
- Oro; al entrar busca una carta del Castillo al Cementerio. En cada Fase
  Final elige Barajar o Desterrar una carta de cualquier Cementerio.
- «Si no has puesto Oros en juego este turno» coincide con la condición
  ordinaria de poner un Oro; no requiere lógica adicional.

### 2251 Empanada
- ETB busca un Pebre; activada 1/turno descarta una carta (la frase «Viva
  Chile» es declarativa) y roba una.
- Continua condicionada a controlar Pebre: Aliados +1 e Imbloqueable.

### 2254 Pebre
- ETB busca Empanada y Anticucho. Activada 1/turno: destruye un Oro propio
  para jugar Anticucho o Terremoto desde la Mano con −1 al coste (mínimo 0).

## Lote 28

### 2231 Ivi Atua
- No puede ser Barajado. Una vez en el turno destierra hasta dos cartas con
  suma de costes ≤ 2 (validador de conjunto de `desterrar`) y roba dos.
- Una vez por turno baraja una carta de la Mano para impedir atacar a los
  Aliados oponentes hasta el próximo turno (`limitar_atacantes` n=0).

### 2256 Horda Tenebris
- Exhumar; ETB opcional pone un Oro en juego desde Mano o Cementerio.
- Activada 1/turno: Bota tres para subir hasta una carta de coste ≤ 2 a la
  mano de su dueño y otra no Talismán del Cementerio propio a la Mano.

### 2008/2174 Chilpilla
- Imbloqueable; restricciones para Aliados propios (sin perder habilidad, sin
  ser Anulados, sin ser Barajados por efectos oponentes) y para el jugador
  (no recibe daño de combate).
- Disparador `salida_aliado` con causa «desterrada»: hasta tres veces por
  turno Baraja dos cartas de los Cementerios y Roba una. Se usa la salida de
  un Aliado en juego; los Aliados desterrados desde Mano/Cementerio no
  disparan esta cláusula (criterio documentado).
- 2174 es reimpresión exacta de 2008.

## Lotes 29-30

### 2245 Carcosa
- ETB y comienzo del turno oponente: elige Destierro (carta no Oro en juego)
  o Mano (Talismán de la Mano rival, elegido por el controlador) y roba una.
- Comienzo de tu turno y salida: el oponente Bota cuatro.
- Las dos ramas de destierro comparten el paso de robo; los disparos de
  comienzo propio/salida se declaran como secuencia con `botar` para encajar
  con la prueba previa del lote 03.

### 2252 Anticucho
- Portador +2. Al atacar, elige un Oro del Cementerio propio: va al Oro
  Pagado, salvo que hayas jugado Terremoto este turno o controles Empanada o
  Pebre; en ese caso va a la Reserva y el portador gana `no_sale` por el turno.
- La condición se evalúa antes de la búsqueda y se elige el destino correcto
  en una sola instrucción.

### 2248 Chakram
- Portador +2 e Indesterrable; activada 1/turno que mira la Mano rival, elige
  una carta no Oro y prohíbe jugarla hasta el próximo turno, luego roba una.
- Se añadió el verbo `prohibir_jugar_de_mano_rival`: abre una elección privada
  sobre la Mano rival, no mueve la carta y registra la prohibición por nombre
  en el mismo almacén que `prohibir_jugar_mostradas`.

### 2255 Legión Paladín
- ETB: roba una, genera Oro restringido a Aliados o Armas de coste 2 o más y
  sube hasta una carta del Cementerio a la Mano.
- Respuesta de prevención: se destierra para impedir que un Aliado propio salga
  del juego por un efecto oponente (`accion_prevenible` / `salir_del_juego`).

## Lote 32

### 2211 Arco Patagón
- Exhumar; portador +1 y Furia; al salir roba dos.
- Activada 1/turno: coste Destruir un Aliado propio (sin `zona`, para que el
  coste use las cinco zonas del DAR) y Baraja una carta en juego de coste ≤ 3.

### 2152 La Lola
- Exhumar; ETB declara hasta dos Aliados propios y destierra del tope del
  Castillo rival tantas cartas como la suma de sus Fuerzas
  (`fuerza_total`), luego roba dos.

### 2161 Mina Maldita (pendiente)
- La rama «carta al azar de la Mano oponente → Oro sin habilidad en tu Oro
  Pagado» no puede cerrarse con los verbos actuales: `mostrar` puede revelar
  al azar, pero `poner_en_oro_pagado` solo autoriza Mano propia o UID ya
  expuestas por vías que no cubren Mano rival. Se deja pendiente.

## Lote 33

### 2034 Quicaví
- Exhumar impreso; ETB genera un Oro por el turno con `inmunidades:
  ["cancelar"]`.
- Activada 1/turno: una carta del Cementerio propio gana Exhumar hasta el
  próximo turno (`conceder_keyword`, zona Cementerio) y se suprime el daño de
  combate al controlador (`suprimir_dano` vía combate, vigencia próximo turno).

### 2165 Peral Encantado (pendiente)
- El ETB exige mostrar un Oro con habilidad y un Oro sin habilidad. En la
  edición todos los Oros tienen texto de habilidad, de modo que
  `oro_sin_habilidad` no encuentra ninguna carta. Se deja pendiente para
  decisión del especialista en lugar de inventar una categoría.

## Lote 34

### 2160 Sable Corto
- Coste −1 si controlas Armas; portador +1 e Indestructible.
- Vigilia 1/turno: declara un Aliado propio y el oponente muestra del tope de
  su Castillo tantas cartas como su Fuerza, que van a su Cementerio.
- Se añadió el verbo `mostrar_por_fuerza` (usa la Fuerza efectiva como `n` de
  `mostrar`) y su rama en `_aplicar_paso_con_objetivo`; el Aliado solo es
  referencia y no recibe ningún efecto.

### 2137 Abuelito Huenteao
- ETB roba dos. En Guerra de Talismanes (activada) o al comienzo de la Vigilia
  oponente (disparada) puede jugar un Tótem con −1 al coste (mínimo 0).

### 2134 Piruquina
- Furia; coste −1 por Oro controlado, mínimo 1 (contador `oros_controlados`).
- Desde la Mano: paga 1 Oro, se pone en el fondo del Castillo y crea un escudo
  que previene el próximo daño al Castillo (`prevenir_proximo_dano`).

## Lote 35

### 2095 Chinivilu
- Una activada con `veces_por_turno: 3` y dos opciones con coste propio:
  pagar 1 Oro o Destruir un Oro controlado; ambas roban dos.
- Al salir del juego busca una copia propia en el Castillo (`nombre_chinivilu`)
  y la juega sin pagar su coste.

## Lote 36

### 2226 Tangata Manu
- Furia e Indestructible; jugable al comienzo del Bloqueo.
- ETB no cancelable: busca entre las seis primeras cartas del Castillo una de
  coste ≤ 2 y la juega sin pagar su coste (`buscar` con `tope: 6` y destino
  jugar). El resto del tope no se mueve.

### 2250 Fonda
- Restricción condicionada a controlar Anticucho, Empanada y Pebre: no se
  pueden Botar ni Desterrar cartas del Castillo por efectos oponentes.
- Disparador de `jugada` de Talismán (2/turno): el oponente Bota dos; si el
  Talismán jugado es Terremoto o Pie de Cueca, además robas una. Se añadió
  `carta: "evento"` en `carta_cumple` para consultar la carta recién jugada.

## Lote 37

### 2061 Bandido Neira
- Furia; al hacer daño de combate puede Desterrar hasta dos cartas de los
  Cementerios.
- Si controla dos o más Bandido (nombre impreso) elige en su lugar poner un
  Oro de un Cementerio como Oro sin habilidad en su Oro Pagado. La conversión
  usa `poner_en_juego` con `a: "oro"` y `zona: "oro_pagado"` (sin
  `entrada_como`). Condición con `filtro: {"tipo": "nombre_bandido_impreso"}`.

## Lote 38

### 2033 Palacio de la Real Audiencia
- Exhumar; ETB baraja hasta tres cartas oponentes en juego con suma de costes
  ≤ 3. Se añadió `suma_coste_max` a `barajar` (objetivo en juego) con elección
  y validador de conjunto.
- Cuando juegas un Aliado, hasta tres veces por turno: baraja hasta dos cartas
  de los Cementerios y roba una.
- Restricción «No puede ser Desterrada del Cementerio» (`objetivo: propia`,
  `zona: cementerio`, `prohibe: ser_desterrado`).

## Lote 39

### 2064 Juan José Carrera
- Indestructible, no Anulable y jugable al comienzo del Bloqueo.
- ETB y `ataque_declarado` con un solo atacante: un Aliado gana 3 por el
  turno y su daño de combate va al Destierro.

### 2065 Justo Estay
- Indestructible; ETB opcional pone un Oro de la Mano en el Oro Pagado.
- Al atacar con un solo Aliado: coste Barajar una carta de la Mano y busca un
  Aliado en el Castillo a la Mano. El disparador usa
  `pagar_coste_disparador` como primer paso.

## Lote 40

### 2091 Juan Mackenna
- Coste −1 si controlas Armas.
- Activada 1/turno con dos opciones: nombrar una carta no Oro y Barajar de la
  Mano rival una carta con ese nombre (`nombre_nombrado`), o nombrar y prohibir
  jugar cartas con ese nombre hasta el próximo turno propio
  (`prohibe_jugar_persistente`, ámbito ambos). Cada opción incluye su propio
  `nombrar`; la elección de modo precede al nombre.

## Lote 41

### 2070 El Mandinga
- Exhumar; activada 1/turno que busca una carta no Talismán en cada Castillo
  (propio y rival) y la manda al Cementerio de su dueño.
- Continua condicionada a controlar otro Aliado con Exhumar (`controlas_otro`
  + filtro `con_exhumar`): Aliados oponentes −1.

### 2106 Húsares de la Muerte
- Permite jugar Aliados propios al comienzo del Bloqueo
  (`permite_jugar`, ventana `bloqueo`).
- ETB busca un Aliado al Castillo a la Mano.
- Restricciones: Aliados propios no Anulados y Héroes no salen del juego en
  Guerra de Talismanes (`en_ventana: guerra`).

## Lote 42

### 2078 Corvo Campesino
- Exhumar; portador +3 y Furia.
- Activada 1/turno: busca un Aliado de coste ≤ 2 en el Castillo y lo juega sin
  pagar; el Aliado entra sin habilidad hasta el final del turno y puede atacar
  ese turno (`ataque al entrar`).
- Matiz de motor: `es_ataque_al_entrar` conserva el permiso temporal aunque la
  carta entre sin habilidad; el permiso no es una habilidad impresa.

## Lote 43

### 2081 Tesoro de la Marquesa
- Activada 1/turno: coste Destruir un Oro de la Reserva propia; busca un Oro en
  el Castillo, lo pone en la Reserva y baraja el Castillo.
- Disparador `carta_a_cementerio` (1/turno, opcional): destierra la carta que
  acaba de entrar en un Cementerio (`carta: "evento"`).

## Lote 44

### 2059 Kanillu
- Disparador `movida` con `cuando.propia`: al ser Barajado desde la Mano por
  un Aliado propio, busca su copia en el Castillo y la juega sin pagar.
- ETB: busca un Talism?n de coste 2 y Baraja una carta de la Mano.

### 2141 Tres Pascualas
- Mismo disparador, jug?ndola con `reduccion_coste` 1/min 0.
- ETB: convierte un Oro oponente en un Oro con la habilidad concedida
  `continuas` ?Tus Aliados pierden 1 de Fuerza?.

### Cambio de motor: `cuando.propia`
- El barrido de `movida` para terceros (#2140) hac?a que ?Cuando SEA Barajado?
  disparara tambi?n cuando se barajaba otra carta. El marcador `propia: true`
  restringe el disparador a la propia carta; 2099 Huenchula tambi?n se marc?.

## Lote 45

### 2057 Pincoy
- Disparador `movida` con `cuando.propia`: al ser Barajado desde la Mano por
  un Aliado propio, busca su copia en el Castillo y la juega PAGANDO su coste.
- ETB: Baraja una carta de coste 2 o menos, Baraja hasta tres de los
  Cementerios y Roba una carta.

### 2101 Laftrache
- Mismo disparador con `reduccion_coste` 1/min 0.
- ETB: Baraja todos los Aliados oponentes de Fuerza menor a Laftrache
  (`todas`, `controlador:"oponente"`).
- Continua: Aliados oponentes ?1.

### Cambio de motor
- Filtro `aliado_fuerza_menor_que_fuente`; `barajar` entrega `game` y
  `referencia_uid` de la fuente en el `Contexto` para comparar Fuerza
  efectiva.

## Lote 46

### 2096 Illapa
- ETB: hasta dos Aliados con coste total ? 2 pierden su habilidad y reciben
  los estados `no_ataque` y `no_bloquea` hasta la Fase Final del turno
  (`fin_de_turno`); se usan estados, no keywords, para que el veto de combate
  sobreviva a la p?rdida de habilidad.
- Activada: coste Barajarse; genera 1 Oro virtual restringido a Aliados o
  T?tem de coste impreso ? 3.

### 2162 Piedra de la Iglesia
- `comienzo_vigilia` con `turno:"ambos"`: mira 3 del tope de un Castillo
  (`de:"elegir"`), manda una al Cementerio y ordena el resto.
- Activada 1/turno: Destruir una carta propia para Robar una carta.

## Lote 47

### 2026 Recta Provincia
- ETB: Roba dos.
- Observador `buscar` con `jugador:"cualquiera"` (1/turno, opcional): el
  oponente Destierra 2 del tope de su Castillo y el controlador Baraja hasta
  dos cartas de los Cementerios.

### 2228 Makemake
- ETB: Baraja todas las cartas oponentes que no sean Oro y Roba dos.
- `comienzo_turno` con `turno:"ambos"` (interpretacion: ?al comienzo del
  turno? sin calificador alcanza a cada turno): modos Barajar o Desterrar una
  carta de la Mano; luego genera 1 Oro y Baraja hasta 3 de los Cementerios.

### 2102 Rosa Pincheira
- Ya estaba completa desde el lote 20; se refresco la entrada y se a?adieron
  pruebas propias para sus dos cl?usulas (ETB Pincheira y coste de Cementerio).

## Lote 48

### 2112 La Fiura
- Exhumar; activada 1/turno en tu turno: coste Barajar una carta de la Mano
  con `deja_referencia`; busca en un Castillo (propio o rival) una carta del
  mismo tipo y la manda al Destierro o Cementerio de su due?o (4 opciones).
- Si la carta buscada es El Trauco, Roba una carta (`carta_cumple`).

### 2115 Duelo a Siete Pasos
- Exhumar; Talism?n. ?Para jugar este Talism?n, Destruye una carta que
  controles? se modela como **primer paso de la resoluci?n** (mismo criterio
  que Jeremiel #1004): si el Talism?n se Anula, no se destruye nada.
- Ranuras: propia y rival con `coste_no_mayor_que:"propia"`; la rival pierde
  su habilidad y es destruida.

### Motor
- `_candidatas_ranura_talisman` excluye cartas con `def_id < 0` (Oro de
  prueba) para que `coste_no_mayor_que` no lance `KeyError`.

## Cierre de 2150 Yekamus

- Estado temporal `no_hace_dano`: lo consulta `botar` al inicio; si la FUENTE
  del dano directo lo tiene, no Bota nada y registra `dano_directo_impedido`.
  Se suma a `no puede bloquear` y a `modificar_dano_combate: anula`.
- Al reanudar un programa suspendido por una eleccion de objetivos se conserva
  `fuente`/`carta_fuente`; se marca `_reanudado` para no reiniciar los nombres
  nombrados (evita romper 2091 Juan Mackenna).
- 2150 pasa a completa; quedan parciales 2119 y 2205.

## Lote 49

### 2240 Depredar
- No puede ser Anulado mediante `resolucion_talisman.inmunidades: ["anular"]`.
- Coste: -1 por cada Aliado en juego (`CONTADORES_COSTE.aliados_en_juego`),
  mínimo 0.
- Resoluci?n: hasta 3 Aliados con coste total ? 3 pierden su habilidad, fijan
  Fuerza 0 y reciben el estado `no_sale`. Interpretación conservadora de ?no
  pueden ser Destruidos este turno?: el motor no tiene un estado espec?fico de
  indestructibilidad temporal que sobreviva al silencio.

## Lote 50

### 2200 Ca??n Naval
- Continua del portador: +2 de Fuerza e Imbloqueable.
- Activada 1/turno y disparo de salida: el oponente Bota 5 y el controlador
  Destierra hasta 3 de un Cementerio; la elecci?n propio/rival se modela con
  opciones (activada) y modos (salida).
- Fase Final (propia, opcional, `oro_agrupable`): coste Botar 2 del Castillo y
  `agrupar` un Oro.

## Lote 51

### 2072 ?nimas de Cucao
- Disparador `movida` con `causante:"propio"` y `propia`: al ser Barajado de la
  Mano por una carta propia, busca su copia en el Castillo y la juega con
  `reduccion_coste` 1/min 0.
- Resoluci?n: `nombrar_tipo` con `sin_habilidad` y `prohibe_botar` hasta el
  pr?ximo turno propio; tipos disponibles: Aliado, T?tem, Arma, Talism?n y Oro.

### Motor
- `GameState.tipos_sin_habilidad`: las cartas en juego del tipo nombrado se
  a?aden al c?lculo de silencio (`continuas`), con caducidad por turno.
- `GameState.prohibiciones_botar`: `botar` la consulta y no Bota para el
  jugador afectado; se purga al avanzar el turno.

## Lote 52

### 2021 Pachamama
- Activada 1/turno: convierte una carta oponente de coste ?3 en T?tem sin
  habilidad y gana su control (`convertir` con `control_si_hasta: 1`).
- Activada 1/turno en tu turno: `mirar` hasta N cartas del tope, con
  N = T?tems en juego (`conteo` de ambos, filtro `totem`), ordenarlas y Roba 2.

## Lote 53

### 2087 Alicanto
- ETB: destruye un Aliado oponente de Fuerza ? 5 (la impresa de Alicanto;
  filtro `aliado_fuerza_5_o_menos`), descarta hasta tener 5 cartas y, si tiene
  menos Mano que el rival, gana Furia e Indesterrable permanentemente.
- Motor: `descartar` admite `hasta_tener`; nueva condici?n
  `mano_menos_que_rival`; filtro `aliado_fuerza_5_o_menos`.

## Lote 54

### 2207 Primer Escudo
- Activada desde Mano o Cementerio: si no entr? ning?n Oro propio este turno
  (`historial` de entradas), se pone a la Reserva con `poner_en_reserva`.
- Respuesta `anular` a Talism?n: coste 1 Oro; convierte la fuente en Oro sin
  habilidad, muestra 2 Aliados de la Mano y Anula.
- Motor: `poner_en_reserva` acepta `cementerio` y `mano_o_cementerio`.

## Lote 55

### 2126 Tesoro del Santiaguillo
- ETB: busca un Aliado en un Castillo (propio o rival) y lo manda al
  Cementerio de su due?o.
- Al ser Destruido (opcional): `poner_en_juego` desde Cementerio con
  `conversion` a Aliado de Fuerza 1 y habilidad concedida ?Furia. Cuando ataca,
  busca una carta en un Castillo y Desti?rrala? (dos modos de Castillo).
- Sin cambios de motor: se corrigi? el formato de los modos (`pasos`) y se
  envolvi? la conversión en `op: secuencia` para no filtrar `clave/cuando` al
  verbo.

## Lote 56

### 2111 Chon Ch?n
- ETB opcional: Roba 3, Descarta 2 y Destierra 3 del tope de un Castillo
  (propio o rival) mediante dos modos.
- Restricciones propias: no puede ser Anulado ni cancelado si busc? en el
  Castillo rival este turno o en su turno anterior.
- Motor: `GameState.busquedas_historial` (con turno) y condici?n
  `busco_en_castillo_rival_reciente`.

## Lote 57

### 2142 Pablo Pincheira
- ETB: Roba 1.
- Activada desde la Mano: coste Desterrarlo; dos opciones: jugar un Aliado
  Pincheira de la Mano pagando su coste con `no_anulable` y `no_cancelable`, o
  jugar un Aliado que no sea Pincheira sin esas inmunidades.
- Motor: `jugar` admite `no_cancelable` (fija inmunidad `cancelar`); filtros
  `aliado_pincheira` y `aliado_no_pincheira`.

## Lote 58

### 2088 Dinosaurio Carnotaurus
- Coste: +1 por carta en la Mano propia; -1 por carta en la Mano rival y -1
  por Dinosaurio en juego (por nombre), mínimo 1.
- ETB y salida opcionales: Roba 2 y Descarta 1.
- Motor: contadores `cartas_en_mano` (incluye la propia) y
  `cartas_en_mano_rival`; `aliados_en_juego` acepta `filtro`; filtro
  `nombre_dinosaurio` (por nombre, no por raza).

## Lote 59

### 2190 Toma del Morro
- Exhumar; no puede ser Anulado (`inmunidades: anular`).
- Resoluci?n con `elige: 1` y dos modos: Destierra una carta oponente que no
  sea Oro y busca en tu Castillo una carta de coste ? al desterrado; la juega
  con -1 Oro (m?n. 0) o la pone en la Mano, seg?n el modo.
- Motor: `buscar` acepta `coste_no_mayor_que` con `{"clave": paso}` y lee el
  coste de la última carta movida por el registro; se a?adi? `carta_fuente`
  al contexto para resolver la clave en Talismanes.

## Lote 60

### 2214 C?nuku
- Indestructible; activada 1/turno con dos opciones: Desterrar una carta de
  coste ?3 (de cualquier jugador) o una carta al azar de la Mano rival.
- Despu?s, `repartir` Baraja y/o Destierra hasta tantas cartas de los
  Cementerios como el COSTE de la carta desterrada (`resultado_paso` medida
  `coste`) y Roba 1.
- Sin cambios de motor.

## Lote 61

### 2220 Flechas Xoon
- Exhumar; portador +2 de Fuerza e Indesterrable.
- ETB y salida opcionales: Desterrar una carta de coste ?2.
- Respuesta `anular` a Talism?n o T?tem de coste ?2: coste Subir una carta
  que controlas a la Mano de su due?o. La prueba elige la activaci?n cuyo
  coste pre-selecciona la carta correcta (el motor ofrece una por candidata).

## Lote 62

### 2121 Casa Colorada
- ETB opcional: Barajar o Desterrar una carta de coste ?2 (modos).
- En tu Vigilia (activada con `momentos: ["vigilia_propia"]`) o al comienzo
  de la Fase Final oponente (trigger `fase_final`, `turno:"oponente"`):
  Desterrar o Barajar hasta 3 cartas de los Cementerios y Robar 1.
- Sin cambios de motor.

## Lote 63

### 2236 Cristo de Mayo
- No puede perder su habilidad (restricci?n propia).
- 1/turno: coste Descartar un Oro o Talism?n; busca un Aliado o T?tem de
  coste 2 y lo pone en la Mano.
- Paga este Oro y se convierte en Oro sin habilidad; Baraja una carta que no
  sea Oro y, si su coste era ?4 (`resultado_paso`, medida coste), Descarta 1.
- Motor: filtro `oro_o_talisman`.

## Lote 64

### 2093 Culebr?n y 2133 Cuchivilu
- Ambos reducen coste por Oro controlado (m?n. 2 y 1).
- ETB opcional: `pagar_hasta` 3 Oros; por cada Oro pagado, 2093 hace que el
  oponente Descarte al azar y 2133 Destruye una carta oponente de coste ?2.
- Motor: verbo `pagar_hasta` (elecci?n 0..N Oros de la Reserva al Oro Pagado);
  las cantidades se leen con `resultado_paso` (cartas movidas Reserva?Pagado).

## Lote 65

### 2234 Hiva
- Indesterrable; 1/turno Destruye un Aliado (de cualquier jugador).
- Continua `silencia` sobre los dem?s T?tems si controla Aliados de coste ?1.
- Aura `prohibe_oros_sin_aliados`: si un jugador no controla Aliados, sus Oros
  no disparan habilidades (`puede_disparar_habilidades`).
- Motor: nuevo flag de Aura y gancho en `puede_disparar_habilidades`.

## Lote 66

### 2127 Dinosaurio Chilesaurus
- Coste: -1 por cada punto de Fuerza total de los Aliados que controlas,
  mínimo 1 (contador `fuerza_total_aliados`).
- No puede portar Armas (restricci?n propia).
- No puedes declarar ataque con Aliados que no sean Dinosaurio (restricci?n
  `atacar` de alcance controlador con filtro `aliado_no_dinosaurio`).

## Lote 67

### 2224 Manu Tara
- Si est? en la Reserva y controla Aliados de coste ?1, los dem?s Oros en
  juego pierden su habilidad (continuas `silencia` con `zona: reserva_oro`).
- `carta_a_cementerio` con `cuando.dueno: propio`, 1/turno, opcional: Baraja
  esa carta en el Castillo.
- No puede ser agrupado por efectos (restricci?n `agrupar`).
- Motor: gating de continuas por zona de la fuente; `dueno` en el evento
  `carta_a_cementerio`; `agrupar` consulta restricciones `agrupar`.

## Lote 68

### 2194 Salitre
- ETB: Roba 2 y Baraja 1 de la Mano.
- Oros en juego Indesterrables (restricci?n `ser_desterrado` sobre `oro`).
- Permiso global `permite_oro_cementerio`: los Oros propios del Cementerio
  pueden ponerse en juego como si estuvieran en la Mano.
- Evento `carta_a_cementerio` con `tipos: ["oro"]` y `causa: "destruida"`:
  Baraja el Oro destruido en el Castillo de su due?o.
- Motor: flag de Aura `permite_oro_cementerio` y filtros adicionales en
  `carta_a_cementerio`.

## Lote 69

### 2230 Ava Rei P?a
- No puede ser Barajado (restricci?n propia).
- ETB: muestra toda la Mano.
- Observador `robo` con `cuando.jugador:"rival"`, opcional: Roba la misma
  cantidad (`cantidad_evento`), sin l?mite por turno.
- Motor: evento global `robo` despachado desde el verbo `robar`;
  `cantidad_evento` lee el n?mero de cartas robadas.

## Lote 70

### 2071 Peripill?n
- ETB: convierte un Oro o una carta oponente de coste ?2 en una carta del
  mismo tipo sin habilidad y Roba 1.
- Al salir (opcional): vuelve a entrar desde el Cementerio convertido en
  Aliado Sombra sin habilidad (conserva Fuerza).
- Sin cambios de motor.

## Lote 71

### 2184 Plaza de Armas - SP
- No puede ser Anulado ni su habilidad cancelada.
- No puedes controlar mas copias (`unica_en_juego`: se veta jugar otra copia
  mientras controles una).
- ETB: nombra un tipo que no sea Oro ni Aliado (Totem, Arma o Talisman).
  Ese tipo cuesta 1 Oro adicional mientras la fuente siga en juego.
- Tus Aliados ganan 1 de Fuerza.
- Motor: `nombrar_tipo` admite `duracion: mientras_en_juego` y `recargo_oro`;
  el recargo se consulta por tipo y caduca al salir la fuente.

### 2023 Mariano Osorio
- ETB: muestra dos cartas del tope del Castillo y las pone en la Mano.
- Si entre las mostradas hay un Aliado o Arma, convierte un Oro en Oro sin
  habilidad.
- Activada en Vigilia o Fase Final: destierra hasta tres cartas del Cementerio
  rival.

### Correccion
- Los `tipos` de 2072 Animas de Cucao estaban corruptos ("T?tem"); se
  restauraron y `nombrar_tipo` ahora rechaza tipos desconocidos.

## Lote 72

### 2046 Tue Tue
- Furia impresa.
- Activada en tu Vigilia, 1/turno: cada jugador Destruye uno de sus Aliados,
  eligiendo cada uno entre los suyos.
- Activada desde el Cementerio: Destierra esta carta para buscar un Tue Tue
  en tu Castillo y ponerlo en tu Mano.
- Motor: `destruir` admite `a: cada_jugador` con eleccion por sujeto y
  continuacion secuencial.

### 2043 Aun tenemos patria!
- Talisman jugable tambien en tu Fase Final: el oponente Bota 3 y tu Robas 2.
- Al comienzo de tu turno, si esta en tu Cementerio, el segundo Aliado que
  juegues ese turno no puede ser Anulado.
- Motor: `proteger_jugada` (estado `jugadas_no_anulables`) y
  `primera_jugada` con `indice` para la N-esima jugada del turno.

## Lote 73

### 2017 Padre de la Patria
- Activada 1/turno: genera un Oro para jugar Armas o Aliados Caballero.
- ETB opcional: sube un Arma propia a la mano de su dueno y juega un Arma de
  coste igual o menor desde la mano sin pagar su coste.
- Motor: `jugar` admite `coste_no_mayor_que` (entero o registro de pasos).

### 2028 Batalla de Rancagua
- Si es Anulado, genera un Oro para jugar Aliados.
- Al jugarlo se destierra; roba dos y destierra hasta un Aliado de coste 3 o
  menos o un Totem.
- Una carta propia gana la habilidad de barajar y/o desterrar hasta tres
  cartas de los Cementerios una vez por turno.
- Motor: filtro `aliado_coste_3_o_menos_o_totem`.

## Lote 74

### 2031 Pistolas de Duelo
- Exhumar impresa; el portador gana 2 de Fuerza e Imbloqueable.
- Activada 1/turno con dos opciones segun el coste del portador:
  - coste <=2: descartar una carta para que dispare su ETB (`usar_etb`).
  - coste >=3: robar dos cartas.

### 2011 Tempilcahue
- Al jugarlo se destierra; elige un modo:
  - buscar una carta del Castillo a la Mano, robar una y no poder jugar mas
    cartas este turno (`regla_global_batalla` con duracion fin_turno).
  - pagar dos Oros para barajar cartas de los Cementerios cuyos costes sumen
    hasta 4 y robar dos.
- Sin cambios de motor.

## Lote 75

### 2014 / 2180 Escarapela Nacional (dos impresiones)
- Al comienzo de la Vigilia oponente, si no controlas mas Oros que el rival,
  puedes ponerla en juego desde la Mano (`poner_en_juego`) y no puedes poner
  Oros en juego en tu proximo turno (`prohibir_poner_oro`).
- ETB: robar dos cartas o buscar un Aliado u Oro en el Castillo.

### 2151 Viuda de Negro
- Reduce su coste en 1 si buscaste en el Castillo rival exactamente en tu
  turno anterior (condicion nueva).
- ETB opcional: juega un Aliado de coste 2 o menos desde Mano o Cementerio
  reduciendo su coste en 1, minimo 0.

## Lote 76

### 2002 / 2168 Bernardo O'Higgins
- Furia e Imbloqueable impresas.
- 1/turno: Barajar un Arma o Aliado Caballero de la Mano o que controles para
  cancelar una habilidad o Desterrar una carta de coste 3 o menos (dos modos).
- No se pueden Barajar Aliados con Arma (restriccion `ser_barajado` con
  `filtro: {portando_arma: true}`).
- Los Talisman y Totem cuestan un Oro adicional.

### 2080 / 2179 Plaza de Armas
- No puede ser Anulado.
- 1/turno: muestra hasta un Arma del tope, la pone en la Mano y genera un Oro
  para Armas de coste 2 o mas.
- Si controlas Aliados de coste 1 o mas, jugar Talismanes en Vigilia cuesta un
  Oro adicional (recargo por fase).

### Motor
- Nuevo recargo continuo `recargo_jugar` (tipo, fases, alcance) consultado en
  `coste_adicional_total`.
- Filtro `arma_o_aliado_caballero`.

## Lote 78

### 2004 / 2170 Ngenechén
- Indestructible impresa.
- ETB: destierra cartas oponentes con coste total <= 6.
- Al comienzo del turno oponente: genera un Oro por el turno y Roba dos.
- 1/turno: Baraja una carta de tu Mano para prevenir un efecto (respuesta).

### 2094 Basilisco Chilote
- Desde la Mano: paga 1 Oro y pon un Aliado de coste >=3 de tu Mano en el
  tope de tu Castillo; se convierte en Oro sin habilidad en tu Oro Pagado.
- 1/turno: Baraja hasta dos cartas de tu Cementerio.

### Motor
- El coste `poner_en_castillo` admite la Mano como origen (con
  `permitir_mano` en el normalizador y las validaciones).
- Mocha Dick (2001/2167) queda parcial: una eleccion anidada pierde el
  contexto de fuente y el registro de pasos no se encuentra al reanudar.

## Mocha Dick: intento revertido

- 2001/2167 siguen parciales. La activada que mide la Fuerza del Aliado
  destruido/descartado no encuentra el registro de pasos al reanudar una
  eleccion anidada.
- Se probo conservar `contexto_paso_pendiente` (fuente) en
  `_encadenar_restante` y `elegir_entre`. Rompio `dracula_lote_38`,
  `poner_en_juego_disparadores` y `dracula_lote_130`; se revirtio.
- Queda pendiente disenar una conservacion de contexto acotada al registro de
  pasos, sin alterar los contextos anidados generales.

## Lote 79

### 2044 Gran Escape
- Al jugarlo se destierra.
- Un Aliado de coste >=1 que controlas gana permanentemente Imbloqueable, la
  habilidad de Destruir una carta de coste <=2 una vez por turno y que su dano
  de combate va al Destierro (`convertir` con `habilidad`).

### 2077 Macuñ
- Si controlas Aliados Caballero, Guerrero o Heroe, gana Exhumar en tu
  Cementerio (concesion de keyword al comienzo de tu Vigilia desde el
  Cementerio).
- El portador gana 2 de Fuerza y no puede ser convertido.
- 1/turno: Barajar o Desterrar una carta de un Cementerio.

### Motor
- Filtro `caballero_guerrero_o_heroe`.

## Lote 80

### 2041 Rey del Disfraz
- Jugable al comienzo de la Fase Final.
- Si el oponente jugo un Aliado sin pagar su coste o de coste 0 este turno,
  se juega sin pagar su coste (`coste_propio` condicionado).
- Al resolver: destierra una carta de coste >=3 o destruye todas las de
  coste 0.

### Motor
- Nuevo hecho de historial `jugada_sin_coste` (se registra al jugar sin
  pagar el coste), para condiciones como la de #2041.
- #2108 Agueda queda parcial: una ranura de objetivo no puede mezclar Mano
  (privada) y mesa; con dos opciones el motor solo ofrece la primera legal.

## Lote 81

### 2244 Tyet
- ETB: busca un Arma o un Oro en tu Castillo y lo pone en tu Mano.
- Paga este Oro para que un Oro de tu Reserva pierda su habilidad este turno
  y se mueva a tu Oro Pagado.
- 1/turno: pone esta carta y otra de tu Mano en el fondo de tu Castillo y
  Roba dos cartas.

### Motor
- Filtro `oro_o_arma`.
- `poner_en_oro_pagado` admite referencias de objetivo en activadas
  (`_VERBOS_REF_HABILIDAD`) y el propio verbo selecciona el Oro movido.
- La concesion de `perder_habilidad` sobre la carta movida se resuelve por
  `registro_pasos`.

## Lote 82

### 2108 Águeda Monasterio
- 1/turno: Desterrar una carta de tu Mano o que controles como coste, para
  Desterrar una carta de coste <=3.
- Cuando es puesta en tu Destierro por la habilidad de un Aliado: Barajar y/o
  Desterrar hasta tres cartas de los Cementerios.

### Motor
- El coste `desterrar` admite `o_en_juego` (Mano o mesa). Las candidatas se
  re?nen de la Mano y las cinco zonas en juego del pagador; el pago mueve al
  Destierro desde su zona real.
- `tests/test_prevenir_8c3.py` se actualiza: el caso invalido equivalente pasa
  a `destruir` con `o_en_juego`, porque `desterrar` ya es valido.

## Lote 83

### 2191 Héroes de la Concepción
- Exhumar impresa.
- Al jugarlo elige:
  - redirigir un efecto oponente a una carta que controles y Robar una
    (modo con `respuesta: redirigir`, solo en ventana de respuesta);
  - Barajar una carta de coste <=3 (modo normal).
- Sin cambios de motor.

## Lote 84

### 2001 / 2167 Mocha Dick
- Exhumar impresa.
- 1/turno: hasta dos Aliados del Cementerio entran sin habilidad.
- 1/turno: Destruye o Descarta un Aliado; un jugador elegido (propio/rival)
  Bota cartas igual a su Fuerza y tu Robas tres.

### Motor
- Nueva formula `fuerza_carta_movida`: lee la Fuerza de la carta del PRIMER
  movimiento de un registro de pasos por clave, sin depender del contexto de
  fuente que puede perderse al reanudar una eleccion anidada.
- #2232 Tapati queda parcial: el reparto ?por cada carta Desterrada, hasta dos
  de los Cementerios? exige cantidad dinamica por iteracion y el constructor de
  Talisman exige ranuras fijas con presupuesto.

## Lote 85

### 2006 / 2172 Antonio Pincheira
- Furia impresa.
- Al entrar o atacar: el oponente Bota seis cartas y puedes poner hasta un
  Oro de su Cementerio en tu Reserva.
- 1/turno: Roba dos.
- Fase Final: agrupa hasta dos Aliados.
- Los Talismanes cuestan un Oro adicional.

### Motor
- `poner_en_reserva` admite `desde: "cementerio_rival"`: candidatas del
  Cementerio rival y movimiento a la Reserva del controlador del efecto.

## Lote 86

### 2003 / 2169 Trentren Vilu
- No puede ser jugado sin pagar su coste.
- ETB opcional: Baraja las demas cartas en juego que no sean Oro (excluye la
  fuente).
- 1/turno: paga un Oro y Bota cuatro cartas para jugar un Aliado de coste <=4
  de Mano o Cementerio sin pagar su coste.

### Motor
- Entrada `no_jugable_sin_pagar`: la carta no se ofrece ni se juega por vias
  sin coste.
- `barajar` admite `excluir_fuente` tambien en el camino `objetivo: en_juego`.
- Filtro `aliado_coste_4_o_menos`.
- `test_lote_libertadores_08` procesa la declaracion de entrada al jugar 2003.

## Lote 87

### 2022 Pincoya
- Jugable al comienzo de cualquier Fase.
- 1/turno: Baraja un Aliado o Talisman de tu Mano para Anular un Totem o
  Talisman de coste <=3 (modo de respuesta) o Robar dos cartas (modo normal).
- Los Aliados oponentes pierden 2 de Fuerza y Furia.

### Motor
- Filtros `aliado_o_talisman` y `totem_o_talisman_coste_3_o_menos`.

## Lote 88

### 2007 / 2173 Manuel Rodriguez
- Furia impresa.
- Hace doble dano de combate al Destierro.
- Cuando atacas con un solo Aliado: Roba una carta y el oponente paga un Oro
  adicional para afectar a tus Aliados hasta tu proximo turno.
- Al comienzo de tu turno, elige: Oro solo para Aliados o Barajar una carta de
  coste <=3 en juego.

### Motor
- Sin cambios de nucleo; usa `recargo_afectar`, `generar_oro` con restriccion y
  `barajar` con `objetivo: en_juego`.

## Lote 89

### 2206 Patria Vieja
- Oro Inicial impreso.
- En tu Vigilia, si no has puesto Oros en juego este turno: mira las seis
  primeras cartas del Castillo y pon un Oro de ahi en tu Reserva.
- Esa habilidad no puede ser cancelada.
- Tus Aliados de coste 1 o mas ganan 1 de Fuerza y no son Destruidos cuando
  bloquean.

### Motor
- Aura `no_destruido_al_bloquear`: el bloqueador no entra en `plan_destruir`;
  el atacante conserva su dano y su propia destruccion.
- `Game._plan_dano_combate` consulta `continuas.no_destruido_al_bloquear` en
  los empates y cuando el atacante supera al bloqueador.

## Lote 90

### 2205 Cruz de Borgona
- ETB: busca en tu Castillo un Aliado de Fuerza 2 o menos y lo pone en tu Mano.
- Para Barajar cartas que controles, tu oponente debe Barajar una carta de su
  Mano.

### Motor
- Restriccion `ser_barajado` con `escape` de Barajar desde Mano y
  `fuentes_bloqueadas: oponente`.
- `_barajar_una` recibe el pagador y cobra el peaje antes de mover la carta;
  sin cartas en Mano la carta no se Baraja. El dueno puede Barajar sus propias
  cartas sin peaje.

## Lote 91

### 2144 Bandido Salas
- ETB opcional con dos modos:
  - busca un Aliado en tu Castillo y lo pone en tu Mano;
  - intercambia el control de un Oro propio por uno oponente y mueve ambos al
    Oro Pagado.
- Si controlas dos o mas Bandido, tus Bandido ganan 1 de Fuerza.

### Motor
- `intercambiar_control` admite `otra` como referencia del Paso A y el flag
  `a_oro_pagado`, que mueve ambos Oros al Oro Pagado de su nuevo controlador.
- `_inmunidad_ante_verbo` resuelve tambien la referencia `otra`.
- El umbral de declaracion considera `intercambiar_control` un efecto real.
- Filtro de aura/condicion `nombre_bandido_impreso` (los nombres de la edicion
  168 no estan en el arquetipo historico).

## Lote 92

### 2092 Ambrosio O'Higgins
- Imbloqueable impreso; se puede jugar al comienzo de la Vigilia.
- 1/turno: busca un Arma en tu Castillo y la pone en tu Mano.
- Al comienzo del Ataque, puedes Desterrarlo de tu Mano o Cementerio para que
  un Aliado no pueda ser declarado atacante este turno.

### Motor
- Ventana `ataque_inicio` (`TP.INICIO_ATAQUE`) y apertura de ventanas cuando
  la unica oferta es una habilidad activada.
- Verbo `prohibir_atacar` y estado `prohibiciones_atacar`, consultado en
  `continuas.puede_atacar_con` y por tanto en `atacantes_posibles`.
- `prohibir_atacar` se anade a `VERBOS_CON_REF_OBJETIVO` y al umbral de efecto.

## Lote 93

### 2247 Dracula
- ETB: roba dos cartas.
- Respuesta: convertirse en Oro sin habilidad para prevenir que una habilidad
  sea cancelada o que un Aliado de coste 1 sea Anulado.
- Desde Mano o Cementerio: se Destierra para cancelar el ataque de hasta dos
  Aliados.
- Sus habilidades no pueden ser canceladas.

### Motor
- Sin cambios de nucleo: usa `convertir`, `prevenir`, `cancelar_ataque` y la
  restriccion `habilidades_de_si_misma` con `prohibe: ser_cancelado`.

## Lote 94

### 2119 Brown Bess
- El portador gana 2 de Fuerza.
- Al jugar un Arma (incluida la propia) o cuando un Arma cambia de portador,
  puedes hacer que un Aliado que controles gane 1 de Fuerza permanentemente.
- Sin limite por turno.

### Motor
- Nuevo evento global `cambio_portador`, despachado desde
  `efectos.cambiar_portador` a las cartas en juego.
- El disparo por la propia entrada usa el observador `entrada` con
  `origen: Mano` y `filtro: arma`, en lugar del evento `jugada` (que no oye a
  la propia carta).

## Lote 95

### 2232 Tapati (cierre de parcial)
- Si es Anulado: agrupa un Oro y busca una carta del Castillo para la Mano.
- Destierra todas las cartas en juego que no sean Oro.
- Por cada carta Desterrada, Baraja y/o Destierra hasta dos cartas de los
  Cementerios.

### Motor
- `repartir` admite `n` como formula dinamica (`resultado_paso` con
  `multiplicador`) y verbos sin referencias de ranura.
- Se sustituye el bucle `por_cada` por un unico reparto con presupuesto
  `2 x Desterradas`, equivalente porque las cartas salen del mismo conjunto
  (los dos Cementerios) y no hay emparejamiento por carta.

## Lote 96

### 2185 Escudo Nacional
- Se pueden tener mas de tres copias en el Castillo.
- ETB: busca una copia de esta carta en el Castillo y la pone en la Mano.
- En tu Vigilia: paga tres Escudo Nacional para jugar un Aliado de tu Mano
  sin pagar su coste.

### Motor
- El coste `pagar` admite `n` Oros fisicos de la Reserva con `filtro` y
  `seleccion` (antes solo la propia fuente, n=1).
- `pagar` entra en `ACCIONES_COSTE`, `candidatas_de_coste` y
  `validar_pago_accion`; los Oros usados pasan al Oro Pagado.
- Filtro `copia_de_escudo_nacional`.

## Lote 97

### 2202 Humberstone
- Si el oponente uso mas de una habilidad o jugo mas de un Talisman este
  turno, no puede ser Anulado ni cancelado este turno.
- Una vez en tu turno: juega un Aliado desde tu Mano o Cementerio reduciendo
  su coste en un Oro, hasta un minimo de 1.

### Motor
- Condicion `activaciones_rival_mas_de`, que lee
  `Game.activaciones_de_jugador(rival)`.
- La inmunidad condicional usa `alguna` con `historial` de Talismanes rivales.

## Lote 98

### 2060 Santos Pincheira
- Furia impresa.
- Si es Anulado o su habilidad es cancelada, tus Aliados ganan 2 de Fuerza
  permanentemente.
- Una vez por turno: Destierra una carta del Cementerio oponente y tus Aliados
  ganan Fuerza igual a su coste por el turno.

### Motor
- Nuevo evento `habilidad_cancelada`, despachado al completar una cancelacion
  efectiva y observado por la propia carta cuya habilidad fue cancelada.
- `al_ser_anulado` ya existente cubre la otra mitad de la clausula.

## Lote 99

### 2025 Camilo Henriquez
- ETB: Destierra hasta una carta de coste 2 o menos y mira las cuatro
  primeras del Castillo; dos al Destierro y el resto a la Mano.
- Las cartas de coste 0 pierden su habilidad y cuestan un Oro adicional.

### Motor
- `recargo_jugar` admite `filtro` (aqui `{coste_max: 0}`).
- La continua usa `ambito: cartas_todas`, `zonas: todas`, `silencia` y el
  recargo filtrado.

## Lote 101

### 2055 Antu
- Al entrar o salir: elige Aliado o Totem; muestra las cinco primeras del
  Castillo y pone las del tipo elegido en la Mano.
- Puede Desterrarse del Cementerio para subir un Aliado a la Mano.

### Motor
- `buscar` admite `todas` para mover todas las candidatas del tope.

## Lote 102

### 2197 Arturo Prat
- 1/turno: intercambia una carta propia por una oponente de coste hasta +1.
- 3/turno: al entrar un Aliado propio, Baraja hasta dos de un Cementerio y Roba 1.

### Motor
- `coste_no_mayor_que` admite `{clave, extra}` para comparar con margen.

## Lote 106

### 2029 Cancha Rayada
- Mientras se resuelve no se pueden jugar Talismanes ni activar habilidades.
- Busca dos Armas en el Castillo y/o Cementerio cuyos costes sumen hasta 3 y
  las juega sin pagar su coste.
- Tus Aliados no pueden salir del juego hasta tu proximo turno.

### Motor
- `buscar` admite los origenes combinados `castillo_y_cementerio_propio` y
  `castillo_y_cementerio_rival`, que tratan Castillo + Cementerio como una
  unica coleccion de busqueda.
- Al jugar una carta buscada desde un origen combinado se autoriza la zona
  REAL de cada carta (`carta.zona`), no la zona generica del origen.
- Con `suma_coste_max`, si la suma solo permite menos cartas que `n`, el
  minimo exigible se ajusta al maximo legal (antes quedaba `min > max` y la
  busqueda era ilegal).
- `regla_global_batalla` admite `duracion:"fin_resolucion"` (vigente mientras
  exista un marco en curso de la fuente) y `tipo` para acotar la prohibicion
  de jugar a un tipo de carta; la comparacion de tipos ignora acentos.
- `prohibicion_global` reconoce el `uid` de `MarcoJugada` como fuente del
  marco en curso.

## Lote 107

### 2020 Caicai Vilu
- No puedes controlar mas copias de esta carta.
- Para jugar Talismanes los jugadores deben Barajar una carta de su Mano.
- Puedes Botar cuatro cartas y pagar un Oro para jugarlo de tu Cementerio sin
  pagar su coste.
- Cuando sea Destruido, sube a tu Mano.

### Motor
- Sin cambios de nucleo. El peaje global se declara con
  `prohibe:"jugar_mismo_tipo"`, `n:0`, `filtro:{"tipo":"talisman"}` y
  `escape:{accion:"barajar", desde:"mano", n:1}`; el coste usa
  `{"tipo":"accion","accion":"botar","n":4,"oro":1}` y el verbo `jugar`
  con `carta:"fuente"` y `sin_coste:true`.

## Lote 108

### 2219 Tierra del Fuego
- Al jugarlo elige efectos y Destierra este Talisman.
- Cada jugador Baraja un Aliado de coste 1 o menos que controle.
- Paga un Oro para Desterrar un Arma o Totem.
- Paga un Oro para Robar tres cartas.

### Motor
- Sin cambios de nucleo. Se usan `resolucion_talisman` con
  `destino_final:"destierro"`, `elige:{min:1,max:3}` y tres modos; el
  modo de barajar hace dos pasos, uno por jugador, con
  `controlador:"propio"` y `"oponente"`.
- Interpretacion registrada: «elige cualquier cantidad» se ofrece como
  1..3 efectos porque el motor exige al menos un modo; elegir cero no
  produce ningun efecto adicional.

## Lote 109

### 2047 El Cuero
- Puedes Descartar o Destruir una de tus cartas para reducir su coste en dos
  Oros.
- En tu Vigilia, una vez por turno, haces que un jugador Bote cartas igual a
  la Fuerza de un Aliado que controles.
- Tus demas Aliados son Imbloqueable.

### Motor
- `reduccion_por_descarte` admite `por_carta` (aqui 2): una carta descartada
  descuenta dos Oros.
- `reduccion_por_destruir` admite `n` como tope de cartas (aqui 1), para que
  «una de tus cartas» no permita destruir varias.
- Si una carta declara las dos vias, el descarte se puede declinar (0 cartas)
  para dejar paso a Destruir; no se acumulan.
- El Bote usa `fuerza_carta` sobre una ranura de Aliado y dos opciones de
  activacion (propio/rival).

## Lote 110

### 2235 Tukuturi
- Al entrar, los demas Oros pierden su habilidad hasta tu proximo turno.
- Cuando el oponente ponga cartas en su Mano por el efecto de un Oro,
  puedes convertir este Oro en un Oro sin habilidad para que los Oros
  pierdan su habilidad por el turno y Robar dos cartas.

### Motor
- El evento `robo` incorpora `fuente_tipo` en el hecho; `cuando` admite
  `fuente_tipo` y `efectos.robar` pasa la fuente causal.
- Filtro `oro_no_tukuturi` para que el ETB silencie a los DEMAS Oros sin
  apagar la propia carta.

## Lote 111

### 2100 Ño Carmelito
- Hasta dos veces por turno, cuando un Aliado sea Barajado de tu Mano por
  la habilidad de un Aliado o juegues un Talisman, el oponente Bota dos
  cartas y tu Robas una.
- Los Aliados oponentes pierden 1 de Fuerza.

### Motor
- `_item_movida` crea el item de `movida` tambien cuando la carta movida
  no tiene disparada propia pero SI hay observadores de la movida de otra
  carta; antes el observador no llegaba a capturarse.
- Los dos disparadores comparten `clave` y `veces_por_turno: 2`, de modo
  que el contador de la copia limita el total a dos usos por turno.

## Lote 112

### 2192 Arturo Prat
- Furia impresa.
- Cuando ataque solo, duplica su Fuerza por el turno y es Destruido en la
  Fase Final.
- Cuando este u otro Aliado que controles salga del juego o haga dano, una
  vez por turno, puedes Barajar una carta de coste 3 o menos.

### Motor
- Condicion `ataca_solo`: la fuente es el unico Aliado atacante.
- `duplicar_fuerza` y `duplicar_o_triplicar_carrera` aceptan `"fuente"` y
  referencias, no solo UID entero.
- `destruir` acepta `carta:"fuente"` y referencias; el destino propio se
  declara con `a:"todos"`/`"propio"`.
- `salida_aliado` y `dano_aliado` comparten clave y limite de una vez por
  turno.

## Lote 113

### 2238 Ryujin el Atormentador
- Exhumar y Furia impresas.
- Al jugarlo, puedes Botar cuatro cartas para reducirlo un Oro.
- Cuando ataca, puedes Desterrar hasta dos cartas cuyos costes sumen 3 o
  menos.
- Una vez por turno, puedes Barajar hasta tres cartas de tu Cementerio y
  Robar dos cartas.

### Motor
- `reduccion_por_botar` admite `por_oro`: cuantas cartas hay que Botar por
  cada Oro de reduccion. En Ryujin, `por_oro: 4`.
- La eleccion sigue expresandose en Oros de descuento; el pago Bota
  `descuento * por_oro` cartas.

## Lote 114

### 2241 Shoki
- Furia impresa.
- Si ataca solo, al oponente le cuesta un Oro adicional disparar
  habilidades de cartas de coste 3 o menos hasta tu proximo turno y
  Destruye hasta una carta de coste 3 o menos.
- En tu Fase Final, Destierra dos cartas de un Cementerio y luego Roba una.

### Motor
- `modificar_coste` admite `filtro` para recargos de `aplica:"disparar"`.
- `recargo_disparar` recibe la carta que dispara y aplica el filtro con
  `pasa_filtro_coste`; sin instancia, un recargo filtrado falla cerrado.

## Lote 116

### 2215 Danza Celestial
- Al jugarlo se destierra.
- Modo 1: Baraja hasta cuatro cartas del Cementerio y Roba tres.
- Modo 2: Destierra una carta propia sin habilidad de la mesa y juégala
  desde el Destierro reduciendo su coste en 1, mínimo 0.

### Motor
- `desterrar` admite `deja_referencia`, que deja las copias movidas en
  `game._referencia_mostradas`.
- `jugar_mostradas` juega ESA copia desde el Destierro con la reducción.
- El validador de `resolucion_talisman` permite `zonas`/`deja_referencia`
  junto al objetivo de `desterrar`.
- Interpretación registrada: la carta «sin habilidad» se identifica por el
  estado efectivo (`sin_habilidad_no_oro`), de modo que una conversión o un
  silencio previos la habilitan; el catálogo impreso no tiene cartas sin
  habilidad. Se exige propiedad (`propietario: propio`), no solo control.

## Lote 115

### 2243 Rey de Amarillo
- Exhumar impresa.
- Al entrar, busca en un Castillo una carta por cada Aliado que controles
  mas una y las Destierra.
- Una vez por turno, puedes Destruir uno de tus Aliados para que una carta
  de coste 3 o menos pierda su habilidad por el turno o para Robar dos.

### Motor
- Sin cambios de nucleo: `sumar` en formulas `conteo` ya estaba soportado y
  `grupo_limite` comparte el uso por turno entre las dos activadas.
- Interpretacion registrada: «cancelar la habilidad» se modela como
  `perder_habilidad` hasta el fin del turno.

## Cambios de motor de este bloque

- `buscar_segun_aliado` + filtro `mismo_coste_distinto_nombre` +
  `aliado_con_habilidad`.
- `reduccion_por_desterrar` y filtro `aliado_sacerdote`.
- Fórmula de cantidad `fuerza_evento`.
- `_inmunidad_ante_verbo` exime a `buscar_segun_aliado` (no afecta al
  objetivo).
- El validador de programas permite parámetros extra en
  `buscar_segun_aliado` (la referencia es solo `carta`).
- Observador global de `movida` para terceros y `_hay_observadores_movida`;
  `_hecho_movimiento` expone `tipo` y `jugador` y normaliza `fuente_tipo`.
- `busqueda_en` admite `castillo: "rival"`/`"oponente"`.
- Filtros `arma_o_totem_coste_3_o_menos` y `nombre_el_trauco` (este último
  preparado para 2112, aún pendiente).

Todos tocan `myl/engine/*`: la L4 sigue pendiente antes de commitear.
